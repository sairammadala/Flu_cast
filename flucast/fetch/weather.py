from typing import Iterable, Tuple

import numpy as np
import pandas as pd

from epiweeks import Week

from flucast.config import settings


def epiweek_to_dates(epiweek_int: int):
    y = epiweek_int // 100
    w = epiweek_int % 100
    ew = Week(y, w)
    start = ew.startdate()
    end = ew.enddate()
    return start, end


def _synthetic_weather(city_key: str, epiweeks: Iterable[int]) -> pd.DataFrame:
    rng = np.random.default_rng(abs(hash(city_key)) % (2**32))
    rows = []
    for ew in sorted(map(int, epiweeks)):
        woy = ew % 100
        # Rough mid-Atlantic seasonality (Celsius) and precipitation (mm)
        tavg = 12 + 10 * np.sin(2 * np.pi * (woy - 8) / 52.18) + rng.normal(0, 1.0)
        tmin = tavg - (5 + rng.normal(0, 0.5))
        tmax = tavg + (5 + rng.normal(0, 0.5))
        prcp = max(0.0, rng.gamma(2.0, 2.0) * 0.5)
        rh = np.clip(60 + 10 * np.cos(2 * np.pi * woy / 52.18) + rng.normal(0, 5), 20, 100)
        rows.append(
            {
                "city": city_key,
                "epiweek": int(ew),
                "tavg": float(tavg),
                "tmin": float(tmin),
                "tmax": float(tmax),
                "prcp": float(prcp),
                "rh": float(rh),
            }
        )
    return pd.DataFrame(rows)


def get_weekly_weather(city_key: str, epiweeks: Iterable[int]) -> pd.DataFrame:
    if settings.OFFLINE_DEMO:
        return _synthetic_weather(city_key, epiweeks)

    # Online path (meteostat). If it fails or is unavailable, fallback to synthetic.
    try:
        from meteostat import Daily, Point  # local import to avoid hard dep

        lat, lon = settings.CITY_COORDS[city_key]
        p = Point(lat, lon)
        rows = []
        from datetime import datetime as _dt
        for ew in sorted(map(int, epiweeks)):
            start, end = epiweek_to_dates(int(ew))
            # Meteostat expects datetime, not date
            start_dt = _dt.combine(start, _dt.min.time())
            end_dt = _dt.combine(end, _dt.min.time())
            df = Daily(p, start_dt, end_dt).fetch()
            if df.empty:
                continue
            rows.append(
                {
                    "city": city_key,
                    "epiweek": int(ew),
                    "tavg": float(df["tavg"].mean()),
                    "tmin": float(df["tmin"].min()),
                    "tmax": float(df["tmax"].max()),
                    "prcp": float(df["prcp"].sum()),
                    "rh": float(df.get("rhum", pd.Series([np.nan])).mean()),
                }
            )
        return pd.DataFrame(rows)
    except Exception:
        return _synthetic_weather(city_key, epiweeks)
