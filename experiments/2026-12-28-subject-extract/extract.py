# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
"""Pull CDA rows by internal ID range and write one JSON object per line.

    uv run extract.py subject data/subject.jsonl.gz
    uv run extract.py file data/file_pdc.jsonl.gz --match "file_data_at_pdc = true"

The API pages with LIMIT/OFFSET and no ORDER BY, so offset pages are not
guaranteed to be disjoint. Ranges of `<table>_id_alias` are.
"""
import argparse
import gzip
import json
import time
import urllib.error
import urllib.request
from pathlib import Path

API = "https://cda.datacommons.cancer.gov"
ADD = {
    "subject": [
        "observation_id_alias", "diagnosis", "stage", "grade", "morphology",
        "age_at_observation", "year_of_observation", "vital_status", "sex",
        "observed_anatomic_site", "resection_anatomic_site",
        "treatment_id_alias", "treatment_type", "therapeutic_agent",
        "treatment_anatomic_site", "project_id",
        "upstream_source", "upstream_field", "upstream_id",
    ],
    "file": ["subject_id", "project_id"],
}
DERIVED = ("_containing_terms", "_slim_terms", "_synonym_terms")


def post(path: str, body: dict, tries: int = 5) -> dict:
    req = urllib.request.Request(
        API + path, json.dumps(body).encode(), {"Content-Type": "application/json"}
    )
    for i in range(tries):
        try:
            with urllib.request.urlopen(req, timeout=180) as r:
                return json.load(r)
        except urllib.error.HTTPError as e:
            if e.code < 500 and e.code != 429:
                raise SystemExit(f"HTTP {e.code}: {e.read().decode()[:500]}")
            err = e
        except (urllib.error.URLError, TimeoutError) as e:
            err = e
        time.sleep(2**i)
    raise SystemExit(f"gave up after {tries} tries: {err}")


def strip(x):
    """Drop the ontology expansion columns, which are derived from the values."""
    if isinstance(x, dict):
        return {k: strip(v) for k, v in x.items() if not k.endswith(DERIVED)}
    return [strip(v) for v in x] if isinstance(x, list) else x


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("table", choices=ADD)
    p.add_argument("out", type=Path)
    p.add_argument("--match", action="append", default=[])
    p.add_argument("--step", type=int, default=5000)
    p.add_argument("--max-ranges", type=int, help="stop early, for testing")
    a = p.parse_args()
    key = f"{a.table}_id_alias"
    path = f"/data/{a.table}"

    def body(*extra: str, add: list[str] | None = None) -> dict:
        return {"MATCH_ALL": [*a.match, *extra], "ADD_COLUMNS": add or [],
                "COLLATE_RESULTS": a.table == "subject"}

    want = post(f"{path}?limit=1", body())["total_row_count"]
    a.out.parent.mkdir(parents=True, exist_ok=True)
    lo = got = n = 0
    t0 = time.time()
    with gzip.open(a.out, "wt") as f:
        while got < want and (a.max_ranges is None or n < a.max_ranges):
            r = post(f"{path}?limit={a.step}",
                     body(f"{key} >= {lo}", f"{key} < {lo + a.step}", add=ADD[a.table]))
            for row in r["result"]:
                f.write(json.dumps(strip(row)) + "\n")
            got, lo, n = got + len(r["result"]), lo + a.step, n + 1
            if n % 10 == 0:
                print(f"{got}/{want} id<{lo} {time.time() - t0:.0f}s", flush=True)
            if lo > 100_000_000:
                raise SystemExit("ID range ran away; are the aliases still dense?")
    print(f"done {got}/{want} in {time.time() - t0:.0f}s")


if __name__ == "__main__":
    main()
