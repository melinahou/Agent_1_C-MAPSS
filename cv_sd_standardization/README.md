# CV Standard Deviation Standardization

This folder documents the R8.3 reporting correction for FD001.

- `update_fd001_r83.py`: One-time script that standardizes CV statistics using sample standard deviation (`ddof=1`).
- `R83_reporting_check.json`: Verification report confirming that the final model selection and eligible candidates remain unchanged.

The selected model remains XGBoost / tuned 4, with CV RMSE of 15.77 ± 1.72 cycles.

No model retraining, recalibration, or new official test evaluation was performed.

The script is retained for reproducibility and refers to the original repository structure before folder renaming.
