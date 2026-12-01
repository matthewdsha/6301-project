
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
OUTPUT = ROOT / "results/comparison"

conditions = ["regression_normal", "regression"]
results = []

for condition in conditions:

    folder = ROOT / "data/experiments" / condition

    for file in sorted(folder.glob("*_XKF4.csv")):

        trial = file.stem.replace("_XKF4", "")
        df = pd.read_csv(file)

        # Read messages while preserving embedded commas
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

        # Identify navigation boundaries
        start = messages.loc[
            messages["Message"].str.contains(
                "Mission: 2 WP", regex=False, na=False
            ),
            "TimeUS"
        ].min()

        end = messages.loc[
            messages["Message"].str.contains(
                "Mission: 3 RTL", regex=False, na=False
            ) & (messages["TimeUS"] > start),
            "TimeUS"
        ].min()

        if pd.isna(start) or pd.isna(end):
            print(f"Skipping {condition}/{trial}")
            continue

        df = df[
            (df["TimeUS"] >= start)
            & (df["TimeUS"] < end)
        ].copy()

        # Evaluate each EKF core separately
        for core, group in df.groupby("C"):

            results.append({
                "condition": condition,
                "trial": trial,
                "core": core,
                "total_samples": len(group),
                "position_ratio_above_one": int(
                    (group["SP"] > 1).sum()
                ),
                "velocity_ratio_above_one": int(
                    (group["SV"] > 1).sum()
                ),
                "position_ratio_above_one_pct": (
                    (group["SP"] > 1).mean() * 100
                ),
                "velocity_ratio_above_one_pct": (
                    (group["SV"] > 1).mean() * 100
                )
            })

if not results:
    raise SystemExit("No valid EKF health records found.")

results = pd.DataFrame(results)

OUTPUT.mkdir(parents=True, exist_ok=True)

results.to_csv(
    OUTPUT / "ekf_health_summary.csv",
    index=False
)

print("\nEKF health results:")
print(results.to_string(index=False))

print("\nEKF health evaluation complete.")
