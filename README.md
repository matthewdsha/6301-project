# UAV GPS Spoofing Analysis

## Overview

This project evaluates EKF-based GPS fault detection and protection mechanisms in unmanned aerial vehicles (UAVs). Experiments are conducted using ArduPilot SITL without physical UAV hardware.

The project compares detector sensitivity, false alarms, onboard protection responses, and physical UAV deviation under normal flight conditions and GPS regression testing.

## Research Objective

Evaluate how existing GPS fault detection and protection mechanisms balance detection sensitivity, false alarms, and physical UAV safety.

## Project Structure

- `missions/` - UAV waypoint missions
- `scripts/` - Data processing, evaluation, and visualization scripts
- `data/baseline/` - Original baseline flight data
- `data/defenses/` - EKF data, calibrated thresholds, and normalization values
- `data/experiments/normal/` - Normal square mission recordings
- `data/experiments/regression_normal/` - Normal regression mission recordings
- `data/experiments/regression/` - GPS regression test recordings
- `results/defenses/` - EKF baseline analysis
- `results/comparison/` - Experimental results and comparison graphs
- `results/research_findings.md` - Research findings and limitations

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

Replace `YOUR_REPOSITORY_URL` with the project repository URL.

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

### 1. Start SITL

```bash
source ~/venv-ardupilot/bin/activate
cd ~/ardupilot/ArduCopter

../Tools/autotest/sim_vehicle.py -v ArduCopter --console --map
```

Wait for the simulator, console, and map to load.

### 2. Load the Square Mission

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

## Experimental Design

The experimental dataset consists of nine independent flight recordings.

| Condition | Trials | Purpose |
|---|---:|---|
| Normal square mission | 3 | Evaluate normal-flight behavior and false alarms |
| Normal regression mission | 3 | Establish a matching spatial reference |
| GPS regression test | 3 | Evaluate GPS fault resilience and onboard protection |

The original square mission is used for baseline analysis and detector evaluation.

ArduPilot's built-in GPSGlitchAuto regression test is used to evaluate existing onboard protection behavior. Since this test uses a different mission, three normal flights using the regression mission were collected for physical trajectory comparison.

## Detection and Protection Mechanisms

### Offline Detection

Three innovation-based detectors are evaluated:

- Position innovation detector
- Velocity innovation detector
- Combined position and velocity innovation detector

Each detector is evaluated at three sensitivity levels:

- High sensitivity
- Medium sensitivity
- Low sensitivity

The thresholds are calibrated using the original baseline recording and remain unchanged during subsequent evaluations.

Offline detector alarms do not modify UAV flight behavior.

### Onboard Protection

The following existing ArduPilot protection mechanisms are monitored:

- EKF measurement rejection indicators
- EKF lane switching
- EKF emergency failsafe

These mechanisms are evaluated using recorded EKF data, system messages, and error logs.

## Collecting Flight Data

### 1. Prepare the Analysis Terminal

```bash
source ~/venv-ardupilot/bin/activate
cd ~/uav-project

mkdir -p data/experiments/{normal,regression_normal,regression}
mkdir -p results/comparison
```

### 2. Save the Flight Log

List the available normal-flight logs:

```bash
ls -lt ~/ardupilot/ArduCopter/logs/*.BIN
```

Identify the correct recording before copying it into the appropriate experimental condition folder.

Use a unique trial number for each recording to avoid overwriting existing data.

### 3. Export Flight Data

The export script extracts GPS, simulator ground truth, EKF innovations, EKF health information, flight modes, system messages, parameters, and error events.

```bash
python scripts/export_logs.py --condition normal
python scripts/export_logs.py --condition regression_normal
python scripts/export_logs.py --condition regression
```

Raw BIN files are required when exporting new recordings. Existing extracted CSV files are included in the repository for analysis.

## Running the Analysis

ArduPilot is not required to analyze the existing CSV data.

Activate the Python environment:

```bash
source ~/venv-ardupilot/bin/activate
cd ~/uav-project
```

### 1. Baseline Visualization

```bash
python scripts/plot_baseline.py
python scripts/analyze_ekf_baseline.py
```

### 2. Threshold Calibration

The calibrated thresholds and normalization values are included in the repository.

To reproduce the original calibration:

```bash
python scripts/calibrate_thresholds.py
```

### 3. Normal-Flight Detector Evaluation

```bash
python scripts/evaluate_normal.py
python scripts/plot_normal_results.py
```

### 4. Reference Trajectory Generation

```bash
python scripts/create_reference.py --condition normal
python scripts/create_reference.py --condition regression_normal
```

Reference trajectories are generated using simulator ground-truth coordinates from normal flights.

### 5. Physical Trajectory Evaluation

```bash
python scripts/evaluate_trajectory.py --condition normal
python scripts/evaluate_trajectory.py --condition regression_normal
python scripts/evaluate_trajectory.py --condition regression
```

Physical path deviation is measured as the shortest horizontal distance between the recorded UAV position and the reference trajectory.

### 6. GPS Regression Detector Evaluation

```bash
python scripts/evaluate_regression.py --condition regression_normal
python scripts/evaluate_regression.py --condition regression
```

These scripts compare offline detector alarm activity using the existing calibrated thresholds.

### 7. Onboard Protection Evaluation

```bash
python scripts/evaluate_failsafe.py
python scripts/evaluate_ekf_health.py
```

The EKF health evaluation identifies logged position and velocity innovation test ratios above one.

These samples indicate measurement rejection conditions and should not be interpreted as counts of distinct rejected GPS measurements.

The consolidated regression protection observations are stored in:

```text
results/comparison/regression_onboard_summary.csv
```

### 8. Event Timing Evaluation

```bash
python scripts/evaluate_detection.py --input data/experiments/regression/protection_events.csv
```

This script calculates elapsed time between recorded events and estimates physical path deviation at observed events.

The existing regression event analysis represents Trial 1 and uses the mission navigation start as its timing reference. It does not establish detection delay from the actual sensor-level fault onset.

### 9. Generate Comparison Graphs

```bash
python scripts/plot_regression.py
python scripts/plot_regression_comparison.py
python scripts/plot_physical_safety.py
```

Generated results are stored in `results/comparison/`.

## Evaluation Metrics

- Normal-flight false alarm sample percentage
- Number of false alarm events
- Regression detector alarm sample percentage
- Number of regression alarm events
- Mean physical path deviation
- Maximum observed physical path deviation
- Physical deviation at selected onboard events
- EKF measurement rejection indicators
- EKF lane switching
- EKF emergency failsafe activation
- Return-to-launch and disarming

## Experimental Results

### Detector Comparison

The following table compares the average percentage of samples triggering offline detector alarms.

| Detector | Sensitivity | Normal | GPS Regression |
|---|---|---:|---:|
| Position | High | 35.99% | 38.43% |
| Position | Medium | 32.61% | 31.68% |
| Position | Low | 19.81% | 25.53% |
| Velocity | High | 18.24% | 38.74% |
| Velocity | Medium | 12.08% | 20.57% |
| Velocity | Low | 8.45% | 18.62% |
| Combined | High | 39.37% | 52.40% |
| Combined | Medium | 28.74% | 39.64% |
| Combined | Low | 16.91% | 33.93% |

The velocity detector produces the lowest normal-flight alarm percentage across all three sensitivity levels.

The combined detector produces the highest regression alarm percentage across all three sensitivity levels.

These percentages represent alarm activity across the evaluated navigation interval, not detection success rates.

### Physical Safety

| Metric | Normal | GPS Regression |
|---|---:|---:|
| Mean path deviation | 1.57 cm | 6.96 cm |
| Maximum observed deviation | 8.95 cm | 35.09 cm |
| Reached RTL | 3/3 | 3/3 |

Average physical path deviation increased approximately 4.42 times during GPS regression testing.

Maximum observed physical deviation increased approximately 3.92 times.

### Onboard Protection

All three GPS regression trials exhibited:

- Three EKF lane switches per trial
- Position measurement rejection indicators
- A GPS-related warning
- A recorded glitch-cleared message
- Successful return-to-launch and disarming
- No EKF emergency failsafe activation

Approximately 8.11% of logged position innovation test ratio samples exceeded one in each EKF core during regression testing.

No velocity innovation test ratio samples exceeded one.

## Key Result Files

| File | Description |
|---|---|
| `normal_summary.csv` | Normal square mission false alarm results |
| `regression_normal_detector_summary.csv` | Normal regression mission detector results |
| `regression_detector_summary.csv` | GPS regression detector results |
| `ekf_health_summary.csv` | EKF measurement rejection indicators |
| `regression_onboard_summary.csv` | Onboard protection observations across three trials |
| `physical_safety_summary.csv` | Physical deviation comparison |
| `physical_safety_trials.png` | Physical deviation across individual trials |
| `physical_safety_comparison.png` | Overall physical safety comparison |
| `cross_mission_false_alarms.png` | False alarm comparison across normal missions |
| `experimental_coverage.csv` | Completed and outstanding evaluation metrics |

All files listed above are located in `results/comparison/`.

## Research Findings

- Lower detector sensitivity reduces normal-flight alarm activity.
- Fixed detector thresholds produce different false alarm rates across different normal missions.
- Different innovation-based detectors exhibit different alarm behavior during GPS regression testing.
- Existing onboard protection responses were consistent across the three regression trials.
- Successful mission completion does not necessarily mean that physical navigation remains unaffected.

## Limitations

- GPS regression testing evaluates GPS fault resilience rather than comprehensive GPS spoofing scenarios.
- Exact sensor-level fault onset was not independently verified.
- Spoofing-specific detection success and detection delay were not established.
- Individual onboard protection mechanisms were not evaluated in isolation.
- Emergency failsafe effectiveness remains untested because no emergency failsafe was activated.
- Normal and regression flight mode sequences differ.
- The normal reference trajectory was constructed using the same normal flights used for comparison.
- The experimental sample size is limited.
- Physical deviation at individual onboard events was evaluated using one representative regression trial.

All experiments were conducted in a software-only simulation environment.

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

Raw BIN logs and virtual environments are excluded from the repository. Retain raw logs locally and commit extracted CSV data, analysis scripts, and relevant results.