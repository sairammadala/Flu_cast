import json
import os
from typing import List, Tuple

import numpy as np
import pandas as pd
from epiweeks import Week

from flucast.fetch.fluview import get_ilinet_states
from flucast.fetch.weather import get_weekly_weather
from flucast.features.make_features import add_holidays, add_lagged_targets, add_time_features, add_weather_lags
from flucast.models.xgb_model import xgb
from flucast.config import settings
import requests


def load_artifacts(dirpath: str = "artifacts/prod"):
    if xgb is None:
        raise RuntimeError("xgboost is required to load artifacts. Please install xgboost.")
    booster = xgb.Booster()
    booster.load_model(os.path.join(dirpath, "model_xgb.json"))
    feature_cols = json.load(open(os.path.join(dirpath, "feature_cols.json")))
    thr = json.load(open(os.path.join(dirpath, "risk_thresholds.json")))
    meta = json.load(open(os.path.join(dirpath, "meta.json")))
    return booster, feature_cols, thr, meta


def _next_epiweek(epiweek_int: int) -> int:
    y = epiweek_int // 100
    w = epiweek_int % 100
    try:
        nxt = Week(y, w).addweeks(1)
    except Exception:
        nxt = Week(y + 1, 1)
    return nxt.year * 100 + nxt.week


def _latest_features_for_region(region_key: str, epi_to: int, states=None) -> pd.DataFrame:
    if states is None:
        states = settings.ALL_STATES
    ilinet = get_ilinet_states((str(int(epi_to) - 400), str(epi_to)), states=states)
    # Map each state to its proxy city defined in config (covers all supported states)
    from flucast.services.states import ABBR_TO_CITY
    state_to_city = {abbr: f"{city.split('_')[0]}_{abbr}" for abbr, city in ABBR_TO_CITY.items()}
    ilinet["region"] = ilinet["region"].map(state_to_city).fillna(region_key)
    ilinet = ilinet[ilinet["region"] == region_key]

    epiweeks = sorted(ilinet["epiweek"].unique())
    if not epiweeks:
        return pd.DataFrame()
    wdf = get_weekly_weather(region_key, epiweeks)
    df = ilinet.merge(wdf.rename(columns={"city": "region"}), on=["region", "epiweek"], how="left")
    df = add_time_features(df)
    df = add_holidays(df)
    df = add_lagged_targets(df, "region")
    df = add_weather_lags(df, "region")
    return df.sort_values(["region", "epiweek"]) 


def predict_next_week(region="Baltimore_MD", artifacts_dir="artifacts/prod", states=None):
    if states is None:
        states = settings.ALL_STATES
    booster, feature_cols, thr, meta = load_artifacts(artifacts_dir)
    epi_to = int(meta["epi_to"])

    df = _latest_features_for_region(region, epi_to, states=states)
    if df.empty:
        return None

    last = df[df["epiweek"] == epi_to].copy()
    if last.empty:
        last = df.iloc[[-1]].copy()
        epi_to = int(last["epiweek"].iloc[0])

    nxt = _next_epiweek(epi_to)
    last["epiweek"] = nxt
    last["year"] = last["epiweek"] // 100
    last["woy"] = last["epiweek"] % 100
    last["sin_w"] = np.sin(2 * np.pi * last["woy"] / 52.18)
    last["cos_w"] = np.cos(2 * np.pi * last["woy"] / 52.18)

    dte = xgb.DMatrix(last[feature_cols])
    yhat = float(booster.predict(dte)[0])
    # bins
    bins = [thr["low_hi"], thr["med_hi"]]
    bin_idx = int(np.digitize([yhat], bins=bins)[0])
    risk = ["Low", "Med", "High"][bin_idx]
    return {"region": region, "epiweek": nxt, "wili_pred": yhat, "risk": risk, "meta_epi_to": meta["epi_to"]}


def _open_meteo_7day_daily(lat: float, lon: float) -> List[dict]:
    """Fetch 7-day daily forecast from Open-Meteo (no API key).
    Returns list of dicts: [{date, tavgC, tminC, tmaxC, prcp_mm}].
    """
    url = (
        "https://api.open-meteo.com/v1/forecast?"
        f"latitude={lat}&longitude={lon}"
        "&daily=temperature_2m_max,temperature_2m_min,precipitation_sum"
        "&temperature_unit=celsius&timezone=UTC"
    )
    r = requests.get(url, timeout=20)
    r.raise_for_status()
    j = r.json()
    days = j.get("daily", {})
    dates = days.get("time", [])[:7]
    tmax = days.get("temperature_2m_max", [])[:7]
    tmin = days.get("temperature_2m_min", [])[:7]
    prcp = days.get("precipitation_sum", [])[:7]
    out = []
    for i, d in enumerate(dates):
        mx = tmax[i] if i < len(tmax) else None
        mn = tmin[i] if i < len(tmin) else None
        pv = prcp[i] if i < len(prcp) else 0.0
        tav = None
        if mx is not None and mn is not None:
            tav = (mx + mn) / 2.0
        out.append({"date": d, "tavgC": tav, "tminC": mn, "tmaxC": mx, "prcp_mm": pv})
    return out


def predict_next_week_with_temp_forecast(region="Baltimore_MD", artifacts_dir="artifacts/prod", states=None):
    if states is None:
        states = settings.ALL_STATES
    booster, feature_cols, thr, meta = load_artifacts(artifacts_dir)
    epi_to = int(meta["epi_to"])

    df = _latest_features_for_region(region, epi_to, states=states)
    if df.empty:
        return None

    # Forecast temperatures for the region using configured coordinates
    if region not in settings.CITY_COORDS:
        return predict_next_week(region, artifacts_dir, states)
    lat, lon = settings.CITY_COORDS[region]
    daily = _open_meteo_7day_daily(lat, lon)
    # Aggregate to a weekly proxy
    tavg_vals = [d.get("tavgC") for d in daily if d.get("tavgC") is not None]
    if len(tavg_vals) == 0:
        return predict_next_week(region, artifacts_dir, states)
    tavg_week = float(np.mean(tavg_vals))
    tmin_week = float(np.min([d.get("tminC") for d in daily if d.get("tminC") is not None]))
    tmax_week = float(np.max([d.get("tmaxC") for d in daily if d.get("tmaxC") is not None]))
    prcp_week = float(np.sum([d.get("prcp_mm") or 0.0 for d in daily]))

    last = df[df["epiweek"] == epi_to].copy()
    if last.empty:
        last = df.iloc[[-1]].copy()
        epi_to = int(last["epiweek"].iloc[0])
    nxt = _next_epiweek(epi_to)
    last["epiweek"] = nxt
    last["year"] = last["epiweek"] // 100
    last["woy"] = last["epiweek"] % 100
    last["sin_w"] = np.sin(2 * np.pi * last["woy"] / 52.18)
    last["cos_w"] = np.cos(2 * np.pi * last["woy"] / 52.18)
    # Inject forecast-based weekly weather
    for k, v in {"tavg": tavg_week, "tmin": tmin_week, "tmax": tmax_week, "prcp": prcp_week}.items():
        if k in last.columns:
            last[k] = v

    dte = xgb.DMatrix(last[feature_cols])
    yhat = float(booster.predict(dte)[0])
    bins = [thr["low_hi"], thr["med_hi"]]
    bin_idx = int(np.digitize([yhat], bins=bins)[0])
    risk = ["Low", "Med", "High"][bin_idx]

    # Save forecast bundle
    out_dir = os.path.join(artifacts_dir, "forecasts")
    os.makedirs(out_dir, exist_ok=True)
    json.dump({
        "region": region,
        "epiweek": nxt,
        "wili_pred": yhat,
        "risk": risk,
        "meta_epi_to": meta["epi_to"],
        "daily": daily,
        "weekly_weather_from_forecast": {
            "tavg": tavg_week,
            "tmin": tmin_week,
            "tmax": tmax_week,
            "prcp": prcp_week,
        },
    }, open(os.path.join(out_dir, f"{region}_next_week.json"), "w"), indent=2)

    return {
        "region": region,
        "epiweek": nxt,
        "wili_pred": yhat,
        "risk": risk,
        "meta_epi_to": meta["epi_to"],
        "used_forecast_temp": True,
        "daily": daily,
        "weekly_weather": {"tavg": tavg_week, "tmin": tmin_week, "tmax": tmax_week, "prcp": prcp_week},
    }
