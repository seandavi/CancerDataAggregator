# How the CDA API behaves

Checked 2026-12-28 against <https://cda.datacommons.cancer.gov>
(CDA release "December 2026"). "Source" means read in the
[cda-api](https://github.com/CancerDataAggregator/cda-api) or
[cdapython](https://github.com/CancerDataAggregator/cdapython) code; everything
else was observed in responses.

- Public, no login. The OpenAPI document gives its version as 0.1.0.
- Endpoints: `/data/{subject,file}`, `/summary/{subject,file}`,
  `/column_values/{column}`, `/columns/`, `/release_metadata/`.
- **Collation.** By default, added columns come back as separate arrays per
  subject, so a stage cannot be matched to its diagnosis. With
  `COLLATE_RESULTS: true` they come back as whole rows
  (`observation_columns`, `treatment_columns`, ...).
- **Paging.** `limit=10000` works. The server applies LIMIT/OFFSET with no
  ORDER BY (source: `cda_api/db/query_builders.py`), so offset pages are not
  guaranteed to be disjoint. We saw no duplicates in 77,701 rows, but filtering
  on ranges of `subject_id_alias` or `file_id_alias` avoids the question.
- **Wildcards** need `like` (`project_short_name like *HTAN*`). With `=`,
  `*` matched nothing.
- Unknown columns and bad syntax return HTTP 400 with a JSON message.
- `next_url` uses `http://`.
- `*_containing_terms`, `*_slim_terms` and `*_synonym_terms` columns carry
  ontology expansions of the values. We drop them.
- CDA documents `file_id` and `project_id` as liable to change between releases.
- `drs_uri` can hold a comma-separated list for IDC series.
- We found no public bulk download, and no blanket license for the aggregated
  metadata.

## Release size

| Table | Rows |
|---|---:|
| file | 4,043,454 |
| mutation | 3,531,749 |
| observation | 412,267 |
| subject | 244,951 |
| treatment | 66,770 |
| project | 921 |
