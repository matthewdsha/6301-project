
# UAV GPS Spoofing Analysis

## Overview

This project evaluates the tradeoff between false alarms and physical UAV deviation before GPS spoofing detection. Experiments are conducted using ArduPilot SITL without physical UAV hardware.

## Project Structure

- `missions/` - UAV waypoint missions
- `scripts/` - Data processing and analysis scripts
- `data/` - Baseline and experimental flight data
- `results/` - Generated graphs and evaluation results

## Installation and Setup

These instructions are intended for Windows users running Ubuntu through WSL2.

### 1. Install WSL2

Run in Windows PowerShell as administrator:

```powershell
wsl --install -d Ubuntu-24.04
```

Install VS Code and the WSL extension. All remaining commands should be executed in Ubuntu.

### 2. Install Dependencies

```bash
sudo apt update
sudo apt install -y git python3-pip software-properties-common

sudo add-apt-repository ppa:deadsnakes/ppa -y
sudo apt update
sudo apt install -y python3.14 python3.14-venv python3.14-dev
```

### 3. Install ArduPilot SITL

```bash
cd ~
git clone --recurse-submodules https://github.com/ArduPilot/ardupilot.git
cd ~/ardupilot

git checkout dc78bc54b855af03597d03e0a6c9ec13b05f41a2
git submodule update --init --recursive

Tools/environment_install/install-prereqs-ubuntu.sh -y
. ~/.profile
```

Official documentation:
https://ardupilot.org/dev/docs/setting-up-sitl-on-linux.html

### 4. Clone the Project

```bash
cd ~
git clone YOUR_REPOSITORY_URL uav-project
cd ~/uav-project
```

### 5. Set Up the Python Environment

The project was developed using Python 3.14.4.

```bash
python3.14 -m venv ~/venv-ardupilot
source ~/venv-ardupilot/bin/activate

cd ~/uav-project
python -m pip install --upgrade pip
python -m pip install -r requirements.txt

code .
```

## Running the Simulation

### 1. Start SITL (Terminal 1)

```bash
source ~/venv-ardupilot/bin/activate
cd ~/ardupilot/ArduCopter

../Tools/autotest/sim_vehicle.py -v ArduCopter --console --map
```

Wait for the simulator, console, and map to load.

### 2. Load the Mission

Run inside MAVProxy:

```text
wp load /home/YOUR_USERNAME/uav-project/missions/baseline_square.waypoints
```

Replace `YOUR_USERNAME` with your Ubuntu username.

### 3. Start the Flight

Run inside MAVProxy:

```text
mode guided
arm throttle
takeoff 10
```

Wait until the UAV reaches 10 meters, then run:

```text
wp set 1
mode auto
```

Wait for the UAV to complete the mission, land, and disarm. Stop SITL using `Ctrl+C` after the flight.

## Collecting Flight Data

### 1. Prepare Terminal 2

```bash
source ~/venv-ardupilot/bin/activate
cd ~/uav-project

mkdir -p data/experiments/{normal,slow,medium,fast}
mkdir -p results/comparison
```

### 2. Save the Flight Log

List the available flight logs:

```bash
ls -lt ~/ardupilot/ArduCopter/logs/*.BIN
```

Save the latest log after confirming it belongs to the intended flight:

```bash
LOG=$(ls -t ~/ardupilot/ArduCopter/logs/*.BIN | head -n 1)
cp "$LOG" data/experiments/normal/trial_02.BIN
```

Use a unique trial number for each flight to avoid overwriting existing data.

### 3. Extract Flight Data

```bash
TRIAL=data/experiments/normal/trial_02

for TYPE in GPS SIM XKF3 XKF4 MODE EV MSG ARM; do
    mavlogdump.py --format csv --types "$TYPE" \
        "${TRIAL}.BIN" > "${TRIAL}_${TYPE}.csv"
done
```

## Running the Analysis

Existing CSV data is included in the repository. ArduPilot is not required to analyze the existing data.

```bash
source ~/venv-ardupilot/bin/activate
cd ~/uav-project
```

### Baseline Visualization

```bash
python scripts/plot_baseline.py
```

### EKF Baseline Analysis

```bash
python scripts/analyze_ekf_baseline.py
```

### Threshold Calibration

```bash
python scripts/calibrate_thresholds.py
```

Use the existing calibrated thresholds for independent experimental trials.

### Normal-Flight Evaluation

```bash
python scripts/evaluate_normal.py
```

Generated results are stored in `results/`.

## Evaluation Metrics

- False alarm sample percentage
- False alarm events
- Detection delay
- Physical UAV deviation before detection

## Current Progress

- [x] Simulation environment setup
- [x] Autonomous waypoint mission
- [x] Baseline flight analysis
- [x] EKF baseline analysis
- [x] Detection threshold calibration
- [x] Preliminary normal-flight evaluation
- [ ] Additional normal-flight trials
- [ ] GPS disturbance implementation and experiments
- [ ] Built-in EKF defense evaluation
- [ ] Detection delay and physical deviation analysis
- [ ] Final defense comparison

## GitHub Collaboration

Pull the latest changes before starting work:

```bash
git switch main
git pull origin main
git switch -c your-branch-name
```

Commit and push changes:

```bash
git add .
git commit -m "Describe changes"
git push -u origin your-branch-name
```

Create a pull request to merge changes into `main`.

Raw `.BIN` logs and virtual environments are excluded from the repository. Retain raw logs locally and commit extracted CSV data and relevant results.

## Experimental Workflow

The simulator setup, normal-flight baseline, detector thresholds, reference trajectory, and reusable evaluation scripts have been completed.

### Processing Experimental Data

1. Store the recorded simulation logs in the corresponding condition folder under `data/experiments/`.
2. Record trial information using `trial_metadata_template.csv`.
3. Export the recorded logs using `scripts/export_logs.py`.
4. Evaluate physical trajectory deviations using `scripts/evaluate_trajectory.py`.
5. Evaluate built-in EKF warnings and failsafe events using `scripts/evaluate_failsafe.py`.
6. Review the generated results in `results/comparison/`.

### Remaining Research Tasks

- Collect experimental flight data.
- Evaluate detection delays using recorded disturbance timestamps.
- Compare physical deviations against the normal reference trajectory.
- Evaluate additional built-in EKF sensitivity settings.
- Compare experimental results with the existing normal-flight false alarm results.

### Experimental Considerations

- Keep the existing baseline reference and calibrated thresholds unchanged.
- Distinguish offline detector alarms from actual onboard failsafe activations.
- Record unsuccessful flights and trials without detection.
- Conduct all experiments within the software-only simulation environment.

The existing analysis pipeline has been validated using three normal flights. Experimental validation remains outstanding.

### Event Timing Evaluation

Use `scripts/evaluate_detection.py` to calculate elapsed time between independently recorded events.

```bash
python scripts/evaluate_detection.py --input path/to/events.csv
```

The script generates `results/comparison/event_timing_summary.csv`. Events that do not occur within the observation window are recorded with an undefined elapsed time.

The timing calculations have been validated using synthetic data. Experimental validation and event labeling are still required.