# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
"""Pull one CDA release through the public API into gzipped JSON lines.

    uv run etl/extract.py OUT_DIR

Writes OUT_DIR/{subject,file}/<first id>.jsonl.gz, projects.jsonl (projects that
have files but no subjects), release_metadata.json and columns.json. Rerun after an interruption: finished pieces are kept.

The API pages with LIMIT/OFFSET and no ORDER BY, so offset pages are not
guaranteed to be disjoint. Ranges of `<table>_id_alias` are.
"""
import argparse
import gzip
import http.client
import json
import time
import urllib.error
import urllib.request
from pathlib import Path

API = "https://cda.datacommons.cancer.gov"
COMMONS = ("ctdc", "gc", "gdc", "icdc", "idc", "pdc")
STEP = 10_000
PROJECT = [
    "project_id", "project_type", "project_name", "project_short_name",
    *(f"project_data_at_{c}" for c in COMMONS),
]
ADD = {
    "subject": [
        "observation_id_alias", "diagnosis", "stage", "grade", "morphology",
        "age_at_observation", "year_of_observation", "vital_status", "sex",
        "observed_anatomic_site", "resection_anatomic_site",
        *(f"observation_data_at_{c}" for c in COMMONS),
        "treatment_id_alias", "treatment_type", "therapeutic_agent",
        "treatment_anatomic_site",
        *(f"treatment_data_at_{c}" for c in COMMONS),
        *PROJECT,
        "upstream_source", "upstream_field", "upstream_id",
    ],
    "file": ["subject_id", "project_id"],
}
# Ontology expansions of the values: derived, and large.
DERIVED = ("_containing_terms", "_slim_terms", "_synonym_terms")


def call(path: str, body: dict | None = None, tries: int = 7) -> dict:
    data = None if body is None else json.dumps(body).encode()
    req = urllib.request.Request(API + path, data, {"Content-Type": "application/json"})
    for i in range(tries):
        try:
            with urllib.request.urlopen(req, timeout=300) as r:
                return json.load(r)
        except urllib.error.HTTPError as e:
            if e.code < 500 and e.code != 429:
                raise SystemExit(f"HTTP {e.code}: {e.read().decode()[:500]}")
            err: Exception = e
        except (OSError, ValueError, http.client.IncompleteRead) as e:  # dropped connection, cut-off JSON
            err = e
        print(f"retry {i + 1} {path}: {err}", flush=True)
        time.sleep(2**i)
    raise SystemExit(f"gave up after {tries} tries: {err}")


def strip(x):
    if isinstance(x, dict):
        return {k: strip(v) for k, v in x.items() if not k.endswith(DERIVED)}
    return [strip(v) for v in x] if isinstance(x, list) else x


def pull(table: str, out: Path) -> None:
    out.mkdir(parents=True, exist_ok=True)
    key, path = f"{table}_id_alias", f"/data/{table}"
    want = call(f"{path}?limit=1", {"MATCH_ALL": []})["total_row_count"]
    lo = got = 0
    t0 = time.time()
    while got < want:
        if lo > 100_000_000:
            raise SystemExit("ID range ran away; are the aliases still dense?")
        piece = out / f"{lo:09d}.jsonl.gz"
        if piece.exists():
            with gzip.open(piece, "rt") as f:
                got += sum(1 for _ in f)
        else:
            r = call(f"{path}?limit={STEP}", {
                "MATCH_ALL": [f"{key} >= {lo}", f"{key} < {lo + STEP}"],
                "ADD_COLUMNS": ADD[table],
                "COLLATE_RESULTS": table == "subject",
            })
            rows = r["result"]
            if len(rows) != r["total_row_count"]:
                raise SystemExit(f"{piece}: {len(rows)} of {r['total_row_count']} rows")
            part = piece.with_suffix(".part")
            with gzip.open(part, "wt", compresslevel=5) as f:
                f.writelines(json.dumps(strip(row)) + "\n" for row in rows)
            part.rename(piece)
            got += len(rows)
        lo += STEP
        print(f"{table} {got}/{want} {time.time() - t0:.0f}s", flush=True)


def rows(folder: Path):
    for piece in sorted(folder.glob("*.jsonl.gz")):
        with gzip.open(piece, "rt") as f:
            yield from map(json.loads, f)


def pull_file_projects(out: Path) -> None:
    known = {p["project_id"] for r in rows(out / "subject") for p in r["project_columns"]}
    missing = {p for r in rows(out / "file") for p in r["project_id"]} - known
    found = []
    for project in sorted(missing):
        r = call("/data/file?limit=1", {
            "MATCH_ALL": [f"project_id = {project}"], "ADD_COLUMNS": PROJECT,
            "COLLATE_RESULTS": True,
        })
        found += [p for p in strip(r["result"][0])["project_columns"] if p["project_id"] == project]
    (out / "projects.jsonl").write_text("".join(json.dumps(p) + "\n" for p in found))
    print(f"{len(found)} projects without subjects")


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("out", type=Path)
    out = p.parse_args().out
    out.mkdir(parents=True, exist_ok=True)
    release = call("/release_metadata/")
    saved = out / "release_metadata.json"
    if not saved.exists():
        part = saved.with_suffix(".part")
        part.write_text(json.dumps(release))
        part.rename(saved)
    elif json.loads(saved.read_text()) != release:
        raise SystemExit(f"{out} holds a different CDA release; use a new directory")
    (out / "columns.json").write_text(json.dumps(call("/columns/")))
    for table in ADD:
        pull(table, out / table)
    pull_file_projects(out)
    if call("/release_metadata/") != release:
        raise SystemExit("CDA changed release during the pull; start again")
    (out / "COMPLETE").touch()  # build.py requires it
    print("done")


if __name__ == "__main__":
    main()
