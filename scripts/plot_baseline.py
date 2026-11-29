
from pathlib import Path
import math

import pandas as pd
import matplotlib.pyplot as plt

# ==========================================
# 1. File Paths
# ==========================================

PROJECT = Path.home() / "uav-project"

GPS_FILE = PROJECT / "data/baseline/baseline_01.csv"
TRUTH_FILE = PROJECT / "data/baseline/baseline_01_truth.csv"
MISSION_FILE = PROJECT / "missions/baseline_square.waypoints"
OUTPUT_FILE = PROJECT / "results/baseline_path.png"

# ==========================================
# 2. Load GPS and Ground Truth Data
# ==========================================

gps = pd.read_csv(GPS_FILE)
truth = pd.read_csv(TRUTH_FILE)

gps = gps.dropna(subset=["Lat", "Lng"])
truth = truth.dropna(subset=["Lat", "Lng"])

print(f"GPS records: {len(gps)}")
print(f"Ground truth records: {len(truth)}")

# ==========================================
# 3. Load Planned Mission Waypoints
# ==========================================

waypoints = []

with open(MISSION_FILE) as file:
    for line in file:
        parts = line.strip().split()

        if len(parts) < 12 or parts[0] == "QGC":
            continue

        command = int(parts[3])

        # 16 = MAV_CMD_NAV_WAYPOINT
        if command == 16:
            lat = float(parts[8])
            lon = float(parts[9])
            waypoints.append((lat, lon))

if not waypoints:
    raise ValueError("No mission waypoints found.")

# ==========================================
# 4. Convert GPS Coordinates to Meters
# ==========================================

origin_lat, origin_lon = waypoints[0]

meters_per_degree_lat = 111_320
meters_per_degree_lon = (
    111_320 * math.cos(math.radians(origin_lat))
)

def to_xy(lat, lon):
    x = (lon - origin_lon) * meters_per_degree_lon
    y = (lat - origin_lat) * meters_per_degree_lat
    return x, y

# Recorded GPS trajectory
gps_x, gps_y = to_xy(gps["Lat"], gps["Lng"])

# Simulator ground-truth trajectory
truth_x, truth_y = to_xy(truth["Lat"], truth["Lng"])

# Planned waypoint coordinates
wp_x = []
wp_y = []

for lat, lon in waypoints:
    x, y = to_xy(lat, lon)
    wp_x.append(x)
    wp_y.append(y)

# ==========================================
# 5. Plot All Three Trajectories
# ==========================================

plt.figure(figsize=(9, 8))

# Planned route
plt.plot(
    wp_x,
    wp_y,
    "k--o",
    linewidth=2,
    markersize=5,
    label="Planned Waypoints",
    zorder=3
)

# Recorded GPS
plt.plot(
    gps_x,
    gps_y,
    "b-",
    linewidth=1.5,
    label="Recorded GPS Path",
    alpha=0.8
)

# Simulator ground truth
plt.plot(
    truth_x,
    truth_y,
    "r-",
    linewidth=1.5,
    label="Simulator Ground Truth",
    alpha=0.8
)

# Starting position
plt.scatter(
    [0],
    [0],
    color="green",
    s=80,
    marker="*",
    label="Mission Start",
    zorder=5
)

plt.xlabel("East (meters)")
plt.ylabel("North (meters)")
plt.title("Baseline UAV Flight: Planned vs GPS vs Ground Truth")

plt.legend()
plt.grid(True)
plt.axis("equal")

# ==========================================
# 6. Save and Display
# ==========================================

OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)

plt.savefig(
    OUTPUT_FILE,
    dpi=300,
    bbox_inches="tight"
)

print(f"\nGraph saved to: {OUTPUT_FILE}")

plt.show()
