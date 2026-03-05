import pandas as pd


def naive_last_week(df: pd.DataFrame) -> pd.DataFrame:
    df = df.sort_values(["region", "epiweek"]).copy()
    df["y_hat"] = df.groupby("region")["wili"].shift(1)
    return df


def moving_average(df: pd.DataFrame, k: int = 3) -> pd.DataFrame:
    df = df.sort_values(["region", "epiweek"]).copy()
    df["y_hat"] = (
        df.groupby("region")["wili"].rolling(k)["wili"].mean().reset_index(level=0, drop=True)
    )
    return df
