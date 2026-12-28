# Do CDA's identifiers work at the source commons?

**Yes**, in every sample we tried, with one catch for GDC index files. Checked
2026-12-28 against CDA release December 2026 and GDC Data Release 46.0.

| Identifier | Tested against | Result |
|---|---|---|
| `case.case_id` in `subject_upstream` | GDC cases | 25 of 25 found |
| `Case.case_id` in `subject_upstream` | PDC cases | 26 of 26 found |
| `file_id` of GDC data files | GDC files | 700 of 700, same name and size |
| `file_id` of GDC index files (BAI, TBI) | GDC files | 0 of 300 |
| DRS UUID | CRDC DRS server | 40 of 40 resolved (GDC, PDC, GC) |
| `file_id` of IDC series | IDC's public S3 buckets | 42 of 42 name a folder with exactly the images CDA lists |

- The cases are 25 random subjects with data in GDC, PDC and IDC.
- **Index files:** GDC lists them under their parent file, not in its file search.
  They were the only GDC files without a match, and CDA gives them no `access`.
- **DRS UUIDs** equal `file_id` for the GDC and PDC files, but not for GC.
- **IDC series** list one DRS object per image, about 50 for each series. The
  folder makes that list redundant, so the snapshot keeps only the count.

## Why do some stages have no diagnosis beside them?

Every one of the 412,267 observation rows comes from exactly one commons, so CDA
does not merge a subject's facts across sources. Of the 4,196 rows with a stage
but no diagnosis, 3,459 come from GC.

## Rerun

    uv run cases.py RAW_DIR
    uv run gdc_files.py RAW_DIR
    uv run idc_series.py

`RAW_DIR` is the output of `etl/extract.py`. The live services change, so results may.
