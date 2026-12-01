# Research Findings

## Finding 1: Detector Sensitivity and False Alarms

Reducing detector sensitivity generally decreases the percentage of normal-flight samples that trigger alarms.

## Finding 2: Threshold Transferability

Thresholds calibrated using one flight do not necessarily produce the same false alarm rates across different missions.

## Finding 3: Detector Comparison

The velocity innovation detector produces the lowest normal-flight alarm percentage across all three tested sensitivity levels. The combined detector produces the highest alarm percentage during the GPS regression experiments.

## Finding 4: Onboard Protection

All three GPS regression trials exhibited position measurement rejection indicators and three EKF lane switches. All three reached return-to-launch and disarmed without triggering an EKF emergency failsafe.

## Finding 5: Physical Safety

Average physical path deviation increased from 1.57 cm during normal flights to 6.96 cm during GPS regression flights.

Maximum observed deviation increased from 8.95 cm to 35.09 cm.

These findings demonstrate that successful mission completion does not necessarily mean that physical navigation remains unaffected.

## Limitations

- Experiments evaluate GPS fault resilience rather than comprehensive GPS spoofing scenarios.
- Exact sensor-level fault onset was not independently verified.
- Detection delay was not established.
- Individual onboard protection mechanisms were not evaluated in isolation.
- Emergency failsafe effectiveness remains untested.
- The experimental sample size is limited.
- Normal and regression flight mode sequences differ.
- The normal reference trajectory was constructed from the same normal flights used for comparison.
