# Contributing to CancerDataAggregator

Bug reports, questions about the data and pull requests are all welcome.

## Before you start

- **Bugs and features:** open an issue first, so we can agree on the approach.
- **Typos, docs and CI:** a pull request alone is fine.
- **CDA itself:** this project is not run by NCI. Questions about the CDA
  website, API or source data belong with the
  [CDA team](https://cda.readthedocs.io/en/latest/).
- **Never post controlled-access or identifiable patient data** in an issue, a
  test or an example.

## Setup

You need R 4.6 or later, [Quarto](https://quarto.org),
[just](https://just.systems) and [uv](https://docs.astral.sh/uv/), which runs
the [Air](https://posit-dev.github.io/air/) formatter and the
[Jarl](https://jarl.etiennebacher.com) linter.

```sh
git clone https://github.com/seandavi/CancerDataAggregator
cd CancerDataAggregator
Rscript -e 'install.packages(c("devtools", "pkgdown", "BiocManager"))'
Rscript -e 'BiocManager::install("BiocCheck")'
Rscript -e 'devtools::install_dev_deps()'
just hooks   # check formatting and lints on every commit
```

## Making a change

1. Branch from `devel`, and open the pull request against `devel`.
2. Add a test. Tests run offline against the example snapshot in
   `inst/extdata/example`, whose subjects are invented. To change it, edit
   `inst/scripts/make-example.R` and run `just example`.
3. Run `just document` if you changed a roxygen comment. Never edit `man/` or
   `NAMESPACE` by hand.
4. Run `just format lint test check`. CI runs the same checks.
5. For a change users will notice, add a bullet to `NEWS.md` and raise the last
   number of `Version` in `DESCRIPTION`.

Pull requests are squash-merged, so keep each one to a single topic.

## AI-assisted changes

They are welcome. You are responsible for what you submit: read the diff, and
say in the pull request what you ran and what you didn't check.

By taking part you agree to the [Code of Conduct](CODE_OF_CONDUCT.md).
