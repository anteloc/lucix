"""Confidence intervals for metrics computed per document.

Chunks from one document are correlated, so intervals resample documents, not chunks: compute the metric
for each document, then bootstrap the mean of those values (scipy.stats.bootstrap, 95%, BCa).
"""

import numpy as np
from scipy.stats import bootstrap


def mean_ci(values) -> tuple[float, float, float]:
    """(mean, low, high) of the per-document values, NaNs dropped."""
    v = np.asarray([x for x in values if not np.isnan(x)], dtype=float)
    if len(v) < 2 or np.all(v == v[0]):
        return float(v.mean()), float(v.mean()), float(v.mean())
    ci = bootstrap((v,), np.mean, confidence_level=0.95, n_resamples=5000, random_state=0).confidence_interval
    return float(v.mean()), float(ci.low), float(ci.high)


def fmt(values, digits: int = 2) -> str:
    """'0.83 [0.78, 0.87]' for a list of per-document values."""
    m, lo, hi = mean_ci(values)
    return f"{m:.{digits}f} [{lo:.{digits}f}, {hi:.{digits}f}]"
