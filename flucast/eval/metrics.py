from typing import Dict

import numpy as np
import pandas as pd
from sklearn.metrics import balanced_accuracy_score, mean_absolute_error, mean_squared_error, r2_score


def regression_report(y, yhat) -> Dict[str, float]:
    y = np.asarray(y)
    yhat = np.asarray(yhat)
    mae = mean_absolute_error(y, yhat)
    # Compute RMSE without relying on the 'squared' kwarg for wider compatibility
    mse = mean_squared_error(y, yhat)
    rmse = float(np.sqrt(mse))
    r2 = r2_score(y, yhat)
    return {"MAE": float(mae), "RMSE": float(rmse), "R2": float(r2)}


def classification_report(y_true_bins, y_hat_bins) -> Dict[str, float]:
    return {"balanced_acc": float(balanced_accuracy_score(y_true_bins, y_hat_bins))}
