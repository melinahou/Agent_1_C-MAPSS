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

## 4. Implementation Workflow

The following table summarizes the methodological workflow of Agent 1 and maps each implementation stage to the corresponding part of the notebook.

| Notebook Section | Methodological Description |
|---|---|
| Part 0 | Global configuration, experimental settings and reproducibility. |
| Part 1 | Loading and validation of the NASA C-MAPSS development dataset. |
| Part 2 | Engine-level splitting into training, validation and calibration subsets to prevent data leakage. |
| Part 3 | RUL target construction and exploratory data analysis. |
| Part 4 | Feature selection, standardization and sliding-window sequence generation. |
| Part 5 | Training and evaluation of baseline machine learning regression models. |
| Part 6 | Development and evaluation of LSTM and 1D-CNN architectures. |
| Part 7 | Hyperparameter optimization using development data. |
| Part 8 | Final model selection based on validation endpoint RMSE. |
| Part 9 | Engine-level conformal prediction for RUL uncertainty quantification. |
| Part 10 | Cost-sensitive maintenance policy optimization and configuration freezing. |
| Part 11 | Official test evaluation, maintenance policy comparison and bootstrap confidence intervals. |
| Part 12 | Generation of publication-oriented scientific visualizations. |
| Part 13 | Construction of the standalone Agent 1 deployment package. |
| Part 14 | Automated regression testing and deployment verification. |
| Part 15 | Export of experimental results and deployment artifacts. |
| Part 16 | Documentation of scientific limitations and methodological assumptions. |

---

## 5. Predictive Models & Model Selection

### 5.1 Machine Learning Models

- Dummy Regressor
- Ridge Regression
- Random Forest Regressor
- XGBoost Regressor

### 5.2 Deep Learning Models

| Architecture | Initial Trainable Parameters |
|---|---:|
| Long Short-Term Memory (LSTM) | 33,953 |
| One-Dimensional CNN (1D-CNN) | 10,049 |

Both architectures use multivariate time-series inputs
with a shape of (30, 17).

The initial training configuration includes the Adam
optimizer, Mean Squared Error loss, dropout regularization,
and early stopping.

### 5.3 Model Selection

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

## 6. Uncertainty Quantification & Cost Optimization

### 6.1 Conformal Prediction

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

### 6.2 Cost-Sensitive Maintenance Decision

The maintenance decision framework incorporates the
lower bound of the predicted RUL interval to support
conservative maintenance scheduling.

The objective is to balance the consequences of premature
maintenance against the risk and cost of unexpected failure.

The economic parameters represent illustrative assumptions
rather than validated industrial maintenance costs.

---

## 7. Experimental Results

### 7.1 Final Model Selection

The initial Long Short-Term Memory (LSTM) architecture was selected as the final predictive model based on validation endpoint RMSE.

The selected model was frozen before evaluation on the official FD001 test dataset.

### 7.2 Official Test Performance

The final model was evaluated on 100 independent test engines using the last eligible sliding window of each engine.

| Evaluation Metric | Result |
|---|---:|
| Selected Model | LSTM |
| Mean Absolute Error (MAE) | 18.5241 cycles |
| Root Mean Squared Error (RMSE) | 26.2132 cycles |
| Coefficient of Determination (R²) | 0.6021 |
| NASA Score | 11798.4767 |
| Evaluated Engines | 100 |
| Excluded Engines | 0 |

### 7.3 Conformal Uncertainty Quantification

| Uncertainty Metric | Result |
|---|---:|
| Nominal Coverage | 90% |
| Empirical Test Coverage (PICP) | 100% |
| Mean Prediction Interval Width (MPIW) | 197.6224 cycles |
| Conformal Quantile | 120.0651 cycles |
| Calibration Engines | 20 |

The conformal prediction framework achieved empirical coverage of 100% on the official FD001 test dataset.

However, the relatively wide prediction intervals indicate a conservative uncertainty estimation approach.

### 7.4 Cost-Sensitive Maintenance Performance

Three maintenance policies were evaluated on the official test dataset.

| Maintenance Policy | Mean Cost | Simulated Failure Rate |
|---|---:|---:|
| Lower-bound Policy | 2.2602 | 0% |
| Point Prediction Policy | 7.1958 | 68% |
| Earliest Feasible Maintenance | 2.4104 | 0% |

The selected lower-bound maintenance policy achieved the lowest mean cost among the evaluated policies while maintaining a simulated failure rate of 0%.

These results are conditional on the FD001 dataset and the illustrative maintenance cost assumptions.

### 7.5 Statistical Evaluation

Engine-level bootstrap resampling with 2,000 iterations was performed to estimate 95% confidence intervals for the final evaluation metrics.

Scientific visualizations are exported in PDF, SVG and high-resolution PNG formats.

---

## 8. Exported Packages & Artifacts

The framework generates two ZIP archives designed for standalone deployment, scientific evaluation and experimental reproducibility.

### 8.1 Agent 1 Deployment Package

**File:** `agent1_cmapss_package.zip`

This package contains the components required to execute Agent 1 independently, without retraining the predictive model or running the original notebook.

#### Package Contents

| File | Description |
|---|---|
| `model.keras` | Trained and frozen LSTM predictive model. |
| `scaler.joblib` | Fitted feature standardization scaler. |
| `policy.json` | Frozen model configuration, conformal prediction parameters, maintenance policy and artifact integrity hashes. |
| `predict.py` | Standalone prediction and maintenance recommendation script. |
| `test_agent.py` | Automated regression testing script. |
| `reference_cases.json` | Reference input data and expected prediction outputs. |
| `requirements.txt` | Required Python dependencies. |
| `README.md` | Installation, input requirements and execution instructions. |

#### Package Functionality

The deployment package provides:

- Remaining Useful Life (RUL) prediction.
- Conformal prediction intervals.
- Cost-sensitive maintenance recommendations.
- Input data validation.
- Model and scaler integrity verification.
- Automated regression testing.

The package accepts operational data from a single engine with at least 30 consecutive operating cycles.

Detailed installation and execution instructions are provided in the internal README file.

### 8.2 Scientific Results Package

**File:** `cmapss_results.zip`

This package contains the exported experimental results, statistical evaluations and scientific visualizations generated during the development and evaluation of Agent 1.

#### Package Contents

| File or Directory | Description |
|---|---|
| `initial_models.csv` | Initial predictive model comparison results. |
| `hyperparameter_search.csv` | Hyperparameter optimization and candidate model evaluation results. |
| `cost_search.csv` | Maintenance policy safety-margin optimization results. |
| `official_test_predictions.csv` | Engine-level RUL predictions, uncertainty intervals and maintenance decisions. |
| `policy_comparison.csv` | Comparative maintenance cost and simulated failure rate results. |
| `bootstrap_ci.csv` | Engine-level bootstrap confidence intervals. |
| `final_metrics.json` | Final predictive, uncertainty and maintenance evaluation metrics. |
| `policy.json` | Frozen experimental and maintenance policy configuration. |
| `figures/` | Scientific visualizations in PDF, SVG and high-resolution PNG formats. |

#### Package Purpose

The scientific results package supports:

- Experimental result analysis.
- Model performance comparison.
- Statistical evaluation.
- Maintenance policy assessment.
- Scientific reporting and publication.
- Experimental reproducibility.

Unlike the deployment package, this archive is intended for scientific analysis rather than standalone prediction.

Both ZIP archives are generated during Part 15 of the notebook.

---

## 9. Repository Structure & Usage

### 9.1 Repository Structure

    Agent_1_C-MAPSS/
    |
    |-- Agent_1_C_MAPSS_draft.ipynb
    |-- README.md
    |
    |-- Data/
        |-- Data_001/
        |-- Data_002/
        |-- Data_003/
        |-- Data_004/

### 9.2 Execution

1. Open `Agent_1_C_MAPSS_draft.ipynb` in Google Colab.

2. Upload the following FD001 dataset files from the `Data/Data_001/` directory to `/content`:

   - `train_FD001.txt`
   - `test_FD001.txt`
   - `RUL_FD001.txt`

3. Execute the notebook sequentially.

4. Export the generated deployment and scientific results packages.

The notebook includes the complete experimental workflow, from data preprocessing and predictive model development to uncertainty quantification, maintenance optimization, scientific visualization, standalone deployment and automated regression testing.

---


## 10. Scientific Limitations & Future Work

### 10.1 Scientific Limitations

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

### 10.2 Future Work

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




