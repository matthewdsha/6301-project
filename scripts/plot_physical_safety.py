
from pathlib import Path
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent.parent
OUTPUT = ROOT / "results/comparison"

normal = pd.read_csv(
    OUTPUT / "regression_normal_trajectory_summary.csv"
)

regression = pd.read_csv(
    OUTPUT / "regression_trajectory_summary.csv"
)

events = pd.read_csv(
    OUTPUT / "regression_protection_events.csv"
)

# Calculate physical safety metrics in centimeters
normal_values = [
    normal["mean_path_deviation_m"].mean() * 100,
    normal["max_path_deviation_m"].max() * 100
]

regression_values = [
    regression["mean_path_deviation_m"].mean() * 100,
    regression["max_path_deviation_m"].max() * 100
]

summary = pd.DataFrame({
    "metric": [
        "Mean path deviation (cm)",
        "Maximum observed path deviation (cm)"
    ],
    "normal": normal_values,
    "regression": regression_values
})

summary["ratio"] = (
    summary["regression"] / summary["normal"]
)

summary.to_csv(
    OUTPUT / "physical_safety_summary.csv",
    index=False
)

# Graph 1: Overall physical safety comparison
x = np.arange(2)
width = 0.35

plt.figure(figsize=(8, 5))

plt.bar(
    x - width / 2,
    normal_values,
    width,
    label="Normal (n=3)"
)

plt.bar(
    x + width / 2,
    regression_values,
    width,
    label="GPS regression (n=3)"
)

plt.xticks(x, ["Mean deviation", "Maximum deviation"])
plt.ylabel("Physical Path Deviation (cm)")
plt.title("Physical Safety: Normal vs. GPS Regression")
plt.legend()
plt.grid(axis="y", alpha=0.3)
plt.tight_layout()

plt.savefig(
    OUTPUT / "physical_safety_comparison.png",
    dpi=300
)

plt.close()

# Graph 2: Physical deviation across individual trials
x = np.arange(3)

plt.figure(figsize=(8, 5))

plt.bar(
    x - width / 2,
    normal["mean_path_deviation_m"] * 100,
    width,
    label="Normal"
)

plt.bar(
    x + width / 2,
    regression["mean_path_deviation_m"] * 100,
    width,
    label="GPS regression"
)

plt.xticks(x, ["Trial 1", "Trial 2", "Trial 3"])
plt.ylabel("Mean Path Deviation (cm)")
plt.title("Physical Deviation Across Repeated Trials")
plt.legend()
plt.grid(axis="y", alpha=0.3)
plt.tight_layout()

plt.savefig(
    OUTPUT / "physical_safety_trials.png",
    dpi=300
)

plt.close()

# Graph 3: Physical deviation at Trial 1 onboard events
events = events[
    events["trial"] == "trial_01"
].sort_values("event_time_us")

labels = {
    "lane_switch_1": "Lane switch 1",
    "lane_switch_2": "Lane switch 2",
    "lane_switch_3": "Lane switch 3",
    "gps_warning": "GPS warning",
    "gps_glitch_cleared": "Glitch cleared"
}

names = events["event_type"].map(labels)

deviations = (
    events["path_deviation_at_event_m"] * 100
)

plt.figure(figsize=(10, 5))

bars = plt.bar(names, deviations)

plt.bar_label(bars, fmt="%.2f", padding=3)

plt.ylabel("Physical Path Deviation (cm)")
plt.title("Physical Deviation at Onboard Events: Trial 1")
plt.ylim(0, deviations.max() * 1.2)
plt.xticks(rotation=15)
plt.grid(axis="y", alpha=0.3)
plt.tight_layout()

plt.savefig(
    OUTPUT / "physical_deviation_at_events.png",
    dpi=300
)

plt.close()

print(summary.to_string(index=False))
print("\nPhysical safety graphs updated.")
