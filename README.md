# CancerDataAggregator

Versioned Parquet releases of the metadata in NCI's
[Cancer Data Aggregator (CDA)](https://cda.readthedocs.io/en/latest/), and an R
client for them. **Unofficial, and at the experiment stage: there is no package
or data release yet.**

CDA indexes subjects and files across six commons of the
[Cancer Research Data Commons](https://datacommons.cancer.gov/): GDC, PDC, IDC,
GC, ICDC and CTDC. It answers "which patients have genomic, proteomic *and*
imaging data?" Its public API serves only the current release. We want results
that can be pinned to a release and queried with dplyr or SQL.

## Plan

    CDA API -> extract -> check counts -> Parquet + Croissant -> R client (DuckDB + dbplyr)

Files stay where NCI hosts them. This project distributes metadata only.

## Contents

- [docs/design.md](docs/design.md): proposed tables, functions and open questions
- [docs/research/cda-api.md](docs/research/cda-api.md): how the API behaves
- [docs/research/crdc-coverage.md](docs/research/crdc-coverage.md): what Bioconductor covers in CRDC today
- [experiments/](experiments/): dated, rerunnable experiments, each with its findings

Extracted data is not committed. Redistribution terms have not been settled.
