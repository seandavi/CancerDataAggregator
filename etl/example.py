# /// script
# requires-python = ">=3.11"
# dependencies = ["duckdb>=1.5", "mlcroissant>=1.0"]
# ///
"""Rebuild the example snapshot in inst/extdata/example.

    uv run etl/example.py

Every subject, file and identifier is invented, but values are written the way CDA writes
them, so that filters shown in the docs also work on a real release. The rows go through build.py,
so the example always has the layout of a real snapshot. Column descriptions
come from CDA's API.
"""
import gzip
import json
import tempfile
from pathlib import Path

from build import COMMONS, build
from extract import call

OUT = Path(__file__).parent.parent / "inst" / "extdata" / "example"


def at(kind: str, commons: list[str]) -> dict:
    return {f"{kind}_data_at_{c}": c in commons for c in COMMONS}


# commons, species, born, died
SUBJECTS = [
    (["gc", "gdc", "idc", "pdc"], "human", 1950, 2019),
    (["gdc", "idc"], "human", 1962, None),
    (["gdc", "pdc"], "human", None, None),
    (["gc", "idc"], "human", 1948, 2020),
    (["gdc"], "human", 1971, None),
    (["idc"], "human", None, None),
    (["icdc"], "dog", None, None),
    (["ctdc"], "human", 1959, None),
]
# subject number, commons, diagnosis, stage, grade, age, year, vital status, sex, site
OBSERVATIONS = [
    # Subject 1's stage is on a different row from its diagnosis, as happens in CDA.
    (1, "gdc", "Adenocarcinoma", None, "High Grade G3", 67, 2017, None, "male", "lung"),
    (1, "gc", None, "Stage III", None, 68, 2018, "dead", None, None),
    (2, "gdc", "Adenocarcinoma", "Stage IA", "Low Grade G1", 55, 2017, "alive", "female", "lung"),
    (3, "pdc", "Infiltrating ductular carcinoma", "Stage II", "Intermediate Grade G2", None, None, None, "female", "breast"),
    (4, "gc", "Adenocarcinoma", "Stage IV", None, 70, 2018, "dead", "male", "colon"),
    (5, "gdc", "Infiltrating ductular carcinoma", "Stage I", "Low Grade G1", 44, 2015, None, "female", "breast"),
    (5, "gdc", "Serous carcinoma", "Stage 2", None, 49, 2020, "alive", None, "ovary"),
    (7, "icdc", "Osteosarcoma", None, None, 8, None, None, "male", "limb bone"),
    (8, "ctdc", "Malignant melanoma", "Stage IV", None, 61, 2020, None, "male", "skin of body"),
]
# subject number, commons, type, agent, site
TREATMENTS = [
    (1, "gdc", "Chemotherapy", "Cisplatin", None),
    (1, "gdc", "Radiation Therapy, NOS", None, "lung"),
    (3, "pdc", "Surgery, NOS", None, "breast"),
    (4, "gc", "Chemotherapy", "Fluorouracil", None),
    (8, "ctdc", "Immunotherapy", "Pembrolizumab", None),
]
# commons, subject numbers, format, category, access, size, number of DRS objects
FILES = [
    ("gdc", [1], "BAM", "Sequencing Reads", "controlled", 9_000_000_000, 1),
    ("gdc", [1], "TSV", "Transcriptome Profiling", "open", 4_000_000, 1),
    ("gdc", [1, 2, 3, 5], "TSV", "Copy Number Variation", "open", 2_000_000, 1),
    ("pdc", [1, 3], "RAW", "Raw Mass Spectra", "open", 1_000_000_000, 1),
    ("idc", [1], "DICOM", "Computed Tomography", "open", 60_000_000, 3),
    ("idc", [2], "DICOM", "Slide Microscopy", "open", 500_000_000, 2),
    ("idc", [4], "DICOM", "Magnetic Resonance", "open", 30_000_000, 2),
    ("gc", [4], "FASTQ", "Sequencing Reads", "controlled", 5_000_000_000, 1),
    ("icdc", [7], "VCF", "Variant Calls", "open", 1_000_000, 1),
    ("ctdc", [8], "PDF", None, None, 200_000, 0),
    ("gc", [], "CSV", None, "open", 10_000, 1),
]


def sid(n: int) -> str:
    return f"EXAMPLE.S{n:02d}"


def uuid(n: int) -> str:
    return f"00000000-0000-4000-8000-{n:012d}"


def project(commons: str) -> dict:
    return {
        "project_id": f"{commons.upper()}.example.project", "project_type": "project",
        "project_name": f"Invented {commons.upper()} project",
        "project_short_name": f"EX-{commons.upper()}", **at("project", [commons]),
    }


# Like caNanoLab in CDA, a project that has files but no subjects.
FILES_ONLY = {**project("gc"), "project_id": "GC.example.files-only", "project_name": "Invented GC project without subjects",
              "project_short_name": "EX-GC-FILES"}


def subjects() -> list[dict]:
    rows = []
    for n, (commons, species, born, died) in enumerate(SUBJECTS, 1):
        rows.append({
            "subject_id": sid(n), "subject_crdc_id": None, "species": species,
            "year_of_birth": born, "year_of_death": died,
            "cause_of_death": "Cancer-Related Death" if died else None, "race": None, "ethnicity": None,
            **at("subject", commons), "subject_data_source_count": len(commons),
            "subject_id_alias": n,
            "observation_columns": [
                {
                    "observation_id_alias": i, "diagnosis": dx, "stage": stage, "grade": grade,
                    "morphology": None, "age_at_observation": age, "year_of_observation": year,
                    "vital_status": vital, "sex": sex, "observed_anatomic_site": site,
                    "resection_anatomic_site": None, **at("observation", [source]),
                }
                for i, (s, source, dx, stage, grade, age, year, vital, sex, site)
                in enumerate(OBSERVATIONS, 1) if s == n
            ],
            "treatment_columns": [
                {
                    "treatment_id_alias": i, "treatment_type": kind, "therapeutic_agent": agent,
                    "treatment_anatomic_site": site, **at("treatment", [source]),
                }
                for i, (s, source, kind, agent, site) in enumerate(TREATMENTS, 1) if s == n
            ],
            "project_columns": [project(c) for c in commons],
            "upstream_identifiers_columns": [
                {"upstream_source": c.upper(), "upstream_field": "example.id",
                 "upstream_id": f"{c.upper()}-{n:02d}"}
                for c in commons
            ],
        })
    return rows


def files() -> list[dict]:
    drs = 100
    rows = []
    for n, (commons, who, form, category, access, size, count) in enumerate(FILES, 1):
        uris = [f"drs://dg.4dfc:{uuid(drs + i)}" for i in range(count)]
        drs += count
        rows.append({
            "file_id": ("dg.4DFC/" if commons in ("gc", "ctdc") else "") + uuid(n), "file_crdc_id": None,
            "file_name": None if commons == "idc" else f"example_{n:02d}.{form.lower()}",
            "file_description": None, "drs_uri": ",".join(uris) or None, "access": access,
            "size": size, "format": form, "file_type": None, "category": category,
            **at("file", [commons]), "file_data_source_count": 1, "file_id_alias": n,
            "anatomic_site": ["lung"] if n == 1 else [], "tumor_vs_normal": ["tumor"],
            "subject_id": [sid(s) for s in who],
            "project_id": [f"{commons.upper()}.example.project" if who else FILES_ONLY["project_id"]],
        })
    return rows


def main() -> None:
    tables = {"subject": subjects(), "file": files()}
    counts = {
        **{t: len(rows) for t, rows in tables.items()}, "observation": len(OBSERVATIONS),
        "treatment": len(TREATMENTS), "project": len(COMMONS) + 1,
    }
    release = [
        {"cda_table": t, "data_source": "CDA", "data_source_version": "Example",
         "data_source_extraction_date": "2026-12-28", "data_source_row_count": n}
        for t, n in counts.items()
    ]
    with tempfile.TemporaryDirectory() as tmp:
        raw = Path(tmp)
        for table, rows in tables.items():
            (raw / table).mkdir()
            (raw / table / "0.jsonl.gz").write_bytes(
                gzip.compress("\n".join(map(json.dumps, rows)).encode())
            )
        (raw / "projects.jsonl").write_text(json.dumps(FILES_ONLY) + "\n")
        (raw / "release_metadata.json").write_text(json.dumps({"result": release}))
        (raw / "columns.json").write_text(json.dumps(call("/columns/")))
        build(raw, OUT, release="example")
    (OUT / "README.md").unlink()  # the dataset card describes real data


if __name__ == "__main__":
    main()
