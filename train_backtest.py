import json
import os

import numpy as np
import pandas as pd

from flucast.config import settings
from flucast.eval.backtest import rolling_backtest
from flucast.eval.metrics import classification_report, regression_report
from flucast.features.make_features import (
    add_lagged_targets,
    add_time_features,
    add_holidays,
    add_weather_lags,
    join_weather,
    make_risk_bins,
)
from flucast.fetch.fluview import get_ilinet_states
from flucast.fetch.weather import get_weekly_weather
from flucast.models.lstm_model import fit_predict_lstm
from flucast.models.stack import simple_stack
from flucast.models.xgb_model import fit_predict_xgb


def prepare_dataset():
    ilinet = get_ilinet_states((str(settings.EPIWEEK_START), str(settings.EPIWEEK_END)), states=settings.STATES)
    # Map states to proxy cities
    ilinet = ilinet.copy()
    if ilinet["region"].dtype == object:
        ilinet["region"] = ilinet["region"].str.upper()
    ilinet["region"] = ilinet["region"].map(settings.STATE_TO_CITY)
    ilinet = ilinet.dropna(subset=["region"])  # drop any unmapped regions
    epiweeks = sorted(ilinet["epiweek"].unique())
    wdfs = []
    for c in set(ilinet["region"]):
        wdfs.append(get_weekly_weather(c, epiweeks))
    weather = pd.concat(wdfs, ignore_index=True) if wdfs else pd.DataFrame(columns=["city","epiweek"])  
    df = ilinet.merge(weather.rename(columns={"city": "region"}), on=["region", "epiweek"], how="left")
    df = add_time_features(df)
    df = add_holidays(df)
    df = add_lagged_targets(df, "region")
    df = add_weather_lags(df, "region")
    # Minimal drop; offline synthetic always has tavg
    min_cols = ["wili", "wili_lag1"]
    df = df.dropna(subset=[c for c in min_cols if c in df.columns])
    return df


def model_fit_xgb(tr, te, feats):
    return fit_predict_xgb(tr, te, feats)


def model_fit_lstm(tr, te, feats):
    return fit_predict_lstm(tr, te, feats)


def main():
    os.makedirs("artifacts", exist_ok=True)
    df = prepare_dataset()
    feature_cols = [
        "wili_lag1",
        "wili_lag2",
        "wili_lag3",
        "wili_ma3",
        "wili_wow",
        "tavg",
        "tmin",
        "tmax",
        "prcp",
        "tavg_lag1",
        "prcp_lag1",
        "sin_w",
        "cos_w",
        "is_thanks",
        "is_thanks_pm1",
        "is_thanks_pp1",
        "is_xmas",
        "is_xmas_pm1",
        "is_xmas_pp1",
        "is_newyr",
        "is_newyr_pm1",
        "is_newyr_pp1",
    ]
    feature_cols = [c for c in feature_cols if c in df.columns]
    # Backtests
    xgb_preds, xgb_reg = rolling_backtest(df, model_fit_xgb, feature_cols, first_train_end=201940, steps=40)
    lstm_preds, lstm_reg = rolling_backtest(df, model_fit_lstm, feature_cols, first_train_end=201940, steps=40)

    if len(xgb_preds) == 0 and len(lstm_preds) == 0:
        raise RuntimeError("Backtest produced no predictions. Check data preparation.")

    # Align and stack
    merged = xgb_preds
    if len(lstm_preds) > 0:
        merged = merged.merge(
            lstm_preds[["region", "epiweek", "y_hat"]].rename(columns={"y_hat": "y_hat_lstm"}),
            on=["region", "epiweek"],
            how="inner",
        )
        merged["y_hat_stack"] = simple_stack(merged["y_hat"], merged["y_hat_lstm"])  # type: ignore
    else:
        merged["y_hat_lstm"] = np.nan
        merged["y_hat_stack"] = merged["y_hat"]

    # Continuous metrics
    reg_xgb = regression_report(merged["wili"], merged["y_hat"]) if "y_hat" in merged else {"MAE": np.nan, "RMSE": np.nan, "R2": np.nan}
    reg_lstm = (
        regression_report(merged["wili"], merged["y_hat_lstm"]) if "y_hat_lstm" in merged and merged["y_hat_lstm"].notna().any() else {"MAE": np.nan, "RMSE": np.nan, "R2": np.nan}
    )
    reg_stk = regression_report(merged["wili"], merged["y_hat_stack"]) if "y_hat_stack" in merged else reg_xgb

    # Binning
    y_bins = make_risk_bins(merged["wili"]) if len(merged) else pd.Series([], dtype=int)
    def bins_or_nan(col):
        if col in merged and merged[col].notna().any():
            return make_risk_bins(merged[col])
        return y_bins

    p_bins_xgb = bins_or_nan("y_hat")
    p_bins_lstm = bins_or_nan("y_hat_lstm")
    p_bins_stk = bins_or_nan("y_hat_stack")
    cls_xgb = classification_report(y_bins, p_bins_xgb)
    cls_lstm = classification_report(y_bins, p_bins_lstm)
    cls_stk = classification_report(y_bins, p_bins_stk)

    print("REG:", {"xgb": reg_xgb, "lstm": reg_lstm, "stack": reg_stk})
    print("CLS:", {"xgb": cls_xgb, "lstm": cls_lstm, "stack": cls_stk})

    merged.to_parquet("artifacts/backtest_preds.parquet")
    with open("artifacts/metrics.json", "w") as f:
        json.dump({"reg": {"xgb": reg_xgb, "lstm": reg_lstm, "stack": reg_stk}, "cls": {"xgb": cls_xgb, "lstm": cls_lstm, "stack": cls_stk}}, f, indent=2)


if __name__ == "__main__":
    main()
