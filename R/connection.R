#' Open a CDA release
#'
#' `cda_con()` opens a local copy of one release of NCI's Cancer Data
#' Aggregator (CDA), ready for [cda_tbl()] and the other functions. The first
#' use of a release downloads it, and later uses work offline.
#'
#' The tables are Parquet files from
#' <https://huggingface.co/datasets/seandavis/cda>. They are kept in a cache and
#' checked against the release's checksums each time. The result is an in-memory
#' DuckDB database with one view per table.
#'
#' The snapshots are unofficial copies, made from CDA's public API.
#' `cda_example()` gives the path to a small snapshot that comes with the
#' package. It has the layout of a real one, but its subjects are invented.
#'
#' @section Terms of use:
#' We found no explicit license for CDA's metadata. The package's MIT license
#' covers its code, not the metadata. If you use the metadata, credit CDA and
#' the source commons. Data files have the terms of the commons that hold them.
#'
#' @param release `character(1)`. The CDA release, as year and month. The
#'     default changes with the package version, so name the release in code
#'     that must be reproducible.
#' @param files `logical(1)`. Also open the tables `file`, `file_subject` and
#'     `file_project`? They are much larger than the rest.
#' @param path `character(1)` or `NULL`. A local snapshot directory to open
#'     instead of downloading `release`.
#' @param cache `character(1)`. Directory of the download cache.
#'
#' @return `cda_con()`: a DuckDB connection. Close it with
#'     [DBI::dbDisconnect()]. `cda_example()`: a path.
#'
#' @examples
#' con <- cda_con(path = cda_example())
#' cda_tables(con)
#' DBI::dbDisconnect(con)
#'
#' @export
cda_con <- function(
    release = "2026-12",
    files = FALSE,
    path = NULL,
    cache = tools::R_user_dir("CancerDataAggregator", "cache")
) {
    if (is.null(path)) {
        .check_string(release, "release")
        fetch <- .fetcher(release, cache)
    } else {
        .check_string(path, "path")
        fetch <- function(file, read) {
            local <- file.path(path, file)
            if (!file.exists(local)) {
                stop("No ", file, " in '", path, "'.", call. = FALSE)
            }
            read(local)
        }
    }
    snapshot <- fetch("croissant.json", jsonlite::read_json)
    tables <- snapshot$recordSet
    names(tables) <- vapply(tables, `[[`, "", "name")
    if (!files) {
        tables <- tables[setdiff(names(tables), .file_tables)]
    }
    sha256 <- lapply(snapshot$distribution, `[[`, "sha256")
    names(sha256) <- vapply(snapshot$distribution, `[[`, "", "name")

    con <- DBI::dbConnect(duckdb::duckdb(shared_home = FALSE))
    ok <- FALSE
    on.exit(if (!ok) DBI::dbDisconnect(con))
    for (table in tables) {
        file <- paste0(table$name, ".parquet")
        parquet <- fetch(file, function(local) {
            .check_sha256(local, sha256[[file]])
            local
        })
        .create_view(con, table, parquet)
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

.file_tables <- c("file", "file_subject", "file_project")

# A function that applies `read` to the cached copy of one file of a release,
# after downloading it if needed. Releases are git tags, so a URL's content is
# fixed. A copy that `read` can't use is dropped, so that the next call
# downloads it again.
.fetcher <- function(release, cache) {
    bfc <- BiocFileCache::BiocFileCache(cache, ask = FALSE)
    base <- "https://huggingface.co/datasets/seandavis/cda/resolve"
    function(file, read) {
        url <- paste(base, release, file, sep = "/")
        local <- tryCatch(
            unname(BiocFileCache::bfcrpath(bfc, url)),
            error = function(e) {
                stop(
                    "Could not download ",
                    file,
                    " of CDA release '",
                    release,
                    "': ",
                    conditionMessage(e),
                    call. = FALSE
                )
            }
        )
        tryCatch(read(local), error = function(e) {
            hit <- BiocFileCache::bfcquery(bfc, url, "rname", exact = TRUE)
            BiocFileCache::bfcremove(bfc, hit$rid)
            stop(
                "The cached copy of ",
                file,
                " was damaged and has been removed. Try again. (",
                conditionMessage(e),
                ")",
                call. = FALSE
            )
        })
    }
}

.check_sha256 <- function(file, sha256) {
    if (is.null(sha256)) {
        stop("croissant.json has no checksum for '", file, "'.", call. = FALSE)
    }
    if (!identical(unname(tools::sha256sum(file)), sha256)) {
        stop("'", file, "' does not match its checksum.", call. = FALSE)
    }
}

# The descriptions become DuckDB comments, where cda_tables() and
# cda_columns() find them.
.create_view <- function(con, table, parquet) {
    view <- DBI::dbQuoteIdentifier(con, table$name)
    parquet <- normalizePath(parquet, winslash = "/")
    DBI::dbExecute(
        con,
        sprintf(
            "CREATE VIEW %s AS SELECT * FROM read_parquet(%s)",
            view,
            DBI::dbQuoteString(con, parquet)
        )
    )
    comment <- function(what, text) {
        text <- DBI::dbQuoteString(con, text)
        DBI::dbExecute(con, sprintf("COMMENT ON %s IS %s", what, text))
    }
    comment(paste("VIEW", view), table$description)
    for (field in table$field) {
        column <- DBI::dbQuoteIdentifier(con, field$name)
        comment(sprintf("COLUMN %s.%s", view, column), field$description)
    }
}

.check_string <- function(x, name) {
    if (!is.character(x) || length(x) != 1L || is.na(x)) {
        stop("`", name, "` must be one string.", call. = FALSE)
    }
}
