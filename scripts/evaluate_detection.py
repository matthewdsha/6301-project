
from pathlib import Path
import argparse
import pandas as pd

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

events.to_csv(
    OUTPUT / "event_timing_summary.csv",
    index=False
)

print(events.to_string(index=False))
print("\nEvent timing evaluation complete.")
