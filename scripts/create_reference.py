
from pathlib import Path
import argparse
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent.parent
OUTPUT = ROOT / "results/comparison"

parser = argparse.ArgumentParser()
parser.add_argument(
    "--condition",
    choices=["normal", "regression_normal"],
    default="normal"
)
args = parser.parse_args()

condition = args.condition
NORMAL = ROOT / "data/experiments" / condition

if condition == "normal":
    filename = "reference_trajectory"
    title = "Normal Flight Reference Trajectory"
    rtl_message = "Mission: 6 RTL"
else:
    filename = "regression_reference_trajectory"
    title = "Regression Normal Flight Reference Trajectory"
    rtl_message = "Mission: 3 RTL"

trajectories = []

for file in sorted(NORMAL.glob("*_SIM.csv")):
    trial = file.stem.replace("_SIM", "")

    sim = pd.read_csv(file)
    modes = pd.read_csv(NORMAL / f"{trial}_MODE.csv")
    messages = pd.read_csv(NORMAL / f"{trial}_MSG.csv")

    if condition == "normal":
        start = modes.loc[
            modes["ModeNum"] == 3, "TimeUS"
        ].min()
    else:
        start = messages.loc[
            messages["Message"].str.contains(
                "Mission: 2 WP", regex=False, na=False
            ),
            "TimeUS"
        ].min()

    end = messages.loc[
        messages["Message"].str.contains(
            rtl_message, regex=False, na=False
        ) & (messages["TimeUS"] > start),
        "TimeUS"
    ].min()

    if pd.isna(start) or pd.isna(end):
        raise ValueError(f"Missing navigation boundaries: {trial}")

    sim = sim[
        (sim["TimeUS"] >= start)
        & (sim["TimeUS"] < end)
    ].sort_values("TimeUS").copy()

    if sim.empty:
        raise ValueError(f"No navigation data: {trial}")

    sim["time_seconds"] = (
        sim["TimeUS"] - start
    ) / 1e6

    trajectories.append(sim)

    print(f"{trial}: {(end - start) / 1e6:.3f} seconds")

if not trajectories:
    raise ValueError(f"No trajectories found in {NORMAL}")

# Use a common geographic origin
lat0 = trajectories[0]["Lat"].iloc[0]
lon0 = trajectories[0]["Lng"].iloc[0]

radius = 6371000

for df in trajectories:
    df["north_m"] = radius * np.radians(
        df["Lat"] - lat0
    )

    df["east_m"] = (
        radius * np.cos(np.radians(lat0))
        * np.radians(df["Lng"] - lon0)
    )

# Common timeline shared by all trials
start_time = max(
    df["time_seconds"].min() for df in trajectories
)

end_time = min(
    df["time_seconds"].max() for df in trajectories
)

times = np.arange(start_time, end_time, 0.1)

north = []
east = []

for df in trajectories:
    north.append(np.interp(
        times, df["time_seconds"], df["north_m"]
    ))

    east.append(np.interp(
        times, df["time_seconds"], df["east_m"]
    ))

reference = pd.DataFrame({
    "time_seconds": times,
    "north_m": np.mean(north, axis=0),
    "east_m": np.mean(east, axis=0),
    "origin_lat": lat0,
    "origin_lon": lon0
})

OUTPUT.mkdir(parents=True, exist_ok=True)

reference.to_csv(
    OUTPUT / f"{filename}.csv",
    index=False
)

# Plot individual flights and average trajectory
plt.figure(figsize=(7, 7))

for i, df in enumerate(trajectories):
    plt.plot(
        df["east_m"],
        df["north_m"],
        alpha=0.5,
        label=f"Trial {i + 1}"
    )

plt.plot(
    reference["east_m"],
    reference["north_m"],
    color="black",
    linestyle="--",
    linewidth=2,
    label="Average reference"
)

plt.xlabel("East (m)")
plt.ylabel("North (m)")
plt.title(title)
plt.axis("equal")
plt.grid(alpha=0.3)
plt.legend()
plt.tight_layout()

plt.savefig(
    OUTPUT / f"{filename}.png",
    dpi=300
)

plt.close()

print(f"Condition: {condition}")
print(f"Normal trials used: {len(trajectories)}")
print(f"Reference samples: {len(reference)}")
print(f"Reference saved: {filename}.csv")
