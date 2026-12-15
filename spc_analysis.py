"""Statistical Process Control (SPC) and Process Capability Analysis.

Simulates a machining process (shaft diameter, mm) measured in small samples, then:
  1. builds X-bar and R control charts from a stable period (Phase 1)
  2. watches new production (Phase 2) and flags out-of-control signals
  3. computes process capability (Cp, Cpk) before and after a process shift
Run:  python spc_analysis.py
"""
import os
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

os.makedirs("outputs", exist_ok=True)
rng = np.random.default_rng(3)

# ---------- 1. Process settings (assumptions for teaching) ----------
NOMINAL, SIGMA = 25.00, 0.04          # target diameter and natural variation (mm)
LSL, USL = 24.85, 25.15               # specification limits (customer requirement)
n = 5                                 # measurements per sample
A2, D3, D4, d2 = 0.577, 0.0, 2.114, 2.326   # standard SPC constants for n = 5

# Phase 1: 25 samples while the process is stable
phase1 = rng.normal(NOMINAL, SIGMA, (25, n))
# Phase 2: 25 new samples; from sample 10 the tool wears and the mean drifts up by 0.06 mm
phase2 = rng.normal(NOMINAL, SIGMA, (25, n))
phase2[9:] += 0.06
data = np.vstack([phase1, phase2])

xbar = data.mean(axis=1)              # sample means
rng_ = data.max(axis=1) - data.min(axis=1)   # sample ranges

# ---------- 2. Control limits from Phase 1 only ----------
xbarbar = xbar[:25].mean()
rbar = rng_[:25].mean()
UCL_x, LCL_x = xbarbar + A2 * rbar, xbarbar - A2 * rbar
UCL_r, LCL_r = D4 * rbar, D3 * rbar
print(f"X-bar chart: CL={xbarbar:.4f}  UCL={UCL_x:.4f}  LCL={LCL_x:.4f}")
print(f"R chart    : CL={rbar:.4f}  UCL={UCL_r:.4f}  LCL={LCL_r:.4f}")

# ---------- 3. Out-of-control rules ----------
signals = []
for i in range(len(xbar)):
    if xbar[i] > UCL_x or xbar[i] < LCL_x:
        signals.append((i + 1, "X-bar beyond control limit"))
    if rng_[i] > UCL_r:
        signals.append((i + 1, "Range beyond control limit"))
side = np.sign(xbar - xbarbar)
for i in range(7, len(xbar)):                       # 8 in a row on the same side
    if abs(side[i - 7:i + 1].sum()) == 8:
        signals.append((i + 1, "8 points in a row on one side of centre line"))
sig_df = pd.DataFrame(signals, columns=["sample", "rule"]).drop_duplicates()
sig_df = sig_df.sort_values("sample").reset_index(drop=True)
sig_df.to_csv("outputs/control_signals.csv", index=False)
first_after_shift = sig_df[sig_df["sample"] > 25]["sample"].min()
print(f"\nProcess shift starts at sample 35. First signal: sample {first_after_shift}")
print(f"False alarms in stable Phase 1: {int((sig_df['sample'] <= 25).sum())}")

# ---------- 4. Capability (Cp, Cpk) ----------
def capability(samples):
    mu = samples.mean()
    sigma_within = (samples.max(axis=1) - samples.min(axis=1)).mean() / d2   # Rbar / d2
    cp = (USL - LSL) / (6 * sigma_within)
    cpk = min(USL - mu, mu - LSL) / (3 * sigma_within)
    return mu, sigma_within, cp, cpk

print("\nProcess capability:")
for name, s in [("Before shift (Phase 1)", phase1), ("After shift (samples 35-50)", data[34:])]:
    mu, sw, cp, cpk = capability(s)
    print(f"  {name:<28} mean={mu:.4f}  sigma={sw:.4f}  Cp={cp:.2f}  Cpk={cpk:.2f}")

# ---------- 5. Plots ----------
x = np.arange(1, len(xbar) + 1)
fig, ax = plt.subplots(2, 1, figsize=(11, 7), sharex=True)
ax[0].plot(x, xbar, "-o", ms=4)
for y, c in [(xbarbar, "green"), (UCL_x, "red"), (LCL_x, "red")]:
    ax[0].axhline(y, color=c, ls="--" if c == "red" else "-")
bad = sig_df["sample"].values
ax[0].scatter(bad, xbar[bad - 1], color="red", zorder=5, label="Signal")
ax[0].axvline(25.5, color="grey", ls=":"); ax[0].axvline(34.5, color="orange", ls=":", label="Tool wear starts")
ax[0].set_title("X-bar chart (limits from Phase 1)"); ax[0].set_ylabel("Mean diameter (mm)"); ax[0].legend()
ax[1].plot(x, rng_, "-o", ms=4, color="purple")
for y, c in [(rbar, "green"), (UCL_r, "red")]:
    ax[1].axhline(y, color=c, ls="--" if c == "red" else "-")
ax[1].set_title("R chart (spread within each sample)"); ax[1].set_ylabel("Range (mm)"); ax[1].set_xlabel("Sample number")
plt.tight_layout(); plt.savefig("outputs/01_control_charts.png", dpi=120); plt.close()

plt.figure(figsize=(8, 4))
plt.hist(data[:25].ravel(), bins=20, alpha=0.6, label="Before shift")
plt.hist(data[34:].ravel(), bins=20, alpha=0.6, label="After shift")
plt.axvline(LSL, color="red", ls="--"); plt.axvline(USL, color="red", ls="--", label="Spec limits")
plt.title("Distribution vs specification limits"); plt.xlabel("Diameter (mm)"); plt.legend()
plt.tight_layout(); plt.savefig("outputs/02_capability_histogram.png", dpi=120); plt.close()
print("\nSaved charts and control_signals.csv to outputs/")
