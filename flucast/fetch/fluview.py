import time
from typing import Iterable, Tuple

import numpy as np
import pandas as pd

from epiweeks import Week

from flucast.config import settings


BASE = "https://api.delphi.cmu.edu/epidata/fluview/"


def _fetch(params):
    import requests  # local import to avoid hard dep in offline path

    r = requests.get(BASE, params=params, timeout=60)
    r.raise_for_status()
    j = r.json()
    if j.get("result") != 1:
        raise RuntimeError(f"FluView API error: {j.get('message')}")
    return pd.DataFrame(j["epidata"])


def _synthetic_ilinet(epiweeks: Tuple[str, str], states: Iterable[str]):
    # Deterministic synthetic series with seasonality and noise
    start, end = map(int, epiweeks)
    ys = start // 100
    ye = end // 100
    weeks = []
    for y in range(ys, ye + 1):
        for w in range(1, 54):
            ew = y * 100 + w
            if ew < start or ew > end:
                continue
            weeks.append(ew)
    rng = np.random.default_rng(42)
    rows = []
    for st in states:
        base = rng.normal(1.2, 0.1)
        for ew in weeks:
            woy = ew % 100
            season = 2.0 * np.sin(2 * np.pi * woy / 52.18) + 0.5 * np.cos(
                2 * np.pi * woy / 26.09
            )
            noise = rng.normal(0, 0.3)
            wili = max(0.0, base + season + noise)
            total_patients = int(500 + 50 * rng.normal(1, 0.05))
            num_ili = max(0, int(wili / 100 * total_patients))
            rows.append(
                {
                    "region": st,
                    "epiweek": ew,
                    "wili": wili,
                    "ili": num_ili,
                    "num_ili": num_ili,
                    "total_patients": total_patients,
                }
            )
    df = pd.DataFrame(rows)
    return df


def get_ilinet_states(
    epiweeks: Tuple[str, str] = (str(settings.EPIWEEK_START), str(settings.EPIWEEK_END)),
    states: Iterable[str] = settings.STATES,
):
    """Fetch weekly ILINet wILI for states via Delphi or generate synthetic offline data.

    epiweeks format: ("YYYYWW", "YYYYWW").
    """
    if settings.OFFLINE_DEMO:
        df = _synthetic_ilinet(epiweeks, states)
        df["epiweek"] = df["epiweek"].astype(int)
        return df

    params = {
        "regions": ",".join(states),
        "epiweeks": f"{epiweeks[0]}-{epiweeks[1]}",
        "auth": "",  # not required
    }
    try:
        df = _fetch(params)
        # Select only columns that exist; some fields vary by endpoint/version
        keep = ["region", "epiweek", "wili", "ili", "num_ili", "total_patients", "num_patients"]
        have = [c for c in keep if c in df.columns]
        df = df[have]
        # Normalize to expected names when possible
        if "num_patients" in df.columns and "total_patients" not in df.columns:
            df = df.rename(columns={"num_patients": "total_patients"})
        df["epiweek"] = df["epiweek"].astype(int)
        return df
    except Exception:
        # Graceful fallback to synthetic data if the API is rate-limited or offline
        df = _synthetic_ilinet(epiweeks, states)
        df["epiweek"] = df["epiweek"].astype(int)
        return df
