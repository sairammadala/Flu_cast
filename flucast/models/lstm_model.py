from typing import List, Tuple

import numpy as np
import pandas as pd


class _TorchUnavailable(Exception):
    pass


def _try_import_torch():
    try:
        import torch  # noqa: F401
        import torch.nn as nn  # noqa: F401
        return True
    except Exception:
        return False


def _fit_predict_torch_lstm(train_df, test_df, features: List[str], target: str = "wili", win: int = 4, epochs: int = 40, lr: float = 1e-3):
    import torch
    import torch.nn as nn

    class LSTMReg(nn.Module):
        def __init__(self, in_dim, hidden=64, layers=1):
            super().__init__()
            self.lstm = nn.LSTM(in_dim, hidden, num_layers=layers, batch_first=True)
            self.fc = nn.Linear(hidden, 1)

        def forward(self, x):
            out, _ = self.lstm(x)
            out = out[:, -1, :]
            return self.fc(out)

    def to_sequences(df, features, target="wili", win=4):
        xs, ys = [], []
        for _, g in df.groupby("region"):
            g = g.sort_values("epiweek")
            X = g[features].values
            y = g[target].values
            for i in range(win, len(g)):
                xs.append(X[i - win : i])
                ys.append(y[i])
        X = np.stack(xs)
        y = np.array(ys)
        return X, y

    Xtr, ytr = to_sequences(train_df.dropna(subset=features + [target]), features, target, win)
    xs = []
    for _, g in test_df.groupby("region"):
        h = pd.concat([train_df[train_df.region == g.name], g]).sort_values("epiweek")
        h = h.dropna(subset=features)
        arr = h[features].values
        if len(arr) < win:
            continue
        xs.append(arr[-win:])
    Xte = np.stack(xs) if xs else np.zeros((0, win, len(features)))

    device = "cuda" if torch.cuda.is_available() else "cpu"
    model = LSTMReg(in_dim=len(features)).to(device)
    opt = torch.optim.Adam(model.parameters(), lr=lr)
    loss_fn = nn.MSELoss()
    Xtr_t = torch.tensor(Xtr, dtype=torch.float32, device=device)
    ytr_t = torch.tensor(ytr, dtype=torch.float32, device=device).unsqueeze(1)
    for _ in range(epochs):
        model.train()
        opt.zero_grad()
        pred = model(Xtr_t)
        loss = loss_fn(pred, ytr_t)
        loss.backward()
        opt.step()
    model.eval()
    with torch.no_grad():
        Xte_t = torch.tensor(Xte, dtype=torch.float32, device=device)
        if len(Xte_t) == 0:
            yhat = np.array([])
        else:
            yhat = model(Xte_t).cpu().numpy().ravel()
    return yhat, model


def fit_predict_lstm(train_df, test_df, features: List[str], target: str = "wili") -> Tuple[np.ndarray, object]:
    if _try_import_torch():
        return _fit_predict_torch_lstm(train_df, test_df, features, target)
    # Fallback: simple linear regression on provided features
    from sklearn.linear_model import LinearRegression

    mdl = LinearRegression()
    tr = train_df.dropna(subset=features + [target])
    if tr.empty:
        return np.zeros(len(test_df)), mdl
    mdl.fit(tr[features], tr[target])
    yhat = mdl.predict(test_df[features])
    return yhat, mdl
