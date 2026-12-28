#' List, describe and open CDA tables
#'
#' `cda_tables()` lists the tables in a snapshot and `cda_columns()` their
#' columns. `cda_tbl()` opens a table for dplyr: filters and joins run in
#' DuckDB, and [dplyr::collect()] brings the result into R.
#'
#' A subject can have many rows in `observation` and `treatment`. Values that
#' describe the same observation, such as a diagnosis and its stage, are on the
#' same row when CDA recorded them together, but CDA sometimes spreads them
#' over several rows.
#'
#' @param con A connection from [cda_con()].
#' @param table `character(1)`. A table name from `cda_tables()`. For
#'     `cda_columns()`, `NULL` means every table.
#'
#' @return `cda_tables()`: a tibble with columns `table` and `rows`.
#'     `cda_columns()`: a tibble with columns `table`, `column` and `type`.
#'     `cda_tbl()`: a lazy table.
#'
#' @examples
#' con <- cda_con(cda_example())
#' cda_tables(con)
#' cda_columns(con, "subject")
#'
#' # Subjects with both genomic and imaging data
#' cda_tbl(con, "subject") |>
#'     dplyr::filter(subject_data_at_gdc, subject_data_at_idc) |>
#'     dplyr::collect()
#' DBI::dbDisconnect(con)
#'
#' @export
cda_tables <- function(con) {
    tables <- DBI::dbListTables(con)
    rows <- vapply(
        tables,
        function(table) {
            id <- DBI::dbQuoteIdentifier(con, table)
            sql <- paste("SELECT count(*)::DOUBLE AS n FROM", id)
            DBI::dbGetQuery(con, sql)$n
        },
        numeric(1)
    )
    tibble::tibble(table = tables, rows = unname(rows))
}

#' @rdname cda_tables
#' @export
cda_columns <- function(con, table = NULL) {
    columns <- DBI::dbGetQuery(
        con,
        'SELECT table_name AS "table", column_name AS "column",
        data_type AS type FROM information_schema.columns
        ORDER BY table_name, ordinal_position'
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

.check_table <- function(con, table) {
    known <- DBI::dbListTables(con)
    if (!is.character(table) || length(table) != 1L || table %notin% known) {
        stop(
            "`table` must be one of: ",
            paste(known, collapse = ", "),
            ".",
            call. = FALSE
        )
    }
}
