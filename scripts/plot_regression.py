from pathlib import Path
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent.parent
FOLDER = ROOT / "data/experiments/regression"
OUTPUT = ROOT / "results/comparison"

ekf = pd.read_csv(FOLDER / "trial_01_XKF3.csv")
with open(FOLDER / "trial_01_MSG.csv", encoding="utf-8") as f:
    columns = f.readline().strip().split(",")

    rows = [
        line.rstrip("\n").split(",", 4)
        for line in f
        if line.strip()
    ]

messages = pd.DataFrame(rows, columns=columns)

messages["TimeUS"] = pd.to_numeric(
    messages["TimeUS"], errors="coerce"
)
modes = pd.read_csv(FOLDER / "trial_01_MODE.csv")

start = modes.loc[modes["ModeNum"] == 3, "TimeUS"].min()

ekf = ekf[ekf["TimeUS"] >= start].copy()

ekf["time_seconds"] = (ekf["TimeUS"] - start) / 1e6

ekf["position_innovation"] = np.hypot(
    ekf["IPN"], ekf["IPE"]
)

ekf["velocity_innovation"] = np.hypot(
    ekf["IVN"], ekf["IVE"]
)

switches = messages[
    messages["Message"].str.contains(
        "EKF3 lane switch", na=False
    )
]

fig, axes = plt.subplots(2, 1, figsize=(11, 7), sharex=True)

for core, data in ekf.groupby("C"):
    axes[0].plot(
        data["time_seconds"],
        data["position_innovation"],
        label=f"EKF core {core}"
    )

    axes[1].plot(
        data["time_seconds"],
        data["velocity_innovation"],
        label=f"EKF core {core}"
    )

for ax in axes:
    for i, (_, event) in enumerate(switches.iterrows()):
        ax.axvline(
            (event["TimeUS"] - start) / 1e6,
            color="red",
            linestyle="--",
            alpha=0.7,
            label="Lane switch" if i == 0 else None
        )

    ax.grid(alpha=0.3)
    ax.legend()

axes[0].set_ylabel("Position innovation (m)")
axes[1].set_ylabel("Velocity innovation (m/s)")
axes[1].set_xlabel("Time since first AUTO mode (s)")

fig.suptitle("GPS Regression Test: EKF Response")

plt.tight_layout()
plt.savefig(
    OUTPUT / "regression_ekf_response.png",
    dpi=300
)
plt.close()

print("Regression EKF graph saved.")