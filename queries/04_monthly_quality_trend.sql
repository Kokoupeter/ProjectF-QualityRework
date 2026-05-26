/* ============================================================
   Query 04: Monthly Quality Trend
   ============================================================
   Business Question:
     Is quality improving or degrading? Are corrective
     actions showing results over time?
   Techniques: CTE, LAG for month-over-month comparison
   Expected Finding:
     Track first pass yield and quality cost trends to
     measure effectiveness of quality initiatives.
   ============================================================ */
WITH monthly AS (
    SELECT
        insp_month,
        COUNT(*) AS inspections,
        SUM(batch_size) AS total_units,
        SUM(defect_count) AS total_defects,
        ROUND(100.0 * SUM(defect_count) / SUM(batch_size), 1) AS defect_rate_pct,
        ROUND(AVG(first_pass_yield), 1) AS avg_fpy,
        ROUND(SUM(total_quality_cost), 2) AS monthly_cost,
        ROUND(SUM(rework_hours), 1) AS rework_hours,
        SUM(is_scrap) AS scrap_events
    FROM quality
    GROUP BY insp_month
)
SELECT
    insp_month,
    inspections,
    total_defects,
    defect_rate_pct,
    avg_fpy,
    LAG(avg_fpy, 1) OVER (ORDER BY insp_month) AS prev_fpy,
    ROUND(avg_fpy - LAG(avg_fpy, 1) OVER (ORDER BY insp_month), 1) AS fpy_change,
    monthly_cost,
    LAG(monthly_cost, 1) OVER (ORDER BY insp_month) AS prev_cost,
    rework_hours,
    scrap_events
FROM monthly
ORDER BY insp_month;
