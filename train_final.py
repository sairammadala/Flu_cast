import argparse
import json
import os
import time
from pathlib import Path

import numpy as np
import pandas as pd

from flucast.fetch.fluview import get_ilinet_states
from flucast.fetch.weather import get_weekly_weather
from flucast.features.make_features import add_holidays, add_lagged_targets, add_time_features, add_weather_lags
import xgboost as xgb
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score


def make_thresholds(y_train: pd.Series):
    q_lo, q_hi = y_train.quantile([0.60, 0.85]).tolist()
    return {"low_hi": q_lo, "med_hi": q_hi}


def prepare_dataset(states, epi_from, epi_to):
    ilinet = get_ilinet_states((epi_from, epi_to), states=tuple(states))
    state_to_city = {"MD": "Baltimore_MD", "DC": "Washington_DC", "VA": "Washington_DC", "PA": "Baltimore_MD"}
    ilinet["region"] = ilinet["region"].map(state_to_city).fillna("Baltimore_MD")

    epiweeks = sorted(ilinet["epiweek"].unique())
    wdfs = [get_weekly_weather(r, epiweeks) for r in ilinet["region"].unique()]
    weather = pd.concat(wdfs, ignore_index=True)

    df = ilinet.merge(weather.rename(columns={"city": "region"}), on=["region", "epiweek"], how="left")
    df = add_time_features(df)
    df = add_holidays(df)
    df = add_lagged_targets(df, "region")
    df = add_weather_lags(df, "region")
    df = df.dropna(subset=["wili", "wili_lag1", "tavg"])  # minimal sanity
    return df


def train_full_xgb(df: pd.DataFrame, feature_cols):
    if xgb is None:
        raise RuntimeError("xgboost is required for final model artifacts. Please install xgboost.")
    tr = df.dropna(subset=feature_cols + ["wili"]).copy()
    dtr = xgb.DMatrix(tr[feature_cols], label=tr["wili"])
    params = dict(
        objective="reg:squarederror",
        max_depth=6,
        eta=0.05,
        subsample=0.9,
        colsample_bytree=0.9,
        min_child_weight=2,
        reg_lambda=1.0,
        nthread=0,
    )
    model = xgb.train(params, dtr, num_boost_round=1000)
    yhat = model.predict(dtr)
    mae = float(mean_absolute_error(tr["wili"], yhat))
    rmse = float(np.sqrt(mean_squared_error(tr["wili"], yhat)))
    r2 = float(r2_score(tr["wili"], yhat))
    metrics = {"MAE": mae, "RMSE": rmse, "R2": r2}
    return model, metrics


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--states", default="MD,DC,VA,PA")
    ap.add_argument("--epi_from", default="201640")
    ap.add_argument("--epi_to", default="202545")
    ap.add_argument("--out_dir", default="artifacts/prod")
    args = ap.parse_args()

    states = [s.strip() for s in args.states.split(",") if s.strip()]
    Path(args.out_dir).mkdir(parents=True, exist_ok=True)

    print("[1/4] Preparing dataset...")
    df = prepare_dataset(states, args.epi_from, args.epi_to)

    print("[2/4] Building features list...")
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
    df = df.dropna(subset=feature_cols + ["wili"])  # ensure clean

    print("[3/4] Training XGBoost on all history...")
    model, fit_metrics = train_full_xgb(df, feature_cols)

    print("[4/4] Freezing thresholds & saving artifacts...")
    thr = make_thresholds(df["wili"])
    model.save_model(os.path.join(args.out_dir, "model_xgb.json"))
    with open(os.path.join(args.out_dir, "feature_cols.json"), "w") as f:
        json.dump(feature_cols, f, indent=2)
    with open(os.path.join(args.out_dir, "risk_thresholds.json"), "w") as f:
        json.dump(thr, f, indent=2)
    meta = {
        "built_at_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "states": states,
        "epi_from": args.epi_from,
        "epi_to": args.epi_to,
        "lib_versions": {"pandas": pd.__version__},
        "train_metrics_on_full_fit": fit_metrics,
    }
    with open(os.path.join(args.out_dir, "meta.json"), "w") as f:
        json.dump(meta, f, indent=2)

    print("Saved artifacts to:", args.out_dir)
    print("Train fit (sanity):", fit_metrics)


if __name__ == "__main__":
    main()
