con <- cda_con(path = cda_example(), files = TRUE)

test_that("tables and columns are listed with descriptions", {
    tables <- cda_tables(con)
    expect_identical(nrow(tables), 10L)
    expect_identical(tables$rows[tables$table == "subject"], 8)
    expect_false(anyNA(tables$description))

    columns <- cda_columns(con, "subject_project")
    expect_identical(columns$column, c("subject_id", "project_id"))
    expect_setequal(cda_columns(con)$table, tables$table)
    expect_false(anyNA(cda_columns(con)$description))
    expect_identical(cda_release(con)$source, "CDA")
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

test_that("files are found for lazy and character subjects", {
    one <- dplyr::collect(cda_files(con, "EXAMPLE.S01"))
    expect_identical(nrow(one), 5L)

    pdc <- cda_tbl(con, "subject") |> dplyr::filter(subject_data_at_pdc)
    files <- dplyr::collect(cda_files(con, pdc))
    # Files 3 and 4 cover both subjects.
    expect_identical(as.vector(table(files$subject_id)), c(5L, 2L))
    expect_error(cda_files(con, 1), "lazy table or a character vector")
})

test_that("file tables are opened only on request", {
    small <- cda_con(path = cda_example())
    on.exit(DBI::dbDisconnect(small))
    expect_false("file" %in% cda_tables(small)$table)
    expect_error(cda_files(small, "EXAMPLE.S01"), "files = TRUE")
})

test_that("unknown tables and bad snapshots give clear errors", {
    expect_error(cda_tbl(con, "subjects"), "must be one of: .*subject")
    expect_error(cda_columns(con, c("subject", "source")), "must be one of")
    expect_error(cda_con(path = NA_character_), "one string")
    expect_error(cda_con(path = tempfile()), "No croissant.json")
})

test_that("odd paths work and a changed file is refused", {
    dir <- file.path(tempfile(), "it's here")
    dir.create(dir, recursive = TRUE)
    file.copy(list.files(cda_example(), full.names = TRUE), dir)
    copy <- cda_con(path = dir)
    expect_identical(nrow(cda_tables(copy)), 7L)
    DBI::dbDisconnect(copy)

    writeLines("damaged", file.path(dir, "subject.parquet"))
    expect_error(cda_con(path = dir), "does not match its checksum")

    manifest <- file.path(dir, "croissant.json")
    writeLines(gsub("sha256", "md5", readLines(manifest)), manifest)
    expect_error(cda_con(path = dir), "no checksum")
})

test_that("the published release opens from the cache", {
    skip_if_not(identical(Sys.getenv("CDA_INTEGRATION"), "true"))
    cache <- tempfile()
    release <- cda_con("2026-12", cache = cache)
    expect_identical(sum(cda_tables(release)$table == "subject"), 1L)
    DBI::dbDisconnect(release)

    # A damaged download is dropped, then fetched again.
    for (kind in c("parquet$", "json$")) {
        cached <- list.files(cache, kind, full.names = TRUE)[1]
        writeLines("damaged", cached)
        expect_error(cda_con("2026-12", cache = cache), "damaged")
        release <- cda_con("2026-12", cache = cache)
        DBI::dbDisconnect(release)
    }
    suppressWarnings(
        expect_error(cda_con("1999-01", cache = cache), "Could not download")
    )
})

DBI::dbDisconnect(con)
