import pandas as pd
import numpy as np
import sqlite3
import os

raw_path = "data/quality_raw.csv"
print(f"Loading {raw_path}...")
df = pd.read_csv(raw_path)
print(f"  Loaded {len(df)} rows, {len(df.columns)} columns")

# Parse date
df["inspection_date"] = pd.to_datetime(df["inspection_date"], errors="coerce")

# Clean strings
for col in ["inspection_id","work_center","shift","operator_id","part_number",
            "product_line","defect_type","disposition"]:
    df[col] = df[col].astype(str).str.strip()
    df[col] = df[col].replace({"": np.nan, "nan": np.nan})

# Clean numerics
num_cols = ["batch_size","good_count","defect_count","has_defect","severity_rating",
            "material_cost_per_unit","rework_hours","rework_cost","scrap_cost",
            "total_quality_cost","first_pass_yield"]
for col in num_cols:
    df[col] = pd.to_numeric(df[col], errors="coerce")

# Feature: month and quarter
df["insp_month"] = df["inspection_date"].dt.to_period("M").astype(str)
df["insp_quarter"] = df["inspection_date"].dt.to_period("Q").astype(str)

# Feature: defect rate per batch
df["defect_rate_pct"] = round(100.0 * df["defect_count"] / df["batch_size"].replace(0, np.nan), 1)

# Feature: cost per defect
df["cost_per_defect"] = np.where(df["defect_count"] > 0,
    round(df["total_quality_cost"] / df["defect_count"], 2), 0)

# Feature: is_rework flag
df["is_rework"] = (df["disposition"] == "Rework").astype(int)
df["is_scrap"] = (df["disposition"] == "Scrap").astype(int)

print(f"\n  Defect rate: {df['has_defect'].mean():.1%}")
print(f"  Avg first pass yield: {df['first_pass_yield'].mean():.1f}%")
print(f"  Total quality cost: ${df['total_quality_cost'].sum():,.0f}")

# Convert date for SQLite
df["inspection_date"] = df["inspection_date"].dt.strftime("%Y-%m-%d")

# Save
db_path = "data/quality.db"
if os.path.exists(db_path):
    os.remove(db_path)
conn = sqlite3.connect(db_path)
df.to_sql("quality", conn, index=False, if_exists="replace")
row_count = pd.read_sql("SELECT COUNT(*) as cnt FROM quality", conn).iloc[0, 0]
print(f"\n  Saved to {db_path}: {row_count} rows, {len(df.columns)} columns")
for i, col in enumerate(df.columns, 1):
    print(f"    {i:2d}. {col}")
conn.close()
print("\nDone.")
