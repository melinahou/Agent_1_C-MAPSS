# Agent 1 — Remaining Useful Life Prediction (NASA C-MAPSS)

### AI Agents for Predictive Maintenance and Cost Optimization

---

## 1. Project Overview

This repository presents an AI-based predictive maintenance
framework for Remaining Useful Life (RUL) estimation using
the NASA C-MAPSS turbofan engine degradation dataset.

The project is developed as part of a Diploma Thesis in
Mechanical Engineering at the University of Patras.

Unlike the previous AI4I implementation, which addresses
binary failure prediction, the C-MAPSS implementation
formulates predictive maintenance as a regression problem,
estimating the remaining operational lifetime of an engine
in operating cycles.

The framework integrates Machine Learning, Deep Learning,
conformal uncertainty quantification, and cost-sensitive
maintenance decision-making.

**Related repository:**
[Agent 1 — AI4I Predictive Maintenance](https://github.com/melinahou/Agent_1)

---

## 2. Dataset

The project uses the NASA C-MAPSS (Commercial Modular
Aero-Propulsion System Simulation) turbofan engine
degradation dataset.

| Dataset | Training Engines | Test Engines | Operating Conditions | Fault Modes |
|---|---:|---:|---:|---:|
| FD001 | 100 | 100 | 1 | 1 |
| FD002 | 260 | 259 | 6 | 1 |
| FD003 | 100 | 100 | 1 | 2 |
| FD004 | 249 | 248 | 6 | 2 |

Each observation includes:

- Engine identification number.
- Operating cycle.
- 3 operational settings.
- 21 sensor measurements.

The current experimental implementation focuses exclusively
on FD001. The remaining subsets are reserved for future
experimental extensions.

---

## 3. Methodology

### 3.1 Data Splitting

Data splitting is performed at the engine level to prevent
information leakage between observations originating from
the same engine.

| Subset | Engines | Purpose |
|---|---:|---|
| Training | 60 | Model training |
| Validation | 20 | Hyperparameter optimization and model selection |
| Calibration | 20 | Conformal uncertainty estimation |
| Official Test | 100 | Final evaluation |

The official test dataset is reserved for final evaluation
after model selection and configuration freezing.

### 3.2 Data Preprocessing

- Remaining Useful Life target construction.
- Training-only exploratory data analysis.
- Removal of constant features.
- Feature standardization using training statistics.
- Sliding-window sequence generation.
- Preservation of temporal order within each engine.

### 3.3 Experimental Configuration

| Parameter | Value |
|---|---:|
| Random seed | 42 |
| Original candidate features | 24 |
| Retained features | 17 |
| Window size | 30 cycles |
| Window stride | 1 |
| Training sequences | 10,530 |
| Validation sequences | 3,656 |
| Calibration sequences | 3,545 |
| Validation endpoints | 20 |

The RUL target is expressed in operating cycles without
artificial upper-bound clipping.

---

## 4. Predictive Models & Model Selection

### 4.1 Machine Learning Models

- Dummy Regressor
- Ridge Regression
- Random Forest Regressor
- XGBoost Regressor

### 4.2 Deep Learning Models

| Architecture | Initial Trainable Parameters |
|---|---:|
| Long Short-Term Memory (LSTM) | 33,953 |
| One-Dimensional CNN (1D-CNN) | 10,049 |

Both architectures use multivariate time-series inputs
with a shape of (30, 17).

The initial training configuration includes the Adam
optimizer, Mean Squared Error loss, dropout regularization,
and early stopping.

### 4.3 Model Selection

Hyperparameter optimization and model selection are
restricted to development data.

The primary model selection criterion is validation
endpoint RMSE.

Predictive performance is evaluated using:

- Mean Absolute Error (MAE).
- Root Mean Squared Error (RMSE).
- Coefficient of Determination (R²).
- Asymmetric NASA scoring function.

Negative RUL predictions are clipped to zero to maintain
physical consistency.

---

## 5. Uncertainty Quantification & Cost Optimization

### 5.1 Conformal Prediction

The framework incorporates conformal prediction intervals
to quantify uncertainty in RUL predictions.

The calibration methodology considers the dependence
between observations originating from the same engine.

Uncertainty evaluation includes:

- Nominal coverage level: 90%.
- Prediction Interval Coverage Probability (PICP).
- Mean Prediction Interval Width (MPIW).

Formal coverage guarantees depend on the exchangeability
assumptions of the conformal prediction procedure.

### 5.2 Cost-Sensitive Maintenance Decision

The maintenance decision framework incorporates the
lower bound of the predicted RUL interval to support
conservative maintenance scheduling.

The objective is to balance the consequences of premature
maintenance against the risk and cost of unexpected failure.

The economic parameters represent illustrative assumptions
rather than validated industrial maintenance costs.

---

## 6. Experimental Results

Final experimental evaluation is currently in progress.

The final results will include:

- Comparative regression performance.
- Hyperparameter optimization results.
- Selected predictive model.
- Official test dataset performance.
- Conformal prediction coverage and interval width.
- Cost-sensitive maintenance performance.
- Statistical uncertainty estimates.

Scientific visualizations are designed to be exported
in PDF, SVG, and high-resolution PNG formats.

---

## 7. Repository Structure & Usage

### 7.1 Repository Structure

    Agent_1_C-MAPSS/
    |
    |-- Agent_1_C_MAPSS.ipynb
    |-- README.md
    |
    |-- Data/
        |-- Data_001/
        |-- Data_002/
        |-- Data_003/
        |-- Data_004/


### 7.2 Execution

1. Open `Agent_1_C_MAPSS.ipynb` in Google Colab.
2. Upload the following FD001 dataset files to `/content`:

   - `train_FD001.txt`
   - `test_FD001.txt`
   - `RUL_FD001.txt`

3. Execute the notebook sequentially.

The notebook includes procedures for scientific figure
generation, standalone deployment, package export,
and automated regression testing.

---

## 8. Scientific Limitations & Future Work

### 8.1 Scientific Limitations

- Experimental evaluation is currently restricted to FD001.
- The number of independent validation and calibration
  engines is limited.
- Overlapping time-series windows introduce statistical
  dependence between observations.
- Conformal coverage depends on exchangeability assumptions.
- Validation endpoints may differ in distribution from
  official test endpoints.
- Maintenance cost parameters are based on illustrative
  assumptions.
- Real-world industrial deployment has not been validated.

### 8.2 Future Work

- Extension to FD002, FD003, and FD004.

- Development of Agent 2 for fault diagnosis and
  identification of failure mechanisms.

- Development of Agent 3 for cost-sensitive maintenance
  decision-making and optimization.

- Establishment of communication and coordination
  mechanisms between the individual AI agents.

- Integration of all agents into a unified software
  application for intelligent predictive maintenance
  and cost optimization.

- End-to-end evaluation of the integrated multi-agent
  system.

---




