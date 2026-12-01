
from pathlib import Path
import argparse
import pandas as pd
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
OUTPUT = ROOT / "results/comparison"

parser = argparse.ArgumentParser()
parser.add_argument("--input", required=True)
args = parser.parse_args()

events = pd.read_csv(args.input)

required = [
    "trial",
    "condition",
    "event_type",
    "start_time_us",
    "event_time_us",
    "observation_end_time_us"
]

missing = set(required) - set(events.columns)

if missing:
    raise SystemExit(f"Missing columns: {missing}")

start = events["start_time_us"]
event = events["event_time_us"]
end = events["observation_end_time_us"]

if (end < start).any():
    raise SystemExit("Invalid observation window.")

events["event_observed"] = (
    event.notna()
    & (event >= start)
    & (event <= end)
)

events["elapsed_seconds"] = (
    (event - start) / 1e6
).where(events["event_observed"])

events["observation_seconds"] = (
    end - start
) / 1e6

OUTPUT.mkdir(parents=True, exist_ok=True)

events["path_deviation_at_event_m"] = float("nan")
events["time_deviation_at_event_m"] = float("nan")

for index, row in events.iterrows():
    if not row["event_observed"]:
        continue

    trajectory_file = OUTPUT / (
        f"{row['condition']}_{row['trial']}_trajectory.csv"
    )

    if not trajectory_file.exists():
        continue

    trajectory = pd.read_csv(trajectory_file)
    trajectory = trajectory.sort_values("TimeUS")

    event_time = row["event_time_us"]

    for source, destination in [
        ("path_deviation_m", "path_deviation_at_event_m"),
        ("time_deviation_m", "time_deviation_at_event_m")
    ]:
        valid = trajectory.dropna(
            subset=["TimeUS", source]
        )

        if valid.empty:
            continue

        if not (
            valid["TimeUS"].min()
            <= event_time
            <= valid["TimeUS"].max()
        ):
            continue

        events.loc[index, destination] = np.interp(
            event_time,
            valid["TimeUS"],
            valid[source]
        )

events.to_csv(
    OUTPUT / "event_timing_summary.csv",
    index=False
)

print(events.to_string(index=False))
print("\nEvent timing evaluation complete.")
