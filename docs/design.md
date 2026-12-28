# Design

Follow the [HTAN](https://github.com/seandavi/HTAN) package: publish a pinned
Parquet snapshot and query it with DuckDB and dbplyr.

## Why a snapshot and not a live API client

- We found no way to query an old CDA release through the API.
- CDA changes by release, so a live client is rarely fresher than a snapshot.
- Joins work, and package checks can run against a small bundled example.
- Python and other languages can read the same files.

The cost is an ETL to run for each CDA release.

## How it fits together

    CDA API -> etl/extract.py -> etl/build.py -> Hugging Face (one tag per release) -> cda_con()

- **Extract** pulls ranges of CDA's internal IDs, because the API's offset pages are
  unordered. It resumes, and stops if CDA changes release during the pull.
- **Build** stops if a row count differs from CDA's own, a key is not unique, or a link
  points nowhere.
- **`croissant.json`** is the only manifest: file names, checksums and the description of
  every table and column.
- **The client** reads it, downloads what it needs into a cache, checks it, and opens
  one DuckDB view per table.

## Decisions

- **File tables are opt-in** (`files = TRUE`), because they are much larger than the rest.
- **Files are linked by `file_id_alias`**, CDA's integer key. Repeating the `file_id` UUIDs
  in each link table would cost far more space.
- **IDC's DRS lists are reduced to a count.** They hold 58.7 million random UUIDs,
  and `file_id` already names the series folder in IDC's public buckets
  ([experiment](../experiments/2026-12-28-identifiers/README.md)).
- **Rows are sorted for lookups:** links by subject or project, files by commons, category
  and format. Compared with CDA's own order, `file` is 7% smaller and finding a category about
  30% faster, and `file_subject` is 40% smaller.
- **CDA's identifiers are kept as they are**, including 3,228 broken ones from GC.
- **`mutation` is left out.** GDC already serves it.
- **No downloads of data files.** Packages such as GenomicDataCommons take the identifiers.

## Open questions

- Confirmation that we may redistribute the metadata, and whether the CDA team would
  provide an export ([#1](https://github.com/seandavi/CancerDataAggregator/issues/1)).
