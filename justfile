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
    Rscript inst/scripts/make-example.R

# Turn on the pre-commit hook
hooks:
    git config core.hooksPath .githooks
