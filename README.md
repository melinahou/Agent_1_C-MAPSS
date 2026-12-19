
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
corresponding part of the final v3 notebook.

| Notebook Section | Methodological Description |
|---|---|
| Part 0 | Global configuration and reproducibility. |
| Part 1 | Dataset loading and validation. |
| Part 2 | Engine-level splitting and development pool construction. |
| Part 3 | Capped RUL target construction and exploratory data analysis. |
| Part 4 | Feature selection, preprocessing and sliding-window generation. |
| Part 5 | Machine Learning cross-validation. |
| Part 6 | Deep Learning cross-validation across multiple random seeds. |
| Part 7 | Hyperparameter optimization. |
| Part 8 | Final model selection, refitting, fold models and RUL cap ablation. |
| Part 9 | Input-dependent uncertainty, smooth difficulty estimation, conformal calibration and v3 artifact freezing. |
| Part 10 | Agent 1 escalation logic and output contract. |
| Part 11 | Standalone deployment package construction. |
| Part 12 | Automated regression testing and deployment verification. |
| Part 13 | Official test evaluation and bootstrap confidence intervals. |
| Part 14 | Publication-oriented scientific visualizations. |
| Part 15 | Export of experimental results and deployment artifacts. |
| Part 16 | Scientific limitations and methodological assumptions. |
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

Cross-validation variability is reported using sample standard deviation (`ddof=1`) across five folds for ML models and 15 fold–seed runs for DL models.

The one-standard-deviation selection rule considers candidates whose mean RMSE is within one sample standard deviation of the minimum-RMSE candidate.

Among eligible candidates, a predefined complexity ranking favors simpler models.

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

The selected XGBoost configuration achieves a mean cross-validation RMSE of **15.77 ± 1.72 cycles**.

Following the R8.3 reporting correction, the one-SD threshold is 16.1688 cycles. The eligible candidates and the final model selection remain unchanged.

After model selection, the model is refitted using
all 80 development engines.

The fitted model and preprocessing scaler are frozen
before independent conformal calibration and official
test evaluation.

Predicted RUL values are constrained to the interval
[0, 125] cycles.

---

## 6. Uncertainty Quantification & Escalation Mechanism

### 6.1 Input-Dependent Uncertainty Estimation

The v3 framework combines smooth difficulty estimation
with fold-model disagreement.

The difficulty function is estimated using 800 out-of-fold
development endpoints, grouped into five predicted-RUL bins.

Linear interpolation between bin centres removes abrupt
changes in the estimated difficulty scale.

Five XGBoost fold models, each with its corresponding
fold-specific scaler, provide additional input-dependent
uncertainty information.

Model disagreement is calculated as the sample standard
deviation of the five fold-model predictions.

The combined uncertainty scale is defined as:

```text
sigma(x) = smooth_sigma(Predicted RUL) + fold_disagreement(x)
```

The fold models are used for uncertainty estimation.
The final refitted XGBoost model remains responsible
for point prediction.

### 6.2 Normalized Split Conformal Prediction

One prediction endpoint is sampled from each of the
20 independent calibration engines using seed 42.

The normalized conformity score is defined as:

```text
score = |Actual RUL - Predicted RUL| / sigma(x)
```

For a nominal coverage level of 90%, the finite-sample
conformal quantile is selected using rank 19 out of 20.

The final frozen v3 quantile is:

```text
qhat = 1.625274
```

The prediction interval is calculated as:

```text
Lower = max(0, Predicted RUL - qhat * sigma(x))
Upper = min(125, Predicted RUL + qhat * sigma(x))
```

A sensitivity analysis using 200 repeated calibration
endpoint draws evaluates the stability of the conformal
quantile without changing the predefined final seed.

The theoretical marginal coverage guarantee depends on
exchangeability between calibration and future prediction
samples. It does not guarantee individual-engine or
RUL-band conditional coverage.

### 6.3 Agent 1 Escalation Mechanism

The previous wide-interval escalation rule is replaced
by an input-dependent high-uncertainty mechanism.

Two escalation conditions are implemented:

| Condition | Threshold | Escalation Reason |
|---|---:|---|
| Lower conformal bound | <= 50 cycles | `lower_bound_below_warning_horizon` |
| Fold-model disagreement | > 5.3759 cycles | `high_uncertainty` |

The disagreement threshold corresponds to the 90th
percentile of model disagreement across all 3,545
calibration windows.

If either condition is satisfied, the output field
`escalate` is set to `true`.

The thresholds are not optimized using maintenance costs
or official test outcomes.

Cost-sensitive maintenance decisions remain the
responsibility of Agent 3.

---
## 7. Experimental Results

### 7.1 Final Model Selection

The selected predictive model remains XGBoost.

| Metric | Cross-Validation Result |
|---|---:|
| Selected Model | XGBoost / tuned 4 |
| Mean RMSE | 15.7735 cycles |
| RMSE Sample Standard Deviation | 1.7203 cycles |
| Cross-Validation Folds | 5 |
| One-SD Threshold | 16.1688 cycles |

The final model is refitted on all 80 development engines.
The v3 revision preserves the original frozen point
prediction model.

### 7.2 Official Test Performance

The final model is evaluated on 100 FD001 test engines,
using the last eligible sliding window from each engine.

| Evaluation Metric | Result |
|---|---:|
| Selected Model | XGBoost |
| MAE | 9.5950 cycles |
| RMSE | 13.0484 cycles |
| R² | 0.8940 |
| NASA Score | 292.6103 |
| Evaluated Engines | 100 |
| Excluded Engines | 0 |

All predictive metrics refer to the RUL target capped
at 125 cycles.

### 7.3 Conformal Uncertainty Quantification

| Uncertainty Metric | v2 | v3 |
|---|---:|---:|
| Nominal Coverage | 90% | 90% |
| Calibration Engines | 20 | 20 |
| Frozen Conformal Quantile | 2.6452 | 1.625274 |
| Calibration PICP | 95% | 95% |
| Calibration MPIW | 47.4937 | 40.5178 |
| Official Test PICP | 97% | 96% |
| Official Test MPIW | 51.5507 | 43.1448 |

Interval widths are expressed in operating cycles.

The v3 implementation reduces the mean test prediction
interval width by approximately 16.3%, while maintaining
empirical coverage above the nominal 90% target.

The conformal quantiles are based on different uncertainty
scales and should not be interpreted as directly comparable
measures of predictive uncertainty.

### 7.4 Agent 1 Escalation Results

| Metric | v2 | v3 |
|---|---:|---:|
| Evaluated Engines | 100 | 100 |
| Escalated Engines | 71 | 49 |
| Escalation Rate | 71% | 49% |
| Critical Engines | 30 | 30 |
| Missed Critical Engines | 0 | 0 |

The v3 escalation mechanism reduces the escalation rate
by 22 percentage points without missing any critical
engine in the evaluated FD001 test sample.

These results do not guarantee zero missed critical
engines in future applications.

### 7.5 Statistical Evaluation

Engine-level bootstrap resampling with 2,000 iterations
is performed to estimate 95% confidence intervals.

| Metric | 95% Bootstrap Confidence Interval |
|---|---:|
| MAE | 7.9208–11.3315 cycles |
| RMSE | 10.6995–15.3091 cycles |
| R² | 0.8379–0.9334 |
| NASA Score | 177.1285–433.1776 |
| PICP | 92%–99% |
| MPIW | 39.8614–46.4904 cycles |

### 7.6 RUL Cap Ablation

The effect of RUL target capping is evaluated using
the same XGBoost configuration, cross-validation folds,
evaluation endpoints and capped evaluation target.

| Metric | Capped Training | Uncapped Training |
|---|---:|---:|
| Mean RMSE | 15.7735 | 18.7499 |
| Mean MAE | 12.1015 | 12.6512 |
| Mean R² | 0.8513 | 0.7911 |
| Mean NASA Score | 768.0142 | 2345.7004 |

Training with capped RUL targets reduces cross-validation
RMSE by approximately 15.9% under the common capped
evaluation objective.

### 7.7 Overall v3 Performance

The v3 revision preserves point prediction accuracy
while producing narrower prediction intervals and
a more selective escalation mechanism.

Scientific visualizations are exported in PDF, SVG
and high-resolution PNG formats.

---

## 8. Exported Packages & Artifacts

The framework generates two v3 ZIP archives for standalone
deployment, scientific evaluation and reproducibility.

### 8.1 Agent 1 Deployment Package

**File:** `agent1_cmapss_package_v3.zip`

The package contains the components required to execute
Agent 1 independently, without retraining the predictive
model or running the original notebook.

#### Package Contents

| Component | Description |
|---|---|
| `model.joblib` | Frozen XGBoost point prediction model. |
| `scaler.joblib` | Fitted feature standardization scaler. |
| Five fold models | XGBoost models used for uncertainty estimation. |
| Five fold-specific scalers | Preprocessing associated with the fold models. |
| `model_metadata.json` | Model configuration and experimental metadata. |
| `conformal.json` | Smooth difficulty parameters and frozen conformal calibration. |
| `agent1_config.json` | Agent 1 escalation configuration. |
| `integrity_hashes.json` | SHA-256 artifact integrity hashes. |
| `predict.py` | Standalone prediction and uncertainty estimation. |
| `test_agent.py` | Automated regression tests. |
| `reference_cases.json` | Reference inputs and expected outputs. |
| `requirements.txt` | Required Python dependencies. |
| `README.md` | Installation and execution instructions. |

#### Package Functionality

- Remaining Useful Life prediction.
- Input-dependent uncertainty estimation.
- Normalized conformal prediction intervals.
- Fold-model disagreement calculation.
- Rule-based escalation decisions.
- Input data validation.
- Artifact integrity verification.
- Automated regression testing.

The package accepts operational data from a single
engine with at least 30 consecutive operating cycles.

The structured output includes:

- Agent identifier.
- Engine identifier and operating cycle.
- Predicted RUL.
- Lower and upper conformal bounds.
- Nominal coverage.
- Escalation status and reasons.

#### Deployment Verification

| Verification | Result |
|---|---|
| Frozen v3 Artifact Integrity | PASSED |
| Development Runtime Regression Tests | 9/9 PASSED |
| Standalone CLI Verification | PASSED |
| Reference Prediction Comparison | PASSED |
| Final ZIP Verification | PASSED |
| Independent Clean Python Environment | PENDING |

Successful verification in the development environment
does not establish compatibility with every independent
Python environment.

### 8.2 Scientific Results Package

**File:** `cmapss_results_v3.zip`

The scientific results package contains experimental
outputs, statistical evaluations, frozen artifacts
and publication-oriented visualizations.

#### Package Contents

| Component | Description |
|---|---|
| `cross_validation/` | Model comparisons, hyperparameter optimization and development results. |
| `official_test/` | Engine-level predictions, evaluation metrics and bootstrap results. |
| `frozen_artifacts/` | Frozen predictive models, scalers, conformal configuration and integrity records. |
| `figures/` | Scientific visualizations in PDF, SVG and PNG formats. |
| `final_metrics.json` | Summary of final evaluation metrics. |

The exported experimental results document:

- Predictive model selection.
- RUL cap ablation.
- Smooth difficulty estimation.
- Fold-model disagreement.
- Conformal quantile stability.
- Official test performance.
- Escalation quality.
- Bootstrap confidence intervals.
- Comparison between v2 and v3.

Unlike the deployment package, the scientific results
package is intended for experimental analysis and
scientific reporting.

Both ZIP archives are generated during Part 15 of
the notebook.

---

## 9. Repository Structure & Usage

### 9.1 Repository Structure

```text
Agent_1_C-MAPSS/
|
|-- Agent_1_C-MAPSS.ipynb
|-- README.md
|-- RESPONSE_TO_PROFESSOR.md
|
|-- Data/
|   |-- Data_001/
|   |-- Data_002/
|   |-- Data_003/
|   |-- Data_004/
|
|-- cmapss_results/
|   |-- cross_validation/
|   |-- figures/
|   |-- frozen_artifacts/
|   |-- official_test/
|   |-- final_metrics.json
|   |-- README.md
|
|-- agent1_cmapss_package/
|   |-- README.md
|   |-- model.joblib
|   |-- scaler.joblib
|   |-- model_metadata.json
|   |-- conformal.json
|   |-- agent1_config.json
|   |-- integrity_hashes.json
|   |-- predict.py
|   |-- test_agent.py
|   |-- reference_cases.json
|   |-- requirements.txt
|   |-- Additional fold-model artifacts
|
|-- agent3_draft/
    |-- cost_policy_v1.py
```

### Repository Components

**Main Notebook — `Agent_1_C-MAPSS.ipynb`**

Contains the complete Agent 1 development workflow,
including model selection, input-dependent uncertainty,
conformal calibration, escalation and deployment.

**Dataset — `Data/`**

Contains the NASA C-MAPSS FD001–FD004 datasets.
The current implementation focuses on FD001.

**Experimental Results — `cmapss_results/`**

Contains experimental results, statistical evaluations,
scientific figures and frozen artifacts.

**Standalone Agent — `agent1_cmapss_package/`**

Contains the predictive model, preprocessing scaler,
fold-model artifacts, conformal configuration,
prediction script and automated regression tests.

**Agent 3 Research Draft — `agent3_draft/`**

Preserves the original cost-based maintenance optimization
code for future Agent 3 development.

This draft is not part of the active Agent 1 pipeline
and requires adaptation before standalone execution.

**Professor Response — `RESPONSE_TO_PROFESSOR.md`**

Documents the methodological revisions, implemented
corrections and corresponding notebook sections.

### 9.2 Notebook Execution

1. Open `Agent_1_C-MAPSS.ipynb` in Google Colab.
2. Upload the required FD001 dataset files:
   - `train_FD001.txt`
   - `test_FD001.txt`
   - `RUL_FD001.txt`
3. Install the required Python dependencies.
4. Execute the notebook sequentially.
5. Export the v3 deployment and scientific results packages.

### 9.3 Standalone Execution

Navigate to the deployment directory:

```bash
cd agent1_cmapss_package
```

Install the required dependencies:

```bash
pip install -r requirements.txt
```

Execute the automated regression tests:

```bash
python test_agent.py
```

Generate a prediction using an engine input CSV:

```bash
python predict.py example_engine.csv
```

The input CSV must contain the required operational
features for a single engine with at least 30
consecutive operating cycles.

The standalone package does not require retraining
or execution of the original notebook.

Successful execution has been verified in the development
environment. Independent clean-environment compatibility
remains under verification.

---

## 10. Scientific Limitations & Future Work

### 10.1 Scientific Limitations

- Experimental evaluation is currently restricted to FD001.
- The RUL cap of 125 cycles defines a modified prediction
  objective rather than unrestricted remaining lifetime.
- The number of independent calibration engines is
  limited to 20.
- Overlapping windows introduce statistical dependence
  between observations from the same engine.
- Fold-model disagreement provides an uncertainty proxy,
  rather than a complete measure of epistemic uncertainty.
- Conformal prediction provides marginal coverage under
  exchangeability assumptions, not individual-engine
  or conditional coverage guarantees.
- Cross-validation and official test endpoint distributions
  may differ.
- The official FD001 test set was previously examined
  during earlier revisions.
- Escalation thresholds are predefined and have not
  been optimized using maintenance costs.
- Zero missed critical engines in the evaluated test
  sample does not guarantee equivalent future performance.
- Independent clean Python environment compatibility
  remains under verification.
- Real-world industrial deployment has not been validated.

### 10.2 Future Work

- Extension of the experimental framework to FD004,
  followed by evaluation on the remaining C-MAPSS subsets.
- Evaluation of uncertainty estimation under multiple
  operating conditions and fault modes.
- Development of Agent 2 for fault diagnosis.
- Development of Agent 3 for cost-sensitive maintenance
  decision-making, using the preserved cost-policy draft.
- Integration of the agents through structured
  communication and decision-making mechanisms.
- End-to-end evaluation of the multi-agent predictive
  maintenance framework.
- Validation under real-world industrial conditions.

---




