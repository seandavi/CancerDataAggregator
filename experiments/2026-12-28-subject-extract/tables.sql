-- duckdb < tables.sql   (run extract.py first)
SET preserve_insertion_order=false;
CREATE TABLE raw AS SELECT * FROM read_json('data/subject.jsonl.gz', format='newline_delimited', sample_size=-1, maximum_object_size=100000000);
CREATE TABLE subject AS SELECT * EXCLUDE (observation_columns,treatment_columns,project_columns,upstream_identifiers_columns) FROM raw;
CREATE TABLE observation AS SELECT subject_id, o.* FROM (SELECT subject_id, unnest(observation_columns) o FROM raw);
CREATE TABLE treatment AS SELECT subject_id, t.* FROM (SELECT subject_id, unnest(treatment_columns) t FROM raw);
CREATE TABLE subject_project AS SELECT subject_id, p.* FROM (SELECT subject_id, unnest(project_columns) p FROM raw);
CREATE TABLE subject_upstream AS SELECT subject_id, u.* FROM (SELECT subject_id, unnest(upstream_identifiers_columns) u FROM raw);
CREATE TABLE file_pdc AS SELECT * FROM read_json('data/file_pdc.jsonl.gz', format='newline_delimited', sample_size=-1);

.print == counts against CDA's own release metadata
CREATE TABLE rel AS SELECT unnest(result, recursive:=true) FROM read_json('data/release_metadata.json', maximum_object_size=100000000);
WITH ours(t,n,ids) AS (
  SELECT 'subject', count(*), count(DISTINCT subject_id) FROM subject UNION ALL
  SELECT 'observation', count(*), count(DISTINCT observation_id_alias) FROM observation UNION ALL
  SELECT 'treatment', count(*), count(DISTINCT treatment_id_alias) FROM treatment)
SELECT t, n AS rows_, ids AS distinct_ids, (SELECT max(data_source_row_count) FROM rel WHERE cda_table=t AND data_source='CDA') AS cda_says FROM ours;
SELECT count(*) pdc_files, count(DISTINCT file_id) ids, (SELECT max(data_source_row_count) FROM rel WHERE cda_table='file' AND data_source='PDC') cda_says FROM file_pdc;

.print == is stage/grade on the same row as the diagnosis?
SELECT count(*) FILTER (diagnosis IS NOT NULL) dx, count(*) FILTER (stage IS NOT NULL) stage, count(*) FILTER (stage IS NOT NULL AND diagnosis IS NOT NULL) stage_with_dx, count(*) FILTER (grade IS NOT NULL) grade, count(*) FILTER (grade IS NOT NULL AND diagnosis IS NOT NULL) grade_with_dx FROM observation;
SELECT count(*) subjects_multi_dx FROM (SELECT subject_id FROM observation WHERE diagnosis IS NOT NULL GROUP BY 1 HAVING count(DISTINCT diagnosis)>1);

.print == commons combinations
SELECT concat_ws('+', if(subject_data_at_gdc,'GDC',NULL), if(subject_data_at_pdc,'PDC',NULL), if(subject_data_at_idc,'IDC',NULL), if(subject_data_at_gc,'GC',NULL), if(subject_data_at_icdc,'ICDC',NULL), if(subject_data_at_ctdc,'CTDC',NULL)) commons, count(*) n FROM subject GROUP BY 1 ORDER BY 2 DESC LIMIT 15;
.print == upstream id fields
SELECT upstream_source, upstream_field, count(*) n FROM subject_upstream GROUP BY ALL ORDER BY n DESC LIMIT 14;

COPY subject TO 'data/subject.parquet' (COMPRESSION zstd);
COPY observation TO 'data/observation.parquet' (COMPRESSION zstd);
COPY treatment TO 'data/treatment.parquet' (COMPRESSION zstd);
COPY subject_project TO 'data/subject_project.parquet' (COMPRESSION zstd);
COPY subject_upstream TO 'data/subject_upstream.parquet' (COMPRESSION zstd);
COPY file_pdc TO 'data/file_pdc.parquet' (COMPRESSION zstd);
