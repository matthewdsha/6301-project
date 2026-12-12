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

### Option A: Docker Image (Recommended)

The preconfigured Linux AMD64 image contains Ubuntu 26.04 LTS, ArduPilot SITL, MAVProxy, the Python virtual environment, project source code, extracted experimental data, results, and a browser-based graphical desktop.

No additional installation inside the container is required for the main demonstration.

#### 1. Prepare Docker

Install [Docker Desktop](https://www.docker.com/products/docker-desktop/) on Windows or macOS, or [Docker Engine](https://docs.docker.com/engine/install/) on Linux.

Start Docker and verify that the engine is running:

```bash
docker --version
docker info --format '{{.OSType}}/{{.Architecture}}'
```

Requirements:

- Docker running in Linux container mode.
- Approximately 25–30 GB of available disk space is recommended for the download, image extraction, and runtime storage.
- AMD64 architecture is recommended.
- Apple Silicon and other ARM64 hosts require AMD64 emulation.

On Apple Silicon Macs, enable Rosetta acceleration in Docker Desktop if supported by your configuration.

Full execution on Apple Silicon has not been verified.

#### 2. Download and Load the Image

Download `UAV-Docker-1.1.tar` from the OneDrive folder linked under Project Resources.

The archive is approximately 2.99 GiB.

Do not extract the TAR file.

Open a terminal in the directory containing the downloaded archive and run:

```bash
docker load -i UAV-Docker-1.1.tar
```

Verify that the image was loaded:

```bash
docker images
```

The image should be listed as `uav-demo:1.1`.

#### 3. Launch the Container

Run the following command from the host terminal:

```bash
docker run --rm -it --platform linux/amd64 --name uav-demo --tmpfs /tmp:rw,mode=1777 -p 127.0.0.1:6080:6080 uav-demo:1.1 /bin/bash
```

This command works in Linux terminals, macOS Terminal, and Windows PowerShell.

The temporary filesystem prevents stale graphical display files from interfering with startup.

The browser port is restricted to localhost because the demonstration desktop does not require a password. Do not expose this port publicly.

The default container username is `matthewdu` to preserve the paths used by the installed environment. No personal password is required.

Unless otherwise specified, subsequent Linux commands should be executed inside the container.

#### 4. Quick Demonstration

Two convenience commands are included in the Docker environment.

To start the simulator and graphical desktop:

```bash
start-demo
```

Open the following URL in a browser on the host computer:

http://localhost:6080/vnc.html

Select **Connect**.

The MAVProxy console and map should appear in the browser.

Wait for GPS and EKF initialization to complete, then follow Steps 2 and 3 under Running the Simulation to load and execute the square mission.

The `start-demo` command initializes the simulator but does not automatically execute the waypoint mission.

After the flight completes, stop SITL using `Ctrl+C` in the terminal where it was started.

To reproduce the main experimental results:

```bash
run-analysis
```

This command executes the 14 main calibration, evaluation, and visualization commands using the supplied experimental CSV files.

No additional flight recordings are required.

The individual simulation and analysis commands are provided in the following sections for users who prefer to execute each stage manually.

#### 5. Retrieve Generated Results

Before exiting the container, open a separate terminal on the host computer and run:

```bash
docker cp uav-demo:/home/matthewdu/uav-project/results ./uav-results
```

This copies the generated results and graphs to the host computer.

The results will be available in the `uav-results` directory.

#### 6. Close the Container

Return to the container terminal and run:

```bash
exit
```

Because the container was launched using `--rm`, changes made inside the container are discarded when it exits.

The original Docker image remains available and can be used to launch another container.

Copy any generated results or new recordings to the host before exiting.

### Option B: Preconfigured WSL2 Environment (Windows Alternative)

A preconfigured WSL2 environment is also available in the OneDrive folder.

The archive contains Ubuntu 26.04 LTS, ArduPilot SITL, MAVProxy, the Python virtual environment, project source code, experimental data, and results.

The compressed download is approximately 3.05 GiB. Allow at least 20 GB of free disk space for extraction and import.

#### 1. Install WSL2

If WSL is not already installed, run Windows PowerShell as administrator:

```powershell
wsl --install --no-distribution
```

Restart Windows if required.

WSLg is required for the graphical map and console.

#### 2. Download and Extract the Environment

Download `UAV-Demo.tar.gz` from the OneDrive folder.

Save the archive in `C:\UAV-Demo`.

Run in Windows PowerShell:

```powershell
New-Item -ItemType Directory -Force C:\UAV-Demo | Out-Null
cd C:\UAV-Demo
tar -tzf UAV-Demo.tar.gz
tar -xzf UAV-Demo.tar.gz
```

The archive listing should show `UAV-Demo.tar`.

Extraction produces the TAR file required for importing the WSL environment.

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

Run the remaining commands inside Ubuntu:

```bash
source ~/venv-ardupilot/bin/activate
cd ~/uav-project
python --version
pip check
```

The project and dependencies are already installed.

Continue to Running the Simulation or Running the Analysis.

The Docker-specific convenience commands and browser desktop are not required when using WSL2.

### Option C: Manual Installation (Alternative)

The original environment uses Ubuntu 26.04 LTS and Python 3.14.4.

This manual installation procedure is provided as an alternative and has not been independently tested from a fresh operating system installation.

The preconfigured Docker image is recommended.

#### 1. Install Basic Dependencies

Use Ubuntu 26.04 LTS on Linux or through WSL2 on Windows.

```bash
sudo apt update
sudo apt install -y git python3-pip python3-venv python3-dev
```

#### 2. Install ArduPilot SITL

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

#### 3. Clone the Project

```bash
cd ~
git clone https://github.com/matthewdsha/6301-project.git uav-project
```

#### 4. Set Up the Python Environment

```bash
python3 -m venv ~/venv-ardupilot
source ~/venv-ardupilot/bin/activate

cd ~/uav-project
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

Install MAVProxy and its graphical dependencies using the official ArduPilot setup instructions if they are not already available.

The original experiments used MAVProxy 1.8.75.

#### 5. Build ArduPilot

```bash
cd ~/ardupilot
./waf configure --board sitl
./waf copter
```

These standalone build commands were not separately tested during packaging.

VS Code and its WSL extension are optional.

## Running the Simulation

The following instructions explain how to execute the simulation manually.

If the Docker `start-demo` command is already running, skip Step 1 and continue to Step 2.

### 1. Start SITL

For Docker users, initialize the virtual graphical desktop:

```bash
export DISPLAY=:99
start-display > /tmp/display.log 2>&1 &
sleep 5
```

This step is not required for WSL2 users with WSLg or Linux users with a graphical desktop.

Activate the Python environment and start ArduPilot SITL:

```bash
source ~/venv-ardupilot/bin/activate
cd ~/ardupilot/ArduCopter

../Tools/autotest/sim_vehicle.py -v ArduCopter --console --map
```

For Docker users, open:

http://localhost:6080/vnc.html

Select **Connect** to view the graphical desktop.

Wait for the simulator, MAVProxy console, and map to initialize.

Wait for GPS and EKF initialization to complete before attempting to arm the UAV.

For a terminal-only simulation, omit the graphical options:

```bash
../Tools/autotest/sim_vehicle.py -v ArduCopter
```

### 2. Load the Square Mission

Run inside the MAVProxy console:

```text
wp load /home/matthewdu/uav-project/missions/baseline_square.waypoints
```

For manual installations, replace `matthewdu` with the appropriate Linux username.

The square mission is approximately 40 by 40 meters and uses a flight altitude of 10 meters.

### 3. Start the Flight

Execute the following commands individually inside MAVProxy:

```text
mode guided
```

```text
arm throttle
```

```text
takeoff 10
```

Wait until the UAV reaches approximately 10 meters.

Then execute:

```text
wp set 1
```

```text
mode auto
```

The UAV should autonomously navigate through the mission waypoints.

Observe the UAV's movement using the graphical map or MAVProxy terminal output.

Wait for the UAV to complete the mission, return to launch, land, and disarm.

Stop SITL using `Ctrl+C` after the flight completes.

### 4. Run the Normal Regression Mission

The normal regression mission is used to establish a spatial reference for comparison against the GPS fault regression test.

Start a separate SITL session using the instructions in Step 1.

Load the regression mission:

```text
wp load /home/matthewdu/uav-project/missions/regression_mission.waypoints
```

Execute:

```text
mode guided
arm throttle
takeoff 20
```

Wait until the UAV reaches approximately 20 meters.

Then execute:

```text
wp set 1
mode auto
```

Wait for the mission to complete.

The regression mission procedure is based on the original experimental setup and was not separately retested in the final Docker image.

### 5. Run the GPS Fault Regression Test

The project uses ArduPilot's existing `GPSGlitchAuto` regression test to evaluate GPS fault resilience.

Stop any running SITL sessions before executing the automated regression test.

Run from the Linux shell:

```bash
source ~/venv-ardupilot/bin/activate
cd ~/ardupilot

Tools/autotest/autotest.py build.Copter test.Copter.GPSGlitchAuto
```

The test introduces incorrect GPS position information during simulated flight and evaluates the behavior of the existing ArduPilot flight software.

This is an existing ArduPilot regression test rather than an independently implemented GPS spoofing attack.

The original experiment executed this test three times and collected the resulting flight logs.

The live regression test was not independently rerun inside the final Docker image.

New simulations may produce slightly different results. The original experimental results can be reproduced directly from the supplied CSV files without running new flights.

## Experimental Design

The experimental dataset consists of nine evaluation flight recordings, in addition to the original calibration flight.

| Condition | Trials | Purpose |
|---|---:|---|
| Normal square mission | 3 | Evaluate normal-flight behavior and false alarms |
| Normal regression mission | 3 | Establish a matching spatial reference |
| GPS regression test | 3 | Evaluate GPS fault resilience and onboard protection |

The original square mission is used for baseline analysis and detector evaluation.

ArduPilot's built-in GPSGlitchAuto regression test is used to evaluate existing onboard protection behavior.

Since this test uses a different mission, three normal flights using the regression mission were collected for physical trajectory comparison.

## Detection and Protection Mechanisms

### Offline Detection

Three innovation-based detectors are evaluated:

- Position innovation detector
- Velocity innovation detector
- Combined position and velocity innovation detector

The position detector uses the magnitude of the horizontal position innovations.

The velocity detector uses the magnitude of the horizontal velocity innovations.

The combined detector uses normalized position and velocity innovation magnitudes.

Each detector is evaluated at three sensitivity levels:

| Sensitivity | Calibration Percentile |
|---|---:|
| High | 90th |
| Medium | 95th |
| Low | 99th |

The thresholds are calibrated using the original baseline recording and remain unchanged during subsequent evaluations.

A sample is flagged when its detector score exceeds the corresponding threshold.

Consecutive flagged samples are grouped into alarm events.

Offline detector alarms do not modify UAV flight behavior.

### Onboard Protection

The following existing ArduPilot protection mechanisms are monitored:

- EKF measurement rejection indicators
- EKF lane switching
- EKF emergency failsafe

These mechanisms are evaluated using recorded EKF data, system messages, and error logs.

## Collecting Flight Data

This section is only required when collecting new experimental recordings.

The supplied CSV files are sufficient for reproducing the original analysis.

Preserve the original experimental data and results before processing new recordings.

### 1. Prepare the Analysis Terminal

```bash
source ~/venv-ardupilot/bin/activate
cd ~/uav-project

mkdir -p data/experiments/{normal,regression_normal,regression}
mkdir -p results/comparison
```

For Docker users, a separate shell can be opened from the host terminal while the container is running:

```bash
docker exec -it uav-demo /bin/bash
```

### 2. Save the Flight Log

List the available normal-flight logs:

```bash
ls -lt ~/ardupilot/ArduCopter/logs/*.BIN
```

Identify the correct recording before copying it into the appropriate experimental condition directory.

Use a unique trial number for each recording to avoid overwriting existing data.

Regression test logs should be identified using the automated test output.

### 3. Export Flight Data

The export script extracts GPS, simulator ground truth, EKF innovations, EKF health information, flight modes, system messages, parameters, and error events.

Run the command corresponding to the experimental condition:

```bash
python scripts/export_logs.py --condition normal
```

```bash
python scripts/export_logs.py --condition regression_normal
```

```bash
python scripts/export_logs.py --condition regression
```

Raw BIN files are required when exporting new recordings.

Existing extracted CSV files are included in the repository for analysis.

## Running the Analysis

The original experimental results can be reproduced without starting ArduPilot or conducting additional flights.

All main analysis commands use the supplied experimental CSV files.

### Quick Analysis (Docker)

Inside the Docker container, run:

```bash
run-analysis
```

This command executes the main analysis pipeline and generates the corresponding results and comparison graphs.

For users who prefer to execute each stage individually, follow the manual instructions below.

### Manual Analysis

First, activate the Python environment and navigate to the project directory:

```bash
source ~/venv-ardupilot/bin/activate
cd ~/uav-project
export MPLBACKEND=Agg
```

The `MPLBACKEND` setting allows Matplotlib to generate and save graphs without requiring a graphical desktop.

### 1. Baseline Visualization (Optional)

```bash
python scripts/plot_baseline.py
```

```bash
python scripts/analyze_ekf_baseline.py
```

These scripts visualize the original baseline recording and examine EKF innovation behavior during normal flight.

These additional baseline commands are not required for the main results reproduction and were not separately retested during Docker packaging.

### 2. Threshold Calibration

```bash
python scripts/calibrate_thresholds.py
```

This script calculates the position, velocity, and combined detector thresholds using the original calibration recording.

The original thresholds and normalization values are also included in the repository.

Expected thresholds:

| Detector | High | Medium | Low |
|---|---:|---:|---:|
| Position | 0.028284 | 0.031623 | 0.040000 |
| Velocity | 0.040000 | 0.050000 | 0.053852 |
| Combined | 1.095445 | 1.280625 | 1.503330 |

Position thresholds are measured in meters, velocity thresholds are measured in meters per second, and combined thresholds are dimensionless.

### 3. Normal-Flight Detector Evaluation

```bash
python scripts/evaluate_normal.py
```

This script evaluates all three detectors at all three sensitivity levels using the normal square mission recordings.

It calculates false alarm sample percentages and false alarm event counts.

### 4. GPS Regression Detector Evaluation

Evaluate the normal regression mission recordings:

```bash
python scripts/evaluate_regression.py --condition regression_normal
```

Evaluate the GPS fault regression recordings:

```bash
python scripts/evaluate_regression.py --condition regression
```

These commands evaluate offline detector alarm activity using the existing calibrated thresholds.

Comparing the normal regression mission against the GPS fault regression test helps distinguish normal mission-related alarm activity from alarm activity under GPS faults.

The resulting percentages represent alarm activity, not independently verified detection success rates.

### 5. Reference Trajectory Generation

Generate the normal square mission reference:

```bash
python scripts/create_reference.py --condition normal
```

Generate the normal regression mission reference:

```bash
python scripts/create_reference.py --condition regression_normal
```

Reference trajectories are generated using simulator ground-truth coordinates from normal flights.

The regression reference is used to compare the physical flight paths of the normal regression and GPS fault regression recordings.

### 6. Physical Trajectory Evaluation

Evaluate the normal square mission:

```bash
python scripts/evaluate_trajectory.py --condition normal
```

Evaluate the normal regression mission:

```bash
python scripts/evaluate_trajectory.py --condition regression_normal
```

Evaluate the GPS fault regression test:

```bash
python scripts/evaluate_trajectory.py --condition regression
```

Physical path deviation is measured as the shortest horizontal distance between the recorded UAV position and the corresponding reference trajectory.

Simulator ground-truth coordinates are used instead of reported GPS coordinates to measure actual simulated movement.

### 7. Onboard Protection Evaluation

Evaluate EKF health:

```bash
python scripts/evaluate_ekf_health.py
```

Evaluate failsafe behavior:

```bash
python scripts/evaluate_failsafe.py
```

The EKF health evaluation identifies logged position and velocity innovation test ratios above one.

These samples indicate measurement rejection conditions and should not be interpreted as counts of distinct rejected GPS measurements.

The failsafe evaluation script evaluates the normal square flights.

The consolidated regression protection observations were manually compiled from recorded logs and are not automatically regenerated by these scripts.

They are stored in:

```text
results/comparison/regression_onboard_summary.csv
```

### 8. Generate Comparison Graphs

Generate the normal-flight detector graphs:

```bash
python scripts/plot_normal_results.py
```

Generate the regression detector comparison graphs:

```bash
python scripts/plot_regression_comparison.py
```

Generate the physical safety comparison graphs:

```bash
python scripts/plot_physical_safety.py
```

Generated results are stored in:

```text
results/comparison/
```

An additional regression visualization script is available:

```bash
python scripts/plot_regression.py
```

This additional command is optional and was not separately retested during Docker packaging.

### 9. Event Timing Evaluation (Optional)

```bash
python scripts/evaluate_detection.py --input data/experiments/regression/protection_events.csv
```

This script calculates elapsed time between recorded events and estimates physical path deviation at observed events.

The existing regression event analysis represents Trial 1 and uses the mission navigation start as its timing reference.

It does not establish detection delay from the actual sensor-level fault onset.

### Complete Main Analysis Sequence

The Docker `run-analysis` command executes the following 14 Python commands:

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

These commands were successfully executed inside the Docker environment and reproduced the original numerical results.

The optional baseline and event analysis commands are not part of this main sequence.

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

| Detector | Sensitivity | Normal Regression Route | GPS Regression |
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

The velocity detector produces the lowest normal regression mission alarm percentage across all three sensitivity levels.

The combined detector produces the highest GPS regression alarm percentage across all three sensitivity levels.

These percentages represent alarm activity across the evaluated navigation interval, not detection success rates.

### Physical Safety

| Metric | Normal Regression Route | GPS Regression |
|---|---:|---:|
| Mean path deviation | 1.57 cm | 6.96 cm |
| Maximum observed deviation | 8.95 cm | 35.09 cm |
| Reached RTL | 3/3 | 3/3 |

Average physical path deviation increased approximately 4.42 times during GPS regression testing.

Maximum observed physical deviation increased approximately 3.92 times.

Although physical deviation increased, the absolute deviations remained relatively small, and all three GPS regression trials successfully returned to launch and disarmed.

These results demonstrate reduced navigation accuracy under the evaluated GPS faults rather than establishing that the UAV experienced unsafe flight.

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
| `regression_onboard_summary.csv` | Manually consolidated onboard protection observations |
| `physical_safety_summary.csv` | Physical deviation comparison |
| `physical_safety_trials.png` | Physical deviation across individual trials |
| `physical_safety_comparison.png` | Overall physical safety comparison |
| `cross_mission_false_alarms.png` | False alarm comparison across normal missions |
| `experimental_coverage.csv` | Completed and outstanding evaluation metrics |

All files listed above are located in:

```text
results/comparison/
```

Additional research findings and explanations are available in:

```text
results/research_findings.md
```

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
- Offline detector alarms do not directly influence the UAV's onboard flight behavior.
- Individual onboard protection mechanisms were not evaluated in isolation.
- Emergency failsafe effectiveness remains untested because no emergency failsafe was activated.
- Normal and regression flight mode sequences differ.
- The normal reference trajectory was constructed using the same normal flights used for comparison.
- The experimental sample size is limited.
- Physical deviation at individual onboard events was evaluated using one representative regression trial.

All experiments were conducted in a software-only simulation environment.

## External Tools and Dependencies

| Tool | Version or Source | Purpose |
|---|---|---|
| Ubuntu | 26.04 LTS | Linux simulation environment |
| Docker | Linux AMD64, `uav-demo:1.1` | Packaged demonstration environment |
| Xvfb | Included in Docker image | Virtual graphical display |
| Openbox | Included in Docker image | Graphical window manager |
| x11vnc | Included in Docker image | Virtual desktop access |
| noVNC | Included in Docker image | Browser-based graphical interface |
| websockify | Included in Docker image | Browser connection to VNC |
| Windows / WSL2 | Alternative environment | Original development environment |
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
- [Docker](https://docs.docker.com/)
- [noVNC](https://github.com/novnc/noVNC)
- [WSL](https://learn.microsoft.com/en-us/windows/wsl/)

The project-developed code consists of the data processing, offline detector evaluation, trajectory analysis, and visualization scripts.

The onboard EKF protections and GPSGlitchAuto regression test are existing ArduPilot components.

All experimental data was generated using SITL. No external dataset or physical UAV hardware was required.

Raw BIN logs and virtual environments are excluded from the GitHub repository.

The extracted CSV data is included for reproducing the original results.

## Verification Scope

### Docker Environment

The Docker environment was tested using Docker Desktop on Windows with the Linux AMD64 engine.

The following functionality was verified:

- Container execution
- Python environment availability
- ArduPilot SITL initialization
- Browser-based graphical desktop
- MAVProxy console and map
- Headless autonomous square mission execution
- Mission completion, landing, and disarming
- Threshold calibration
- Normal-flight detector evaluation
- GPS regression detector evaluation using recorded data
- Reference trajectory generation
- Physical trajectory evaluation
- EKF health evaluation
- Failsafe evaluation
- Comparison graph generation
- Reproduction of the original numerical results

A fresh container from the final Docker image was used to check graphical startup.

### Apple Silicon Compatibility

The Docker image targets Linux AMD64.

The uploaded archive was successfully downloaded and loaded on an Apple Silicon MacBook.

However, full container execution could not be verified because Docker reported missing image content and a read-only internal filesystem. Limited local storage was suspected.

Apple Silicon execution requires AMD64 emulation and remains unverified.

Native AMD64 Linux is an intended target but was not independently tested on a separate Linux host.

### WSL2 Environment

The uploaded WSL2 archive was downloaded, extracted, and imported into a separate WSL2 distribution.

The main analysis sequence reproduced the original experimental results.

Graphical SITL startup was also verified in the copied environment.

### Additional Verification Limitations

The live GPS fault regression test was performed in the original experimental environment and was not independently rerun inside the final Docker image.

The manual installation procedure was not independently tested from a fresh operating system installation.

## Troubleshooting

### Docker Daemon Unavailable

Ensure Docker Desktop or Docker Engine is running.

```bash
docker info
```

### Missing Image Layer or Read-Only Docker Filesystem

Check available disk space and Docker storage health.

Restart Docker and test a basic container:

```bash
docker run --rm hello-world
```

If necessary, remove only the UAV image:

```bash
docker image rm uav-demo:1.1
```

Reload the downloaded archive:

```bash
docker load -i UAV-Docker-1.1.tar
```

Avoid factory resets unless you intend to remove other Docker data.

### Architecture Mismatch

The image was created for Linux AMD64.

Keep the following option when launching the container:

```text
--platform linux/amd64
```

ARM64 hosts require working AMD64 emulation.

### Browser Desktop Unavailable

Confirm that the container was launched with the correct port mapping:

```text
-p 127.0.0.1:6080:6080
```

Confirm that the temporary filesystem option was included:

```text
--tmpfs /tmp:rw,mode=1777
```

Inspect the display log inside the container:

```bash
cat /tmp/display.log
```

Ensure the browser is using:

http://localhost:6080/vnc.html

If the graphical interface is unavailable, the simulator can also be executed without the map and graphical console:

```bash
source ~/venv-ardupilot/bin/activate
cd ~/ardupilot/ArduCopter

../Tools/autotest/sim_vehicle.py -v ArduCopter
```

### Port Already in Use

Change the host port to another available port:

```bash
docker run --rm -it --platform linux/amd64 --name uav-demo --tmpfs /tmp:rw,mode=1777 -p 127.0.0.1:6081:6080 uav-demo:1.1 /bin/bash
```

Then open:

http://localhost:6081/vnc.html

### Slow Startup

ArduPilot may rebuild components before launching the simulator.

AMD64 emulation on ARM64 hosts may also increase startup time.

Allow GPS and EKF initialization to complete before arming the UAV.

### Missing Python Modules

Ensure the Python virtual environment is activated:

```bash
source ~/venv-ardupilot/bin/activate
```

Check the installed Python version and dependencies:

```bash
python --version
pip check
```

### WSL2 Systemd User Session Warning

A systemd user session warning appeared during testing but did not prevent calibration or graphical startup.

If necessary, restart the distribution from Windows PowerShell:

```powershell
wsl --terminate UAV-Demo
wsl -d UAV-Demo -u matthewdu
```

### WSL2 Graphical Interface Unavailable

Ensure WSLg is available or execute SITL without the graphical console and map.

## Authors

Matthew Du and Elsha Valluru

The University of Texas at Dallas

CS 6301 – Cyber Physical Systems

Fall 2026
