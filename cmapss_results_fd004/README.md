# C-MAPSS FD004 Results — Revisions 8–10

This folder contains the development, cross-validation,
calibration, frozen model artifacts and final official test
results of Agent 1 on the NASA C-MAPSS FD004 dataset.

## Folder Contents

| Folder | Description |
|---|---|
| `CV_results/` | Nested preprocessing, cross-validation, model selection and calibration results. |
| `fd004_frozen_draft/` | Original Revision 8 frozen LSTM models, preprocessing parameters, conformal configuration and integrity hashes. |
| `figures/` | Development and calibration scientific visualizations. |
| `official_test/` | Revision 10 official test results, bootstrap confidence intervals, escalation analysis and comparative evaluation. |

## Official Test Performance

| Metric | Result |
|---|---:|
| Evaluated Engines | 248 |
| Excluded Engines | 0 |
| RMSE | 15.2210 |
| MAE | 10.9547 |
| R² | 0.8746 |
| NASA Score | 1322.6684 |
| PICP | 95.16% |
| MPIW | 54.4983 cycles |
| Missed Critical Engines | 0/79 |

## Evaluation Status

Official FD004 test evaluation was completed in Revision 10
following supervisor approval and pre-registration of the
evaluation protocol.

All 23 original frozen artifacts were verified before
official test access.

No retraining, recalibration, threshold optimization
or repeated official test inference was performed.
