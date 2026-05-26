# Project F: Quality & Rework Cost Analysis

## Overview
Analysis of 7,500 quality inspection records across 6 work centers in a metal fabrication facility (NJ Sullivan-style). Tracks defect rates, rework/scrap costs, and first pass yield to identify where quality investment will have the biggest ROI.

## Key Findings
- **Welding and Fiber Laser have the highest defect rates** (14-16%), driving the majority of rework cost
- **Night shift quality drops 35%+ across all work centers** — fatigue, lighting, and supervision gaps are likely contributors
- **Pareto analysis shows ~20% of defect types drive ~80% of quality cost** — focused corrective action on the top 5 defect types would dramatically reduce spend
- **Bottom-quartile operators have 2-3x the defect rate of top-quartile** — targeted training opportunity

**Recommendations:**
1. Implement additional quality checkpoints on Night shift
2. Focus corrective action on top Pareto defect types (Welding porosity, Fiber Laser burn marks)
3. Pair bottom-quartile operators with top performers for mentoring

## Tools & Techniques
- Python (pandas, matplotlib, seaborn)
- SQL (SQLite) with CTEs, RANK, NTILE, LAG, SUM OVER, PARTITION BY, Pareto cumulative analysis

## Queries

| # | Query | Technique | Business Question |
|---|-------|-----------|-------------------|
| 01 | Defect by Work Center | CTE + RANK | Which centers drive the most quality cost? |
| 02 | Shift Quality | CTE + PARTITION BY | Does Night shift hurt quality? |
| 03 | Defect Pareto | Running SUM OVER | Which 20% of defects cause 80% of cost? |
| 04 | Monthly Trend | LAG window function | Is quality improving over time? |
| 05 | Operator Ranking | NTILE + RANK | Who needs training vs recognition? |

## Visualizations

### Defect Rate by Work Center
![Defect Rate](visuals/01_defect_by_workcenter.png)

### Night Shift Quality Impact (Headline)
![Shift Quality](visuals/02_shift_quality.png)

### Defect Pareto Analysis
![Pareto](visuals/03_defect_pareto.png)

### Monthly Quality Trend
![Trend](visuals/04_monthly_trend.png)

### Operator Quality Ranking
![Operators](visuals/05_operator_quality.png)

## Author
**Kokou Peter** — Data Analyst | [GitHub](https://github.com/kokoupeter)
