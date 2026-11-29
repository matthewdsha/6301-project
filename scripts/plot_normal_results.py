
from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
OUTPUT = ROOT / "results/comparison"

df = pd.read_csv(OUTPUT / "normal_summary.csv")

levels = ["High", "Medium", "Low"]

position = (
    df[df["detector"] == "position"]
    .set_index("sensitivity")
    .loc[levels]
)

velocity = (
    df[df["detector"] == "velocity"]
    .set_index("sensitivity")
    .loc[levels]
)

x = np.arange(len(levels))
width = 0.35

# False alarm percentage
fig, ax = plt.subplots(figsize=(8, 5))

ax.bar(
    x - width / 2,
    position["avg_false_alarm_pct"],
    width,
    label="Position",
    yerr=position["std_false_alarm_pct"],
    capsize=4
)

ax.bar(
    x + width / 2,
    velocity["avg_false_alarm_pct"],
    width,
    label="Velocity",
    yerr=velocity["std_false_alarm_pct"],
    capsize=4
)

ax.set_xticks(x, levels)
ax.set_xlabel("Detector Sensitivity")
ax.set_ylabel("False Alarm Percentage (%)")
ax.set_title("False Alarms During Normal Flight")
ax.legend()
ax.grid(axis="y", alpha=0.3)

fig.tight_layout()
fig.savefig(
    OUTPUT / "normal_false_alarm_pct.png",
    dpi=300
)
plt.close(fig)

# Average false alarm events
fig, ax = plt.subplots(figsize=(8, 5))

ax.bar(
    x - width / 2,
    position["avg_false_alarm_events"],
    width,
    label="Position"
)

ax.bar(
    x + width / 2,
    velocity["avg_false_alarm_events"],
    width,
    label="Velocity"
)

ax.set_xticks(x, levels)
ax.set_xlabel("Detector Sensitivity")
ax.set_ylabel("Average False Alarm Events")
ax.set_title("False Alarm Events During Normal Flight")
ax.legend()
ax.grid(axis="y", alpha=0.3)

fig.tight_layout()
fig.savefig(
    OUTPUT / "normal_false_alarm_events.png",
    dpi=300
)
plt.close(fig)

print("Baseline comparison graphs saved.")
