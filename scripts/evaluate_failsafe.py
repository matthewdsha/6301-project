
from pathlib import Path
import argparse
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
OUTPUT = ROOT / "results/comparison"

parser = argparse.ArgumentParser()
parser.add_argument("--condition", default="normal")
args = parser.parse_args()

folder = ROOT / "data/experiments" / args.condition

results = []

for file in sorted(folder.glob("*_ERR.csv")):
    trial = file.stem.replace("_ERR", "")

    errors = pd.read_csv(file)
    modes = pd.read_csv(folder / f"{trial}_MODE.csv")
    messages = pd.read_csv(folder / f"{trial}_MSG.csv")
    params = pd.read_csv(folder / f"{trial}_PARM.csv")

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

    errors = errors[errors["TimeUS"] >= start]

    if not rtl.empty:
        errors = errors[
            errors["TimeUS"] < rtl["TimeUS"].min()
        ]

    variance_errors = errors[
        (errors["Subsys"] == 16)
        & (errors["ECode"] == 2)
    ]

    failsafes = errors[
        (errors["Subsys"] == 17)
        & (errors["ECode"] == 1)
    ]

    threshold = params[
        (params["Name"] == "FS_EKF_THRESH")
        & (params["TimeUS"] <= start)
    ].sort_values("TimeUS")

    threshold_value = (
        threshold["Value"].iloc[-1]
        if not threshold.empty
        else float("nan")
    )

    first_failsafe = (
        (failsafes["TimeUS"].min() - start) / 1e6
        if not failsafes.empty
        else float("nan")
    )

    results.append({
        "trial": trial,
        "condition": args.condition,
        "ekf_threshold": threshold_value,
        "variance_errors": len(variance_errors),
        "failsafe_events": len(failsafes),
        "failsafe_triggered": not failsafes.empty,
        "first_failsafe_mission_seconds": first_failsafe,
        "reached_rtl": not rtl.empty
    })

if not results:
    raise SystemExit("No valid trials found.")

results = pd.DataFrame(results)

OUTPUT.mkdir(parents=True, exist_ok=True)

results.to_csv(
    OUTPUT / f"{args.condition}_failsafe_summary.csv",
    index=False
)

print(results.to_string(index=False))
print("\nFailsafe evaluation complete.")
