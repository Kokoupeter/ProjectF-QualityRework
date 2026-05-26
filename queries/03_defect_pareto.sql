/* ============================================================
   Query 03: Defect Type Pareto Analysis
   ============================================================
   Business Question:
     Which defect types account for the most cost? Classic
     80/20 — do 20% of defect types drive 80% of cost?
   Techniques: CTE, running total for Pareto, SUM OVER
   Expected Finding:
     A small number of defect types drive the majority of
     rework and scrap cost. Focus corrective action there.
   ============================================================ */
WITH defect_stats AS (
    SELECT
        defect_type,
        work_center,
        COUNT(*) AS occurrences,
        SUM(defect_count) AS total_defects,
        ROUND(SUM(total_quality_cost), 2) AS total_cost,
        ROUND(AVG(severity_rating), 1) AS avg_severity,
        SUM(is_rework) AS rework_count,
        SUM(is_scrap) AS scrap_count
    FROM quality
    WHERE has_defect = 1
    GROUP BY defect_type, work_center
)
SELECT
    defect_type,
    work_center,
    occurrences,
    total_defects,
    total_cost,
    avg_severity,
    rework_count,
    scrap_count,
    ROUND(100.0 * total_cost / SUM(total_cost) OVER (), 1) AS pct_of_total_cost,
    ROUND(SUM(total_cost) OVER (ORDER BY total_cost DESC) * 100.0
          / SUM(total_cost) OVER (), 1) AS cumulative_cost_pct
FROM defect_stats
ORDER BY total_cost DESC
LIMIT 15;
