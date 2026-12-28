# CancerDataAggregator

<!-- badges: start -->
[![CI](https://github.com/seandavi/CancerDataAggregator/actions/workflows/ci.yml/badge.svg?branch=devel)](https://github.com/seandavi/CancerDataAggregator/actions/workflows/ci.yml)
[![pkgdown](https://github.com/seandavi/CancerDataAggregator/actions/workflows/pkgdown.yml/badge.svg?branch=devel)](https://seandavi.github.io/CancerDataAggregator/)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](https://github.com/seandavi/CancerDataAggregator/blob/devel/LICENSE.md)
<!-- badges: end -->

Find cancer patients and their data files across the repositories of the National
Cancer Institute (NCI), from R.

NCI keeps the data of large cancer studies in a set of repositories called the
[Cancer Research Data Commons](https://datacommons.cancer.gov/) (CRDC): genomics in
one, proteomics in another, images in a third. NCI's
[Cancer Data Aggregator](https://cda.readthedocs.io/en/latest/) (CDA) records which
patient is which across six of them. This package downloads a copy of one CDA
release and lets you query it with dplyr or SQL. You get patients, their
identifiers and their files. The data files stay in the repositories.

Each release is kept, so a result can be reproduced later. **The package is
unofficial and still early:** functions may change.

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

# Subjects with records in the genomic (GDC), proteomic (PDC) and imaging (IDC)
# repositories. Check their files before you call it a cohort with all three data types.
cda_tbl(con, "subject") |>
    dplyr::filter(subject_data_at_gdc, subject_data_at_pdc, subject_data_at_idc) |>
    dplyr::collect()
```

Add `files = TRUE` to open the file tables too, and find a set of subjects' files
with `cda_files()`.

## Learn more

- [Getting started](https://seandavi.github.io/CancerDataAggregator/articles/CancerDataAggregator.html)
- [The Cancer Research Data Commons, and where CDA fits](https://seandavi.github.io/CancerDataAggregator/articles/crdc.html): the names, the data model and related packages
- [RNA and protein in kidney cancer](https://seandavi.github.io/CancerDataAggregator/articles/kidney.html): a question that spans two commons
- [Dogs, scans and other questions CDA can start](https://seandavi.github.io/CancerDataAggregator/articles/cohorts.html)
- [From CDA to Bioconductor objects](https://seandavi.github.io/CancerDataAggregator/articles/bioconductor.html)

## How it works

    CDA API -> extract -> check counts -> Parquet + Croissant -> R client (DuckDB + dbplyr)

The snapshots are at
[seandavis/cda](https://huggingface.co/datasets/seandavis/cda) on Hugging Face,
and can be used from Python or SQL too.

## For developers

- [docs/design.md](https://github.com/seandavi/CancerDataAggregator/blob/devel/docs/design.md): how it fits together, and why
- [docs/research/cda-api.md](https://github.com/seandavi/CancerDataAggregator/blob/devel/docs/research/cda-api.md): how the API behaves
- [docs/research/crdc-coverage.md](https://github.com/seandavi/CancerDataAggregator/blob/devel/docs/research/crdc-coverage.md): what Bioconductor covers in CRDC today
- [experiments/](https://github.com/seandavi/CancerDataAggregator/tree/devel/experiments): dated, rerunnable experiments, each with its findings

CDA's metadata has no explicit license that we could find. If you use it, credit
CDA and the source repositories.

## Contributing

See the [contributing guide](https://github.com/seandavi/CancerDataAggregator/blob/devel/.github/CONTRIBUTING.md).
The code is under the MIT license. The license does not cover CDA's metadata.

Most of the code and documentation was written by an AI coding agent under the
maintainer's direction.
