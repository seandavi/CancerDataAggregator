# CRDC coverage in Bioconductor

Checked 2026-12-28 by searching package titles and descriptions in the
Bioconductor devel `VIEWS` files. A package that doesn't mention a commons there
would be missed.

| CRDC part | Bioconductor | Coverage |
|---|---|---|
| GDC (genomic) | GenomicDataCommons, TCGAbiolinks | Strong |
| PDC (proteomic) | CPTACdata (devel) | CPTAC only |
| GC (General Commons) | HTAN | Open HTAN Phase 1 only |
| IDC (imaging) | none found; imageTCGA covers TCGA diagnostic slides | Gap |
| ICDC, CTDC, PSDC | none found | Gap |
| CDA (cross-commons search) | none found | This project |
| DRS resolution | `AnVILGCP::drs_nci_crdc()`; HTAN has its own | Duplicated |

CDA does not index PSDC (Population Science Data Commons).

## Notes

- All 13 GDC file UUIDs sampled resolved at
  `https://nci-crdc.datacommons.io/ga4gh/drs/v1/objects/<uuid>`. The form
  `dg.4DFC:<uuid>` returned 404 for the 3 tried.
- IDC publishes its own index as Parquet (`idc-index-data`), a likely route to
  an R client for imaging.

## Sources

- [NCI: CRDC overview](https://www.cancer.gov/about-nci/organization/cbiit/projects/crdc)
- [CRDC core services](https://datacommons.cancer.gov/explore/core-services)
