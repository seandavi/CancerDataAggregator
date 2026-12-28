# `just --list` shows the recipes.

# Keep these versions equal to the ones in .github/workflows/ci.yml.
air := "uvx --from air-formatter@0.13.0 air"
jarl := "uvx --from jarl-linter@0.7.1 jarl"
# Library of this worktree, so parallel worktrees don't overwrite each other.
lib := justfile_directory() / ".lib"
# Borrow Quarto's pandoc when pandoc isn't installed.
export RSTUDIO_PANDOC := env('RSTUDIO_PANDOC', `q=$(command -v quarto) && echo $(dirname $(readlink -f $q))/tools/x86_64 || true`)

default:
    @just --list

# Regenerate man/ and NAMESPACE
document:
    Rscript -e 'roxygen2::roxygenise()'

# Format R code
format:
    {{air}} format .

# Check formatting without changing files
style:
    {{air}} format . --check

# Lint R code and vignettes
lint:
    {{jarl}} check .

# Run the tests
test:
    Rscript -e 'devtools::test(stop_on_failure = TRUE)'

# R CMD check, then BiocCheck
check:
    rm -rf check && mkdir check
    cd check && R CMD build .. && R CMD check --no-manual CancerDataAggregator_*.tar.gz
    Rscript -e 'BiocCheck::BiocCheck(list.files("check", "tar.gz$", full.names = TRUE), `new-package` = TRUE, `no-check-bioc-help` = TRUE)'

# Install into ./.lib
install:
    mkdir -p {{lib}}
    R CMD INSTALL -l {{lib}} .

# Build the docs site into site/ (docs/ holds design notes)
site: install
    R_LIBS={{lib}} Rscript -e 'pkgdown::build_site_github_pages(dest_dir = "site", new_process = FALSE, install = FALSE)'

# Rebuild the invented example snapshot
example:
    uv run etl/example.py

# Lint the Python code
lint-etl:
    uvx ruff@0.14.0 check etl

# Pull the current CDA release (about 1.5 hours; resumes)
extract dir:
    uv run etl/extract.py {{dir}}

# Check a pull and turn it into a snapshot
build dir out:
    uv run etl/build.py {{dir}} {{out}}

# Upload a snapshot to Hugging Face and tag it, such as `just publish out 2026-12`
publish out release:
    hf upload seandavis/cda {{out}} . --repo-type dataset --commit-message "CDA release {{release}}"
    hf repo tag create seandavis/cda {{release}} --repo-type dataset

# Run the tests against the published release
test-live:
    CDA_INTEGRATION=true Rscript -e 'devtools::test(stop_on_failure = TRUE)'

# Turn on the pre-commit hook
hooks:
    git config core.hooksPath .githooks
