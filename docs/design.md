# Design (proposal, 2026-12-28)

Follow the [HTAN](https://github.com/seandavi/HTAN) package: publish a pinned
Parquet snapshot and query it with DuckDB and dbplyr.

## Why a snapshot and not a live API client

- We found no way to query an old CDA release through the API.
- CDA changes by release, so a live client is rarely fresher than a snapshot.
- Joins work, and package checks can run against a small bundled fixture.
- Python and other languages can read the same files.

The cost is an ETL to run for each CDA release.

## Tables

| Table | One row per |
|---|---|
| `subject` | subject |
| `observation` | clinical observation of a subject (diagnosis, stage, grade, ...) |
| `treatment` | treatment of a subject |
| `project` | project, study, program or collection |
| `subject_project` | subject and project |
| `subject_upstream` | subject and identifier at a source commons |
| `file` | file, or DICOM series for IDC |
| `file_subject`, `file_project` | links |
| `file_drs` | file and DRS object; an IDC series can have many |

`mutation` is left out: GDC already serves it. DRS IDs get a plain lower-case
UUID column, because prefixes differ between sources.

## R functions

Written so far, for a local snapshot directory: `cda_con()`, `cda_tables()`,
`cda_columns()` and `cda_tbl()`. The full proposal:

`cda_con()`, `cda_release()`, `cda_tables()`, `cda_columns()`, `cda_tbl()`,
`cda_subjects()`, `cda_files()`. No downloads or loading at first; packages
such as GenomicDataCommons take the identifiers.

## Open questions

- May we redistribute the metadata, and would the CDA team provide an export?
- Do CDA identifiers work directly in GenomicDataCommons and with PDC?
- How large is the full `file` table, and how long does it take to pull?
- What does an observation or treatment row mean in each source?
