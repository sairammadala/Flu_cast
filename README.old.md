FluCast: Simple Flu Nowcasting/Forecasting

Overview

This project trains models to predict next-week ILINet weighted ILI (WILI) rates using public data sources and simple features. It includes:

- Data fetching (CDC Delphi FluView, Meteostat) with an offline demo mode
- Feature engineering (lags, seasonality, weather)
- Models: XGBoost (fallback to sklearn), LSTM (fallback to linear), simple stacking
- Rolling-origin backtesting
- FastAPI endpoint to serve a demo forecast

Quick Start

1) Create environment and install deps

- Minimal install to run the offline demo and training:
  - pandas, numpy, scikit-learn, requests, epiweeks, pyarrow
- Full requirements are in `requirements.txt` (optional heavy libs: xgboost, torch, meteostat, fastapi, uvicorn, optuna, etc.).

2) Run training

- Offline mode is enabled by default; training will generate synthetic ILINet and weather data and run fast.
- Outputs will be stored under `artifacts/`.

3) Serve a demo endpoint (optional)

- Starts a FastAPI app and returns the last backtest prediction for a given (region, epiweek).

Project Structure

flucast/
  fetch/       # data acquisition (with offline demo fallback)
  features/    # feature engineering
  models/      # models and stacking
  eval/        # metrics and backtesting
  serve/       # schema for API

Key Files

- train_backtest.py: End-to-end data prep + backtest + artifacts
- fastapi_app.py: Minimal FastAPI app exposing /forecast
- flucast/config.py: Global config; set OFFLINE_DEMO=False to use online APIs

Offline vs Online

- By default, OFFLINE_DEMO=True in `flucast/config.py`, so no network calls are made.
- To use real data, set OFFLINE_DEMO=False. You’ll need network access and recommended packages installed (meteostat, requests, etc.).

How to run

Minimal install for offline training (macOS zsh):

```
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install pandas numpy scikit-learn requests epiweeks pyarrow
```

Run training:

```
python train_backtest.py
```

Inspect metrics:

```
python - << 'PY'
from pathlib import Path
print(Path('artifacts/metrics.json').read_text())
PY
```

Optional: install full requirements and serve API:

```
pip install -r requirements.txt
uvicorn fastapi_app:app --reload --port 8000
```

Notes

- If `xgboost` or `torch` are not installed, code falls back to sklearn regressors and skips LSTM.
- In offline mode, synthetic data is generated deterministically (seeded) for reproducibility.
