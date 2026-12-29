# CancerDataAggregator 0.99.3

* `?cda_con` and the getting started article state the terms of the metadata.

# CancerDataAggregator 0.99.2

* `?CancerDataAggregator` explains what the package is for and where to start.
* New articles on the CRDC and its names, on RNA and protein in kidney cancer,
  on other cohort questions, and on building Bioconductor objects.
* The example snapshot writes its values the way CDA does.

# CancerDataAggregator 0.99.1

* `cda_con()` downloads a CDA release, checks it and keeps it in a cache. The
  first release is `"2026-12"`. Use `files = TRUE` to open the file tables too,
  and `path` for a local snapshot. **Breaking:** the first argument is now the
  release, not a path.
* `cda_files()` finds the files of a set of subjects.
* `cda_release()` gives the version of each source commons.
* `cda_tables()` and `cda_columns()` include descriptions.

# CancerDataAggregator 0.99.0

* `cda_con()` opens a directory of CDA Parquet tables as a DuckDB connection.
  `cda_tables()` and `cda_columns()` describe the tables, and `cda_tbl()` opens
  one for dplyr.
* `cda_example()` gives the path to a small example snapshot with invented
  subjects.
