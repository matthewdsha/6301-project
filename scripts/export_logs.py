
from pathlib import Path
import subprocess
import argparse

ROOT = Path(__file__).resolve().parent.parent

LOG_TYPES = [
    "GPS", "SIM", "XKF3", "XKF4",
    "MODE", "EV", "MSG", "ARM", "PARM", "ERR"
]

parser = argparse.ArgumentParser()
parser.add_argument("--condition", default="normal")
args = parser.parse_args()

folder = ROOT / "data" / "experiments" / args.condition
files = sorted(folder.glob("*.BIN"))

if not files:
    print(f"No BIN files found in {folder}")
    raise SystemExit(1)

for file in files:
    print(f"\nProcessing {file.name}")

    for log_type in LOG_TYPES:
        output = folder / f"{file.stem}_{log_type}.csv"

        with output.open("w") as f:
            subprocess.run(
                [
                    "mavlogdump.py",
                    "--format", "csv",
                    "--types", log_type,
                    str(file)
                ],
                stdout=f,
                check=True
            )

        print(f"  Exported {output.name}")

print("\nAll logs exported successfully.")
