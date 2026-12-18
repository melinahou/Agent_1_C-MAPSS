# Agent 1 — NASA C-MAPSS FD001 (Revision 8 / v3.1)

## 1. Overview

Agent 1 predicts Remaining Useful Life (RUL),
estimates prediction uncertainty using normalized
split conformal prediction, and generates
rule-based escalation signals.

The final point prediction is produced by a
trained XGBoost model.

Uncertainty combines a smooth difficulty function
with disagreement among five cross-validation models.

### Python Compatibility

| Python Version | Regression Tests |
|---|---|
| Python 3.11 | 9/9 PASSED |
| Python 3.12 | 9/9 PASSED |

Both versions were verified in clean virtual environments.

Version 3.1 is a packaging-only update.
All six models produced identical predictions across
3,545 calibration windows.
No retraining or new official test evaluation was performed.

## 2. Package Contents

| File | Description |
|---|---|
| `model.json` | Final trained XGBoost model. |
| `scaler.json` | Final fitted preprocessing scaler. |
| `model_metadata.json` | Model and preprocessing metadata. |
| `difficulty.json` | Smooth difficulty function parameters. |
| `conformal.json` | Conformal calibration parameters and qhat. |
| `agent1_config.json` | Escalation thresholds and configuration. |
| `integrity_hashes.json` | SHA-256 integrity verification manifest. |
| `fold_models/` | Five CV models, each with its own scaler. |
| `predict.py` | Standalone prediction and escalation script. |
| `reference_cases.json` | Reference predictions for regression testing. |
| `test_agent.py` | Automated regression tests. |
| `requirements.txt` | Python dependency versions. |
| `README.md` | Package documentation. |

## 3. Installation

The package was developed in Google Colab.
Clean Python 3.11/3.12 compatibility tests are pending.
v3.1 changes packaging only: native XGBoost JSON and plain JSON scalers; the runtime does not use pickle, joblib, dill or scikit-learn.

Install the dependencies:

    python -m pip install -r requirements.txt

## 4. Model Development

- Dataset: NASA C-MAPSS FD001
- Selected model: XGBoost / tuned 4
- Hyperparameters: {'max_depth': 4, 'n_estimators': 300}
- RUL cap: 125 cycles
- Input window: 30 cycles
- Development engines: 80
- Calibration engines: 20
- Cross-validation: 5-fold GroupKFold
- Calibration: one endpoint per engine, seed 42
- Nominal conformal coverage: 90%

The five fold-models are used only to estimate
prediction disagreement. The final XGBoost
model produces the point RUL prediction.

## 5. Input Requirements

- One engine identifier (`Unit`).
- Positive, consecutive operating cycles (`Cycle`).
- At least 30 observations.
- Raw, unscaled sensor measurements.
- Finite numeric values.

Required features:

Sensor_2, Sensor_3, Sensor_4, Sensor_7, Sensor_8, Sensor_9, Sensor_11, Sensor_12, Sensor_13, Sensor_14, Sensor_15, Sensor_17, Sensor_20, Sensor_21

## 6. Uncertainty Quantification

The uncertainty scale is computed as:

    sigma(x) = smooth_sigma(RUL_prediction)
               + fold_model_disagreement(x)

The smooth component is obtained by linear
interpolation between difficulty-bin centres
estimated from development out-of-fold predictions.

Model disagreement is the sample standard
deviation of predictions from the five fold-models.

The conformal interval is:

    lower = max(0, RUL - qhat * sigma(x))
    upper = min(125, RUL + qhat * sigma(x))

The nominal coverage is 90%.

## 7. Escalation Rules

Agent 1 generates an escalation signal when:

1. The lower RUL prediction bound is at most
   50 cycles.

2. Model disagreement exceeds the calibrated
   threshold of 5.375924 cycles.

Possible escalation reasons:

- `lower_bound_below_warning_horizon`
- `high_uncertainty`

The disagreement threshold is determined
from the 90th percentile of disagreement
across calibration inputs, without labels.

No maintenance cost optimization is performed.

## 8. Prediction Output

| Field | Description |
|---|---|
| `agent` | Agent identifier |
| `unit` | Engine identifier |
| `cycle` | Last observed operating cycle |
| `rul` | Predicted capped RUL |
| `lower` | Lower conformal bound |
| `upper` | Upper conformal bound |
| `coverage` | Nominal coverage |
| `escalate` | Boolean escalation decision |
| `reason` | List of escalation reasons |

## 9. Execution

Run the agent:

    python predict.py engine.csv

Python integration:

    import pandas as pd
    from predict import predict

    result = predict(pd.read_csv("engine.csv"))
    print(result)

## 10. Automated Testing

Run:

    python test_agent.py

The tests verify reference prediction
consistency, interval validity, escalation
behavior, and invalid input handling.

## 11. Limitations

This package is a research prototype for FD001.

Conformal coverage relies on exchangeability
between calibration and future prediction endpoints.

Coverage is marginal, not guaranteed for every
individual engine or RUL range.

The calibration set contains only 20 engines.

The official FD001 test set was examined during
earlier thesis revisions. Revision 7 changes
were designed using development and calibration
data, not by optimizing against official test
performance.

The v3 official test evaluation was completed previously. No new official test evaluation was performed for this packaging-only migration.

Real-world industrial deployment has not
been validated.

Only load serialized model artifacts
from trusted sources.

Agent 1 does not perform maintenance scheduling
or economic optimization.

