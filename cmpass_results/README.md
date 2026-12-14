
# C-MAPSS FD001 — Experimental Results

This folder contains the final experimental results and scientific visualizations of Agent 1, developed for Remaining Useful Life (RUL) prediction and uncertainty quantification using the NASA C-MAPSS FD001 dataset.

The results are organized into the following directories:

- **cross_validation/** — Model comparisons, hyperparameter optimization, and final model selection.
- **frozen_artifacts/** — Final XGBoost model, preprocessing scaler, conformal calibration parameters, and integrity verification files.
- **official_test/** — Final RUL predictions, performance metrics, prediction intervals, and bootstrap confidence intervals.
- **figures/** — Scientific visualizations covering exploratory analysis, model performance, and uncertainty evaluation.

The **final_metrics.json** file provides a summary of the final evaluation metrics, including MAE, RMSE, R², NASA Score, PICP, and MPIW.

These artifacts support transparent evaluation, reproducibility, and scientific reporting without requiring the full training workflow to be executed.

