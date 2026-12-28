#' Open a snapshot of the CDA tables
#'
#' A snapshot is a directory with one Parquet file per table, such as
#' `subject.parquet` and `observation.parquet`. `cda_con()` opens it as an
#' in-memory DuckDB database with one view per file. Rows are read from the
#' files when a query needs them.
#'
#' No CDA snapshot is available for download yet. `cda_example()` gives the
#' path to a small snapshot that comes with the package. It has the layout of
#' the real tables, but its subjects are invented.
#'
#' @param snapshot `character(1)`. Path to a snapshot directory.
#'
#' @return `cda_con()`: a DuckDB connection. Close it with
#'     [DBI::dbDisconnect()]. `cda_example()`: a path.
#'
#' @examples
#' con <- cda_con(cda_example())
#' cda_tables(con)
#' DBI::dbDisconnect(con)
#'
#' @export
cda_con <- function(snapshot) {
    if (!is.character(snapshot) || length(snapshot) != 1L || is.na(snapshot)) {
        stop("`snapshot` must be the path to one directory.", call. = FALSE)
    }
    files <- list.files(snapshot, "\\.parquet$", full.names = TRUE)
    if (!length(files)) {
        stop("No Parquet files found in '", snapshot, "'.", call. = FALSE)
    }
    con <- DBI::dbConnect(duckdb::duckdb(shared_home = FALSE))
    ok <- FALSE
    on.exit(if (!ok) DBI::dbDisconnect(con))
    for (file in files) {
        sql <- sprintf(
            "CREATE VIEW %s AS SELECT * FROM read_parquet(%s)",
            DBI::dbQuoteIdentifier(con, sub("\\.parquet$", "", basename(file))),
            DBI::dbQuoteString(con, normalizePath(file, winslash = "/"))
        )
        DBI::dbExecute(con, sql)
    }
    ok <- TRUE
    con
}

#' @rdname cda_con
#' @export
cda_example <- function() {
    system.file(
        "extdata",
        "example",
        package = "CancerDataAggregator",
        mustWork = TRUE
    )
}
