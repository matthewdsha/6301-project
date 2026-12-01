# UAV GPS Fault Detection and Physical Safety Evaluation

## 1. Research overview

### Research question

**How do EKF-based GPS fault detection and protection mechanisms perform in terms of false alarms, detection sensitivity, and physical UAV safety?**

### Motivation and objective

Autonomous UAVs rely on GPS and other sensors to estimate their location and follow waypoints. Unreliable GPS measurements can affect navigation even when the UAV appears to complete its mission successfully. This project evaluates detector alarm behavior, existing onboard protection responses, and actual simulated movement together.

The original midpoint proposal focused on gradual GPS spoofing and the tradeoff between false positives and physical deviation before detection. The final evaluation narrows that objective to GPS fault regression conditions and measurable alarm and physical safety outcomes. Exact spoofing detection latency was not established, and this narrower scope was not explicitly approved by the professor.

### Contribution

The contribution is a repeatable simulation-based evaluation, not a new onboard defense algorithm. We compare three innovation-based offline detectors at three sensitivity levels, examine existing EKF protection behavior, and measure physical deviation using simulator ground truth. We also examine whether thresholds calibrated on one mission transfer to another normal mission.

## 2. Implementation and experimental process

### Step 1 — Set up the simulation

We installed ArduPilot Software-in-the-Loop (SITL) in Ubuntu 24.04 through WSL2 and used VS Code for development. MAVProxy provided mission control and a map for monitoring the simulated UAV. Python, pandas, NumPy, pymavlink and Matplotlib were used to extract logs, calculate metrics and generate graphs. No physical UAV hardware was required.

### Step 2 — Establish normal flight behavior

We created an autonomous square waypoint mission approximately 40 × 40 meters at 10 meters altitude. An initial normal recording was used for detector calibration. Three additional normal square flights were collected for evaluation. Their simulator ground-truth positions were aligned and averaged to create a reference trajectory.

![Normal square reference trajectory](comparison/reference_trajectory.png)

The reference shows the expected path during normal flight. The three repeated flights provide a measure of normal variation.

### Step 3 — Extract flight data

ArduPilot recorded binary flight logs (`.BIN`). We exported the relevant messages into CSV files using Python scripts.

| Log | Purpose |
|---|---|
| GPS | Reported GPS position and movement |
| SIM | Actual simulated position (ground truth) |
| XKF3 | EKF position and velocity innovations |
| XKF4 | EKF measurement consistency and health indicators |
| MODE | Flight mode changes |
| MSG | System messages and warnings |
| ERR | Error and failsafe records |
| PARM | Recorded parameter values |

GPS reports what the navigation sensor measures; SIM records where the UAV actually is in the simulation. This distinction is essential when GPS information is unreliable.

### Step 4 — Implement offline detectors

The Extended Kalman Filter (EKF) combines sensor measurements and a prediction of the UAV state. An innovation is the difference between a measurement and its predicted value. Large innovations can indicate inconsistent measurements, although normal movement can also produce threshold exceedances.

We implemented three offline detector scores using horizontal innovations from EKF core 0:

| Detector | Score |
|---|---|
| Position | Magnitude of north/east position innovations, in meters |
| Velocity | Magnitude of north/east velocity innovations, in meters per second |
| Combined | Magnitude of the two scores after normalization by their respective calibration 95th percentiles |

For each score, we used the 90th, 95th and 99th percentiles of the initial normal calibration recording as high, medium and low sensitivity thresholds. An alarm sample occurs when the score is strictly above its threshold. This creates nine detector configurations.

These are offline analysis detectors, not modifications to ArduPilot's flight controller. Changing their thresholds does not change the recorded UAV trajectory.

### Step 5 — Evaluate normal-flight false alarms

We applied the calibrated thresholds to three independent normal square flights during their autonomous navigation intervals. We counted alarm samples and separate alarm episodes (consecutive above-threshold samples form one episode). Thresholds were kept fixed for subsequent comparisons.

### Step 6 — Collect GPS regression and matching normal recordings

We used ArduPilot's existing `GPSGlitchAuto` regression test to obtain three GPS fault recordings. All three tests passed. Because the regression mission differs from the original square mission, we collected three additional normal flights following the regression mission's outbound path at approximately 20 meters altitude.

| Dataset | Trials | Purpose |
|---|---:|---|
| Normal square mission | 3 | Independent normal detector evaluation |
| Matching normal regression mission | 3 | Comparison baseline and physical reference |
| GPS regression mission | 3 | GPS fault alarm, protection and trajectory evaluation |
| Total evaluation recordings | 9 | Excludes the initial calibration recording |

![Matching normal regression reference trajectory](comparison/regression_reference_trajectory.png)

The matching normal flights provide a spatial reference for the regression recordings. The regression flights also experienced different flight-mode behavior, so this is not a perfectly controlled comparison of GPS faults alone.

### Step 7 — Evaluate onboard protection

We examined the existing ArduPilot mechanisms rather than implementing new flight-control defenses:

- **Measurement rejection:** EKF innovation test ratios above one indicate measurements outside the acceptance gate. We examined position and velocity ratios in XKF4.
- **EKF lane switching:** ArduPilot can switch between EKF instances when another instance is considered healthier. We examined recorded system messages.
- **Emergency EKF failsafe:** A protective response when navigation estimates become sufficiently unreliable. We monitored error and failsafe records; the failsafe did not activate in the regression trials.

### Step 8 — Measure physical movement

We converted SIM latitude and longitude to local horizontal coordinates and calculated the shortest distance from each actual position to the corresponding normal reference path (a piecewise-linear trajectory). We measured mean and maximum path deviation over the outbound navigation interval and recorded whether the UAV reached return-to-launch (RTL). We also evaluated physical deviation at selected recorded protection events in the first regression trial.

Spatial path deviation was used for regression comparisons rather than time-aligned position error because flight durations and mode behavior differed.

## 3. Evaluation metrics

| Metric | Meaning |
|---|---|
| False alarm sample percentage | Percentage of normal-flight samples exceeding a detector threshold |
| False alarm events | Number of separate above-threshold episodes during normal flight |
| Regression alarm sample percentage | Percentage of samples exceeding a threshold across the regression observation interval |
| Mean path deviation | Average horizontal distance from the normal reference path |
| Maximum path deviation | Largest observed horizontal distance from that path |
| Onboard protection observations | Logged rejection indicators, lane switches, warnings and failsafe events |
| Mission outcome | Whether RTL and, where recorded, disarm occurred |

Regression alarm percentage is not a true-positive rate: the entire observation interval is not independently labeled as faulty. Normal false alarm sample percentage is not the probability that a whole flight produces a false alarm.

## 4. Research findings

### Finding 1 — Lower sensitivity reduces normal-flight alarm samples

![Normal false alarm percentages](comparison/normal_false_alarm_pct.png)

| Detector | High | Medium | Low |
|---|---:|---:|---:|
| Position | 20.33% | 14.43% | 7.93% |
| Velocity | 18.90% | 8.54% | 7.72% |
| Combined | 28.46% | 17.48% | 9.96% |

Each configuration was evaluated on 984 normal square-flight samples across three trials. The mean percentage of alarm samples decreased as sensitivity decreased for every detector. Velocity also produced the fewest separate alarm episodes at each sensitivity in these flights. Alarm episode counts need not decrease monotonically because threshold changes can split episodes.

**Interpretation:** A detector that is too sensitive can generate frequent alarms during normal operation. Threshold selection matters, although these results alone do not establish an optimal threshold.

Supporting files: [normal summary](comparison/normal_summary.csv), [false alarm events graph](comparison/normal_false_alarm_events.png).

### Finding 2 — Thresholds do not transfer perfectly across missions

![Cross-mission false alarm comparison](comparison/cross_mission_false_alarms.png)

| Detector (low sensitivity) | Normal square | Matching normal regression mission |
|---|---:|---:|
| Position | 7.93% | 19.81% |
| Velocity | 7.72% | 8.45% |
| Combined | 9.96% | 16.91% |

The same thresholds produced different alarm percentages in two normal mission datasets. Position and combined scores showed particularly large increases at low sensitivity, while velocity was more stable at that setting.

**Interpretation:** Calibration on one normal mission does not guarantee the same false alarm behavior on another. Mission geometry, flight dynamics and other configuration differences may contribute; we did not isolate their individual effects.

### Finding 3 — Detectors exhibit different alarm behavior

![Velocity regression comparison](comparison/velocity_regression_comparison.png)

![Combined regression comparison](comparison/combined_regression_comparison.png)

| Detector | Sensitivity | Matching normal alarm samples | Regression alarm samples |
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

Values are mean trial-level alarm sample percentages, rounded to two decimal places. The matching normal dataset contains 828 samples per configuration; the regression dataset contains 1,332.

Velocity had the lowest normal alarm percentage at each sensitivity. Combined had the highest regression alarm percentage at each sensitivity, but also more normal alarms than velocity. Position at medium sensitivity actually produced a slightly lower alarm percentage in regression than in matching normal flights.

**Interpretation:** More alarm activity is not automatically better detection. The results show different alarm profiles, not a definitive ranking of detection accuracy or performance at equal false alarm rates.

Supporting files: [position comparison](comparison/position_regression_comparison.png), [matching normal summary](comparison/regression_normal_detector_summary.csv), [regression summary](comparison/regression_detector_summary.csv).

### Finding 4 — Onboard protection behavior was consistent across regression trials

![EKF innovation response, Trial 1](comparison/regression_ekf_response.png)

This graph is a single-trial case study of EKF innovation behavior. Innovations represent measurement-prediction discrepancies, not actual physical displacement.

| Observation | Result |
|---|---:|
| Position rejection indicated | 3/3 trials |
| Velocity rejection indicated | 0/3 trials |
| EKF lane switching | 3/3 trials |
| GPS warning and glitch-cleared notification | 3/3 trials |
| Emergency EKF failsafe | 0/3 trials |
| RTL and disarm | 3/3 trials |

For both logged EKF cores, position test ratios exceeded one in approximately 8.1% of regression samples per trial, compared with zero samples in matching normal flights. Velocity ratios did not exceed one. These are logged rejection-indicating samples, not counts of individual rejected GPS measurements.

**Interpretation:** Existing onboard protection behavior was repeatable under the tested conditions. The UAVs reached RTL and disarmed without activating the emergency EKF failsafe. We cannot attribute mission completion to any single mechanism because the defenses were not isolated.

Supporting files: [onboard summary](comparison/regression_onboard_summary.csv), [EKF health summary](comparison/ekf_health_summary.csv).

### Finding 5 — Mission completion can coexist with increased physical deviation

![Physical safety comparison](comparison/physical_safety_comparison.png)

| Metric | Matching normal | Regression | Ratio |
|---|---:|---:|---:|
| Mean path deviation | 1.57 cm | 6.96 cm | 4.42× |
| Maximum observed path deviation | 8.95 cm | 35.09 cm | 3.92× |

Mean deviation is the mean of the three trial means; maximum observed deviation is the largest sample deviation across the three trials in each condition.

![Physical deviation by trial](comparison/physical_safety_trials.png)

| Trial | Normal mean | Regression mean |
|---|---:|---:|
| 1 | 2.14 cm | 6.91 cm |
| 2 | 1.21 cm | 6.97 cm |
| 3 | 1.37 cm | 7.01 cm |

All three regression recordings showed greater mean deviation than the matching normal recordings. Nevertheless, all reached RTL and disarmed.

**Interpretation:** Mission completion alone does not capture navigation quality. The absolute deviations were small in these simulations; the results do not demonstrate catastrophic flight behavior or establish an unsafe distance threshold.

Supporting files: [physical safety summary](comparison/physical_safety_summary.csv), [normal trajectories](comparison/regression_normal_trajectory_summary.csv), [regression trajectories](comparison/regression_trajectory_summary.csv).

### Finding 6 — Physical deviation can be measured at recorded protection events

![Physical deviation at protection events, Trial 1](comparison/physical_deviation_at_events.png)

In the first regression trial, physical path deviation was approximately 10.41 cm at the recorded GPS warning and 0.50 cm at the glitch-cleared notification. This connects logged software behavior with physical movement in a single case study.

**Interpretation:** Event-associated physical measurements provide additional context beyond alarm counts. They do not establish exact detection delay or demonstrate that a particular defense caused a reduction in deviation.

Supporting file: [Trial 1 protection event results](comparison/regression_protection_events.csv).

## 5. Overall conclusion

The experiments show that detector sensitivity influences normal alarm activity, fixed thresholds can behave differently across missions, and different innovation scores exhibit different alarm profiles. Existing onboard EKF protection mechanisms showed repeatable responses in the regression trials. Although all regression flights reached RTL and disarmed, physical path deviation was greater than in the matching normal flights.

The central contribution is evaluating detector behavior, onboard protection observations and physical navigation quality together. This provides a more complete description of the tested UAV behavior than alarm counts or mission completion alone. It is an empirical contribution; novelty relative to all prior research has not been established.

## 6. Limitations and scope boundaries

- The GPS regression test is a controlled GPS fault test, not a comprehensive evaluation of deliberate spoofing scenarios.
- Exact fault onset, verified detection latency and physical deviation before detection were not established.
- Offline detectors did not control the UAV; their sensitivity cannot be claimed to cause changes in physical deviation.
- Onboard defenses operated together, and emergency failsafe effectiveness was not tested because it did not activate.
- Matching normal and regression missions differed in flight-mode behavior and may differ in other settings. The observed deviation differences cannot be attributed solely to a single factor.
- Only three trials per evaluation condition were collected. Results are descriptive, not evidence of statistical significance or real-world generalizability.
- Normal reference trajectories were derived from the same normal evaluation flights, which can make normal deviations appear smaller than against an independent reference.
- Physical deviation is horizontal and relative to a spatial path, not a complete assessment of altitude, timing or collision risk.
- All experiments were simulated. The final research question is narrower than the original proposal and was not explicitly approved by the professor.

## 7. Presentation priorities

Use the existing project graphs rather than generating new ones. The following order is recommended for the main slides.

| Priority | Visual | Main point |
|---|---|---|
| Essential | Own SITL/MAVProxy screenshot | Demonstrate working implementation |
| Essential | `comparison/reference_trajectory.png` | Explain normal reference flight |
| Essential | `comparison/normal_false_alarm_pct.png` | Sensitivity changes false alarm activity |
| Essential | `comparison/cross_mission_false_alarms.png` | Thresholds do not transfer perfectly |
| Essential | `comparison/velocity_regression_comparison.png` and `comparison/combined_regression_comparison.png` | Different detector alarm profiles |
| Essential | `comparison/regression_ekf_response.png` and onboard summary table | Existing protection observations |
| Essential | `comparison/physical_safety_comparison.png` | Physical deviation despite mission completion |
| Supporting | `comparison/physical_safety_trials.png` | Consistency across repeated trials |
| Supporting | `comparison/physical_deviation_at_events.png` | Single-trial event-associated physical deviation |
| Backup | `comparison/position_regression_comparison.png`, `comparison/normal_false_alarm_events.png`, `comparison/regression_reference_trajectory.png`, `defenses/baseline_ekf.png` | Additional methodology and results for questions |

If time is limited, prioritize the normal false alarm, cross-mission false alarm and physical safety comparison graphs, plus the onboard summary table. Include the matching normal regression reference when explaining the physical comparison.

## 8. Demo and handoff

Demonstrate the existing normal autonomous square mission in SITL, then show the analysis scripts and saved results from the completed recordings. Explain that the regression graphs are previously collected experimental results, not a live demonstration. The README contains environment and execution instructions; exported CSVs allow analysis without rerunning the simulator. Raw BIN logs are excluded from Git, so re-exporting requires the original local recordings.

The experimental work is finalized within the narrowed scope. Remaining delivery tasks are verifying the final GitHub push, preparing the slides, rehearsing the demo and preparing for questions about novelty, scope and limitations.

### Short project explanation

We simulated autonomous UAV flights using ArduPilot SITL and evaluated three innovation-based GPS fault detectors at three sensitivity levels. We compared normal alarm behavior across two missions, examined existing onboard EKF protection responses during GPS regression tests, and measured physical deviation using simulator ground truth. Our results show that fixed detector thresholds do not always generalize across missions and that successful mission completion can coexist with increased physical deviation.
