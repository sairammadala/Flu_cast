import numpy as np
from typing import Callable


def simple_stack(yhat_xgb, yhat_lstm, w=(0.6, 0.4)):
    return w[0] * np.asarray(yhat_xgb) + w[1] * np.asarray(yhat_lstm)


def calibrate_to_bins(y_cont, y_true_cont) -> Callable[[np.ndarray], np.ndarray]:
    try:
        from sklearn.isotonic import IsotonicRegression
    except Exception:
        # Fallback: identity mapping
        return lambda x: x

    iso = IsotonicRegression(out_of_bounds="clip")
    iso.fit(np.asarray(y_cont), np.asarray(y_true_cont))

    def f(x):
        return iso.transform(x)

    return f
