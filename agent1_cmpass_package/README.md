
# Agent 1 - NASA C-MAPSS FD001

## 1. Overview

Agent 1 predicts Remaining Useful Life (RUL),
provides normalized conformal prediction intervals
and generates escalation signals.

Cost optimization is reserved for Agent 3.

## 2. Package Contents

- model.joblib
- scaler.joblib
- model_metadata.json
- conformal.json
- agent1_config.json
- integrity_hashes.json
- predict.py
- reference_cases.json
- test_agent.py
- requirements.txt
- README.md

## 3. Installation

    python -m pip install -r requirements.txt

## 4. Model Development

- Dataset: NASA C-MAPSS FD001
- Selected model: XGBoost / tuned 4
- Hyperparameters: {'max_depth': 4, 'n_estimators': 300}
- RUL cap: 125 cycles
- Window size: 30 cycles
- Development engines: 80
- Calibration engines: 20
- Cross-validation: 5-fold GroupKFold
- Calibration: one random endpoint per engine
- Nominal coverage: 90%

RUL targets and predictions are capped at 125 cycles.
Prediction intervals are restricted to [0, 125].

## 5. Input Requirements

- One engine identifier (Unit).
- Consecutive positive integer cycles (Cycle).
- At least 30 observations.
- Finite, unscaled sensor measurements.

Required features:

Sensor_2, Sensor_3, Sensor_4, Sensor_7, Sensor_8, Sensor_9, Sensor_11, Sensor_12, Sensor_13, Sensor_14, Sensor_15, Sensor_17, Sensor_20, Sensor_21

Constant and low-information features were excluded.

## 6. Prediction Output

| Field | Description |
|---|---|
| agent | Agent identifier |
| unit | Engine identifier |
| cycle | Last observed cycle |
| rul | Predicted capped RUL |
| lower | Lower prediction interval bound |
| upper | Upper prediction interval bound |
| coverage | Nominal conformal coverage |
| escalate | Escalation flag |
| reason | List of escalation reasons |

Escalation is triggered when:

- Lower RUL bound <= 50 cycles.
- Prediction interval width > 60 cycles.

These thresholds are fixed and not cost-optimized.

## 7. Execution

    python predict.py engine.csv

Python integration:

    import pandas as pd
    from predict import predict

    result = predict(pd.read_csv("engine.csv"))
    print(result)

## 8. Automated Testing

    python test_agent.py

## 9. Limitations

This package is a research prototype for FD001.

Generalization to real industrial equipment and
other operating conditions has not been established.

Conformal coverage requires exchangeability between
calibration and future prediction endpoints.

Coverage is marginal, not guaranteed for each
individual engine or RUL band.

The official test set was previously evaluated in
Revision 5. Revision 6 introduced methodological
corrections and was evaluated after freezing the
model, calibration and escalation rules.

No further tuning was performed using Revision 6
official test results.

Only load trusted serialized artifacts.

Agent 1 does not perform maintenance scheduling
or economic optimization.
