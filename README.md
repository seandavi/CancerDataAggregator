# CancerDataAggregator

<!-- badges: start -->
[![CI](https://github.com/seandavi/CancerDataAggregator/actions/workflows/ci.yml/badge.svg?branch=devel)](https://github.com/seandavi/CancerDataAggregator/actions/workflows/ci.yml)
[![pkgdown](https://github.com/seandavi/CancerDataAggregator/actions/workflows/pkgdown.yml/badge.svg?branch=devel)](https://seandavi.github.io/CancerDataAggregator/)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](https://github.com/seandavi/CancerDataAggregator/blob/devel/LICENSE.md)
<!-- badges: end -->

An R client for the metadata in NCI's
[Cancer Data Aggregator (CDA)](https://cda.readthedocs.io/en/latest/), queried
locally from versioned Parquet snapshots. **Unofficial and early:** the package
works on a snapshot directory, but there is no CDA snapshot to download yet
([#1](https://github.com/seandavi/CancerDataAggregator/issues/1)).

CDA indexes subjects and files across six commons of the
[Cancer Research Data Commons](https://datacommons.cancer.gov/): GDC, PDC, IDC,
GC, ICDC and CTDC. It answers "which patients have genomic, proteomic *and*
imaging data?" Its public API serves only the current release. We want results
that can be pinned to a release and queried with dplyr or SQL.

## Install

```r
if (!requireNamespace("BiocManager", quietly = TRUE)) {
    install.packages("BiocManager")
}
BiocManager::install("seandavi/CancerDataAggregator")
```

## Try it

The package comes with a small example snapshot. It has the layout of the real
tables, but its subjects are invented.

```r
library(CancerDataAggregator)
con <- cda_con(cda_example())
cda_tables(con)

# Subjects with genomic, proteomic and imaging data
cda_tbl(con, "subject") |>
    dplyr::filter(subject_data_at_gdc, subject_data_at_pdc, subject_data_at_idc) |>
    dplyr::collect()
```

See the [getting started guide](https://seandavi.github.io/CancerDataAggregator/articles/CancerDataAggregator.html).

## Plan

    CDA API -> extract -> check counts -> Parquet + Croissant -> R client (DuckDB + dbplyr)

Files stay where NCI hosts them. This project distributes metadata only.

## Contents

- [docs/design.md](https://github.com/seandavi/CancerDataAggregator/blob/devel/docs/design.md): proposed tables, functions and open questions
- [docs/research/cda-api.md](https://github.com/seandavi/CancerDataAggregator/blob/devel/docs/research/cda-api.md): how the API behaves
- [docs/research/crdc-coverage.md](https://github.com/seandavi/CancerDataAggregator/blob/devel/docs/research/crdc-coverage.md): what Bioconductor covers in CRDC today
- [experiments/](https://github.com/seandavi/CancerDataAggregator/tree/devel/experiments): dated, rerunnable experiments, each with its findings

Extracted data is not committed, because redistribution terms have not been
settled.

## Contributing

See the [contributing guide](https://github.com/seandavi/CancerDataAggregator/blob/devel/.github/CONTRIBUTING.md).
The code is under the MIT license. The license does not cover CDA's metadata.

Most of the code and documentation was written by an AI coding agent under the
maintainer's direction.
