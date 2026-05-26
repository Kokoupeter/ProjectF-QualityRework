/* ============================================================
   Query 02: Quality Performance by Shift
   ============================================================
   Business Question:
     Does shift timing affect defect rates? Is Night shift
     a quality risk?
   Techniques: CTE, cross-comparison, RANK
   Expected Finding:
     *** HEADLINE: Night shift defect rate is 35%+ higher ***
     Night shift produces more defects across all work centers.
   ============================================================ */
WITH shift_stats AS (
    SELECT
        shift,
        work_center,
        COUNT(*) AS inspections,
        SUM(batch_size) AS total_units,
        SUM(defect_count) AS total_defects,
        ROUND(100.0 * SUM(defect_count) / SUM(batch_size), 1) AS defect_rate_pct,
        ROUND(AVG(first_pass_yield), 1) AS avg_fpy,
        ROUND(SUM(total_quality_cost), 2) AS quality_cost
    FROM quality
    GROUP BY shift, work_center
),
shift_totals AS (
    SELECT
        shift,
        SUM(inspections) AS total_inspections,
        ROUND(100.0 * SUM(total_defects) / SUM(total_units), 1) AS overall_defect_rate,
        ROUND(AVG(avg_fpy), 1) AS overall_fpy,
        ROUND(SUM(quality_cost), 2) AS total_cost
    FROM shift_stats
    GROUP BY shift
)
SELECT
    s.shift,
    s.work_center,
    s.inspections,
    s.defect_rate_pct,
    s.avg_fpy,
    s.quality_cost,
    t.overall_defect_rate AS shift_overall_rate,
    t.total_cost AS shift_total_cost,
    RANK() OVER (PARTITION BY s.work_center ORDER BY s.defect_rate_pct DESC) AS worst_shift_rank
FROM shift_stats s
JOIN shift_totals t ON s.shift = t.shift
ORDER BY s.work_center, s.defect_rate_pct DESC;
