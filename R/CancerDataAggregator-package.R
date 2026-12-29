#' Query NCI Cancer Data Aggregator metadata across commons
#'
#' @description
#' The National Cancer Institute (NCI) keeps the data of its large cancer
#' studies in several repositories, together called the Cancer Research Data
#' Commons (CRDC). Genomic data are in the Genomic Data Commons (GDC),
#' proteomic data in the Proteomic Data Commons (PDC), images in the Imaging
#' Data Commons (IDC), and there are others. The same patient is often in
#' several of them, under different identifiers. NCI's Cancer Data Aggregator
#' (CDA) links those records.
#'
#' This package downloads a snapshot of CDA's tables and queries it on your
#' computer, to answer questions such as "which patients have RNA sequencing,
#' proteomics *and* imaging, and what are the identifiers of their files?" It
#' holds descriptions of patients and files. The data files themselves stay in
#' the commons.
#'
#' The package is unofficial. NCI does not run or endorse it.
#'
#' @section Start here:
#' * [cda_con()] opens a CDA release, and downloads it the first time.
#' * [cda_tables()] and [cda_columns()] show what is in it, with descriptions.
#' * [cda_tbl()] opens a table for dplyr. Work runs in DuckDB until
#'   [dplyr::collect()].
#' * [cda_files()] finds the files of a set of subjects.
#' * [cda_release()] gives the version of each commons, to report with your
#'   results.
#' * [cda_example()] is a tiny invented snapshot for trying things offline.
#'
#' @section Before you analyze:
#' * A subject is one CDA record. Most are patients, but some are mice, cell
#'   lines or laboratory controls.
#' * CDA collects values from its sources, and spellings differ. Look at the
#'   values first, for example with
#'   `cda_tbl(con, "observation") |> dplyr::count(stage, sort = TRUE)`.
#'   A filter on a value that does not occur gives zero rows, not an error.
#' * Many values are missing, and a missing value does not mean "no". For
#'   example, no CTDC file has an `access` value, so a filter on `access` drops
#'   them all.
#' * Identifiers can change between CDA releases, so name the release you used.
#'
#' @section Articles:
#' * `vignette("CancerDataAggregator")`: getting started
#' * `vignette("crdc")`: the commons, their names and how CDA links them
#' * `vignette("kidney")`: RNA and protein in kidney cancer
#' * `vignette("cohorts")`: dogs, scans and other questions
#' * `vignette("bioconductor")`: from CDA to Bioconductor objects
#'
#' @section How this package was written:
#' Most of the code and documentation was written by an AI coding agent, Claude
#' Code (Anthropic), under the direction of the maintainer, who is responsible
#' for the package.
#'
#' Assisted-by: Claude (Anthropic)
#'
#' @examples
#' con <- cda_con(path = cda_example())
#' cda_tables(con)
#'
#' # Subjects with records in both the genomic and the proteomic commons
#' cda_tbl(con, "subject") |>
#'     dplyr::filter(subject_data_at_gdc, subject_data_at_pdc) |>
#'     dplyr::collect()
#' DBI::dbDisconnect(con)
#'
#' @keywords internal
#' @aliases CancerDataAggregator
#' @importFrom dplyr .data
"_PACKAGE"
