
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

The experimental framework currently includes two subsets:

- **FD001:** Completed development, calibration and official test evaluation.
- **FD004:** Completed development, nested cross-validation,
  conformal calibration and official test evaluation
  (Revision 10).
Both implementations use shared methodological functions through `cmapss_common.py`, while maintaining independently trained models and dataset-specific preprocessing.

FD002 and FD003 are reserved for future experimental extensions.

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

### 3.4 FD004 Methodological Extension (Revisions 8–9)

The FD004 implementation extends the original FD001 methodology
to multiple operating conditions and fault modes.

| Parameter | FD004 Configuration |
|---|---|
| Development engines | 199 |
| Calibration engines | 50 |
| Operating regimes | 6 |
| Outer cross-validation | 5-fold GroupKFold |
| Inner preprocessing selection | 3-fold GroupKFold |
| RUL cap | 125 cycles |
| Final window size | 30 cycles |
| Final retained sensors | 17 |
| Short-history handling | First-row left padding |

The main methodological extensions include:

- KMeans clustering of operational settings into six regimes.
- Regime-specific sensor normalization fitted exclusively on training engines.
- Nested feature selection using Extra Trees feature importance and grouped endpoint RMSE.
- Comparison of feature subsets and temporal windows within inner cross-validation.
- Inclusion of short histories in validation endpoint sampling.
- Independent conformal calibration using 50 engines.
- Shared methodological functions between FD001 and FD004 through `cmapss_common.py`.

#### Preprocessing Selection Clarification (R9.2)

Preprocessing policies are ranked by mean inner-CV endpoint RMSE.
Exact ties are resolved by preferring fewer features, shorter
windows and finally the policy name.

| Feature Policy | Mean Inner-CV RMSE |
|---|---:|
| All 17 nonconstant sensors | 17.3754 |
| Top 14 sensors | 17.3794 |

The difference of approximately 0.0040 cycles is negligible
relative to the observed cross-validation variability.

Four of the five outer folds selected the top-14 sensor policy.
Nested cross-validation evaluates the preprocessing selection
procedure rather than a single fixed feature subset.

The preprocessing search uses a fixed XGBoost proxy,
whereas the final selected predictive model is LSTM.

The original selection of 17 sensors and a 30-cycle window
remains unchanged.

All preprocessing and model selection decisions are made
before official test evaluation.
---

## 4. Implementation Workflow

Agent 1 is implemented through two dataset-specific notebooks
that follow a common methodological framework and share
utility functions through `cmapss_common.py`.

### 4.1 FD001 Notebook Structure

Notebook: `Agent_1_C-MAPSS.ipynb`

| Notebook Section | Methodological Description |
|---|---|
| Part 0 | Global configuration and reproducibility. |
| Part 1 | Dataset loading and validation. |
| Part 2 | Engine-level splitting and development pool construction. |
| Part 3 | Capped RUL target construction and exploratory data analysis. |
| Part 4 | Feature selection, preprocessing and sliding-window generation. |
| Part 5 | Machine Learning baseline models and cross-validation. |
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
| Part 18 | Shared code integration and frozen calibration parity verification (Revision 8 / F7). |

### 4.2 FD004 Notebook Structure

Notebook: `Agent_1_C-MAPSS_FD004.ipynb`

| Notebook Section | Methodological Description |
|---|---|
| Part 0 | Global configuration, reproducibility and shared utilities. |
| Part 1 | Dataset loading and integrity validation. |
| Part 2 | Engine-level development/calibration splitting and grouped CV folds. |
| Part 3 | Capped RUL target construction and development-only exploratory data analysis. |
| Part 4 | Operating-regime normalization, nonlinear feature selection, short-history padding and nested preprocessing selection. |
| Part 5 | Machine Learning baseline model configuration and regression metrics. |
| Part 6 | Deep Learning model architectures and training configuration. |
| Part 7 | Hyperparameter optimization, grouped cross-validation, checkpointing and model comparison. |
| Part 8 | Final model selection, refitting, fold models and artifact verification. |
| Part 9 | Normalized conformal prediction, uncertainty estimation and calibration diagnostics. |
| Part 10 | Shared Agent 1 escalation logic and output contract. |
| Part 11 | Development-only artifact freezing and review deliverables. |
| Part 12 | Scientific limitations and supervisor approval gate. |
| Part 13 | Approved official FD004 test evaluation, bootstrap confidence intervals, FD001–FD004 comparison, scientific figures and final results export (Revision 10). |

Both notebooks preserve the same Agent 1 responsibilities
while accounting for dataset-specific operating conditions
and preprocessing requirements.

The official test evaluations have been completed for both
datasets. The FD004 evaluation was performed using the
original frozen Revision 8 artifacts following supervisor
approval, without retraining or post-test optimization.

---

## 5. Predictive Models & Model Selection

### 5.1 Machine Learning Models

The following regression models are evaluated for both
FD001 and FD004:

- Dummy Regressor.
- Ridge Regression.
- Random Forest Regressor.
- XGBoost Regressor.

These models provide different levels of predictive
complexity and enable comparisons between simple
statistical baselines and nonlinear ensemble methods.

### 5.2 Deep Learning Models

Two Deep Learning architectures are investigated:

| Architecture | Initial Trainable Parameters (FD001) |
|---|---:|
| Long Short-Term Memory (LSTM) | 33,185 |
| One-Dimensional CNN (1D-CNN) | 9,473 |

The final preprocessing configurations differ between
the two datasets:

| Parameter | FD001 | FD004 |
|---|---:|---:|
| Window Size | 30 | 30 |
| Retained Features | 14 | 17 |
| Input Shape | (30, 14) | (30, 17) |

For FD004, input dimensions may vary across
cross-validation folds due to nested preprocessing
and feature selection.

The training configuration includes:

- Adam optimizer.
- Mean Squared Error loss.
- Dropout regularization.
- Early stopping.
- Multiple random seeds.

An internal validation subset is used for early stopping,
separately from the held-out cross-validation fold.

### 5.3 FD001 Model Selection

Model selection and hyperparameter optimization are
restricted to the 80 development engines.

Five-fold engine-level cross-validation is applied.
Each held-out engine contributes 10 sampled prediction endpoints.

Predictive performance is evaluated using:

- Mean Absolute Error (MAE).
- Root Mean Squared Error (RMSE).
- Coefficient of Determination (R²).
- Asymmetric NASA scoring function.

The primary model selection criterion is mean
cross-validation RMSE.

Cross-validation variability is reported using sample
standard deviation (`ddof=1`) across five folds for ML
models and 15 fold–seed runs for DL models.

The one-standard-deviation selection rule considers
candidates whose mean RMSE is within one sample
standard deviation of the minimum-RMSE candidate.

Among eligible candidates, a predefined complexity
ranking favors simpler models.

The selected model is **XGBoost / tuned 4**,
configured with:

| Hyperparameter | Selected Value |
|---|---:|
| `max_depth` | 4 |
| `n_estimators` | 300 |
| `learning_rate` | 0.05 |
| `subsample` | 0.8 |
| `colsample_bytree` | 0.8 |

The selected XGBoost configuration achieves a mean
cross-validation RMSE of **15.77 ± 1.72 cycles**.

Following the R8.3 reporting correction, the one-SD
threshold is 16.1688 cycles. The eligible candidates
and final model selection remain unchanged.

After model selection, the model is refitted using
all 80 development engines.

### 5.4 FD004 Model Selection

Model selection and hyperparameter optimization are
restricted to the 199 development engines.

The same six model families and 21 configurations
are evaluated using five-fold grouped cross-validation
and the one-standard-deviation selection rule.

Operating-regime normalization, feature selection
and window selection are performed within the
nested preprocessing procedure.

The selected model is **LSTM / tuned 2**,
configured with:

| Hyperparameter | Selected Value |
|---|---:|
| First LSTM Layer Units | 64 |
| Second LSTM Layer Units | 32 |
| Dropout Rate | 0.4 |

The selected LSTM configuration achieves a mean
cross-validation RMSE of **13.76 ± 0.78 cycles**,
with a one-SD selection threshold of 14.5417 cycles.

The final model is refitted using all 199 development
engines, with 17 sensors and a 30-cycle input window.

For both datasets, the fitted models and preprocessing
parameters are frozen before independent conformal
calibration and official test evaluation.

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

### 6.4 FD004 Uncertainty and Escalation Configuration

The FD004 implementation follows the same normalized
split conformal methodology as FD001, using dataset-specific
frozen parameters.

| Parameter | FD004 |
|---|---:|
| Calibration engines | 50 |
| Nominal coverage | 90% |
| Conformal quantile (qhat) | 2.446385 |
| Warning horizon | 50 cycles |
| Model disagreement threshold | 8.908168 cycles |
| Fold-model disagreement SD | Sample SD (ddof=1) |

An engine is escalated when its lower conformal bound is
at most 50 cycles or its model disagreement exceeds the
frozen threshold.

No thresholds or conformal parameters were modified
following official test evaluation.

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

### 7.8 FD004 Development & Calibration Results (Revision 8)

#### Model Selection

The same model families and one-standard-deviation selection
rule are used for FD004.

| Model | CV RMSE Mean ± Sample SD |
|---|---:|
| Dummy Regressor | 40.66 ± 0.55 |
| Ridge Regression | 17.53 ± 0.76 |
| Random Forest | 16.42 ± 0.49 |
| XGBoost | 14.94 ± 0.46 |
| CNN | 17.92 ± 0.92 |
| LSTM | 13.76 ± 0.78 |

The selected model is **LSTM / tuned 2**, with a one-SD
selection threshold of 14.5417 cycles.

#### Conformal Calibration

| Metric | Result |
|---|---:|
| Calibration engines | 50 |
| Nominal coverage | 90% |
| Conformal quantile (qhat) | 2.446385 |
| Conformal rank | 46 |
| Calibration PICP | 92% |
| Calibration MPIW | 54.1834 cycles |
| qhat sample SD (200 draws) | 0.4908 |
| Excluded calibration engines | 0 |

Calibration coverage is descriptive and does not constitute
independent test performance.

The final model, five fold-models and conformal parameters
are frozen with SHA-256 integrity verification.

### 7.9 FD004 Calibration Diagnostics (Revision 9)

A read-only diagnostic investigation was performed on
calibration engines 17, 105 and 185.

| Engine | Actual RUL | Predicted RUL |
|---|---:|---:|
| 17 | 85 | 122.97 |
| 105 | 84 | 121.18 |
| 185 | 44 | 119.76 |

All 1,990 development out-of-fold endpoints were examined.

Among the 947 endpoints with predicted RUL of at least
115 cycles, none had an actual RUL of 50 cycles or less.
The minimum actual RUL within this group was 76 cycles.

Engine 185 exhibited an abrupt multivariate sensor change
between cycles 196 and 197 without a change in operating regime.

All 17 selected sensors showed changes outside the observed
ranges of the corresponding RUL-matched development windows.

The conformal interval for engine 185 was [86.37, 125] cycles.
Neither escalation condition was triggered.

These findings indicate an atypical sensor trajectory but
do not establish a specific fault mode or causal mechanism.

No model modification, recalibration or calibration-driven
method selection was performed.

Detailed results and visualizations are available in
`r9_1_calibration_diagnostics/`.

The Revision 9 findings were approved by the supervisor
before the official FD004 test evaluation in Revision 10.

### 7.10 FD004 Official Test Performance (Revision 10)

The evaluation protocol was pre-registered in
`test_protocol.json` before official test access.

The original Revision 8 frozen artifacts were verified
and used for the single official test evaluation.

| Metric | Result |
|---|---:|
| Selected Model | LSTM / tuned 2 |
| Evaluated Engines | 248 |
| Excluded Engines | 0 |
| RMSE | 15.2210 |
| MAE | 10.9547 |
| R² | 0.8746 |
| NASA Score | 1322.6684 |
| PICP | 95.16% |
| MPIW | 54.4983 cycles |
| Critical Engines | 79 |
| Escalated Engines | 132 |
| Missed Critical Engines | 0 |
| False Alarms | 53 |
| Escalation Rate | 53.23% |

#### Statistical Evaluation

| Metric | 95% Bootstrap Confidence Interval |
|---|---:|
| RMSE | 13.4241–16.9108 |
| MAE | 9.6154–12.2238 |
| R² | 0.8362–0.9071 |
| NASA Score | 870.6487–1858.9728 |
| PICP | 92.34%–97.58% |
| MPIW | 50.8491–58.0863 |

Confidence intervals are estimated using 2,000 engine-level
bootstrap repetitions with seed 42.

All 11 engines with histories shorter than 30 cycles
were included through first-row left padding.

The combined escalation rule detected all 79 critical
engines in the evaluated test sample.

The high-uncertainty rule added two false alarms relative
to the warning-only rule, without detecting additional
critical engines.

No model or threshold modifications were performed
after official test access.

### 7.11 FD001 vs FD004 Comparative Evaluation

| Metric | FD001 | FD004 |
|---|---:|---:|
| Selected Model | XGBoost / tuned 4 | LSTM / tuned 2 |
| CV RMSE | 15.77 ± 1.72 | 13.76 ± 0.78 |
| Calibration RMSE | 14.7033 | 21.7479 |
| Calibration PICP | 95% | 92% |
| Calibration MPIW | 40.5178 | 54.1834 |
| Official Test Engines | 100 | 248 |
| Official Test RMSE | 13.0484 | 15.2210 |
| Official Test MAE | 9.5950 | 10.9547 |
| Official Test R² | 0.8940 | 0.8746 |
| Official Test PICP | 96% | 95.16% |
| Official Test MPIW | 43.1448 | 54.4983 |
| Critical Engines | 30 | 79 |
| Missed Critical Engines | 0 | 0 |
| Escalation Rate | 49% | 53.23% |

Both implementations achieve empirical marginal coverage
above the nominal 90% target in their respective test samples.

The comparison uses previously approved FD001 results
and the single official FD004 evaluation of Revision 10.

The full CV, calibration and test comparison is available in
`cmapss_results_fd004/official_test/fd001_fd004_comparison.csv`.
---

## 8. Exported Packages & Artifacts

The repository separates the portable v3.1 deployment package from the scientific results and frozen v3 artifacts.

Revision 8 updates portability and CV reporting without model retraining, recalibration, or new official test evaluation.

### 8.1 Agent 1 Deployment Package

**Directory:** `agent1_cmapss_package_v3/`

**Artifact Version:** v3.1

The package contains the components required to execute Agent 1 independently, without retraining the predictive model or running the original notebook.

#### Package Contents

| Component | Description |
|---|---|
| `model.json` | Frozen XGBoost point prediction model in native JSON format. |
| `scaler.json` | Fitted preprocessing means and scales. |
| `fold_models/` | Five XGBoost models with corresponding JSON scalers. |
| `model_metadata.json` | Model configuration and experimental metadata. |
| `difficulty.json` | Smooth difficulty function parameters. |
| `conformal.json` | Frozen conformal calibration parameters. |
| `agent1_config.json` | Agent 1 escalation configuration. |
| `integrity_hashes.json` | SHA-256 artifact integrity hashes. |
| `migration_parity.json` | Verification of identical predictions after migration. |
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

The package accepts operational data from a single engine with at least 30 consecutive operating cycles.

#### Deployment Verification

| Verification | Result |
|---|---|
| Migration prediction parity | Maximum absolute difference = 0 |
| Calibration engines | 20 |
| Calibration windows | 3,545 |
| Models verified | 6/6 |
| Python 3.11 regression tests | 9/9 PASSED |
| Python 3.12 regression tests | 9/9 PASSED |
| Regression tests after R8.3 (Python 3.12) | 9/9 PASSED |

The v3.1 package uses native XGBoost JSON models and JSON scalers without requiring pickle, joblib, dill, scikit-learn, or TensorFlow at runtime.

The migration preserves all fitted parameters, calibration parameters, predictions and escalation decisions.

Supporting test logs are available in `python_compatibility_tests/`.

### 8.2 Scientific Results Package

**Directory:** `cmapss_results_v3/`

The scientific results package contains experimental outputs, statistical evaluations, frozen artifacts and publication-oriented visualizations.

#### Package Contents

| Component | Description |
|---|---|
| `cross_validation/` | Model comparisons, hyperparameter optimization and development results. |
| `official_test/` | Previously evaluated engine-level predictions, metrics and bootstrap results. |
| `frozen_artifacts/` | Frozen v3 models, scalers, conformal configuration and integrity records. |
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

Unlike the deployment package, the scientific results package is intended for experimental analysis and scientific reporting.

CV standard deviations follow the sample SD convention (`ddof=1`).

Supporting documentation for the R8.3 reporting correction is available in `cv_sd_standardization/`.

### 8.3 FD004 Scientific Results

**Directory:** `cmapss_results_fd004/`

The folder contains the development, calibration,
original frozen artifacts and official test results.

| Component | Description |
|---|---|
| `CV_results/` | Nested preprocessing, model selection and conformal calibration. |
| `fd004_frozen_draft/` | Original Revision 8 frozen LSTM models and associated configuration. |
| `figures/` | Development and calibration visualizations. |
| `official_test/` | Revision 10 official test evaluation and comparative results. |
| `README.md` | Folder documentation. |

The original frozen artifacts were preserved unchanged
throughout Revision 10.

### 8.4 FD004 Reproducibility Verification (Revision 9)

A complete notebook restart and sequential execution
was performed in a separate output directory.

| Verification | Result |
|---|---|
| Sequential code-cell execution | 46/46 |
| Saved execution errors | 0 |
| Signature-verified CV checkpoints | 165/165 |
| Frozen artifact integrity | 23/23 in each archive |
| Frozen files byte agreement | 16/23 |
| Model weights agreement | 6/6 |
| CV results agreement | 53/53 |
| Conformal parameters | IDENTICAL |
| PNG figures agreement | 8/8 |

The 165 cross-validation runs were resumed from verified
checkpoints rather than trained from scratch.

The final model and five fold-models were refitted and serialized.

Differences in the outer Keras file hashes originate from
serialization metadata and runtime-specific object identifiers.
All six internal model weight files remain byte-identical.

The original Revision 8 frozen artifacts remain the
authoritative reference.

Supporting documentation:

- `r9_1_calibration_diagnostics/`: Calibration case analysis.
- `r9_3_reproducibility/`: Reproducibility scripts and verification reports.

The approved FD001 implementation remains unchanged.

The original Revision 8 frozen artifacts were retained
and subsequently used for the official test evaluation
of Revision 10.

Standalone FD004 deployment remains future work.
### 8.5 FD004 Official Test Artifacts (Revision 10)

**Directory:** `cmapss_results_fd004/official_test/`

The exported results include:

- Pre-registered evaluation protocol and integrity records.
- Engine-level predictions and escalation decisions.
- Regression and conformal uncertainty metrics.
- Coverage analysis by RUL band.
- Short-history evaluation.
- Bootstrap confidence intervals.
- FD001–FD004 comparative evaluation.
- Six scientific figures in PNG, PDF and SVG formats.

All 38 exported files were verified using SHA-256 hashes.
---

## 9. Repository Structure & Usage
### 9.1 Repository Structure

```text
Agent_1_C-MAPSS/
|
|-- Agent_1_C-MAPSS.ipynb
|-- Agent_1_C-MAPSS_FD004.ipynb
|-- cmapss_common.py
|-- README.md
|-- RESPONSE_TO_PROFESSOR.md
|-- test_protocol.json
|
|-- Data/
|   |-- Data_001/
|   |-- Data_002/
|   |-- Data_003/
|   |-- Data_004/
|
|-- agent1_cmapss_package_v3/
|   |-- README.md
|   |-- model.json
|   |-- scaler.json
|   |-- model_metadata.json
|   |-- difficulty.json
|   |-- conformal.json
|   |-- agent1_config.json
|   |-- fold_models/
|   |-- migration_parity.json
|   |-- integrity_hashes.json
|   |-- predict.py
|   |-- test_agent.py
|   |-- reference_cases.json
|   |-- requirements.txt
|   |-- __pycache__/
|
|-- cmapss_results_v3/
|   |-- cross_validation/
|   |   |-- cap_ablation/
|   |   |-- hyperparameter_search/
|   |   |-- revision7_staging/
|   |-- figures/
|   |-- frozen_artifacts/
|   |   |-- fold_models/
|   |-- official_test/
|   |-- final_metrics.json
|   |-- README.md
|
|-- cmapss_results_fd004/
|   |-- CV_results/
|   |-- fd004_frozen_draft/
|   |   |-- final/
|   |   |-- fold_models/
|   |   |   |-- fold_1/
|   |   |   |-- fold_2/
|   |   |   |-- fold_3/
|   |   |   |-- fold_4/
|   |   |   |-- fold_5/
|   |   |-- integrity_hashes.json
|   |   |-- point_model_hashes.json
|   |   |-- run_metadata.json
|   |-- figures/
|   |-- README.md
|
|-- cmapss_results_fd004_official_test/
|   |-- official_test/
|   |   |-- figures/
|   |   |-- README.md
|   |   |-- test_protocol.json
|   |   |-- pretest_integrity.json
|   |   |-- model_preflight.json
|   |   |-- test_access_started.json
|   |   |-- test_inference_evidence.json
|   |   |-- predictions_before_labels.csv
|   |   |-- test_predictions.csv
|   |   |-- test_metrics.csv
|   |   |-- test_coverage_by_band.csv
|   |   |-- test_escalation_metrics.csv
|   |   |-- test_escalation_reason_counts.csv
|   |   |-- test_missed_critical_engines.csv
|   |   |-- test_false_alarm_engines.csv
|   |   |-- test_short_history_metrics.csv
|   |   |-- test_short_history_predictions.csv
|   |   |-- bootstrap_results.csv
|   |   |-- bootstrap_confidence_intervals.csv
|   |   |-- fd001_fd004_comparison.csv
|   |   |-- comparison_notes.json
|   |   |-- integrity_hashes.json
|
|-- python_compatibility_tests/
|   |-- README.md
|   |-- test_log_py312.txt
|   |-- test_log_conversion_env.txt
|   |-- test_log_v31_py311.txt
|   |-- test_log_v31_py312.txt
|
|-- cv_sd_standardization/
|   |-- README.md
|   |-- R83_reporting_check.json
|   |-- update_fd001_r83.py
|
|-- r9_1_calibration_diagnostics/
|   |-- README.md
|   |-- analyze_fd004_r91.py
|   |-- r91_oof_summary.csv
|   |-- r91_case_summary.csv
|   |-- r91_regime_counts.csv
|   |-- r91_sensor_change_summary.csv
|   |-- r91_unit185_transition.csv
|   |-- r91_case_analysis.png
|   |-- r91_case_analysis.pdf
|   |-- r91_case_analysis.svg
|   |-- r91_integrity_check.json
|
|-- r9_3_reproducibility/
|   |-- README.md
|   |-- verify_fd004_r93.py
|   |-- r93_comparison.json
|   |-- r93_notebook_execution_check.json
|
|-- agent3_draft/
|   |-- cost_policy_v1.py
```

### Repository Components

| Component | Description |
|---|---|
| `Agent_1_C-MAPSS.ipynb` | FD001 development, calibration and official test evaluation. |
| `Agent_1_C-MAPSS_FD004.ipynb` | FD004 development, nested cross-validation, calibration and official test evaluation. |
| `cmapss_common.py` | Shared methodological functions for both notebooks. |
| `Data/` | NASA C-MAPSS datasets. |
| `agent1_cmapss_package_v3/` | Portable FD001 deployment package, artifact version v3.1. |
| `cmapss_results_v3/` | FD001 experimental results, frozen artifacts and official test evaluation. |
| `cmapss_results_fd004/` | FD004 development and calibration results and original Revision 8 frozen artifacts. |
| `cmapss_results_fd004_official_test/` | Revision 10 official FD004 test results, bootstrap confidence intervals, escalation analysis and FD001–FD004 comparative evaluation. |
| `python_compatibility_tests/` | Python compatibility and regression test logs. |
| `cv_sd_standardization/` | R8.3 cross-validation reporting correction and verification. |
| `r9_1_calibration_diagnostics/` | FD004 calibration case analysis and diagnostic visualizations. |
| `r9_3_reproducibility/` | FD004 notebook execution and artifact reproducibility verification. |
| `agent3_draft/` | Research draft for future cost-based maintenance decisions. |
| `test_protocol.json` | Pre-registered FD004 official test evaluation protocol. |
| `README.md` | Project documentation. |
| `RESPONSE_TO_PROFESSOR.md` | Methodological revisions and verification results. |

### 9.2 Notebook Execution

Both notebooks use Google Colab and the shared
`cmapss_common.py` module.

**FD001:**

- `Agent_1_C-MAPSS.ipynb`
- `train_FD001.txt`
- `test_FD001.txt`
- `RUL_FD001.txt`
- `cmapss_common.py`

**FD004:**

- `Agent_1_C-MAPSS_FD004.ipynb`
- `train_FD004.txt`
- `test_FD004.txt`
- `RUL_FD004.txt`
- `cmapss_common.py`
- `test_protocol.json`
- Original Revision 8 frozen artifact archive.

Official test evaluation has already been completed
for both datasets.

The notebooks document the completed experimental workflows.
The approved frozen artifacts must remain unchanged.

The official FD004 test evaluation must not be repeated.

### 9.3 Standalone Execution (FD001)

Navigate to the deployment directory:

```bash
cd agent1_cmapss_package_v3
```

Install the required dependencies:

```bash
python -m pip install -r requirements.txt
```

Execute the automated regression tests:

```bash
python -m unittest -v test_agent.py
```

Generate a prediction using an engine input CSV:

```bash
python predict.py example_engine.csv
```

The input CSV must contain the required operational features
for a single engine with at least 30 consecutive cycles.

The standalone FD001 package does not require model retraining
or execution of the original notebook.

Successful execution has been verified in clean Python 3.11
and Python 3.12 environments.

---
## 10. Scientific Limitations & Future Work

### 10.1 Scientific Limitations

- Official test evaluation has been completed for FD001 and FD004.
- The RUL cap of 125 cycles defines a modified prediction objective.
- The calibration sets contain 20 engines for FD001 and 50 engines for FD004.
- Overlapping windows introduce statistical dependence.
- FD004 uses nested preprocessing selection with an XGBoost proxy rather than the final LSTM architecture.
- Fold-model disagreement is an uncertainty proxy, not a complete measure of epistemic uncertainty.
- Conformal prediction provides marginal coverage under exchangeability assumptions, not conditional coverage guarantees.
- Cross-validation variability includes dependent fold and seed runs.
- The official FD001 test set was previously examined during earlier revisions.
- FD004 calibration engine 185 illustrates the risk of confident overestimation under atypical sensor trajectories.
- FD004 test coverage in the 75–100 RUL band is below the nominal 90% target.
- The short-history subgroup contains only 11 engines and has limited actual capped RUL variability.
- Zero missed critical engines in the evaluated test samples does not guarantee zero missed critical engines in future applications.
- Escalation thresholds have not been optimized using maintenance costs.
- Revision 9 reproducibility verification reused verified CV checkpoints.
- Real-world industrial deployment has not been validated.

### 10.2 Future Work

- Standalone FD004 deployment and unified prediction interface.
- Investigation of out-of-distribution sensor trajectories.
- Experimental extensions to FD002 and FD003.
- Development of Agent 2 for fault diagnosis.
- Development of Agent 3 for cost-sensitive maintenance decisions.
- Integration and evaluation of the multi-agent predictive maintenance framework.
- Validation under real-world industrial conditions.

---


