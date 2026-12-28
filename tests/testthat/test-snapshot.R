con <- cda_con(cda_example())

test_that("tables and columns are listed", {
    tables <- cda_tables(con)
    expect_setequal(
        tables$table,
        c(
            "observation",
            "subject",
            "subject_project",
            "subject_upstream",
            "treatment"
        )
    )
    expect_identical(tables$rows[tables$table == "subject"], 8)

    columns <- cda_columns(con, "subject_project")
    expect_identical(columns$column, c("subject_id", "project_id"))
    expect_setequal(cda_columns(con)$table, tables$table)
})

test_that("tables can be filtered and joined in DuckDB", {
    both <- cda_tbl(con, "subject") |>
        dplyr::filter(subject_data_at_gdc, subject_data_at_idc)
    expect_s3_class(both, "tbl_lazy")

    diagnoses <- both |>
        dplyr::inner_join(cda_tbl(con, "observation"), by = "subject_id") |>
        dplyr::filter(!is.na(diagnosis)) |>
        dplyr::collect()
    expect_setequal(diagnoses$subject_id, c("EXAMPLE.S01", "EXAMPLE.S02"))
})

test_that("unknown tables and bad snapshots give clear errors", {
    expect_error(cda_tbl(con, "subjects"), "must be one of: .*subject")
    expect_error(cda_columns(con, c("subject", "treatment")), "must be one of")
    expect_error(cda_con(NA_character_), "one directory")
    expect_error(cda_con(tempfile()), "No Parquet files")
})

test_that("a quote in the path is safe", {
    dir <- file.path(tempfile(), "it's here")
    dir.create(dir, recursive = TRUE)
    file.copy(file.path(cda_example(), "subject.parquet"), dir)
    quoted <- cda_con(dir)
    expect_identical(cda_tables(quoted)$rows, 8)
    DBI::dbDisconnect(quoted)
})

DBI::dbDisconnect(con)
