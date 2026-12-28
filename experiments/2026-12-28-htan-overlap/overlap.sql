INSTALL httpfs; LOAD httpfs;
CREATE MACRO uuid(x) AS lower(regexp_extract(x, '[0-9a-fA-F]{8}(-[0-9a-fA-F]{4}){3}-[0-9a-fA-F]{12}'));
SET VARIABLE htan = 'https://huggingface.co/datasets/seandavis/htan/resolve/r7/';
CREATE TABLE f AS SELECT * FROM read_json('data/files.jsonl', format='newline_delimited', sample_size=-1);
CREATE TABLE s AS SELECT regexp_extract(subject_id, 'HTA[0-9]+_[0-9A-Za-z]+') AS pid FROM read_json('data/subjects.jsonl', format='newline_delimited');
CREATE TABLE m AS SELECT DISTINCT uuid(drs_uri) AS id FROM read_parquet(getvariable('htan') || 'gc_drs_map.parquet') WHERE drs_uri IS NOT NULL;
CREATE TABLE p AS SELECT DISTINCT HTAN_Participant_ID AS pid, HTAN_Data_File_ID AS fid FROM read_parquet(getvariable('htan') || 'id_provenance.parquet') WHERE HTAN_Participant_ID IS NOT NULL;
.print == CDA files (rows must equal ids)
SELECT count(*) AS n, count(DISTINCT file_id) AS ids FROM f;
SELECT file_data_at_gc AS gc, file_data_at_idc AS idc, access, count(*) AS n FROM f GROUP BY ALL ORDER BY n DESC;
.print == DRS overlap
SELECT count(*) AS snapshot_drs, count(*) FILTER (id IN (SELECT uuid(drs_uri) FROM f WHERE file_data_at_gc)) AS in_cda FROM m;
CREATE TABLE extra AS SELECT * FROM f WHERE file_data_at_gc AND uuid(drs_uri) NOT IN (SELECT id FROM m);
SELECT count(*) AS cda_gc_not_in_snapshot, count(DISTINCT file_name) AS names FROM extra;
SELECT access, format, category, count(*) AS n FROM extra GROUP BY ALL ORDER BY n DESC LIMIT 12;
SELECT file_name FROM extra USING SAMPLE 6 (reservoir, 1);
.print == participants
SELECT count(DISTINCT pid) AS snapshot_participants, count(DISTINCT fid) AS snapshot_files FROM p;
SELECT count(DISTINCT pid) AS in_both FROM s WHERE pid IN (SELECT pid FROM p);
