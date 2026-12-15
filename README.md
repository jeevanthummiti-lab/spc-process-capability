# Statistical Process Control and Process Capability Analysis (Python)
![Control charts](01_control_charts.png)
![Capability histogram](02_capability_histogram.png)

Simulates a machining process (shaft diameter, target 25.00 mm, spec limits 24.85 to 25.15 mm), builds
X-bar and R control charts from a stable period, detects a process shift (tool wear), and compares
process capability (Cp, Cpk) before and after the shift.

> **Data note:** all measurements are simulated with NumPy. No real plant data is used.

## Run
```
pip install numpy pandas matplotlib
python spc_analysis.py
```

## Results (from my run)
- Control limits from 25 stable samples: X-bar 24.9385 to 25.0596 mm, R chart upper limit 0.2219 mm
- Mean shift of +0.06 mm starting at sample 35 was flagged at sample 35; no false alarms in the stable period
- Cpk fell from 1.10 to 0.74 after the shift, while Cp stayed above 1.1 (spread was unchanged; the process went off-centre)

## Outputs
`01_control_charts.png`, `02_capability_histogram.png`, `control_signals.csv`

## Tools
Python, NumPy, pandas, matplotlib
