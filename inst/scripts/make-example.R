# Writes the example snapshot in inst/extdata/example. Run from the repo root:
#   Rscript inst/scripts/make-example.R
# Every subject, value and identifier is invented. Table and column names and
# types follow experiments/2026-12-28-subject-extract in the source repository.

out <- file.path("inst", "extdata", "example")
dir.create(out, recursive = TRUE, showWarnings = FALSE)
con <- DBI::dbConnect(duckdb::duckdb(shared_home = FALSE))

id <- sprintf("EXAMPLE.S%02d", 1:8)
at <- list(
    ctdc = c(0, 0, 0, 0, 0, 0, 0, 1),
    gc = c(1, 0, 0, 1, 0, 0, 0, 0),
    gdc = c(1, 1, 1, 0, 1, 0, 0, 0),
    icdc = c(0, 0, 0, 0, 0, 0, 1, 0),
    idc = c(1, 1, 0, 1, 0, 1, 0, 0),
    pdc = c(1, 0, 1, 0, 0, 0, 0, 0)
)
at <- lapply(at, as.logical)

subject <- data.frame(
    subject_id = id,
    subject_crdc_id = NA_character_,
    species = c(rep("human", 6), "dog", "human"),
    year_of_birth = c(1950, 1962, NA, 1948, 1971, NA, NA, 1959),
    year_of_death = c(2019, NA, NA, 2020, NA, NA, NA, NA),
    cause_of_death = c("cancer", NA, NA, "cancer", NA, NA, NA, NA),
    race = NA_character_,
    ethnicity = NA_character_
)
subject[paste0("subject_data_at_", names(at))] <- at
subject$subject_data_source_count <- Reduce(`+`, at)
subject$subject_id_alias <- seq_along(id)

observation <- data.frame(
    subject_id = id[c(1, 1, 2, 3, 4, 5, 5, 7, 8)],
    observation_id_alias = 1:9,
    diagnosis = c(
        "lung adenocarcinoma",
        NA,
        "lung adenocarcinoma",
        "breast carcinoma",
        "colon adenocarcinoma",
        "breast carcinoma",
        "ovarian carcinoma",
        "osteosarcoma",
        "melanoma"
    ),
    # S01's stage is on a different row from its diagnosis, as happens in CDA.
    stage = c(
        NA,
        "stage iii",
        "stage i",
        "stage ii",
        "stage iv",
        "stage i",
        "stage ii",
        NA,
        "stage iv"
    ),
    grade = c("g3", NA, "g1", "g2", NA, "g1", NA, NA, NA),
    morphology = NA_character_,
    age_at_observation = c(67, 68, 55, NA, 70, 44, 49, 8, 61),
    year_of_observation = c(2017, 2018, 2017, NA, 2018, 2015, 2020, NA, 2020),
    vital_status = c(NA, "dead", "alive", NA, "dead", NA, "alive", NA, NA),
    sex = c(
        "male",
        NA,
        "female",
        "female",
        "male",
        "female",
        NA,
        "male",
        "male"
    ),
    observed_anatomic_site = c(
        "lung",
        NA,
        "lung",
        "breast",
        "colon",
        "breast",
        "ovary",
        "bone",
        "skin"
    ),
    resection_anatomic_site = NA_character_
)

treatment <- data.frame(
    subject_id = id[c(1, 1, 3, 4, 8)],
    treatment_id_alias = 1:5,
    treatment_type = c(
        "chemotherapy",
        "radiation therapy",
        "surgery",
        "chemotherapy",
        "immunotherapy"
    ),
    therapeutic_agent = c(
        "cisplatin",
        NA,
        NA,
        "fluorouracil",
        "pembrolizumab"
    ),
    treatment_anatomic_site = c(NA, "lung", "breast", NA, NA)
)

# One project and one source identifier per subject and commons.
links <- do.call(
    rbind,
    lapply(names(at), function(commons) {
        data.frame(subject_id = id[at[[commons]]], source = toupper(commons))
    })
)
subject_project <- data.frame(
    subject_id = links$subject_id,
    project_id = paste0(links$source, ".example.project")
)
subject_upstream <- data.frame(
    subject_id = links$subject_id,
    upstream_source = links$source,
    upstream_field = "example.id",
    upstream_id = paste(links$source, links$subject_id, sep = "-")
)

tables <- list(
    subject = subject,
    observation = observation,
    treatment = treatment,
    subject_project = subject_project,
    subject_upstream = subject_upstream
)
for (name in names(tables)) {
    table <- tables[[name]]
    # CDA's numbers are all whole; DuckDB stores them as BIGINT.
    number <- names(table)[vapply(table, is.numeric, logical(1))]
    cast <- sprintf("CAST(%s AS BIGINT) AS %s", number, number)
    replace <- if (length(cast)) {
        paste0("REPLACE (", paste(cast, collapse = ", "), ")")
    }
    DBI::dbWriteTable(con, name, table)
    sql <- sprintf(
        "COPY (SELECT * %s FROM %s) TO '%s' (FORMAT parquet)",
        paste(replace, collapse = ""),
        name,
        file.path(out, paste0(name, ".parquet"))
    )
    DBI::dbExecute(con, sql)
}
DBI::dbDisconnect(con)
