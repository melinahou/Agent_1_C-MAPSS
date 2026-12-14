
### Cross-Validation & Hyperparameter Search

This folder contains the results of model evaluation, hyperparameter optimization, and final model selection for Agent 1 on NASA C-MAPSS FD001.

Five-fold engine-level GroupKFold cross-validation is used to evaluate Machine Learning and Deep Learning models, with multiple random seeds for neural networks.

The hyperparameter search results include the tested model configurations, evaluation metrics (MAE, RMSE, R², and NASA Score), and performance comparisons.

Results are summarized using mean performance and standard deviation across cross-validation folds, supporting the selection of the final XGBoost model through a one-standard-deviation selection rule.

