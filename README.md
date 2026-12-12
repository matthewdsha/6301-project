# UAV GPS Fault Detection and Physical Safety Evaluation

CS 6301 – Cyber Physical Systems  
The University of Texas at Dallas  
Matthew Du and Elsha Valluru

## Project Resources

- [Code Repository](https://github.com/matthewdsha/6301-project)
- [Demo Environment (OneDrive)](https://cometmail-my.sharepoint.com/:f:/r/personal/mhd210005_utdallas_edu/_layouts/15/onedrive.aspx?id=%2Fpersonal%2Fmhd210005%5Futdallas%5Fedu%2FDocuments%2FCS%206301%20%2D%20Project&share=cgoJxGFKsGyMSrxPPJdUCYidEgUDC4Dmd2dKGjPvvHqPlpBOxA)
- [Demonstration Video](https://youtu.be/qZocRjBrF90)

## Overview

This project evaluates EKF-based GPS fault detection, onboard protection mechanisms, and physical UAV navigation accuracy using ArduPilot SITL.

The experiments compare three conditions:

- Normal square mission
- Normal regression mission
- GPS fault regression test (GPSGlitchAuto)

Three evaluation trials were conducted for each condition, in addition to an initial calibration flight.

## Reproduction Guide

Follow these sections in order:

1. [Environment Setup](#1-environment-setup)
2. [Running the Missions](#2-running-the-missions)
3. [Collecting Flight Data](#3-collecting-flight-data) (optional)
4. [Running the Analysis](#4-running-the-analysis)
5. [Expected Results](#5-expected-results)
6. [Exporting Results and Closing Docker](#6-exporting-results-and-closing-docker)

The Docker environment includes two optional convenience commands:

- `start-demo` — Starts the simulator and graphical interface.
- `run-analysis` — Executes the main analysis pipeline.

Individual commands are provided below for manual execution.

The supplied experimental CSV files can be used to reproduce the original results without conducting new flights.

## 1. Environment Setup

### 1.1 Install Docker

Install and start Docker:

- [Docker Desktop (Windows/macOS)](https://www.docker.com/products/docker-desktop/)
- [Docker Engine (Linux)](https://docs.docker.com/engine/install/)

The image targets Linux AMD64. Apple Silicon Macs require AMD64 emulation.

Approximately 25–30 GB of available disk space is recommended.

### 1.2 Download and Load the Image

Download `UAV-Docker-1.1.tar` from the OneDrive link above.

The download is approximately 3 GB. Do not extract the TAR file.

Open a terminal in the directory containing the downloaded file and run:

```bash
docker load -i UAV-Docker-1.1.tar
```

Verify that `uav-demo:1.1` appears:

```bash
docker images
```

### 1.3 Launch the Container

```bash
docker run --rm -it --platform linux/amd64 --name uav-demo --tmpfs /tmp:rw,mode=1777 -p 127.0.0.1:6080:6080 uav-demo:1.1 /bin/bash
```

The environment already contains ArduPilot, MAVProxy, Python dependencies, project scripts, experimental data, and results.

No additional installation is required.

The remaining commands should be executed inside the container unless otherwise specified.

## 2. Running the Missions

### 2.1 Start the Simulator

#### Quick Start

```bash
start-demo
```

#### Manual Start

Alternatively, execute the following commands:

```bash
export DISPLAY=:99
start-display > /tmp/display.log 2>&1 &
sleep 5

source ~/venv-ardupilot/bin/activate
cd ~/ardupilot/ArduCopter

../Tools/autotest/sim_vehicle.py -v ArduCopter --console --map
```

Open the following URL in a browser on the host computer:

http://localhost:6080/vnc.html

Click **Connect** to view the MAVProxy console and map.

Wait for GPS and EKF initialization before starting a mission.

### 2.2 Normal Square Mission

This mission evaluates normal-flight behavior and detector false alarms.

Mission file:

```text
missions/baseline_square.waypoints
```

Run the following commands individually inside MAVProxy:

```text
wp load /home/matthewdu/uav-project/missions/baseline_square.waypoints
mode guided
arm throttle
takeoff 10
```

Wait until the UAV reaches 10 meters, then run:

```text
wp set 1
mode auto
```

Observe the UAV navigating through the square mission.

Wait for the UAV to return to launch, land, and disarm.

Stop SITL using `Ctrl+C` in the terminal where it was started.

### 2.3 Normal Regression Mission

This mission establishes a normal reference trajectory for comparison against the GPS fault regression test.

Start a new SITL session using Section 2.1. The graphical desktop does not need to be restarted if it is already running.

Mission file:

```text
missions/regression_mission.waypoints
```

Run inside MAVProxy:

```text
wp load /home/matthewdu/uav-project/missions/regression_mission.waypoints
mode guided
arm throttle
takeoff 20
```

Wait until the UAV reaches 20 meters, then run:

```text
wp set 1
mode auto
```

Wait for mission completion and return-to-launch.

Stop SITL using `Ctrl+C`.

### 2.4 GPS Fault Regression Test

The project uses ArduPilot's existing GPSGlitchAuto regression test to evaluate GPS fault resilience.

Stop any running SITL sessions before executing the test.

Run from the Linux shell:

```bash
source ~/venv-ardupilot/bin/activate
cd ~/ardupilot

Tools/autotest/autotest.py build.Copter test.Copter.GPSGlitchAuto
```

The automated test manages the simulated flight and GPS fault scenario. Manual waypoint loading and arming are not required.

The original experiment executed this test successfully three times.

Repeat each experimental condition three times if collecting a new evaluation dataset.

## 3. Collecting Flight Data

Skip this section if reproducing the results using the supplied CSV files.

### 3.1 Locate Flight Logs

For manually executed missions:

```bash
ls -lt ~/ardupilot/ArduCopter/logs/*.BIN
```

For automated regression tests, identify the generated recording using the test output.

### 3.2 Organize Recordings

The experimental data is organized into:

| Condition | Directory |
|---|---|
| Normal square | `data/experiments/normal/` |
| Normal regression | `data/experiments/regression_normal/` |
| GPS fault regression | `data/experiments/regression/` |

Preserve the original data before adding new recordings.

Inspect `scripts/export_logs.py` and the existing directory structure for the expected trial naming conventions.

### 3.3 Export Flight Logs

```bash
source ~/venv-ardupilot/bin/activate
cd ~/uav-project
```

Run the command corresponding to the experimental condition:

```bash
python scripts/export_logs.py --condition normal
python scripts/export_logs.py --condition regression_normal
python scripts/export_logs.py --condition regression
```

These commands extract GPS, simulator ground truth, EKF innovations, flight modes, system messages, and other flight information.

Raw BIN files are required when exporting new recordings. The original extracted CSV files are already included.

## 4. Running the Analysis

The original experimental results can be reproduced without running new simulations.

### Quick Analysis

Inside Docker, run:

```bash
run-analysis
```

This executes the main analysis pipeline described below.

### Manual Analysis

Execute the following steps in order to reproduce the results individually.

#### Step 1: Prepare the Python Environment

```bash
source ~/venv-ardupilot/bin/activate
cd ~/uav-project
export MPLBACKEND=Agg
```

#### Step 2: Baseline Visualization (Optional)

```bash
python scripts/plot_baseline.py
python scripts/analyze_ekf_baseline.py
```

Visualizes the original baseline flight and EKF innovation behavior.

#### Step 3: Calibrate Detector Thresholds

```bash
python scripts/calibrate_thresholds.py
```

Calculates the thresholds for the position, velocity, and combined innovation detectors at three sensitivity levels.

#### Step 4: Evaluate Normal-Flight False Alarms

```bash
python scripts/evaluate_normal.py
```

Evaluates detector false alarm percentages and event counts during normal square missions.

#### Step 5: Evaluate GPS Regression Detector Behavior

```bash
python scripts/evaluate_regression.py --condition regression_normal
python scripts/evaluate_regression.py --condition regression
```

Compares detector alarm activity between normal regression flights and GPS fault regression flights.

#### Step 6: Generate Reference Trajectories

```bash
python scripts/create_reference.py --condition normal
python scripts/create_reference.py --condition regression_normal
```

Generates normal reference trajectories using simulator ground-truth coordinates.

#### Step 7: Evaluate Physical Path Deviation

```bash
python scripts/evaluate_trajectory.py --condition normal
python scripts/evaluate_trajectory.py --condition regression_normal
python scripts/evaluate_trajectory.py --condition regression
```

Measures physical UAV deviation from the corresponding reference trajectories.

#### Step 8: Evaluate Onboard Protection

```bash
python scripts/evaluate_ekf_health.py
python scripts/evaluate_failsafe.py
```

Evaluates EKF measurement rejection indicators and normal-flight failsafe behavior.

The manually consolidated regression protection observations are available in:

```text
results/comparison/regression_onboard_summary.csv
```

#### Step 9: Generate Comparison Graphs

```bash
python scripts/plot_normal_results.py
python scripts/plot_regression_comparison.py
python scripts/plot_physical_safety.py
```

Generates the detector comparison and physical safety graphs.

#### Step 10: Additional Event Analysis (Optional)

```bash
python scripts/evaluate_detection.py --input data/experiments/regression/protection_events.csv

python scripts/plot_regression.py
```

Evaluates recorded onboard events and generates additional regression visualizations.

The event analysis represents Trial 1 and does not establish detection delay from the actual GPS fault onset.

## 5. Expected Results

### Physical Safety Comparison

| Metric | Normal Regression | GPS Fault Regression |
|---|---:|---:|
| Mean path deviation | 1.57 cm | 6.96 cm |
| Maximum path deviation | 8.95 cm | 35.09 cm |
| Return-to-launch | 3/3 | 3/3 |

The original experiments observed approximately 4.42 times greater mean physical deviation during GPS regression testing.

All three GPS regression trials returned to launch and disarmed without activating the EKF emergency failsafe.

New flight experiments may produce different numerical results.

### Key Result Files

All files below are located in `results/comparison/`.

| File | Description |
|---|---|
| `normal_summary.csv` | Normal-flight false alarm results |
| `regression_normal_detector_summary.csv` | Normal regression detector results |
| `regression_detector_summary.csv` | GPS fault detector results |
| `ekf_health_summary.csv` | EKF health evaluation |
| `regression_onboard_summary.csv` | Onboard protection observations |
| `physical_safety_summary.csv` | Physical deviation results |
| `normal_false_alarm_pct.png` | Normal-flight false alarm graph |
| `cross_mission_false_alarms.png` | Cross-mission detector comparison |
| `position_regression_comparison.png` | Position detector comparison |
| `velocity_regression_comparison.png` | Velocity detector comparison |
| `combined_regression_comparison.png` | Combined detector comparison |
| `physical_safety_comparison.png` | Physical safety comparison |
| `physical_safety_trials.png` | Individual trial comparison |

Additional findings are available in `results/research_findings.md` and the final project report.

## 6. Exporting Results and Closing Docker

The container is automatically removed when it exits. Preserve any generated results or new recordings before closing it.

Open a separate terminal on the host computer while the container is running.

Copy the results:

```bash
docker cp uav-demo:/home/matthewdu/uav-project/results ./uav-results
```

If new experimental data was collected, copy it as well:

```bash
docker cp uav-demo:/home/matthewdu/uav-project/data ./uav-data
```

Raw SITL logs can be copied using:

```bash
docker cp uav-demo:/home/matthewdu/ardupilot/ArduCopter/logs ./uav-flight-logs
```

Preserve automated regression logs separately from their reported output locations if needed.

Return to the container terminal and run:

```bash
exit
```

The Docker image remains available for future use.

## 7. Project Structure

```text
uav-project/
├── missions/
│   ├── baseline_square.waypoints
│   └── regression_mission.waypoints
├── scripts/
├── data/
│   ├── baseline/
│   ├── defenses/
│   └── experiments/
│       ├── normal/
│       ├── regression_normal/
│       └── regression/
├── results/
│   ├── defenses/
│   ├── comparison/
│   └── research_findings.md
├── requirements.txt
└── README.md
```

- `missions/` — UAV waypoint mission files.
- `scripts/` — Project-developed data processing, evaluation, and visualization scripts.
- `data/` — Calibration and experimental flight data.
- `results/` — Experimental results and graphs.
- `requirements.txt` — Python dependencies.

## 8. Alternative Installation

The preconfigured Docker environment is recommended.

### WSL2 (Windows)

Download `UAV-Demo.tar.gz` from OneDrive.

Install WSL2 if necessary using Windows PowerShell as administrator:

```powershell
wsl --install --no-distribution
```

Save the archive in `C:\UAV-Demo`, then run:

```powershell
cd C:\UAV-Demo
tar -xzf UAV-Demo.tar.gz

New-Item -ItemType Directory -Force C:\UAV-Demo\Environment

wsl --import UAV-Demo C:\UAV-Demo\Environment C:\UAV-Demo\UAV-Demo.tar --version 2

wsl -d UAV-Demo -u matthewdu
```

Continue to Section 2.1 using the manual simulator commands, skipping the Docker-specific graphical display initialization.

WSLg provides the graphical interface.

For analysis, follow Section 4 using the individual Python commands.

### Manual Linux Installation

The original environment uses Ubuntu 26.04 LTS and Python 3.14.4.

Install the basic dependencies:

```bash
sudo apt update
sudo apt install -y git python3-pip python3-venv python3-dev
```

Install ArduPilot:

```bash
cd ~
git clone --recurse-submodules https://github.com/ArduPilot/ardupilot.git
cd ~/ardupilot

git checkout dc78bc54b855af03597d03e0a6c9ec13b05f41a2
git submodule update --init --recursive

Tools/environment_install/install-prereqs-ubuntu.sh -y
. ~/.profile
```

Clone the project and install its dependencies:

```bash
cd ~
git clone https://github.com/matthewdsha/6301-project.git uav-project

python3 -m venv ~/venv-ardupilot
source ~/venv-ardupilot/bin/activate

cd ~/uav-project
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

Install MAVProxy and its graphical dependencies using the official ArduPilot documentation if necessary.

Build ArduPilot SITL:

```bash
cd ~/ardupilot
./waf configure --board sitl
./waf copter
```

Continue to Sections 2 and 4.

Replace `/home/matthewdu/` in the mission commands with the appropriate home directory.

## 9. External Tools and Dependencies

| Tool | Version |
|---|---|
| Ubuntu | 26.04 LTS |
| Python | 3.14.4 |
| ArduPilot | `dc78bc54b855af03597d03e0a6c9ec13b05f41a2` |
| MAVProxy | 1.8.75 |
| pymavlink | 2.4.50 |
| NumPy | 2.5.4 |
| pandas | 3.0.6 |
| matplotlib | 3.11.2 |

External resources:

- [ArduPilot](https://github.com/ArduPilot/ardupilot)
- [ArduPilot SITL Documentation](https://ardupilot.org/dev/docs/setting-up-sitl-on-linux.html)
- [MAVProxy](https://github.com/ArduPilot/MAVProxy)
- [pymavlink](https://github.com/ArduPilot/pymavlink)
- [Docker](https://docs.docker.com/)
- [noVNC](https://github.com/novnc/noVNC)

The onboard EKF protections and GPSGlitchAuto regression test are existing ArduPilot components.

The detector evaluation, data processing, trajectory analysis, and visualization scripts were developed for this project.

All experimental data was generated using SITL. No external dataset or physical UAV hardware was required.

## 10. Verification and Limitations

- Docker was tested using Docker Desktop on Windows with the Linux AMD64 engine.
- SITL startup, graphical access, autonomous square mission execution, and all 14 main analysis commands were verified.
- The main analysis reproduced the original experimental results.
- Apple Silicon execution was not verified due to Docker storage-related errors. The exact cause was not confirmed.
- Native Linux execution was not independently tested on a separate host.
- The normal regression mission and live GPS fault regression test were conducted in the original environment but were not separately retested inside the final Docker image.
- Optional analysis scripts, new-data collection, and manual installation were not independently retested during packaging.
- Offline detector alarms do not modify onboard flight behavior.

## 11. Troubleshooting

**Docker is not running:** Start Docker Desktop or Docker Engine and run `docker info`.

**Graphical interface is unavailable:** Verify the container port mapping and inspect `cat /tmp/display.log`.

**UAV will not arm:** Wait for GPS and EKF initialization and review the MAVProxy messages.

**Missing Python dependencies:** Activate `~/venv-ardupilot/bin/activate` using `source`.

**Analysis cannot locate files:** Ensure the current directory is `~/uav-project`.

**Docker storage or image layer errors:** Check available disk space, restart Docker, and reload the image if necessary.
