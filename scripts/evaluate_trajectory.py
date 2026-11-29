
from pathlib import Path
import argparse
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent.parent
OUTPUT = ROOT / "results/comparison"

parser = argparse.ArgumentParser()
parser.add_argument("--condition", default="normal")
args = parser.parse_args()

folder = ROOT / "data/experiments" / args.condition

reference = pd.read_csv(
    OUTPUT / "reference_trajectory.csv"
)

lat0 = reference["origin_lat"].iloc[0]
lon0 = reference["origin_lon"].iloc[0]

radius = 6371000
results = []

ref_points = reference[
    ["east_m", "north_m"]
].to_numpy()

for file in sorted(folder.glob("*_SIM.csv")):
    trial = file.stem.replace("_SIM", "")

    sim = pd.read_csv(file)
    modes = pd.read_csv(
        folder / f"{trial}_MODE.csv"
    )
    messages = pd.read_csv(
        folder / f"{trial}_MSG.csv"
    )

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

    end = (
        rtl["TimeUS"].min()
        if not rtl.empty
        else sim["TimeUS"].max()
    )

    sim = sim[
        (sim["TimeUS"] >= start)
        & (sim["TimeUS"] < end)
    ].sort_values("TimeUS").copy()

    if sim.empty:
        continue

    sim["time_seconds"] = (
        sim["TimeUS"] - start
    ) / 1e6

    sim["north_m"] = radius * np.radians(
        sim["Lat"] - lat0
    )

    sim["east_m"] = (
        radius * np.cos(np.radians(lat0))
        * np.radians(sim["Lng"] - lon0)
    )

    # Distance to the closest reference sample
    points = sim[["east_m", "north_m"]].to_numpy()

    sim["path_deviation_m"] = [
        np.min(np.linalg.norm(ref_points - p, axis=1))
        for p in points
    ]

    # Time-aligned deviation within reference duration
    valid = sim["time_seconds"].between(
        reference["time_seconds"].min(),
        reference["time_seconds"].max()
    )

    sim["time_deviation_m"] = np.nan

    ref_east = np.interp(
        sim.loc[valid, "time_seconds"],
        reference["time_seconds"],
        reference["east_m"]
    )

    ref_north = np.interp(
        sim.loc[valid, "time_seconds"],
        reference["time_seconds"],
        reference["north_m"]
    )

    sim.loc[valid, "time_deviation_m"] = np.hypot(
        sim.loc[valid, "east_m"] - ref_east,
        sim.loc[valid, "north_m"] - ref_north
    )

    results.append({
        "trial": trial,
        "condition": args.condition,
        "mean_path_deviation_m":
            sim["path_deviation_m"].mean(),
        "max_path_deviation_m":
            sim["path_deviation_m"].max(),
        "mean_time_deviation_m":
            sim["time_deviation_m"].mean(),
        "max_time_deviation_m":
            sim["time_deviation_m"].max(),
        "reached_rtl": not rtl.empty
    })

    sim.to_csv(
        OUTPUT / f"{args.condition}_{trial}_trajectory.csv",
        index=False
    )

    plt.figure(figsize=(7, 7))

    plt.plot(
        reference["east_m"],
        reference["north_m"],
        "k--",
        label="Normal reference"
    )

    plt.plot(
        sim["east_m"],
        sim["north_m"],
        label="Actual trajectory"
    )

    plt.xlabel("East (m)")
    plt.ylabel("North (m)")
    plt.title(f"{args.condition} - {trial}")
    plt.axis("equal")
    plt.grid(alpha=0.3)
    plt.legend()
    plt.tight_layout()

    plt.savefig(
        OUTPUT / f"{args.condition}_{trial}_trajectory.png",
        dpi=300
    )

    plt.close()

if not results:
    raise SystemExit("No valid trials found.")

results = pd.DataFrame(results)

results.to_csv(
    OUTPUT / f"{args.condition}_trajectory_summary.csv",
    index=False
)

print(results.to_string(index=False))
print("\nTrajectory evaluation complete.")
