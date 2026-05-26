import pandas as pd
import numpy as np
import sqlite3
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns
import os

db_path = "data/quality.db"
vis_path = "visuals"
conn = sqlite3.connect(db_path)
sns.set_theme(style="whitegrid")
plt.rcParams["figure.dpi"] = 150

def run_query(f):
    with open(f, "r") as fh:
        return pd.read_sql_query(fh.read(), conn)

# ---- Q01: Defect by Work Center ----
print("Q01: Defect Rate by Work Center")
df1 = run_query("queries/01_defect_by_workcenter.sql")
print(df1.to_string(index=False))

fig, ax1 = plt.subplots(figsize=(10, 6))
df1s = df1.sort_values("defect_rate_pct", ascending=True)
colors = ["#e74c3c" if v > 10 else "#f39c12" if v > 7 else "#2ecc71" for v in df1s["defect_rate_pct"]]
ax1.barh(df1s["work_center"], df1s["defect_rate_pct"], color=colors, edgecolor="white")
for i, (rate, cost) in enumerate(zip(df1s["defect_rate_pct"], df1s["total_quality_cost"])):
    ax1.text(rate + 0.2, i, f"{rate}% | ${cost/1000:.0f}K cost", va="center", fontsize=9)
ax1.set_xlabel("Defect Rate (%)", fontsize=12)
ax1.set_title("Defect Rate & Quality Cost by Work Center", fontsize=13, fontweight="bold")
plt.tight_layout()
plt.savefig(f"{vis_path}/01_defect_by_workcenter.png")
plt.close()
print("  -> Saved 01\n")

# ---- Q02: Shift Quality ----
print("Q02: Shift Quality")
df2 = run_query("queries/02_shift_quality.sql")
print(df2.to_string(index=False))

# Pivot for grouped bar chart: shift x work_center
pivot = df2.pivot_table(values="defect_rate_pct", index="work_center", columns="shift")
fig, ax = plt.subplots(figsize=(10, 6))
x = np.arange(len(pivot.index))
w = 0.25
ax.bar(x - w, pivot["Day"], w, label="Day", color="#2ecc71")
ax.bar(x, pivot["Swing"], w, label="Swing", color="#f39c12")
ax.bar(x + w, pivot["Night"], w, label="Night", color="#e74c3c")
ax.set_xticks(x)
ax.set_xticklabels(pivot.index, fontsize=10)
ax.set_ylabel("Defect Rate (%)", fontsize=12)
ax.set_title("Night Shift Quality Drops Across All Work Centers", fontsize=13, fontweight="bold")
ax.legend()
plt.tight_layout()
plt.savefig(f"{vis_path}/02_shift_quality.png")
plt.close()
print("  -> Saved 02\n")

# ---- Q03: Defect Pareto ----
print("Q03: Defect Pareto")
df3 = run_query("queries/03_defect_pareto.sql")
print(df3.to_string(index=False))

fig, ax1 = plt.subplots(figsize=(12, 6))
x = np.arange(len(df3))
labels = df3["work_center"].str[:6] + ": " + df3["defect_type"]
ax1.bar(x, df3["total_cost"] / 1000, color="#3498db", edgecolor="white")
ax1.set_xticks(x)
ax1.set_xticklabels(labels, fontsize=7, rotation=45, ha="right")
ax1.set_ylabel("Quality Cost ($K)", fontsize=12)
ax1.set_title("Defect Pareto: Top 15 Defect Types by Cost", fontsize=13, fontweight="bold")
ax2 = ax1.twinx()
ax2.plot(x, df3["cumulative_cost_pct"], "D-", color="#e74c3c", markersize=5, linewidth=2)
ax2.set_ylabel("Cumulative Cost %", fontsize=12)
ax2.axhline(y=80, color="red", linestyle="--", alpha=0.5)
ax2.text(len(df3)-1, 82, "80% line", color="red", fontsize=9)
plt.tight_layout()
plt.savefig(f"{vis_path}/03_defect_pareto.png")
plt.close()
print("  -> Saved 03\n")

# ---- Q04: Monthly Trend ----
print("Q04: Monthly Quality Trend")
df4 = run_query("queries/04_monthly_quality_trend.sql")
print(df4.to_string(index=False))

fig, ax1 = plt.subplots(figsize=(12, 6))
x = np.arange(len(df4))
ax1.plot(x, df4["avg_fpy"], "o-", color="#2ecc71", linewidth=2.5, markersize=7, label="First Pass Yield %")
ax1.fill_between(x, df4["avg_fpy"], alpha=0.1, color="#2ecc71")
ax1.set_xticks(x)
ax1.set_xticklabels([m[-2:] for m in df4["insp_month"]], fontsize=10)
ax1.set_xlabel("Month (2023)", fontsize=12)
ax1.set_ylabel("First Pass Yield (%)", fontsize=12)
ax1.set_title("Monthly First Pass Yield & Quality Cost Trend", fontsize=13, fontweight="bold")
ax2 = ax1.twinx()
ax2.bar(x, df4["monthly_cost"] / 1000, 0.4, alpha=0.3, color="#e74c3c", label="Quality Cost ($K)")
ax2.set_ylabel("Quality Cost ($K)", fontsize=12)
lines1, labels1 = ax1.get_legend_handles_labels()
lines2, labels2 = ax2.get_legend_handles_labels()
ax1.legend(lines1 + lines2, labels1 + labels2, loc="upper right")
plt.tight_layout()
plt.savefig(f"{vis_path}/04_monthly_trend.png")
plt.close()
print("  -> Saved 04\n")

# ---- Q05: Operator Quality ----
print("Q05: Operator Quality Ranking")
df5 = run_query("queries/05_operator_quality.sql")
print(df5.to_string(index=False))

fig, ax = plt.subplots(figsize=(10, 7))
qcolors = {1: "#2ecc71", 2: "#3498db", 3: "#f39c12", 4: "#e74c3c"}
c = [qcolors[q] for q in df5["quality_quartile"]]
ax.scatter(df5["defect_rate_pct"], df5["avg_fpy"],
           s=df5["total_units"] * 0.03, c=c, alpha=0.75, edgecolors="white", linewidth=1.5)
for _, row in df5.iterrows():
    ax.annotate(row["operator_id"], (row["defect_rate_pct"], row["avg_fpy"]),
                fontsize=7, ha="center", va="bottom")
ax.set_xlabel("Defect Rate (%)", fontsize=12)
ax.set_ylabel("First Pass Yield (%)", fontsize=12)
ax.set_title("Operator Quality: Defect Rate vs First Pass Yield", fontsize=13, fontweight="bold")
from matplotlib.patches import Patch
legend_items = [Patch(facecolor=qcolors[q], label=f"Q{q}") for q in [1, 2, 3, 4]]
ax.legend(handles=legend_items, title="Quality Quartile", loc="lower left")
plt.tight_layout()
plt.savefig(f"{vis_path}/05_operator_quality.png")
plt.close()
print("  -> Saved 05\n")

conn.close()
print("ALL 5 QUERIES + CHARTS COMPLETE")
for f in sorted(os.listdir(vis_path)):
    print(f"  [OK] {vis_path}/{f}")
