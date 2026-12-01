from pathlib import Path

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent.parent
OUTPUT = ROOT / "results/comparison"

df = pd.read_csv(OUTPUT / "normal_summary.csv")

levels = ["High", "Medium", "Low"]
detectors = ["position", "velocity", "combined"]

x = np.arange(len(levels))
width = 0.25

# False alarm percentage comparison
fig, ax = plt.subplots(figsize=(9, 5))

for i, detector in enumerate(detectors):
    data = (
        df[df["detector"] == detector]
        .set_index("sensitivity")
        .reindex(levels)
    )

    ax.bar(
        x + (i - 1) * width,
        data["avg_false_alarm_pct"],
        width,
        yerr=data["std_false_alarm_pct"],
        capsize=4,
        label=detector.capitalize()
    )

ax.set_xticks(x)
ax.set_xticklabels(levels)
ax.set_xlabel("Detector Sensitivity")
ax.set_ylabel("False Alarm Samples (%)")
ax.set_title("Normal Flight False Alarm Comparison")
ax.legend()
ax.grid(axis="y", alpha=0.3)

fig.tight_layout()
fig.savefig(
    OUTPUT / "normal_false_alarm_pct.png",
    dpi=300
)
plt.close(fig)

# False alarm event comparison
fig, ax = plt.subplots(figsize=(9, 5))

for i, detector in enumerate(detectors):
    data = (
        df[df["detector"] == detector]
        .set_index("sensitivity")
        .reindex(levels)
    )

    ax.bar(
        x + (i - 1) * width,
        data["avg_false_alarm_events"],
        width,
        label=detector.capitalize()
    )

ax.set_xticks(x)
ax.set_xticklabels(levels)
ax.set_xlabel("Detector Sensitivity")
ax.set_ylabel("Average False Alarm Events")
ax.set_title("Normal Flight False Alarm Events")
ax.legend()
ax.grid(axis="y", alpha=0.3)

fig.tight_layout()
fig.savefig(
    OUTPUT / "normal_false_alarm_events.png",
    dpi=300
)
plt.close(fig)

print("Normal flight comparison graphs saved.")