# R9.1 — FD004 Calibration Case Analysis

Read-only diagnostic of calibration units 17, 105 and 185, using the approved FD004 training file, existing development OOF predictions and calibration endpoints, and the frozen final regime normalizer. No model fitting, recalibration, method selection, artifact modification or official test access was performed.

## Findings

- All 1,990 OOF endpoints (199 development engines) were checked: 947 had predicted RUL ≥115 cycles; none had actual RUL ≤50. The minimum actual RUL among those 947 endpoints was 76 cycles.
- Unit 185: actual RUL 44, predicted RUL 119.76, interval [86.37, 125]. Model disagreement 6.85 is below the frozen escalation limit 8.91, so neither escalation condition fired.
- Units 17 and 105 also showed overestimation near the cap (actual/predicted RUL: 85/122.97 and 84/121.18). Their normalized S4 and S11 levels are relatively low compared with the development windows at their corresponding actual RUL.
- All six regimes occur in the final 30-cycle window of each case. Unit 185 exhibits a synchronized change at cycles 196–197, while both cycles remain in regime 0 (operating settings approximately 35, 0.84, 100). S4 and S11 decrease and S15 increases relative to the preceding window portion.
- For each case, the difference between the last ten and first ten normalized observations of its 30-cycle input was compared with one full window per development engine ending at the same actual RUL (199 reference engines). Unit 185's change is outside the observed development min–max range for all 17 selected sensors. Units 17 and 105 have respectively zero and one sensor outside these ranges. These are exploratory descriptive comparisons, not formal significance tests or conditional coverage guarantees. The dataset contains no per-engine fault-mode label, so no alternative fault mode or causal mechanism can be established.

**Conclusion:** Unit 185 represents an atypical multivariate sensor trajectory in the observed development comparison. The shift may help explain the overestimation but does not establish a causal mechanism. No calibration-driven method change is proposed or implemented. The findings are submitted for supervisor review before any modification or official test evaluation.

## Files

| File | Contents |
|---|---|
| `analyze_fd004_r91.py` | Reproducible, read-only analysis script. |
| `r91_oof_summary.csv` | Complete OOF high-prediction check. |
| `r91_case_summary.csv` | Calibration predictions, uncertainty and escalation for the three units. |
| `r91_regime_counts.csv` | Six-regime counts in each observed history and final input window, with matched development means. |
| `r91_sensor_change_summary.csv` | All 17 selected sensors compared with matched development windows. |
| `r91_unit185_transition.csv` | Raw and normalized measurements at cycles 196 and 197. |
| `r91_case_analysis.png/.pdf/.svg` | Figure: last 30 observed cycles, regime counts and normalized S4, S11 and S15. The dashed line marks cycle 197. S4 and S11 are the two highest-ranked sensors in the frozen development ranking; S15 was retained under F3. |
| `r91_integrity_check.json` | Training-file identity, original CSV identity and all 23 frozen artifact SHA-256 verifications. |

## Reproduce

From the repository root, with the original `train_FD004.txt` (exact bytes) available, run:

```bash
python r9_1_calibration_diagnostics/analyze_fd004_r91.py --train train_FD004.txt --results cmapss_results_fd004 --output r91_reproduced
```

The `--results` argument also accepts the original Revision 8 result archive (ZIP). The output directory must be new. Dependencies: Python 3.11+, NumPy, pandas, Matplotlib. The script checks the exact source identities and never writes to the original results or frozen artifacts.

The official FD004 test remains closed.
