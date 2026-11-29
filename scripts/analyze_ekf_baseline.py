
from pathlib import Path

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent.parent

# Load EKF innovation data
df = pd.read_csv(
    ROOT / "data/defenses/baseline_ekf_innovations.csv"
)

# Analyze one EKF core to avoid duplicate timestamps
df = df[df["C"] == 0].copy()
df = df.sort_values("TimeUS")

# Convert timestamps to elapsed seconds
df["time"] = (df["TimeUS"] - df["TimeUS"].iloc[0]) / 1e6

# Calculate horizontal position and velocity innovations
df["position_error"] = np.hypot(df["IPN"], df["IPE"])
df["velocity_error"] = np.hypot(df["IVN"], df["IVE"])

# Summarize normal-flight behavior
for metric in ["position_error", "velocity_error"]:
    print(f"\n{metric}")
    print(f"Mean: {df[metric].mean():.4f}")
    print(f"Maximum: {df[metric].max():.4f}")
    print(f"95th percentile: {df[metric].quantile(0.95):.4f}")
    print(f"99th percentile: {df[metric].quantile(0.99):.4f}")

print(f"\nTotal samples: {len(df)}")
print(f"Duration: {df['time'].max():.2f} seconds")

# Generate graphs
fig, axes = plt.subplots(2, 1, figsize=(12, 8))

axes[0].plot(df["time"], df["position_error"])
axes[0].set_title("Baseline EKF Position Innovation")
axes[0].set_ylabel("Innovation (m)")
axes[0].grid(True)

axes[1].plot(df["time"], df["velocity_error"])
axes[1].set_title("Baseline EKF Velocity Innovation")
axes[1].set_ylabel("Innovation (m/s)")
axes[1].set_xlabel("Elapsed time (seconds)")
axes[1].grid(True)

plt.tight_layout()

output = ROOT / "results/defenses/baseline_ekf.png"
output.parent.mkdir(parents=True, exist_ok=True)

plt.savefig(output, dpi=200)
print(f"\nGraph saved to: {output}")

plt.show()
