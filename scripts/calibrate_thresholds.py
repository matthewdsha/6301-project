
from pathlib import Path

import pandas as pd
import numpy as np

ROOT = Path(__file__).resolve().parent.parent

df = pd.read_csv(
    ROOT / "data/defenses/baseline_ekf_innovations.csv"
)

df = df[df["C"] == 0].copy()
df = df.sort_values("TimeUS")

# Calculate horizontal innovations
df["position"] = np.hypot(df["IPN"], df["IPE"])
df["velocity"] = np.hypot(df["IVN"], df["IVE"])

# Candidate sensitivity levels
levels = {
    "High": 0.90,
    "Medium": 0.95,
    "Low": 0.99
}

results = []

for metric in ["position", "velocity"]:
    for sensitivity, percentile in levels.items():
        threshold = df[metric].quantile(percentile)

        alarms = df[metric] > threshold
        alarm_rate = alarms.mean() * 100

        results.append({
            "detector": metric,
            "sensitivity": sensitivity,
            "threshold": threshold,
            "baseline_exceedance_pct": alarm_rate
        })

results = pd.DataFrame(results)

print(results.to_string(index=False))

output = ROOT / "data/defenses/thresholds.csv"
results.to_csv(output, index=False)

print(f"\nThresholds saved to: {output}")
