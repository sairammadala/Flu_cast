import numpy as np
import pandas as pd


def add_time_features(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df["year"] = df["epiweek"] // 100
    df["woy"] = df["epiweek"] % 100
    df["sin_w"] = np.sin(2 * np.pi * df["woy"] / 52.18)
    df["cos_w"] = np.cos(2 * np.pi * df["woy"] / 52.18)
    return df


def add_lagged_targets(df: pd.DataFrame, group_col: str = "region") -> pd.DataFrame:
    df = df.sort_values([group_col, "epiweek"]).copy()
    for L in [1, 2, 3, 4]:
        df[f"wili_lag{L}"] = df.groupby(group_col)["wili"].shift(L)
    df["wili_ma3"] = df.groupby(group_col)["wili"].rolling(3).mean().reset_index(level=0, drop=True)
    df["wili_wow"] = df["wili"] - df["wili_lag1"]
    return df


def join_weather(ilinet_df: pd.DataFrame, weather_df: pd.DataFrame) -> pd.DataFrame:
    w = weather_df.rename(columns={"city": "region"})
    return ilinet_df.merge(w, on=["region", "epiweek"], how="left")


def make_risk_bins(y: pd.Series, method: str = "quantile") -> pd.Series:
    if method == "quantile":
        q = y.quantile([0.6, 0.85]).values
        return pd.cut(y, bins=[-1, q[0], q[1], 100], labels=[0, 1, 2]).astype(int)
    raise ValueError("Unsupported method for risk bins")


def add_weather_lags(df: pd.DataFrame, group_col: str = "region") -> pd.DataFrame:
    """Add 1-week lags for a couple of weather features that help most."""
    df = df.sort_values([group_col, "epiweek"]).copy()
    for col in ["tavg", "prcp"]:
        if col in df.columns:
            df[f"{col}_lag1"] = df.groupby(group_col)[col].shift(1)
    return df


# Rough holiday week-of-year per year (epiweek indices)
HOLI_WEEKS = {
    "thanks": {2017: 47, 2018: 47, 2019: 48, 2020: 48, 2021: 47, 2022: 47, 2023: 47, 2024: 48, 2025: 47},
    "xmas": {2017: 52, 2018: 52, 2019: 52, 2020: 53, 2021: 52, 2022: 52, 2023: 52, 2024: 52, 2025: 52},
    "newyr": {2018: 1, 2019: 1, 2020: 1, 2021: 53, 2022: 52, 2023: 1, 2024: 1, 2025: 1, 2026: 1},
}


def add_holidays(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    for name, table in HOLI_WEEKS.items():
        wk = df["year"].map(table)
        df[f"is_{name}"] = (df["woy"] == wk).astype(int)
        df[f"is_{name}_pm1"] = (df["woy"] == ((wk - 1) % 53)).astype(int)
        df[f"is_{name}_pp1"] = (df["woy"] == ((wk + 1) % 53)).astype(int)
    return df
