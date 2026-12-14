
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
engine-level model validation, and conformal uncertainty
quantification.

Agent 1 is responsible for predicting RUL, estimating
prediction uncertainty, and identifying cases that require
further evaluation.

Cost-sensitive maintenance scheduling and optimization are
reserved for Agent 3 within the broader multi-agent
predictive maintenance framework.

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

The 100 available FD001 development engines are divided
into two independent subsets:

| Subset | Engines | Purpose |
|---|---:|---|
| Development | 80 | Model training, cross-validation, hyperparameter optimization and model selection |
| Calibration | 20 | Independent conformal calibration |
| Official Test | 100 | Final evaluation |

Five-fold GroupKFold cross-validation is performed on the
80 development engines, using engine IDs as groups.

For each fold, 64 engines are used for training and
16 engines for validation.

For Deep Learning models, the 64 training engines
are further divided into 56 model-fitting engines
and 8 internal early-stopping engines.

The 16 outer validation engines remain exclusively
reserved for cross-validation evaluation.

The 20 calibration engines remain excluded from model
training, cross-validation and hyperparameter optimization.

After selecting the final model, it is refitted using
all 80 development engines.

Conformal calibration is then performed using the
20 independent calibration engines.

The official test dataset is reserved for final evaluation
after model selection and configuration freezing.

### 3.2 Data Preprocessing

The preprocessing workflow includes:

- Remaining Useful Life target construction.
- RUL target capping at 125 operating cycles.
- Preliminary exploratory data analysis using the initial
  training subset.
- Feature exclusions defined before cross-validation.
- Fold-specific scaler fitting using only the respective
  training engines.
- Removal of constant and low-information features.
- Feature standardization.
- Sliding-window sequence generation.
- Preservation of temporal order within each engine.
- Engine-level separation during cross-validation.

The RUL target is calculated from the difference between
the final observed training cycle and the current cycle.

A maximum RUL value of 125 cycles is applied:

```python
RUL = min(RUL_raw, 125)
```

The uncapped RUL values are retained separately for
exploratory analysis.

Feature scaling is fitted exclusively on the corresponding
training engines within each cross-validation fold to
avoid information leakage.

### 3.3 Experimental Configuration

| Parameter | Value |
|---|---:|
| Global random seed | 42 |
| Original candidate features | 24 |
| Retained features | 14 |
| RUL upper cap | 125 cycles |
| Window size | 30 cycles |
| Window stride | 1 |
| Development engines | 80 |
| Calibration engines | 20 |
| Cross-validation folds | 5 |
| Validation endpoints per engine | 10 |
| Deep Learning random seeds | 3 |
| Nominal conformal coverage | 90% |

Seven constant features are excluded.

The operational settings `Op_Setting_1` and
`Op_Setting_2`, together with `Sensor_6`, are also
excluded due to their limited information content
in the FD001 exploratory analysis.

The resulting feature set consists of 14 sensor signals.

---

## 4. Implementation Workflow

The following table summarizes the methodological workflow
of Agent 1 and maps each implementation stage to the
corresponding part of the notebook.

| Notebook Section | Methodological Description |
|---|---|
| Part 0 | Global configuration, experimental settings and reproducibility. |
| Part 1 | Loading and validation of the NASA C-MAPSS development dataset. |
| Part 2 | Engine-level splitting and definition of the cross-validation development pool. |
| Part 3 | Capped RUL target construction and exploratory data analysis. |
| Part 4 | Feature selection, standardization, sliding-window generation and fold preprocessing. |
| Part 5 | Engine-level cross-validation of baseline machine learning regressors. |
| Part 6 | Cross-validation of LSTM and 1D-CNN architectures across multiple random seeds. |
| Part 7 | Hyperparameter optimization using development data. |
| Part 8 | Final model selection, refitting and configuration freezing. |
| Part 9 | Normalized split conformal prediction and uncertainty evaluation. |
| Part 10 | Agent 1 escalation logic and output configuration. |
| Part 11 | Official test evaluation and bootstrap confidence intervals. |
| Part 12 | Generation of publication-oriented scientific visualizations. |
| Part 13 | Construction of the standalone Agent 1 deployment package. |
| Part 14 | Automated regression testing and deployment verification. |
| Part 15 | Export of experimental results and deployment artifacts. |
| Part 16 | Documentation of scientific limitations and methodological assumptions. |
| Part 17 | Final standalone deployment package verification. |

---

## 5. Predictive Models & Model Selection

### 5.1 Machine Learning Models

The following regression models are evaluated:

- Dummy Regressor.
- Ridge Regression.
- Random Forest Regressor.
- XGBoost Regressor.

These models provide different levels of predictive
complexity and enable comparisons between simple
statistical baselines and nonlinear ensemble methods.

### 5.2 Deep Learning Models

Two Deep Learning architectures are investigated:

| Architecture | Initial Trainable Parameters |
|---|---:|
| Long Short-Term Memory (LSTM) | 33,185 |
| One-Dimensional CNN (1D-CNN) | 9,473 |

Both architectures use multivariate time-series inputs
with a shape of (30, 14).

The training configuration includes:

- Adam optimizer.
- Mean Squared Error loss.
- Dropout regularization.
- Early stopping.
- Multiple random seeds.

An internal validation subset is used for early stopping,
separately from the held-out cross-validation fold.

### 5.3 Model Selection

Model selection and hyperparameter optimization are
restricted to the 80 development engines.

Five-fold engine-level cross-validation is applied.

Each held-out engine contributes 10 sampled prediction
endpoints, reducing reliance on highly overlapping
observations from a single engine.

Predictive performance is evaluated using:

- Mean Absolute Error (MAE).
- Root Mean Squared Error (RMSE).
- Coefficient of Determination (R²).
- Asymmetric NASA scoring function.

The primary model selection criterion is mean
cross-validation RMSE.

Performance variability across folds is also considered.

A one-standard-deviation selection rule is applied:
candidate models with mean RMSE within one standard
deviation of the best-performing candidate are considered
eligible.

Among eligible candidates, a predefined complexity
ranking favors simpler models.

The selected model is **XGBoost**, configured with:

| Hyperparameter | Selected Value |
|---|---:|
| `max_depth` | 4 |
| `n_estimators` | 300 |
| `learning_rate` | 0.05 |
| `subsample` | 0.8 |
| `colsample_bytree` | 0.8 |

The selected XGBoost configuration achieves a mean
cross-validation RMSE of approximately **15.77 cycles**
with a standard deviation of **1.54 cycles**.

After model selection, the model is refitted using
all 80 development engines.

The fitted model and preprocessing scaler are frozen
before independent conformal calibration and official
test evaluation.

Predicted RUL values are constrained to the interval
[0, 125] cycles.

---

## 6. Uncertainty Quantification & Escalation Mechanism

### 6.1 Conformal Prediction

The framework incorporates normalized split conformal
prediction to quantify uncertainty in RUL estimates.

Instead of using a single constant uncertainty width,
the method estimates a prediction-dependent difficulty
scale from out-of-fold development predictions.

The normalized conformity score is defined as:

```text
score = |Actual RUL - Predicted RUL| / sigma(Predicted RUL)
```

Here, `sigma` represents an estimated prediction-dependent
error scale.

The difficulty function is fitted exclusively using
development data.

For calibration, one prediction endpoint is randomly
sampled from each of the 20 independent calibration engines.

This produces 20 engine-level calibration scores.

For a nominal coverage level of 90%, the finite-sample
conformal quantile is selected using rank 19 out of 20.

The calibrated quantile is approximately:

```text
qhat = 2.6452
```

The final prediction interval is:

```text
Lower = max(0, Predicted RUL - qhat * sigma)
Upper = min(125, Predicted RUL + qhat * sigma)
```

Uncertainty evaluation includes:

- Nominal coverage level: 90%.
- Prediction Interval Coverage Probability (PICP).
- Mean Prediction Interval Width (MPIW).
- Coverage and interval width across different RUL bands.
- Additional evaluation of the critical RUL region below
  50 cycles.

The theoretical marginal coverage guarantee depends on
exchangeability between calibration and future engine-level
prediction samples.

It does not guarantee coverage for every individual engine
or every RUL interval.

### 6.2 Agent 1 Escalation Mechanism

Agent 1 uses the predicted RUL interval to identify cases
that may require further evaluation.

Two fixed escalation conditions are implemented:

1. The lower prediction interval bound is at most
   50 operating cycles.
2. The prediction interval width exceeds
   60 operating cycles.

If either condition is satisfied, the output field
`escalate` is set to `true`.

The output also includes a list describing the reasons
for escalation.

These thresholds define a rule-based warning mechanism.
They are not obtained through cost optimization.

The economic evaluation and optimization of maintenance
decisions are reserved for Agent 3.

---

## 7. Experimental Results

### 7.1 Final Model Selection

The final predictive model is an XGBoost regressor,
selected through engine-level cross-validation and
hyperparameter optimization.

| Metric | Cross-Validation Result |
|---|---:|
| Selected Model | XGBoost |
| Mean RMSE | 15.7735 cycles |
| RMSE Standard Deviation | 1.5387 cycles |
| Cross-Validation Folds | 5 |

The selected model is refitted on the complete
80-engine development pool.

Independent conformal calibration is subsequently
performed on the remaining 20 engines.

### 7.2 Official Test Performance

The final frozen model is evaluated on 100 independent
FD001 test engines using the last eligible sliding
window from each engine.

| Evaluation Metric | Result |
|---|---:|
| Selected Model | XGBoost |
| Mean Absolute Error (MAE) | 9.5950 cycles |
| Root Mean Squared Error (RMSE) | 13.0484 cycles |
| Coefficient of Determination (R²) | 0.894 |
| NASA Score | 292.6103 |
| Evaluated Engines | 100 |
| Excluded Engines | 0 |

All reported predictive metrics refer to the
RUL target capped at 125 cycles.

### 7.3 Conformal Uncertainty Quantification

| Uncertainty Metric | Result |
|---|---:|
| Nominal Coverage | 90% |
| Calibration Engines | 20 |
| Conformal Quantile | 2.6452 |
| Calibration PICP | 95% |
| Calibration MPIW | 47.4937 cycles |
| Official Test PICP | 97% |
| Official Test MPIW | 51.5507 cycles |

The observed empirical test coverage exceeds the nominal
90% target while producing substantially narrower
intervals than the earlier unnormalized implementation.

Coverage and interval width are also evaluated across
different RUL ranges.

For the critical region **RUL < 50 cycles**:

| Metric | Result |
|---|---:|
| Test Engines | 30 |
| Empirical PICP | 100% |
| MPIW | 31.6068 cycles |

These results describe the evaluated FD001 test sample
and do not constitute a separate conditional coverage
guarantee for the critical region.

### 7.4 Agent 1 Escalation Results

Agent 1 generates a structured prediction containing:

- Predicted Remaining Useful Life.
- Lower and upper conformal prediction bounds.
- Nominal uncertainty coverage.
- Escalation status.
- Reasons for escalation.

The fixed escalation rules identify 71 out of
100 evaluated test engines for further assessment.

The mechanism is intended to support subsequent
decision-making by other agents.

It does not directly calculate maintenance costs
or optimize intervention schedules.

### 7.5 Statistical Evaluation

Engine-level bootstrap resampling with 2,000 iterations
is performed to estimate 95% confidence intervals.

| Metric | 95% Bootstrap Confidence Interval |
|---|---:|
| MAE | 7.9208–11.3315 cycles |
| RMSE | 10.6995–15.3091 cycles |
| R² | 0.8379–0.9334 |
| PICP | 93%–100% |
| MPIW | 47.0355–56.2330 cycles |

Scientific visualizations are exported in PDF, SVG
and high-resolution PNG formats.

---

## 8. Exported Packages & Artifacts

The framework generates two ZIP archives designed for
standalone deployment, scientific evaluation, and
experimental reproducibility.

### 8.1 Agent 1 Deployment Package

**File:** `agent1_cmapss_package_v2.zip`

This package contains the components required to execute
Agent 1 independently, without retraining the predictive
model or running the original notebook.

#### Package Contents

| File | Description |
|---|---|
| `model.joblib` | Trained and frozen XGBoost predictive model. |
| `scaler.joblib` | Fitted feature standardization scaler. |
| `model_metadata.json` | Predictive model configuration and experimental metadata. |
| `conformal.json` | Frozen conformal calibration configuration. |
| `agent1_config.json` | Agent 1 escalation parameters. |
| `integrity_hashes.json` | Cryptographic hashes of deployment artifacts. |
| `predict.py` | Standalone RUL prediction and uncertainty estimation script. |
| `test_agent.py` | Automated regression testing script. |
| `reference_cases.json` | Reference input data and expected outputs. |
| `requirements.txt` | Required Python dependencies. |
| `README.md` | Installation, input requirements and execution instructions. |

#### Package Functionality

The deployment package provides:

- Remaining Useful Life prediction.
- Normalized conformal prediction intervals.
- Rule-based escalation decisions.
- Input data validation.
- Model and configuration integrity verification.
- Automated regression testing.

The package accepts operational data from a single
engine with at least 30 consecutive operating cycles.

The standalone prediction script returns structured
JSON output:

```json
{
  "agent": "Agent 1",
  "unit": 6,
  "cycle": 188,
  "rul": 5.117390155792236,
  "lower": 0.0,
  "upper": 18.941256046295166,
  "coverage": 0.9,
  "escalate": true,
  "reason": [
    "lower_bound_below_warning_horizon"
  ]
}
```

The final deployment ZIP has been verified through:

- Successful ZIP extraction.
- Automated regression tests.
- Standalone execution of `predict.py`.
- Comparison against stored reference predictions.

These checks were performed in the development Python
environment.

Detailed installation and execution instructions are
provided in the package's internal README.

### 8.2 Scientific Results Package

**File:** `cmapss_results_v2.zip`

This package contains the exported experimental results,
statistical evaluations, frozen configuration artifacts,
and scientific visualizations generated during development
and evaluation.

#### Package Contents

| File or Directory | Description |
|---|---|
| `cross_validation/` | Initial model comparisons, hyperparameter search results, model selection summaries and related outputs. |
| `official_test/` | Final engine-level predictions, evaluation metrics, RUL-band coverage and bootstrap results. |
| `frozen_artifacts/` | Frozen model, scaler, conformal configuration and integrity records. |
| `figures/` | Scientific visualizations in PDF, SVG and high-resolution PNG formats. |
| `final_metrics.json` | Summary of final predictive and uncertainty evaluation metrics. |

#### Package Purpose

The scientific results package supports:

- Experimental result analysis.
- Model performance comparison.
- Cross-validation assessment.
- Conformal uncertainty evaluation.
- Statistical analysis.
- Scientific reporting and publication.
- Experimental reproducibility.

Unlike the deployment package, this archive is intended
for scientific analysis rather than standalone prediction.

Both ZIP archives are generated during Part 15 of
the notebook.

---

## 9. Repository Structure & Usage

### 9.1 Repository Structure

The repository contains the complete C-MAPSS implementation,
dataset files, project documentation, experimental results,
scientific figures, and the standalone Agent 1 deployment package.

```text
Agent_1_C-MAPSS/
|
|-- Agent_1_C_MAPSS.ipynb
|-- README.md
|-- RESPONSE_TO_PROFESSOR.md
|
|-- Data/
|   |-- Data_001/
|   |-- Data_002/
|   |-- Data_003/
|   |-- Data_004/
|
|-- cmpass_results/
|   |-- README.md
|   |-- cross_validation/
|   |-- figures/
|   |-- frozen_artifacts/
|   |-- official_test/
|   |-- final_metrics.json
|
|-- agent1_cmpass_package/
    |-- README.md
    |-- model.joblib
    |-- scaler.joblib
    |-- model_metadata.json
    |-- conformal.json
    |-- agent1_config.json
    |-- integrity_hashes.json
    |-- predict.py
    |-- test_agent.py
    |-- reference_cases.json
    |-- requirements.txt
```

### Repository Components

**Main Notebook — `Agent_1_C_MAPSS.ipynb`**

Contains the complete development workflow, including
data preprocessing, cross-validation, model selection,
conformal calibration, evaluation, and deployment preparation.

**Dataset — `Data/`**

Contains the NASA C-MAPSS FD001–FD004 datasets.
The current experimental implementation focuses on FD001.

**Experimental Results — `cmpass_results/`**

Contains model comparisons, hyperparameter search results,
official test evaluation metrics, conformal uncertainty
analysis, frozen artifacts, and scientific figures.

**Standalone Agent — `agent1_cmpass_package/`**

Contains the trained XGBoost model, preprocessing scaler,
conformal configuration, prediction script, automated tests,
and reference cases required to execute Agent 1 independently.

**Professor Response — `RESPONSE_TO_PROFESSOR.md`**

Documents the methodological revisions, implemented
corrections, and corresponding notebook sections.

Each results and deployment directory includes its own
README with additional information about its contents.


### 9.2 Execution

1. Open `Agent_1_C_MAPSS.ipynb` in Google Colab.

2. Upload the following FD001 dataset files from the
   `Data/Data_001/` directory to `/content`:

   - `train_FD001.txt`
   - `test_FD001.txt`
   - `RUL_FD001.txt`

3. Install any missing Python dependencies.

4. Execute the notebook sequentially to reproduce
   preprocessing, cross-validation, model selection,
   calibration and evaluation.

5. Export the generated deployment and scientific
   results packages.

For standalone prediction, extract the deployment ZIP,
install its required dependencies and run:

```bash
python test_agent.py
python predict.py example_engine.csv
```

The input CSV must contain the required operational
features for one engine with at least 30 consecutive
operating cycles.

The standalone deployment package does not require
executing the original training notebook.

---

## 10. Scientific Limitations & Future Work

### 10.1 Scientific Limitations

- Experimental evaluation is currently restricted to
  the FD001 subset of NASA C-MAPSS.

- The capped RUL target represents a modified prediction
  objective rather than unrestricted remaining lifetime.

- The number of independent calibration engines is
  limited to 20.

- Overlapping time-series windows introduce statistical
  dependence between observations from the same engine.

- Model comparison and hyperparameter search are based
  on a finite development sample.

- Conformal coverage depends on exchangeability
  assumptions and provides marginal rather than
  individual-engine guarantees.

- Validation endpoint sampling may not perfectly
  reproduce the official test endpoint distribution.

- The official FD001 test set had also been examined
  during an earlier version of the thesis, before the
  present methodology was finalized.

- The escalation thresholds are predefined and have
  not been optimized using maintenance costs.

- Real-world industrial deployment has not been
  validated.

### 10.2 Future Work

- Extension of experimental evaluation to FD002,
  FD003 and FD004.

- Development of Agent 2 for fault diagnosis and
  identification of failure mechanisms.

- Development of Agent 3 for cost-sensitive
  maintenance decision-making and optimization.

- Establishment of communication and coordination
  mechanisms between the individual AI agents.

- Integration of all agents into a unified software
  application for intelligent predictive maintenance
  and cost optimization.

- End-to-end evaluation of the integrated multi-agent
  system.

---




