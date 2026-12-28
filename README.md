# CancerDataAggregator

<!-- badges: start -->
[![CI](https://github.com/seandavi/CancerDataAggregator/actions/workflows/ci.yml/badge.svg?branch=devel)](https://github.com/seandavi/CancerDataAggregator/actions/workflows/ci.yml)
[![pkgdown](https://github.com/seandavi/CancerDataAggregator/actions/workflows/pkgdown.yml/badge.svg?branch=devel)](https://seandavi.github.io/CancerDataAggregator/)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](https://github.com/seandavi/CancerDataAggregator/blob/devel/LICENSE.md)
<!-- badges: end -->

An R client for the metadata in NCI's
[Cancer Data Aggregator (CDA)](https://cda.readthedocs.io/en/latest/), queried
locally from versioned Parquet snapshots. **Unofficial, and still early:**
functions may change.

CDA indexes subjects and files across six commons of the
[Cancer Research Data Commons](https://datacommons.cancer.gov/): GDC, PDC, IDC,
GC, ICDC and CTDC. It answers "which patients have genomic, proteomic *and*
imaging data?" Its public API serves only the current release. Here, each release
is kept, so results can be reproduced, and queried with dplyr or SQL.

## Install

```r
if (!requireNamespace("BiocManager", quietly = TRUE)) {
    install.packages("BiocManager")
}
BiocManager::install("seandavi/CancerDataAggregator")
```

## Try it

```r
library(CancerDataAggregator)
con <- cda_con("2026-12") # downloads the release once, then uses the cache
cda_tables(con)

# Subjects with genomic, proteomic and imaging data
cda_tbl(con, "subject") |>
    dplyr::filter(subject_data_at_gdc, subject_data_at_pdc, subject_data_at_idc) |>
    dplyr::collect()
```

Add `files = TRUE` to open the file tables too, and find a set of subjects' files
with `cda_files()`. See the [getting started guide](https://seandavi.github.io/CancerDataAggregator/articles/CancerDataAggregator.html).

## How it works

    CDA API -> extract -> check counts -> Parquet + Croissant -> R client (DuckDB + dbplyr)

The snapshots are at
[seandavis/cda](https://huggingface.co/datasets/seandavis/cda) on Hugging Face,
and can be used from Python or SQL too. Files stay where NCI hosts them. This project distributes metadata only.

## Contents

- [docs/design.md](https://github.com/seandavi/CancerDataAggregator/blob/devel/docs/design.md): how it fits together, and why
- [docs/research/cda-api.md](https://github.com/seandavi/CancerDataAggregator/blob/devel/docs/research/cda-api.md): how the API behaves
- [docs/research/crdc-coverage.md](https://github.com/seandavi/CancerDataAggregator/blob/devel/docs/research/crdc-coverage.md): what Bioconductor covers in CRDC today
- [experiments/](https://github.com/seandavi/CancerDataAggregator/tree/devel/experiments): dated, rerunnable experiments, each with its findings

CDA's metadata has no explicit license that we could find. If you use it, credit
CDA and the source commons.

## Contributing

See the [contributing guide](https://github.com/seandavi/CancerDataAggregator/blob/devel/.github/CONTRIBUTING.md).
The code is under the MIT license. The license does not cover CDA's metadata.

Most of the code and documentation was written by an AI coding agent under the
maintainer's direction.
