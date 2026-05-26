/* ============================================================
   Query 05: Operator Quality Performance Ranking
   ============================================================
   Business Question:
     Which operators produce the best/worst quality? Where
     should training resources be directed?
   Techniques: CTE, NTILE quartile, RANK
   Expected Finding:
     Bottom-quartile operators have 2-3x the defect rate of
     top-quartile. Targeted training opportunity.
   ============================================================ */
WITH op_stats AS (
    SELECT
        operator_id,
        COUNT(*) AS inspections,
        SUM(batch_size) AS total_units,
        SUM(defect_count) AS total_defects,
        ROUND(100.0 * SUM(defect_count) / SUM(batch_size), 1) AS defect_rate_pct,
        ROUND(AVG(first_pass_yield), 1) AS avg_fpy,
        ROUND(SUM(total_quality_cost), 2) AS total_cost,
        ROUND(SUM(rework_hours), 1) AS rework_hours,
        COUNT(DISTINCT work_center) AS centers_worked
    FROM quality
    GROUP BY operator_id
)
SELECT
    operator_id,
    inspections,
    total_units,
    total_defects,
    defect_rate_pct,
    avg_fpy,
    total_cost,
    rework_hours,
    centers_worked,
    RANK() OVER (ORDER BY avg_fpy DESC) AS quality_rank,
    NTILE(4) OVER (ORDER BY avg_fpy DESC) AS quality_quartile
FROM op_stats
ORDER BY avg_fpy DESC;
