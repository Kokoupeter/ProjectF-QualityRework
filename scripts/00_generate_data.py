"""
00_generate_data.py — Project F: Quality & Rework Cost Analysis
Generates 7,500 quality inspection records with defect tracking.
Simulates NJ Sullivan-style manufacturing quality data for 2023.
Key finding: Welding and Fiber Laser have highest rework rates,
and Night shift quality drops significantly.
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta

np.random.seed(88)
N = 7500

# --------------------------------------------------
# Work centers and their defect profiles
# --------------------------------------------------
work_centers = {
    "Fiber Laser":  {"share": 0.22, "defect_rate": 0.14, "rework_rate": 0.65},
    "Press Brake":  {"share": 0.18, "defect_rate": 0.08, "rework_rate": 0.75},
    "CNC Mill":     {"share": 0.18, "defect_rate": 0.06, "rework_rate": 0.80},
    "Welding":      {"share": 0.17, "defect_rate": 0.16, "rework_rate": 0.55},
    "Paint Booth":  {"share": 0.13, "defect_rate": 0.10, "rework_rate": 0.70},
    "Assembly":     {"share": 0.12, "defect_rate": 0.07, "rework_rate": 0.85},
}

wc_names = list(work_centers.keys())
wc_weights = [work_centers[w]["share"] for w in wc_names]

# --------------------------------------------------
# Defect types by work center
# --------------------------------------------------
defect_types = {
    "Fiber Laser": ["Burn Mark", "Dimensional Error", "Edge Roughness", "Material Warp", "Incomplete Cut"],
    "Press Brake": ["Angle Deviation", "Crack/Split", "Surface Scratch", "Dimensional Error", "Spring Back"],
    "CNC Mill":    ["Surface Finish", "Dimensional Error", "Tool Mark", "Burr", "Hole Misalignment"],
    "Welding":     ["Porosity", "Undercut", "Spatter", "Incomplete Fusion", "Crack"],
    "Paint Booth": ["Orange Peel", "Run/Sag", "Color Mismatch", "Adhesion Fail", "Contamination"],
    "Assembly":    ["Missing Component", "Wrong Part", "Alignment Error", "Torque Spec Fail", "Cosmetic Damage"],
}

# --------------------------------------------------
# Shifts with quality multipliers
# Night shift has worse quality (key finding)
# --------------------------------------------------
shifts = {
    "Day":   {"share": 0.40, "quality_mult": 1.00},
    "Swing": {"share": 0.35, "quality_mult": 1.08},
    "Night": {"share": 0.25, "quality_mult": 1.35},
}

shift_names = list(shifts.keys())
shift_weights = [shifts[s]["share"] for s in shift_names]

# Operators
operators = [f"OP{100+i}" for i in range(30)]

# Part numbers and product lines
product_lines = ["Structural Steel", "Sheet Metal Assembly", "Custom Fabrication", "HVAC Components"]
product_weights = [0.30, 0.30, 0.25, 0.15]

parts = [f"PN-{2000+i}" for i in range(50)]

# --------------------------------------------------
# Rework cost drivers
# --------------------------------------------------
rework_cost_per_hour = 65.0  # labor rate for rework

print("Generating 7,500 quality inspection records...")
records = []

for i in range(N):
    # Work center
    wc = np.random.choice(wc_names, p=wc_weights)
    wc_info = work_centers[wc]

    # Shift
    shift = np.random.choice(shift_names, p=shift_weights)
    shift_mult = shifts[shift]["quality_mult"]

    # Date, operator, part
    insp_date = datetime(2023, 1, 1) + timedelta(days=int(np.random.randint(0, 365)))
    operator = np.random.choice(operators)
    part = np.random.choice(parts)
    product_line = np.random.choice(product_lines, p=product_weights)

    # Batch size
    batch_size = int(np.random.choice([10, 25, 50, 75, 100], p=[0.10, 0.25, 0.30, 0.20, 0.15]))

    # Determine defect rate (adjusted by shift)
    adj_defect_rate = min(0.50, wc_info["defect_rate"] * shift_mult * np.random.uniform(0.7, 1.3))

    # Inspection result
    defect_count = int(np.random.binomial(batch_size, adj_defect_rate))
    good_count = batch_size - defect_count
    has_defect = 1 if defect_count > 0 else 0

    # Defect type (if any)
    defect_type = ""
    if has_defect:
        defect_type = np.random.choice(defect_types[wc])

    # Disposition: Rework, Scrap, or Use-As-Is
    disposition = ""
    rework_hours = 0.0
    rework_cost = 0.0
    scrap_cost = 0.0
    material_cost_per_unit = round(np.random.uniform(5, 80), 2)

    if has_defect:
        if np.random.rand() < wc_info["rework_rate"]:
            disposition = "Rework"
            rework_hours = round(defect_count * np.random.uniform(0.15, 0.75), 2)
            rework_cost = round(rework_hours * rework_cost_per_hour, 2)
        elif np.random.rand() < 0.6:
            disposition = "Scrap"
            scrap_cost = round(defect_count * material_cost_per_unit, 2)
        else:
            disposition = "Use-As-Is"
    else:
        disposition = "Pass"

    total_quality_cost = round(rework_cost + scrap_cost, 2)
    first_pass_yield = round(100.0 * good_count / batch_size, 1)

    # Severity rating (1-5)
    if defect_count == 0:
        severity = 0
    elif defect_count <= 2:
        severity = 1
    elif defect_count <= 5:
        severity = 2
    elif defect_count <= 10:
        severity = 3
    elif defect_count <= 20:
        severity = 4
    else:
        severity = 5

    records.append({
        "inspection_id": f"INS{700000 + i}",
        "inspection_date": insp_date.strftime("%Y-%m-%d"),
        "work_center": wc,
        "shift": shift,
        "operator_id": operator,
        "part_number": part,
        "product_line": product_line,
        "batch_size": batch_size,
        "good_count": good_count,
        "defect_count": defect_count,
        "has_defect": has_defect,
        "defect_type": defect_type,
        "severity_rating": severity,
        "disposition": disposition,
        "material_cost_per_unit": material_cost_per_unit,
        "rework_hours": rework_hours,
        "rework_cost": rework_cost,
        "scrap_cost": scrap_cost,
        "total_quality_cost": total_quality_cost,
        "first_pass_yield": first_pass_yield,
    })

df = pd.DataFrame(records)
print(f"\nShape: {df.shape}")
print(f"\nDefect rate: {df['has_defect'].mean():.1%}")
print(f"First pass yield avg: {df['first_pass_yield'].mean():.1f}%")
print(f"\nDefect rate by work center:")
print(df.groupby("work_center")["has_defect"].mean().round(3).sort_values(ascending=False))
print(f"\nDefect rate by shift:")
print(df.groupby("shift")["has_defect"].mean().round(3).sort_values(ascending=False))
print(f"\nDisposition distribution:")
print(df["disposition"].value_counts(normalize=True).round(3))
print(f"\nTotal quality cost: ${df['total_quality_cost'].sum():,.2f}")

df.to_csv("data/quality_raw.csv", index=False)
print(f"\nSaved {len(df)} records to data/quality_raw.csv")
