# CancerDataAggregator 0.99.0

* `cda_con()` opens a directory of CDA Parquet tables as a DuckDB connection.
  `cda_tables()` and `cda_columns()` describe the tables, and `cda_tbl()` opens
  one for dplyr.
* `cda_example()` gives the path to a small example snapshot with invented
  subjects.
