-- SQLite. Input schema is created by build.py. CMS scores are already risk-standardized.
CREATE VIEW clean AS
SELECT facility_id, facility_name, state, measure_id,
       date(substr(start_date, 7, 4)||'-'||substr(start_date, 1, 2)||'-'||substr(start_date, 4, 2)) AS period_start,
       date(substr(end_date, 7, 4)||'-'||substr(end_date, 1, 2)||'-'||substr(end_date, 4, 2)) AS period_end,
       CASE WHEN trim(score) <> '' AND trim(score) NOT GLOB '*[^0-9.-]*'
            THEN CAST(score AS REAL) END AS score,
       CASE WHEN trim(denominator) <> '' AND trim(denominator) NOT GLOB '*[^0-9]*'
            THEN CAST(denominator AS INTEGER) END AS cases,
       NULLIF(compared_to_national, 'Not Available') AS cms_comparison
FROM raw_cms;
CREATE VIEW state_summary AS
SELECT state, measure_id, period_start, period_end, COUNT(*) AS hospitals_listed,
       COUNT(score) AS hospitals_scored, ROUND(AVG(score), 2) AS mean_hospital_score,
       ROUND(100.0 * COUNT(score) / COUNT(*), 1) AS coverage_pct
FROM clean GROUP BY state, measure_id, period_start, period_end;
CREATE VIEW hf_ranking AS
SELECT *, DENSE_RANK() OVER (ORDER BY score) AS low_rank,
          DENSE_RANK() OVER (ORDER BY score DESC) AS high_rank
FROM clean
WHERE measure_id = 'READM_30_HF' AND score IS NOT NULL AND cases >= 100;
