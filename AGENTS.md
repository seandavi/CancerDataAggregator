# Agent notes

- Default branch is `devel`. Branch from it and open PRs into it; they are squash-merged.
- `R/connection.R` is the only file that knows about snapshots and Parquet. Everything else takes the
  DuckDB connection it returns.
- `just --list` shows the tasks. Before pushing: `just format lint test check`.
- `docs/` holds design notes and research, not the website. pkgdown builds into `site/` (ignored);
  don't call `pkgdown::build_site_github_pages()` without `dest_dir = "site"`, because it empties `docs/`.
- Never commit CDA data to git. Releases go to the Hugging Face dataset `seandavis/cda`, one tag per
  CDA release; never move a tag. The example snapshot is invented by `etl/example.py`, which runs it
  through `etl/build.py` so that its layout matches a real one. Keep it invented.
- Data release: `just extract DIR`, `just build DIR OUT`, `just publish OUT RELEASE`, then change the default
  `release` in `cda_con()` and run `just test-live`. `croissant.json` is the manifest the client reads.
- We assume the metadata may be redistributed; issue #1 tracks the confirmation.
- `experiments/` holds dated records. Add a new folder instead of rewriting an old one.
- Update `NEWS.md` and bump `z` in `Version` for changes users will notice.
- Air formats (`air.toml`) and Jarl lints (`jarl.toml`). Their versions are pinned in both `justfile`
  and `ci.yml`; change them together.
