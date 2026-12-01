
from pathlib import Path
import pandas as pd
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
NORMAL = ROOT / "data/experiments/normal"
OUTPUT = ROOT / "results/comparison"

thresholds = pd.read_csv(
    ROOT / "data/defenses/thresholds.csv"
)

normalization = pd.read_csv(
    ROOT / "data/defenses/normalization.csv"
).iloc[0]

position_scale = normalization["position_scale"]
velocity_scale = normalization["velocity_scale"]

results = []

for file in sorted(NORMAL.glob("*_XKF3.csv")):
    trial = file.stem.replace("_XKF3", "")

    df = pd.read_csv(file)
    modes = pd.read_csv(NORMAL / f"{trial}_MODE.csv")
    messages = pd.read_csv(NORMAL / f"{trial}_MSG.csv")

    # Identify waypoint navigation period
    auto = modes[modes["ModeNum"] == 3]

    if auto.empty:
        print(f"Skipping {trial}: no AUTO mode")
        continue

    start = auto["TimeUS"].min()

    rtl = messages[
        messages["Message"].str.contains(
            "Mission: 6 RTL", regex=False, na=False
        )
        & (messages["TimeUS"] > start)
    ]

    if rtl.empty:
        print(f"Skipping {trial}: no RTL marker")
        continue

    end = rtl["TimeUS"].min()

    # Keep EKF core 0 during waypoint navigation
    df = df[
        (df["C"] == 0)
        & (df["TimeUS"] >= start)
        & (df["TimeUS"] < end)
    ].copy()

    df = df.sort_values("TimeUS")

    if df.empty:
        print(f"Skipping {trial}: no EKF samples")
        continue

    duration = (end - start) / 1e6

    # Horizontal position and velocity innovations
    df["position"] = np.hypot(df["IPN"], df["IPE"])
    df["velocity"] = np.hypot(df["IVN"], df["IVE"])
    
    df["combined"] = np.hypot(
        df["position"] / position_scale,
        df["velocity"] / velocity_scale
    )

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
            "false_alarm_samples": int(alarms.sum()),
            "false_alarm_events": int(events.sum()),
            "false_alarm_pct": alarms.mean() * 100
        })

if not results:
    raise SystemExit("No valid trials found.")

results = pd.DataFrame(results)

# Aggregate results across normal trials
summary = results.groupby(
    ["detector", "sensitivity", "threshold"],
    sort=False,
    as_index=False
).agg(
    trials=("trial", "nunique"),
    total_samples=("total_samples", "sum"),
    false_alarm_samples=("false_alarm_samples", "sum"),
    total_false_alarm_events=("false_alarm_events", "sum"),
    avg_false_alarm_events=("false_alarm_events", "mean"),
    avg_false_alarm_pct=("false_alarm_pct", "mean"),
    std_false_alarm_pct=("false_alarm_pct", "std")
)

summary["pooled_false_alarm_pct"] = (
    summary["false_alarm_samples"]
    / summary["total_samples"] * 100
)

OUTPUT.mkdir(parents=True, exist_ok=True)

results.to_csv(
    OUTPUT / "normal_evaluation.csv", index=False
)

summary.to_csv(
    OUTPUT / "normal_summary.csv", index=False
)

print("\nIndividual trial results:")
print(results.to_string(index=False))

print("\nAggregated normal-flight results:")
print(summary.to_string(index=False))

print(f"\nResults saved to {OUTPUT}")
