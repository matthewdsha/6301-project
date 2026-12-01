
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

is_regression = args.condition in [
    "regression",
    "regression_normal"
]

# Select the appropriate reference trajectory
reference_file = (
    "regression_reference_trajectory.csv"
    if is_regression
    else "reference_trajectory.csv"
)

reference = pd.read_csv(OUTPUT / reference_file)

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

    # Read messages while preserving commas inside message text
    with open(folder / f"{trial}_MSG.csv") as f:
        header = f.readline().strip().split(",")
        rows = [
            line.strip().split(",", 4)
            for line in f
            if line.strip()
        ]

    messages = pd.DataFrame(rows, columns=header)
    messages["TimeUS"] = pd.to_numeric(
        messages["TimeUS"]
    )

    # Select navigation boundaries
    if is_regression:
        start = messages.loc[
            messages["Message"].str.contains(
                "Mission: 2 WP",
                regex=False,
                na=False
            ),
            "TimeUS"
        ].min()

        rtl_message = "Mission: 3 RTL"

    else:
        auto = modes[modes["ModeNum"] == 3]

        if auto.empty:
            print(f"Skipping {trial}: no AUTO mode")
            continue

        start = auto["TimeUS"].min()
        rtl_message = "Mission: 6 RTL"

    if pd.isna(start):
        print(f"Skipping {trial}: no navigation start")
        continue

    rtl = messages[
        messages["Message"].str.contains(
            rtl_message,
            regex=False,
            na=False
        )
        & (messages["TimeUS"] > start)
    ]

    reference_duration = reference["time_seconds"].max()

    # Evaluate the full outbound segment for regression flights
    if is_regression:
        end = sim["TimeUS"].max()
    else:
        end = min(
            start + reference_duration * 1e6,
            sim["TimeUS"].max()
        )

    if not rtl.empty:
        end = min(end, rtl["TimeUS"].min())

    sim = sim[
        (sim["TimeUS"] >= start)
        & (sim["TimeUS"] < end)
    ].sort_values("TimeUS").copy()

    if sim.empty:
        print(f"Skipping {trial}: no navigation data")
        continue

    sim["time_seconds"] = (
        sim["TimeUS"] - start
    ) / 1e6

    # Convert geographic coordinates to local meters
    sim["north_m"] = radius * np.radians(
        sim["Lat"] - lat0
    )

    sim["east_m"] = (
        radius * np.cos(np.radians(lat0))
        * np.radians(sim["Lng"] - lon0)
    )

    # Distance to the closest reference line segment
    points = sim[["east_m", "north_m"]].to_numpy()

    segment_start = ref_points[:-1]
    segment_end = ref_points[1:]

    segment_vectors = segment_end - segment_start

    segment_lengths_squared = np.sum(
        segment_vectors ** 2, axis=1
    )

    valid_segments = segment_lengths_squared > 0

    segment_start = segment_start[valid_segments]
    segment_vectors = segment_vectors[valid_segments]
    segment_lengths_squared = segment_lengths_squared[valid_segments]

    def distance_to_path(point):
        if len(segment_start) == 0:
            return np.min(
                np.linalg.norm(ref_points - point, axis=1)
            )

        offsets = point - segment_start

        projection = np.sum(
            offsets * segment_vectors, axis=1
        ) / segment_lengths_squared

        projection = np.clip(projection, 0, 1)

        closest_points = (
            segment_start
            + projection[:, None] * segment_vectors
        )

        distances = np.linalg.norm(
            closest_points - point, axis=1
        )

        return np.min(distances)

    sim["path_deviation_m"] = [
        distance_to_path(point)
        for point in points
    ]
    # Time-aligned deviation
    sim["time_deviation_m"] = np.nan

    # The regression test includes a LOITER period,
    # so direct time-aligned comparison is not appropriate.
    if args.condition != "regression":

        valid = sim["time_seconds"].between(
            reference["time_seconds"].min(),
            reference["time_seconds"].max()
        )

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

    # Record trial results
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

    # Save detailed trajectory data
    sim.to_csv(
        OUTPUT / f"{args.condition}_{trial}_trajectory.csv",
        index=False
    )

    # Plot actual trajectory against normal reference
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
