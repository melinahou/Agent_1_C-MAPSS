# C-MAPSS Experimental Results — Agent 1 v3

This directory contains the experimental results and
scientific artifacts of Agent 1 for the NASA C-MAPSS
FD001 dataset.

## Directory Contents

| Directory / File | Description |
|---|---|
| `cross_validation/` | Model comparison and hyperparameter optimization results. |
| `official_test/` | Final predictions, evaluation metrics and statistical analysis. |
| `frozen_artifacts/` | Frozen models, scalers and uncertainty configurations. |
| `figures/` | Scientific visualizations in PNG, PDF and SVG formats. |
| `final_metrics.json` | Summary of final evaluation metrics. |

## Final v3 Results

| Metric | Value |
|---|---:|
| Selected Model | XGBoost |
| MAE | 9.5950 cycles |
| RMSE | 13.0484 cycles |
| R² | 0.8940 |
| NASA Score | 292.6103 |
| Nominal Coverage | 90% |
| Empirical Coverage | 96% |
| Mean Prediction Interval Width | 43.1448 cycles |
| Escalation Rate | 49% |
| Missed Critical Engines | 0/30 |

## Purpose

These artifacts support scientific reporting,
experimental analysis and reproducibility.

For methodology and implementation details, refer to
the [main repository README](../README.md).

For standalone prediction, refer to
the [Agent 1 deployment package](../agent1_cmapss_package/).
