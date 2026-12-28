# Can the API give us complete, correctly linked tables?

**Yes.** Every subject, observation and treatment came through, and the counts
equal CDA's own `release_metadata`.

| Table | Pulled | CDA reports |
|---|---:|---:|
| subject | 244,951 | 244,951 |
| observation | 412,267 | 412,267 |
| treatment | 66,770 | 66,770 |
| file (PDC only) | 217,502 | 217,502 |

- **Time:** 101 s for all subjects, 273 s for the PDC files, one request at a time.
- **Size as Parquet:** the five subject tables total about 12 MB; PDC files 12.5 MB.
- **Links hold:** with `COLLATE_RESULTS`, stage and grade stay on their observation
  row. 9,116 subjects have more than one distinct diagnosis, so this matters.
- **But not every stage has a diagnosis beside it:** 23,520 of 27,716 rows with a
  stage also have a diagnosis, and 14,114 of 17,886 rows with a grade. A subject's
  facts can be spread over several observation rows. We have not looked at why.
- **Cross-commons subjects:** 2,130 have data in GDC, PDC and IDC (1,122 of those
  in GC too).
- **Source identifiers** are available, such as GDC `case.case_id` and PDC
  `Case.case_id`.

Not tested: the full 4.04 million row file table, or whether the values agree
with each source commons.

## Rerun

    uv run extract.py subject data/subject.jsonl.gz
    uv run extract.py file data/file_pdc.jsonl.gz --match "file_data_at_pdc = true" --step 10000
    curl -sL https://cda.datacommons.cancer.gov/release_metadata/ > data/release_metadata.json
    duckdb < tables.sql

The API serves only the current release, so counts will change.
