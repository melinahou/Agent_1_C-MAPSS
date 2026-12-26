# C-MAPSS FD004 — Official Test Results

## Revision 10

Final official test evaluation of Agent 1 on 248 FD004
engines using the original Revision 8 frozen artifacts.

## Contents

- `test_protocol.json`: Pre-registered evaluation protocol.
- `pretest_integrity.json`: Verification of all 23 frozen artifacts.
- `model_preflight.json`: Frozen-model inference verification.
- `test_access_started.json`: Official test access record.
- `test_inference_evidence.json`: Evaluation evidence and data hashes.
- `predictions_before_labels.csv`: Predictions saved before label access.
- `test_predictions.csv`: Engine-level prediction and uncertainty results.
- `test_metrics.csv`: Overall regression and uncertainty metrics.
- `test_coverage_by_band.csv`: RUL-band coverage and interval widths.
- `test_escalation*.csv`: Escalation analysis and trigger counts.
- `test_short_history*.csv`: Separate short-history evaluation.
- `test_missed_critical_engines.csv`: Missed critical engines.
- `test_false_alarm_engines.csv`: False alarms.
- `bootstrap_results.csv`: 2,000 engine-level bootstrap repetitions.
- `bootstrap_confidence_intervals.csv`: 95% confidence intervals.
- `fd001_fd004_comparison.csv`: CV, calibration and test comparison.
- `comparison_notes.json`: Comparison methodology and source identities.
- `figures/`: Scientific visualizations in PNG, PDF and SVG formats.
- `integrity_hashes.json`: SHA-256 integrity manifest.

## Evaluation Policy

One final endpoint per engine, including all 11 short
histories. No engines were excluded.

The original trained models, calibration parameters and
escalation thresholds remain unchanged.

No retraining, recalibration, threshold optimization
or repeated official test inference was performed.
