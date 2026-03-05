from typing import List, Tuple

import numpy as np

try:
    import xgboost as xgb  # re-exported for other modules needing Booster
except Exception:  # pragma: no cover - fallback path
    xgb = None  # type: ignore


def fit_predict_xgb(train_df, test_df, features: List[str], target: str = "wili") -> Tuple[np.ndarray, object]:
    """Train XGBoost if available; otherwise fallback to RandomForestRegressor.

    Returns (predictions, model_object)
    """
    if xgb is not None:
        dtr = xgb.DMatrix(train_df[features], label=train_df[target])
        dte = xgb.DMatrix(test_df[features])
        params = dict(
            objective="reg:squarederror",
            max_depth=6,
            eta=0.05,
            subsample=0.9,
            colsample_bytree=0.9,
            min_child_weight=2,
            nthread=0,
            reg_lambda=1.0,
        )
        mdl = xgb.train(params, dtr, num_boost_round=900)
        yhat = mdl.predict(dte)
        return yhat, mdl
    else:
        # Fallback: RandomForest
        from sklearn.ensemble import RandomForestRegressor

        mdl = RandomForestRegressor(n_estimators=300, random_state=42)
        mdl.fit(train_df[features], train_df[target])
        yhat = mdl.predict(test_df[features])
        return yhat, mdl
