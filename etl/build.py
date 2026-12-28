# /// script
# requires-python = ">=3.11"
# dependencies = ["duckdb>=1.5", "mlcroissant>=1.0"]
# ///
"""Turn a raw pull from extract.py into a checked snapshot.

    uv run etl/build.py RAW_DIR OUT_DIR

Writes one Parquet file per table, croissant.json (which the R package reads
to find, verify and describe the tables) and README.md, the dataset card.
Stops if a count differs from CDA's own or a link points nowhere.
"""
import argparse
import hashlib
import json
from datetime import datetime
from pathlib import Path

import duckdb
import mlcroissant

HOME = "https://github.com/seandavi/CancerDataAggregator"
REPO = "seandavis/cda"
COMMONS = ("ctdc", "gc", "gdc", "icdc", "idc", "pdc")
ONE_DRS = "^drs://dg\\.4dfc[:/]([0-9a-f-]{36,})$"

# name: (description, SQL). Order is the order of the dataset card. Rows are sorted for the
# common lookups: by subject, by project, and files by commons and kind.
TABLES = {
    "subject": (
        "One row per subject, with the commons that hold data on it. Most subjects are patients; "
        "some are animals, cell lines or laboratory controls.",
        """SELECT * EXCLUDE (observation_columns, treatment_columns, project_columns,
        upstream_identifiers_columns) FROM s ORDER BY subject_id_alias""",
    ),
    "observation": (
        "One row per clinical observation of a subject. Each row comes from one commons, "
        "and a subject's facts can be spread over several rows.",
        """SELECT * FROM (SELECT subject_id, unnest(observation_columns, recursive := true) FROM s)
        ORDER BY subject_id, observation_id_alias""",
    ),
    "treatment": (
        "One row per treatment of a subject.",
        """SELECT * FROM (SELECT subject_id, unnest(treatment_columns, recursive := true) FROM s)
        ORDER BY subject_id, treatment_id_alias""",
    ),
    "project": (
        "One row per project, study, program or collection.",
        "SELECT * FROM p ORDER BY project_id",
    ),
    "subject_project": (
        "Links subjects to projects.",
        """SELECT DISTINCT subject_id, project.project_id AS project_id
        FROM (SELECT subject_id, unnest(project_columns) AS project FROM s)
        ORDER BY project_id, subject_id""",
    ),
    "subject_upstream": (
        "Each subject's identifiers at the source commons.",
        """SELECT DISTINCT * FROM (
        SELECT subject_id, unnest(upstream_identifiers_columns, recursive := true) FROM s)
        ORDER BY upstream_source, upstream_field, subject_id, upstream_id""",
    ),
    "file": (
        "One row per file or, for IDC, per DICOM series.",
        f"""SELECT * EXCLUDE (drs_uri, subject_id, project_id),
        nullif(regexp_extract(lower(drs_uri), '{ONE_DRS}', 1), '') AS drs_id,
        coalesce(len(string_split(drs_uri, ',')), 0) AS drs_count
        FROM f ORDER BY file_data_at_gdc DESC, file_data_at_pdc DESC, file_data_at_gc DESC,
        file_data_at_idc DESC, file_data_at_icdc DESC, category, format, file_id_alias""",
    ),
    "file_subject": (
        "Links files to subjects.",
        """SELECT DISTINCT * FROM (SELECT file_id_alias, unnest(subject_id) AS subject_id FROM f)
        ORDER BY subject_id, file_id_alias""",
    ),
    "file_project": (
        "Links files to projects.",
        """SELECT DISTINCT * FROM (SELECT file_id_alias, unnest(project_id) AS project_id FROM f)
        ORDER BY project_id, file_id_alias""",
    ),
    "source": (
        "The version of each source commons that this CDA release was built from.",
        """SELECT DISTINCT data_source AS source, data_source_version AS version,
        data_source_extraction_date::DATE AS extraction_date
        FROM r ORDER BY source, extraction_date, version""",
    ),
}

# Descriptions of columns that CDA does not describe, or that we made.
OURS = {
    "subject_id_alias": "CDA's internal integer key for this subject. Changes between releases.",
    "file_id_alias": "CDA's internal integer key for this file. Joins file to file_subject "
    "and file_project. Changes between releases.",
    "observation_id_alias": "CDA's internal integer key for this observation.",
    "treatment_id_alias": "CDA's internal integer key for this treatment.",
    "drs_id": "Identifier of the file's DRS object, to look up at "
    "https://nci-crdc.datacommons.io/ga4gh/drs/v1/objects/<drs_id>. "
    "Missing where CDA lists none or, for an IDC series, several.",
    "drs_count": "Number of DRS objects that CDA lists for this file.",
    "file_type": "Kind of data in the file. Most commons give a numeric code, not a name; "
    "for GDC, look the file up to get its data type.",
    "source": "Data commons, or CDA itself.",
    "version": "Version of the source, as CDA reports it.",
    "extraction_date": "Date that CDA extracted the source.",
}


def quote(path: Path) -> str:
    return "'" + str(path).replace("'", "''") + "'"


CROISSANT_TYPE = {"BOOLEAN": "sc:Boolean", "BIGINT": "sc:Integer", "DATE": "sc:Date"}


def load(con: duckdb.DuckDBPyConnection, raw: Path) -> None:
    big = "maximum_object_size = 100000000"
    for name, table in (("s", "subject"), ("f", "file")):
        con.execute(
            f"""CREATE TABLE {name} AS SELECT * FROM read_json({quote(raw / table / '*.jsonl.gz')},
            format = 'newline_delimited', union_by_name = true, sample_size = -1, {big})"""
        )
    con.execute(
        """CREATE TABLE p AS SELECT DISTINCT unnest(project_columns, recursive := true) FROM s"""
    )
    con.execute(f"INSERT INTO p BY NAME SELECT * FROM read_json({quote(raw / 'projects.jsonl')})")
    con.execute(
        f"""CREATE TABLE r AS SELECT unnest(result, recursive := true)
        FROM read_json({quote(raw / 'release_metadata.json')}, {big})"""
    )


def check(con: duckdb.DuckDBPyConnection) -> list[str]:
    def one(sql: str):
        return con.execute(sql).fetchone()[0]

    problems = []
    for table, key in (
        ("subject", "subject_id"), ("observation", "observation_id_alias"),
        ("treatment", "treatment_id_alias"), ("project", "project_id"), ("file", "file_id"),
    ):
        rows, keys = one(f"SELECT count(*) FROM {table}"), one(f"SELECT count(DISTINCT {key}) FROM {table}")
        cda = one(f"SELECT max(data_source_row_count) FROM r WHERE cda_table = '{table}' AND data_source = 'CDA'")
        print(f"{table}: {rows:,} rows, {keys:,} distinct {key}, CDA reports {cda:,}")
        if rows != keys:
            problems.append(f"{table}: {key} is not unique")
        if rows != cda:
            problems.append(f"{table}: {rows} rows, CDA reports {cda}")
    if one("SELECT count(DISTINCT file_id_alias) FROM file") != one("SELECT count(*) FROM file"):
        problems.append("file: file_id_alias is not unique")
    for table, key, parent in (
        ("observation", "subject_id", "subject"), ("treatment", "subject_id", "subject"),
        ("subject_project", "subject_id", "subject"), ("subject_project", "project_id", "project"),
        ("subject_upstream", "subject_id", "subject"), ("file_subject", "subject_id", "subject"),
        ("file_subject", "file_id_alias", "file"), ("file_project", "project_id", "project"),
        ("file_project", "file_id_alias", "file"),
    ):
        lost = one(
            f"""SELECT count(*) FROM {table}
            WHERE {key} IS NULL OR {key} NOT IN (SELECT {key} FROM {parent})"""
        )
        if lost:
            problems.append(f"{table}: {lost} rows whose {key} is not in {parent}")
    # drs_id must account for every file that has exactly one DRS URI.
    lost = one("SELECT count(*) FROM file WHERE (drs_count = 1) <> (drs_id IS NOT NULL)")
    if lost:
        problems.append(f"file: {lost} rows with a DRS URI in an unknown form")
    return problems


def describe(column: str, cda: dict[str, str]) -> str:
    if column in OURS:
        return OURS[column]
    if cda.get(column):
        return cda[column]
    for kind in ("subject", "observation", "treatment", "project", "file"):
        if column == f"{kind}_data_source_count":
            return f"Number of commons with data on this {kind}."
        for commons in COMMONS:
            if column == f"{kind}_data_at_{commons}":
                return f"Is there data on this {kind} at {commons.upper()}?"
    raise SystemExit(f"no description for column {column}")


def croissant(release: str, version: str, date: str, tables: list[dict]) -> dict:
    base = f"https://huggingface.co/datasets/{REPO}/resolve/{release}"
    return {
        "@context": {
            "@language": "en", "@vocab": "https://schema.org/", "sc": "https://schema.org/",
            "cr": "http://mlcommons.org/croissant/", "dct": "http://purl.org/dc/terms/",
            "citeAs": "cr:citeAs", "column": "cr:column", "conformsTo": "dct:conformsTo",
            "dataType": {"@id": "cr:dataType", "@type": "@vocab"}, "extract": "cr:extract",
            "field": "cr:field", "fileObject": "cr:fileObject", "recordSet": "cr:recordSet",
            "repeated": "cr:repeated", "source": "cr:source",
        },
        "@type": "sc:Dataset",
        "conformsTo": "http://mlcommons.org/croissant/1.0",
        "name": "cda",
        "description": f"Unofficial snapshot of the metadata in NCI's Cancer Data Aggregator, release {version}.",
        "version": release,
        "datePublished": date,
        "url": f"https://huggingface.co/datasets/{REPO}",
        "creator": {"@type": "sc:Person", "name": "Sean Davis", "url": HOME},
        "citeAs": f"Cancer Data Aggregator, National Cancer Institute, release {version}. "
        f"Snapshot by the CancerDataAggregator R package, {HOME}.",
        "distribution": [
            {
                "@type": "cr:FileObject", "@id": f"{t['name']}.parquet", "name": f"{t['name']}.parquet",
                "contentUrl": f"{base}/{t['name']}.parquet", "contentSize": f"{t['bytes']} B",
                "encodingFormat": "application/vnd.apache.parquet", "sha256": t["sha256"],
            }
            for t in tables
        ],
        "recordSet": [
            {
                "@type": "cr:RecordSet", "@id": t["name"], "name": t["name"], "description": t["description"],
                "field": [
                    {
                        "@type": "cr:Field", "@id": f"{t['name']}/{c['name']}", "name": c["name"],
                        "description": c["description"],
                        "dataType": CROISSANT_TYPE.get(c["type"], "sc:Text"),
                        **({"repeated": True} if c["type"].endswith("[]") else {}),
                        "source": {
                            "fileObject": {"@id": f"{t['name']}.parquet"},
                            "extract": {"column": c["name"]},
                        },
                    }
                    for c in t["columns"]
                ],
            }
            for t in tables
        ],
    }


def card(release: str, version: str, tables: list[dict]) -> str:
    configs = "\n".join(
        f"- config_name: {t['name']}\n  data_files: {t['name']}.parquet" for t in tables
    )
    rows = "\n".join(
        f"| `{t['name']}` | {t['rows']:,} | {t['bytes'] / 1e6:.1f} | {t['description']} |" for t in tables
    )
    return f"""---
license: other
license_name: cda-no-explicit-license
pretty_name: Cancer Data Aggregator metadata snapshot
tags:
- cancer
- crdc
- metadata
- bioconductor
configs:
{configs}
---

# Cancer Data Aggregator metadata, {version}

The metadata in NCI's [Cancer Data Aggregator (CDA)](https://cda.readthedocs.io/en/latest/),
which links subjects and files across six commons of the
[Cancer Research Data Commons](https://datacommons.cancer.gov/), as Parquet tables.

**This is an unofficial copy.** It was made from CDA's public API by the
[CancerDataAggregator]({HOME}) project, which is not run by NCI. We found no explicit license
for the metadata. If you use it, credit CDA and the source commons. The data files stay in
the commons, and access to controlled files goes through dbGaP.

Each CDA release is a git tag here. This one is `{release}`.

| Table | Rows | MB | Contents |
|---|---:|---:|---|
{rows}

`croissant.json` describes every column and gives each file's checksum.

## Use it

In R, with the [CancerDataAggregator]({HOME}) package:

```r
con <- CancerDataAggregator::cda_con("{release}")
```

In DuckDB:

```sql
SELECT count(*) FROM 'hf://datasets/{REPO}@{release}/subject.parquet'
WHERE subject_data_at_gdc AND subject_data_at_pdc AND subject_data_at_idc;
```

## Before you analyze

- Each observation comes from one commons, and a subject can have several. A stage and a
  diagnosis on different rows may not describe the same tumor.
- CDA identifiers can change between releases. Use `subject_upstream` to refer to a subject
  at its source.
- IDC rows in `file` are DICOM series. CDA lists a DRS object for every image in a series;
  this copy keeps only their number (`drs_count`). In IDC's public buckets, `file_id` is the
  name of the folder that holds the series.
- Not every file has an `access` value. It is missing for GDC index files (BAI, TBI), which GDC
  lists only under their parent file, and for all CTDC files.
- In `file_id`, GC and CTDC identifiers have the prefix `dg.4DFC/`.
- CDA's `mutation` table is not included. The Genomic Data Commons serves those data.
"""


def build(raw: Path, out: Path, release: str | None = None) -> str:
    """Build the snapshot and return its release name, such as 2026-12."""
    out.mkdir(parents=True, exist_ok=True)
    con = duckdb.connect()
    load(con, raw)
    for name, (_, sql) in TABLES.items():
        con.execute(f"CREATE TABLE {name} AS {sql}")
        # Columns with no value at all are read as JSON.
        for column, kind in con.execute(
            f"SELECT column_name, data_type FROM duckdb_columns() WHERE table_name = '{name}'"
        ).fetchall():
            empty = {"JSON": "VARCHAR", '"NULL"': "VARCHAR", "JSON[]": "VARCHAR[]"}
            if kind in empty:
                con.execute(f'ALTER TABLE {name} ALTER "{column}" TYPE {empty[kind]}')
    problems = check(con)
    if problems:
        raise SystemExit("\n".join(problems))

    version, date = con.execute("SELECT version, extraction_date FROM source WHERE source = 'CDA'").fetchone()
    release = release or datetime.strptime(version, "%B %Y").strftime("%Y-%m")  # "December 2026"
    cda = {
        c["column"]: c["description"]
        for c in json.loads((raw / "columns.json").read_text())["result"]
    }
    tables = []
    for name, (description, _) in TABLES.items():
        path = out / f"{name}.parquet"
        con.execute(f"COPY {name} TO {quote(path)} (FORMAT parquet, COMPRESSION zstd, COMPRESSION_LEVEL 15)")
        tables.append({
            "name": name, "description": description, "bytes": path.stat().st_size,
            "rows": con.execute(f"SELECT count(*) FROM {quote(path)}").fetchone()[0],
            "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
            "columns": [
                {"name": c, "type": t, "description": describe(c, cda)}
                for c, t, *_ in con.execute(f"DESCRIBE {name}").fetchall()
            ],
        })
        print(f"{path.name}: {tables[-1]['rows']:,} rows, {tables[-1]['bytes'] / 1e6:.1f} MB")
    meta = croissant(release, version, str(date), tables)
    (out / "croissant.json").write_text(json.dumps(meta, indent=1) + "\n")
    mlcroissant.Dataset(jsonld=meta)  # raises if invalid
    (out / "README.md").write_text(card(release, version, tables))
    return release


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("raw", type=Path)
    p.add_argument("out", type=Path)
    a = p.parse_args()
    if not (a.raw / "COMPLETE").exists():
        raise SystemExit(f"{a.raw} is not a finished pull; rerun extract.py")
    print(f"release {build(a.raw, a.out)} is ready in {a.out}")


if __name__ == "__main__":
    main()
