# Could the HTAN package reuse CDA's tables?

**As an optional join, not as a replacement.** Compared with the HTAN package's
r7 snapshot:

| | HTAN r7 | CDA |
|---|---:|---:|
| Participants | 2,415 | 2,413 of the same |
| Files with a DRS ID | 66,244 | all 66,244, plus 11,091 more in GC |
| All files | 219,417 (linked to a participant) | 77,701 |

- The 11,091 extra files are a mix of controlled sequencing (FASTQ, BAM) and open
  images and tables (TIFF, SVS, CSV). We don't know why the snapshot lacks them.
- CDA also lists 366 HTAN image series in IDC.
- HTAN's biospecimen, lineage, assay and Synapse metadata have no counterpart in
  the CDA columns.
- Join on the DRS UUID: HTAN writes `dg.4DFC/<uuid>`, CDA `drs://dg.4dfc:<uuid>`.

Rerun with `./run.sh` (needs curl, jq and duckdb).
