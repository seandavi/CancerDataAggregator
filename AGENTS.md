# Agent notes

- Default branch is `devel`. Branch from it and open PRs into it; they are squash-merged.
- `R/connection.R` is the only file that knows about snapshots and Parquet. Everything else takes the
  DuckDB connection it returns.
- `just --list` shows the tasks. Before pushing: `just format lint test check`.
- `docs/` holds design notes and research, not the website. pkgdown builds into `site/` (ignored);
  don't call `pkgdown::build_site_github_pages()` without `dest_dir = "site"`, because it empties `docs/`.
- Never commit CDA data. Redistribution terms are unsettled (issue #1). The example snapshot is invented
  by `inst/scripts/make-example.R`; keep it that way, and keep its columns equal to the real tables.
- `experiments/` holds dated records. Add a new folder instead of rewriting an old one.
- Update `NEWS.md` and bump `z` in `Version` for changes users will notice.
- Air formats (`air.toml`) and Jarl lints (`jarl.toml`). Their versions are pinned in both `justfile`
  and `ci.yml`; change them together.
