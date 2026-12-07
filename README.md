# UAV GPS Fault Detection and Physical Safety Evaluation

CS 6301 – Cyber Physical Systems  
The University of Texas at Dallas  
Matthew Du and Elsha Valluru

## Project Resources

- [Code repository](https://github.com/matthewdsha/6301-project)
- [Demo environment (OneDrive)](https://cometmail-my.sharepoint.com/:f:/r/personal/mhd210005_utdallas_edu/_layouts/15/onedrive.aspx?id=%2Fpersonal%2Fmhd210005%5Futdallas%5Fedu%2FDocuments%2FCS%206301%20%2D%20Project&share=cgoJxGFKsGyMSrxPPJdUCYidEgUDC4Dmd2dKGjPvvHqPlpBOxA)
- [Demonstration video](https://youtu.be/qZocRjBrF90)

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

These instructions are intended for Windows users running Ubuntu through WSL2. The preconfigured demo environment is recommended.

### Option A: Preconfigured Demo Environment (Recommended)

The archive contains Ubuntu 26.04 LTS, ArduPilot SITL, MAVProxy, the Python virtual environment, project source code, experimental data, and results. The compressed download is approximately 3.05 GiB; allow at least 20 GB of free disk space for extraction and import. Windows with WSL2 support is required; WSLg is needed for the graphical demonstration.

#### 1. Install WSL2

If WSL is not already installed, run in Windows PowerShell as administrator:

```powershell
wsl --install --no-distribution
```

Restart Windows if required. WSLg is required for the graphical map and console.

#### 2. Download and Extract the Environment

Download `UAV-Demo.tar.gz` from the OneDrive folder linked under Project Resources. Save it in `C:\UAV-Demo` (create the folder if needed).

Run in Windows PowerShell:

```powershell
New-Item -ItemType Directory -Force C:\UAV-Demo | Out-Null
cd C:\UAV-Demo
tar -tzf UAV-Demo.tar.gz
tar -xzf UAV-Demo.tar.gz
```

The archive listing should show `UAV-Demo.tar`. Extraction produces that file. Do not import the outer `.tar.gz` directly.

#### 3. Import the Environment

```powershell
New-Item -ItemType Directory -Force C:\UAV-Demo\Environment | Out-Null
wsl --import UAV-Demo C:\UAV-Demo\Environment C:\UAV-Demo\UAV-Demo.tar --version 2
wsl --list --verbose
```

Use a different distribution name and installation directory if `UAV-Demo` already exists.

#### 4. Launch the Environment

```powershell
wsl -d UAV-Demo -u matthewdu
```

The existing username is retained to preserve absolute paths in the installed environment. No personal password is required to launch it.

Run the remaining Linux commands inside Ubuntu:

```bash
source ~/venv-ardupilot/bin/activate
cd ~/uav-project
python --version
pip check
```

The project and dependencies are already installed; no cloning or rebuilding is required for the main demonstration. If a rebuild is needed, activate the virtual environment, run `cd ~/ardupilot`, `./waf configure --board sitl`, and `./waf copter`. These standalone rebuild commands were not separately tested during packaging. Continue to Running the Simulation for the live demo or Running the Analysis to reproduce the existing results.

### Option B: Manual Installation (Alternative)

The original environment uses Ubuntu 26.04 LTS and Python 3.14.4. The following manual setup is an alternative and has not been independently tested from a fresh installation. Use Option A for the verified environment.

Install WSL2 and Ubuntu 26.04 LTS, then open Ubuntu. Install the basic dependencies:

```bash
sudo apt update
sudo apt install -y git python3-pip python3-venv python3-dev
```

Install ArduPilot at the commit used in the experiments:

```bash
cd ~
git clone --recurse-submodules https://github.com/ArduPilot/ardupilot.git
cd ~/ardupilot
git checkout dc78bc54b855af03597d03e0a6c9ec13b05f41a2
git submodule update --init --recursive
Tools/environment_install/install-prereqs-ubuntu.sh -y
. ~/.profile
```

Official setup documentation: https://ardupilot.org/dev/docs/setting-up-sitl-on-linux.html

Clone the project and install its Python dependencies:

```bash
cd ~
git clone https://github.com/matthewdsha/6301-project.git uav-project
python3 -m venv ~/venv-ardupilot
source ~/venv-ardupilot/bin/activate
cd ~/uav-project
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

Install MAVProxy and its graphical dependencies using the official ArduPilot setup instructions if they are not already available. VS Code and its WSL extension are optional.

## Running the Simulation

### 1. Start SITL

```bash
source ~/venv-ardupilot/bin/activate
cd ~/ardupilot/ArduCopter

../Tools/autotest/sim_vehicle.py -v ArduCopter --console --map
```

Wait for the simulator, console, and map to load and for GPS and EKF initialization to complete before arming.

### 2. Load the Square Mission

Run inside MAVProxy:

```text
wp load /home/YOUR_USERNAME/uav-project/missions/baseline_square.waypoints
```

Replace `YOUR_USERNAME` with your Ubuntu username (`matthewdu` in the provided demo environment).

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

### 4. Run the Normal Regression Mission

Start a separate SITL session and follow the same procedure using `regression_mission.waypoints` instead of `baseline_square.waypoints`. Use the regression mission altitude of 20 meters (`takeoff 20`). The regression mission procedure is based on the original experimental setup and was not separately retested in the exported archive.

### 5. Run the GPS Fault Regression Test

Stop any running SITL sessions before executing the automated test:

```bash
source ~/venv-ardupilot/bin/activate
cd ~/ardupilot
Tools/autotest/autotest.py build.Copter test.Copter.GPSGlitchAuto
```

The built-in ArduPilot test introduces GPS faults during simulated flight. Repeat three times if collecting a new experimental dataset, preserving each recording separately. New flights may produce slightly different results. The original results can be reproduced directly from the supplied CSV data without running new flights.

## Experimental Design

The experimental dataset consists of nine evaluation flight recordings, in addition to the original calibration flight.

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

ArduPilot is not required to analyze the existing CSV data. The main calibration, detector evaluation, reference trajectory, physical safety, EKF health, failsafe and comparison plotting commands were successfully run in the copied demo environment. The exported TAR was also imported separately and checked for calibration and graphical SITL startup. The additional baseline and event analysis commands below are retained from the original project instructions and were not separately retested during packaging.

Activate the Python environment:

```bash
source ~/venv-ardupilot/bin/activate
cd ~/uav-project
```

### Main Results Reproduction (Recommended)

Run the following commands against the supplied CSV data. No new flights or raw log exports are required.

```bash
python scripts/calibrate_thresholds.py
python scripts/evaluate_normal.py
python scripts/evaluate_regression.py --condition regression_normal
python scripts/evaluate_regression.py --condition regression
python scripts/create_reference.py --condition normal
python scripts/create_reference.py --condition regression_normal
python scripts/evaluate_trajectory.py --condition normal
python scripts/evaluate_trajectory.py --condition regression_normal
python scripts/evaluate_trajectory.py --condition regression
python scripts/evaluate_ekf_health.py
python scripts/evaluate_failsafe.py
python scripts/plot_normal_results.py
python scripts/plot_regression_comparison.py
python scripts/plot_physical_safety.py
```

Check `results/comparison/physical_safety_summary.csv` and the detector summary CSVs against the Experimental Results section below. The expected mean deviations are approximately 1.57 cm and 6.96 cm. The manually consolidated onboard summary is supplied separately. The following numbered sections explain the individual analysis stages and additional commands; they are not required after running the main sequence.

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

The failsafe evaluation script evaluates the normal square flights. The consolidated regression protection observations were manually compiled from recorded logs and are not automatically regenerated by these scripts. They are stored in:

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

| Detector | Sensitivity | Normal regression route | GPS Regression |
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

| Metric | Normal regression route | GPS Regression |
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

## External Tools and Dependencies

| Tool | Version or source | Purpose |
|---|---|---|
| Windows / WSL2 | Ubuntu 26.04 LTS | Simulation environment |
| Python | 3.14.4 | Analysis scripts |
| ArduPilot | `dc78bc54b855af03597d03e0a6c9ec13b05f41a2` | SITL, flight software, EKF protection, GPSGlitchAuto test |
| MAVProxy | 1.8.75 | Ground control and mission execution |
| pymavlink | 2.4.50 | Flight log processing |
| NumPy | 2.5.4 | Numerical calculations |
| pandas | 3.0.6 | Data processing |
| matplotlib | 3.11.2 | Visualization |

External source code and documentation:

- [ArduPilot](https://github.com/ArduPilot/ardupilot)
- [ArduPilot SITL setup](https://ardupilot.org/dev/docs/setting-up-sitl-on-linux.html)
- [MAVProxy](https://github.com/ArduPilot/MAVProxy)
- [pymavlink](https://github.com/ArduPilot/pymavlink)
- [WSL](https://learn.microsoft.com/en-us/windows/wsl/)

The project-developed code consists of the data processing, offline detector evaluation, trajectory analysis, and visualization scripts. The onboard EKF protections and GPSGlitchAuto regression test are existing ArduPilot components. All experimental data was generated using SITL; no external dataset or physical UAV hardware was required.

Raw BIN logs and virtual environments are excluded from the GitHub repository. The extracted CSV data is included for reproducing the original results. Preserve the original data and results before processing new recordings.

## Verification Scope

The main analysis sequence was tested in the copied environment and reproduced the original results. A separate import of the exported uncompressed TAR was tested for calibration and graphical SITL startup. The complete download, compressed extraction, and import sequence was not independently verified during packaging. The manual installation alternative was not tested from a fresh OS.

## Troubleshooting

- **Slow initial startup:** ArduPilot may rebuild components before launching the simulator.
- **Missing Python modules:** Activate `~/venv-ardupilot/bin/activate` using `source` and run `pip check`.
- **Systemd user session warning:** A warning about the systemd user session appeared during the test import, but calibration and graphical SITL startup still worked. If startup fails, inspect `journalctl` and restart the distribution from PowerShell using `wsl --terminate UAV-Demo` followed by `wsl -d UAV-Demo`.
- **Map or console unavailable:** Ensure WSLg is available, or omit `--console --map` for a terminal-only simulation.
- **Administrator access:** If needed, launch the imported distribution from PowerShell using `wsl -d UAV-Demo -u root`. Run normal simulation and analysis commands as the non-root user.
- **WSL command not found inside Ubuntu:** Run WSL management commands in Windows PowerShell, or use `wsl.exe` inside Ubuntu.
