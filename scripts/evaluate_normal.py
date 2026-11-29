
from pathlib import Path
import pandas as pd
import numpy as np

ROOT = Path(__file__).resolve().parent.parent

# Previously calibrated thresholds
thresholds = {
    "position": {
        "High": 0.028284,
        "Medium": 0.031623,
        "Low": 0.040000
    },
    "velocity": {
        "High": 0.040000,
        "Medium": 0.050000,
        "Low": 0.053852
    }
}

results = []

# Process all independent normal-flight trials
for file in sorted(
    (ROOT / "data/experiments/normal").glob("*_XKF3.csv")
):
    df = pd.read_csv(file)

    # Use EKF core 0
    df = df[df["C"] == 0].copy()
    df = df.sort_values("TimeUS")

    df["position"] = np.hypot(df["IPN"], df["IPE"])
    df["velocity"] = np.hypot(df["IVN"], df["IVE"])

    for detector, levels in thresholds.items():
        for sensitivity, threshold in levels.items():

            alarms = df[detector] > threshold

            # Count consecutive alarm samples as one event
            events = alarms & ~alarms.shift(
                1, fill_value=False
            )

            results.append({
                "trial": file.stem.replace("_XKF3", ""),
                "detector": detector,
                "sensitivity": sensitivity,
                "threshold": threshold,
                "total_samples": len(df),
                "false_alarm_samples": int(alarms.sum()),
                "false_alarm_events": int(events.sum()),
                "false_alarm_pct": alarms.mean() * 100
            })

results = pd.DataFrame(results)

print(results.to_string(index=False))

output = ROOT / "results/comparison/normal_evaluation.csv"
output.parent.mkdir(parents=True, exist_ok=True)

results.to_csv(output, index=False)

print(f"\nResults saved to: {output}")
