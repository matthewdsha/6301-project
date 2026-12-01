
from pathlib import Path
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent.parent
OUTPUT = ROOT / "results/comparison"

normal = pd.read_csv(
    OUTPUT / "regression_normal_detector_summary.csv"
)

regression = pd.read_csv(
    OUTPUT / "regression_detector_summary.csv"
)

detectors = ["position", "velocity", "combined"]
sensitivities = ["High", "Medium", "Low"]

x = np.arange(len(sensitivities))
width = 0.35

# Compare detector alarm activity
for detector in detectors:

    n = normal[
        normal["detector"] == detector
    ].set_index("sensitivity").loc[sensitivities]

    r = regression[
        regression["detector"] == detector
    ].set_index("sensitivity").loc[sensitivities]

    plt.figure(figsize=(8, 5))

    plt.bar(
        x - width / 2,
        n["avg_alarm_pct"],
        width,
        yerr=n["std_alarm_pct"],
        capsize=4,
        label="Normal (n=3)"
    )

    plt.bar(
        x + width / 2,
        r["avg_alarm_pct"],
        width,
        yerr=r["std_alarm_pct"],
        capsize=4,
        label="GPS regression (n=3)"
    )

    plt.xticks(x, sensitivities)
    plt.xlabel("Sensitivity")
    plt.ylabel("Alarm Samples (%)")
    plt.title(
        f"{detector.capitalize()} Detector: "
        "Normal vs. GPS Regression"
    )

    plt.ylim(0, 100)
    plt.legend()
    plt.grid(axis="y", alpha=0.3)
    plt.tight_layout()

    plt.savefig(
        OUTPUT / f"{detector}_regression_comparison.png",
        dpi=300
    )

    plt.close()

# Compare normal false alarms across missions
square = pd.read_csv(
    OUTPUT / "normal_summary.csv"
)

labels = []
square_values = []
square_errors = []
regression_values = []
regression_errors = []

for detector in detectors:
    for sensitivity in sensitivities:

        s = square[
            (square["detector"] == detector)
            & (square["sensitivity"] == sensitivity)
        ].iloc[0]

        n = normal[
            (normal["detector"] == detector)
            & (normal["sensitivity"] == sensitivity)
        ].iloc[0]

        labels.append(
            f"{detector.capitalize()}\n{sensitivity}"
        )

        square_values.append(s["avg_false_alarm_pct"])
        square_errors.append(s["std_false_alarm_pct"])

        regression_values.append(n["avg_alarm_pct"])
        regression_errors.append(n["std_alarm_pct"])

x = np.arange(len(labels))

plt.figure(figsize=(12, 5))

plt.bar(
    x - width / 2,
    square_values,
    width,
    yerr=square_errors,
    capsize=3,
    label="Square mission (n=3)"
)

plt.bar(
    x + width / 2,
    regression_values,
    width,
    yerr=regression_errors,
    capsize=3,
    label="Regression mission, normal (n=3)"
)

plt.xticks(x, labels)
plt.ylabel("False Alarm Samples (%)")
plt.title("Normal False Alarms Across Different Missions")
plt.legend()
plt.grid(axis="y", alpha=0.3)
plt.tight_layout()

plt.savefig(
    OUTPUT / "cross_mission_false_alarms.png",
    dpi=300
)

plt.close()

print("All four comparison graphs updated.")
