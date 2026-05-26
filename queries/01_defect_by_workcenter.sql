/* ============================================================
   Query 01: Defect Rate & Quality Cost by Work Center
   ============================================================
   Business Question:
     Which work centers produce the most defects and drive
     the highest quality costs?
   Techniques: CTE, RANK, SUM OVER for cost share
   Expected Finding:
     Welding and Fiber Laser have highest defect rates.
     Rework costs concentrate in these two centers.
   ============================================================ */
WITH wc_stats AS (
    SELECT
        work_center,
        COUNT(*) AS total_inspections,
        SUM(batch_size) AS total_units,
        SUM(defect_count) AS total_defects,
        SUM(good_count) AS total_good,
        ROUND(100.0 * SUM(defect_count) / SUM(batch_size), 1) AS defect_rate_pct,
        ROUND(AVG(first_pass_yield), 1) AS avg_fpy,
        ROUND(SUM(rework_cost), 2) AS total_rework_cost,
        ROUND(SUM(scrap_cost), 2) AS total_scrap_cost,
        ROUND(SUM(total_quality_cost), 2) AS total_quality_cost,
        ROUND(SUM(rework_hours), 1) AS total_rework_hours
    FROM quality
    GROUP BY work_center
)
SELECT
    work_center,
    total_inspections,
    total_units,
    total_defects,
    defect_rate_pct,
    RANK() OVER (ORDER BY defect_rate_pct DESC) AS defect_rank,
    avg_fpy,
    total_rework_cost,
    total_scrap_cost,
    total_quality_cost,
    ROUND(100.0 * total_quality_cost / SUM(total_quality_cost) OVER (), 1) AS pct_of_total_cost,
    total_rework_hours
FROM wc_stats
ORDER BY total_quality_cost DESC;
