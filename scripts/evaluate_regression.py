
from pathlib import Path
import argparse
import pandas as pd
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
OUTPUT = ROOT / "results/comparison"

parser = argparse.ArgumentParser()
parser.add_argument(
    "--condition",
    choices=["regression", "regression_normal"],
    default="regression"
)
args = parser.parse_args()

condition = args.condition
FOLDER = ROOT / "data/experiments" / condition

thresholds = pd.read_csv(
    ROOT / "data/defenses/thresholds.csv"
)

normalization = pd.read_csv(
    ROOT / "data/defenses/normalization.csv"
).iloc[0]

position_scale = normalization["position_scale"]
velocity_scale = normalization["velocity_scale"]

results = []

for file in sorted(FOLDER.glob("*_XKF3.csv")):
    trial = file.stem.replace("_XKF3", "")

    df = pd.read_csv(file)

    # Read messages while preserving embedded commas
    with open(FOLDER / f"{trial}_MSG.csv") as f:
        header = f.readline().strip().split(",")
        rows = [
            line.strip().split(",", 4)
            for line in f
            if line.strip()
        ]

    messages = pd.DataFrame(rows, columns=header)
    messages["TimeUS"] = pd.to_numeric(
        messages["TimeUS"]
    )

    # Identify outbound navigation period
    start = messages.loc[
        messages["Message"].str.contains(
            "Mission: 2 WP", regex=False, na=False
        ),
        "TimeUS"
    ].min()

    end = messages.loc[
        messages["Message"].str.contains(
            "Mission: 3 RTL", regex=False, na=False
        ) & (messages["TimeUS"] > start),
        "TimeUS"
    ].min()

    if pd.isna(start) or pd.isna(end):
        print(f"Skipping {trial}: missing boundaries")
        continue

    # Keep EKF core 0 for consistent comparison
    df = df[
        (df["C"] == 0)
        & (df["TimeUS"] >= start)
        & (df["TimeUS"] < end)
    ].sort_values("TimeUS").copy()

    if df.empty:
        print(f"Skipping {trial}: no EKF samples")
        continue

    duration = (end - start) / 1e6

    # Calculate existing detector metrics
    df["position"] = np.hypot(
        df["IPN"], df["IPE"]
    )

    df["velocity"] = np.hypot(
        df["IVN"], df["IVE"]
    )

    df["combined"] = np.hypot(
        df["position"] / position_scale,
        df["velocity"] / velocity_scale
    )

    # Evaluate all detector configurations
    for _, row in thresholds.iterrows():
        detector = row["detector"]
        sensitivity = row["sensitivity"]
        threshold = row["threshold"]

        alarms = df[detector] > threshold

        events = alarms & ~alarms.shift(
            1, fill_value=False
        )

        results.append({
            "trial": trial,
            "detector": detector,
            "sensitivity": sensitivity,
            "threshold": threshold,
            "duration_seconds": duration,
            "total_samples": len(df),
            "alarm_samples": int(alarms.sum()),
            "alarm_events": int(events.sum()),
            "alarm_pct": alarms.mean() * 100
        })

if not results:
    raise SystemExit("No valid trials found.")

results = pd.DataFrame(results)

# Aggregate results across trials
summary = results.groupby(
    ["detector", "sensitivity", "threshold"],
    sort=False,
    as_index=False
).agg(
    trials=("trial", "nunique"),
    total_samples=("total_samples", "sum"),
    total_alarm_samples=("alarm_samples", "sum"),
    total_alarm_events=("alarm_events", "sum"),
    avg_alarm_events=("alarm_events", "mean"),
    avg_alarm_pct=("alarm_pct", "mean"),
    std_alarm_pct=("alarm_pct", "std")
)

summary["pooled_alarm_pct"] = (
    summary["total_alarm_samples"]
    / summary["total_samples"] * 100
)

OUTPUT.mkdir(parents=True, exist_ok=True)

results.to_csv(
    OUTPUT / f"{condition}_detector_evaluation.csv",
    index=False
)

summary.to_csv(
    OUTPUT / f"{condition}_detector_summary.csv",
    index=False
)

print(f"\nCondition: {condition}")

print("\nIndividual trial results:")
print(results.to_string(index=False))

print("\nAggregated detector results:")
print(summary.to_string(index=False))

print(f"\nResults saved to {OUTPUT}")
