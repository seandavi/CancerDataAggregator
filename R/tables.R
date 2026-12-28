#' List, describe and open CDA tables
#'
#' `cda_tables()` lists the tables of an open release and `cda_columns()` their
#' columns, with CDA's descriptions. `cda_tbl()` opens a table for dplyr:
#' filters and joins run in DuckDB, and [dplyr::collect()] brings the result
#' into R. `cda_release()` gives the version of the CDA release and of each source
#' commons that it was built from.
#'
#' A subject can have many rows in `observation`. Each row comes from one
#' commons, and a diagnosis and a stage on different rows may not describe the
#' same tumor.
#'
#' @param con A connection from [cda_con()].
#' @param table `character(1)`. A table name from `cda_tables()`. For
#'     `cda_columns()`, `NULL` means every table.
#'
#' @return `cda_tables()`: a tibble with columns `table`, `rows` and
#'     `description`. `cda_columns()`: a tibble with columns `table`, `column`,
#'     `type` and `description`. `cda_tbl()`: a lazy table. `cda_release()`: a
#'     tibble with columns `source`, `version` and `extraction_date`.
#'
#' @examples
#' con <- cda_con(path = cda_example())
#' cda_tables(con)
#' cda_columns(con, "subject")
#' cda_release(con)
#'
#' # Subjects with records in both the genomic and the imaging commons
#' cda_tbl(con, "subject") |>
#'     dplyr::filter(subject_data_at_gdc, subject_data_at_idc) |>
#'     dplyr::collect()
#' DBI::dbDisconnect(con)
#'
#' @export
cda_tables <- function(con) {
    tables <- DBI::dbGetQuery(
        con,
        'SELECT view_name AS "table", comment AS description
        FROM duckdb_views() WHERE NOT internal ORDER BY view_name'
    )
    rows <- vapply(
        tables$table,
        function(table) {
            id <- DBI::dbQuoteIdentifier(con, table)
            sql <- paste("SELECT count(*)::DOUBLE AS n FROM", id)
            DBI::dbGetQuery(con, sql)$n
        },
        numeric(1)
    )
    tibble::tibble(
        table = tables$table,
        rows = unname(rows),
        description = tables$description
    )
}

#' @rdname cda_tables
#' @export
cda_columns <- function(con, table = NULL) {
    columns <- DBI::dbGetQuery(
        con,
        'SELECT table_name AS "table", column_name AS "column",
        data_type AS type, comment AS description
        FROM duckdb_columns() WHERE NOT internal
        ORDER BY table_name, column_index'
    )
    if (!is.null(table)) {
        .check_table(con, table)
        columns <- columns[columns$table == table, ]
    }
    tibble::as_tibble(columns)
}

#' @rdname cda_tables
#' @export
cda_tbl <- function(con, table) {
    .check_table(con, table)
    dplyr::tbl(con, dbplyr::ident(table))
}

#' @rdname cda_tables
#' @export
cda_release <- function(con) {
    dplyr::collect(cda_tbl(con, "source"))
}

#' Find the files of a set of subjects
#'
#' @param con A connection from [cda_con()], opened with `files = TRUE`.
#' @param subjects A lazy table with a column `subject_id`, such as a filtered
#'     `cda_tbl(con, "subject")`, or a character vector of subject identifiers.
#'     A lazy table must come from `con` itself. For subjects from another
#'     connection or a collected table, pass the identifiers.
#'
#' @return A lazy table with one row per subject and file: `subject_id`, then
#'     the columns of `file`. A file that covers several of the subjects
#'     appears once for each.
#'
#' @examples
#' con <- cda_con(path = cda_example(), files = TRUE)
#' cda_files(con, "EXAMPLE.S01") |>
#'     dplyr::count(category, access)
#'
#' cda_tbl(con, "subject") |>
#'     dplyr::filter(subject_data_at_gdc, subject_data_at_pdc) |>
#'     cda_files(con = con) |>
#'     dplyr::filter(access == "open")
#' DBI::dbDisconnect(con)
#'
#' @export
cda_files <- function(con, subjects) {
    links <- cda_tbl(con, "file_subject")
    if (is.character(subjects)) {
        links <- dplyr::filter(links, .data$subject_id %in% !!subjects)
    } else if (inherits(subjects, "tbl_lazy")) {
        links <- dplyr::semi_join(links, subjects, by = "subject_id")
    } else {
        stop(
            "`subjects` must be a lazy table or a character vector.",
            call. = FALSE
        )
    }
    links |>
        dplyr::inner_join(cda_tbl(con, "file"), by = "file_id_alias") |>
        dplyr::relocate("subject_id")
}

.check_table <- function(con, table) {
    known <- DBI::dbListTables(con)
    if (!is.character(table) || length(table) != 1L || !table %in% known) {
        if (identical(table %in% .file_tables, TRUE)) {
            stop(
                "Open the file tables with `cda_con(files = TRUE)`.",
                call. = FALSE
            )
        }
        stop(
            "`table` must be one of: ",
            paste(known, collapse = ", "),
            ".",
            call. = FALSE
        )
    }
}
