from typing import Callable, Dict, List, Tuple

import numpy as np
import pandas as pd

from .metrics import regression_report


def rolling_backtest(
    df: pd.DataFrame,
    model_fit_fn: Callable,
    feature_cols: List[str],
    horizon: int = 1,
    first_train_end: int = 201940,
    steps: int = 20,
) -> Tuple[pd.DataFrame, Dict[str, float]]:
    """Each step: train up to a cut, predict next week, roll forward."""
    preds = []
    cut = first_train_end
    all_weeks = sorted(df["epiweek"].unique())
    for _ in range(steps):
        train_weeks = [w for w in all_weeks if w <= cut]
        test_week = next((w for w in all_weeks if w > cut), None)
        if test_week is None:
            break
        tr = df[df.epiweek.isin(train_weeks)].dropna(subset=feature_cols + ["wili"])
        te = df[df.epiweek == test_week].dropna(subset=feature_cols)
        if tr.empty or te.empty:
            cut = test_week
            continue
        yhat, mdl = model_fit_fn(tr, te, feature_cols)
        te = te.copy()
        te["y_hat"] = yhat
        te["train_cut"] = cut
        preds.append(te[["region", "epiweek", "wili", "y_hat", "train_cut"]])
        cut = test_week
    out = pd.concat(preds, ignore_index=True) if preds else pd.DataFrame(columns=["region","epiweek","wili","y_hat","train_cut"]) 
    if len(out) == 0:
        return out, {"MAE": float("nan"), "RMSE": float("nan"), "R2": float("nan")}
    reg = regression_report(out["wili"], out["y_hat"])
    return out, reg
