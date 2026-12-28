# Builds inst/extdata/kidney.rds, the RNA and protein data behind the vignettes
# "RNA and protein in kidney cancer" and "From CDA to Bioconductor objects".
#
#   Rscript inst/scripts/make-kidney-data.R   (from the top of the repository)
#
# Sources, all open access:
#   cohort   CDA release 2026-12: subjects of PDC study PDC000127
#   protein  PDC, study PDC000127 (CPTAC CCRCC Discovery Study - Proteome),
#            log2 ratios to a pooled reference
#   RNA      GDC, project CPTAC-3, STAR gene counts (277 files, 1.1 GB)
#
# Kept: clear cell samples with both data types, and the genes of two pathways
# plus 1,000 others drawn at random. Files are cached in the directory given
# as the first argument (default: a temporary one).

library(CancerDataAggregator)
cache <- commandArgs(TRUE)
cache <- if (length(cache)) cache[1] else tempfile("kidney")
dir.create(cache, showWarnings = FALSE)
study <- "dbe94609-1fb3-11e9-b7f8-0a80fada099c" # PDC000127

# 1. Cohort: the study's subjects and their identifiers at GDC and PDC
con <- cda_con("2026-12")
ids <- cda_tbl(con, "subject_project") |>
    dplyr::filter(project_id == !!paste0("PDC.Study.", study)) |>
    dplyr::inner_join(cda_tbl(con, "subject_upstream"), by = "subject_id") |>
    dplyr::filter(upstream_field %in% c("case.case_id", "Case.case_id")) |>
    dplyr::select(subject_id, upstream_source, upstream_id) |>
    dplyr::collect()
DBI::dbDisconnect(con)

# 2. Protein from PDC
pdc <- function(query) {
    httr2::request("https://pdc.cancer.gov/graphql") |>
        httr2::req_body_json(list(query = query)) |>
        httr2::req_retry(max_tries = 3) |>
        httr2::req_perform() |>
        httr2::resp_body_json(simplifyVector = TRUE)
}
quant <- pdc(
    '{quantDataMatrix(pdc_study_id: "PDC000127" data_type: "log2_ratio"
    acceptDUA: true)}'
)$data$quantDataMatrix
if (is.list(quant)) {
    quant <- do.call(rbind, quant)
}
# Column names are <run id>:<aliquot id>.
aliquot <- sub(".*:", "", quant[1, -1])
protein <- matrix(
    as.numeric(quant[-1, -1]),
    nrow(quant) - 1,
    dimnames = list(quant[-1, 1], aliquot)
)
biospecimen <- pdc(sprintf(
    '{biospecimenPerStudy(study_id: "%s" acceptDUA: true) {
    aliquot_submitter_id sample_submitter_id case_id sample_type
    disease_type}}',
    study
))$data$biospecimenPerStudy
biospecimen <- biospecimen[
    biospecimen$disease_type == "Clear Cell Renal Cell Carcinoma" &
        biospecimen$aliquot_submitter_id %in% aliquot,
]
tissues <- c("Primary Tumor" = "tumor", "Solid Tissue Normal" = "normal")
stopifnot(
    biospecimen$sample_type %in% names(tissues),
    # one protein column per aliquot, and one aliquot per sample
    sum(aliquot %in% biospecimen$aliquot_submitter_id) == nrow(biospecimen),
    !anyDuplicated(biospecimen$sample_submitter_id)
)

# 3. RNA from GDC
gdc_cases <- ids$upstream_id[ids$upstream_source == "GDC"]
files <- GenomicDataCommons::files() |>
    GenomicDataCommons::filter(
        cases.case_id %in%
            gdc_cases &
            data_type == "Gene Expression Quantification" &
            analysis.workflow_type == "STAR - Counts" &
            access == "open"
    ) |>
    GenomicDataCommons::select(
        c("file_id", "cases.samples.submitter_id")
    ) |>
    GenomicDataCommons::results_all()
stopifnot(vapply(files$cases, nrow, 1L) == 1L)
rna_samples <- lapply(
    files$cases,
    function(case) unique(case$samples[[1]]$submitter_id)
)
# A few files hold RNA pooled from several samples of a patient. Leave them
# out: their protein was measured on one sample.
one <- lengths(rna_samples) == 1L
message(sum(!one), " RNA files are pools of several samples and are left out")
rna_files <- data.frame(
    rna_file_id = files$file_id[one],
    sample_id = unlist(rna_samples[one])
)
samples <- merge(
    biospecimen,
    rna_files,
    by.x = "sample_submitter_id",
    by.y = "sample_id"
)
# If a sample has several RNA files, take the first by file identifier.
samples <- samples[order(samples$rna_file_id), ]
extra <- duplicated(samples$sample_submitter_id)
message(sum(extra), " further RNA files of the same samples are left out")
samples <- samples[!extra, ]
# Clark et al. (2019, STAR Methods) removed this normal sample because its RNA
# and protein do not match.
mismatch <- samples$aliquot_submitter_id == "CPT0012090003"
stopifnot(sum(mismatch) == 1L) # its identifier has not changed
samples <- samples[!mismatch, ]
pdc_ids <- ids[ids$upstream_source == "PDC", ]
samples <- merge(samples, pdc_ids, by.x = "case_id", by.y = "upstream_id")
samples <- data.frame(
    sample_id = samples$sample_submitter_id,
    subject_id = samples$subject_id,
    tissue = unname(tissues[samples$sample_type]),
    pdc_case_id = samples$case_id,
    protein_aliquot_id = samples$aliquot_submitter_id,
    rna_file_id = samples$rna_file_id
)
samples <- samples[order(samples$sample_id), ]
rownames(samples) <- NULL

read_star <- function(id) {
    file <- file.path(cache, id)
    if (!file.exists(file)) {
        url <- paste0("https://api.gdc.cancer.gov/data/", id)
        httr2::request(url) |>
            httr2::req_retry(max_tries = 3) |>
            httr2::req_perform(path = file)
    }
    star <- utils::read.delim(file, comment.char = "#")
    star[startsWith(star$gene_id, "ENSG"), ]
}
star <- lapply(samples$rna_file_id, read_star)
stopifnot(vapply(star, \(x) identical(x$gene_id, star[[1]]$gene_id), NA))
counts <- vapply(star, `[[`, integer(nrow(star[[1]])), "unstranded")
tpm <- vapply(star, `[[`, numeric(nrow(star[[1]])), "tpm_unstranded")
samples$rna_library_size <- colSums(counts)

# 4. Genes measured both ways: two pathways, four markers of ccRCC, and 1,000
# genes drawn at random from the rest as a background
genes <- star[[1]][, c("gene_id", "gene_name", "gene_type")]
genes$row <- seq_len(nrow(genes))
genes <- genes[
    genes$gene_type == "protein_coding" &
        genes$gene_name %in% rownames(protein) &
        !duplicated(genes$gene_name),
]
in_go <- function(id) {
    genes$gene_name %in%
        suppressMessages(AnnotationDbi::select(
            org.Hs.eg.db::org.Hs.eg.db,
            id,
            "SYMBOL",
            "GOALL"
        ))$SYMBOL
}
go <- c(
    "glycolysis" = "GO:0061621", # canonical glycolysis
    "oxidative phosphorylation" = "GO:0006119"
)
genes$pathway <- NA_character_
genes$pathway[
    genes$gene_name %in% c("CA9", "VEGFA", "SLC2A1", "VHL")
] <- "marker"
for (pathway in names(go)) {
    genes$pathway[in_go(go[[pathway]])] <- pathway
}
set.seed(20261228)
genes$pathway[sample(which(is.na(genes$pathway)), 1000)] <- "background"
genes <- genes[!is.na(genes$pathway), ]

name <- function(x) {
    dimnames(x) <- list(genes$gene_name, samples$sample_id)
    x
}
kidney <- list(
    samples = samples,
    genes = data.frame(
        symbol = genes$gene_name,
        ensembl_id = sub("\\..*", "", genes$gene_id),
        pathway = genes$pathway
    ),
    rna_counts = name(counts[genes$row, ]),
    rna_tpm = name(signif(tpm[genes$row, ], 4)),
    protein_log2_ratio = name(
        round(protein[genes$gene_name, samples$protein_aliquot_id], 3)
    ),
    provenance = list(
        retrieved = as.character(Sys.Date()),
        cda_release = "2026-12",
        gdc_release = GenomicDataCommons::status()$data_release,
        gdc_workflow = "STAR - Counts",
        pdc_study = "PDC000127",
        pdc_data_type = "log2_ratio",
        gene_ontology = go,
        org.Hs.eg.db = as.character(utils::packageVersion("org.Hs.eg.db")),
        excluded = "CPT0012090003: RNA and protein do not match (Clark 2019)"
    )
)
out <- file.path("inst", "extdata", "kidney.rds")
saveRDS(kidney, out, compress = "xz")
print(table(samples$tissue))
print(table(genes$pathway))
print(file.size(out))
