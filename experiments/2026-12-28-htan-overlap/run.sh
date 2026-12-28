#!/usr/bin/env bash
# Compare HTAN records in CDA with the HTAN R package's r7 snapshot.
set -euo pipefail
cd "$(dirname "$0")"; mkdir -p data
api=https://cda.datacommons.cancer.gov
post() { curl -sSfL -m 180 -X POST -H 'content-type: application/json' -d "$2" "$api$1"; }
m='"MATCH_ALL":["project_short_name like *HTAN*"]'
# ponytail: offset pages, unordered on the server; overlap.sql checks for duplicates.
# Use ../2026-12-28-subject-extract/extract.py for anything larger.
for o in $(seq 0 10000 70000); do
  post "/data/file?limit=10000&offset=$o" "{$m}" | jq -c '.result[]'
done > data/files.jsonl
post "/data/subject?limit=10000" "{$m}" | jq -c '.result[]' > data/subjects.jsonl
duckdb < overlap.sql
