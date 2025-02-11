"""Drift por PSI (Population Stability Index): < 0,1 estável; > 0,25 mudou bastante."""
import numpy as np

from model import FEATURES


def psi(reference, current, bins: int = 5) -> float:
    edges = np.unique(np.quantile(reference, np.linspace(0, 1, bins + 1)))[1:-1]
    n = len(edges) + 1
    share = lambda x: np.bincount(np.searchsorted(edges, x), minlength=n).clip(0.5) / len(x)
    r, c = share(reference), share(current)
    return float(np.sum((c - r) * np.log(c / r)))


def drift_report(reference, current) -> dict:
    values = {f: round(psi(reference[:, i], current[:, i]), 3) for i, f in enumerate(FEATURES)}
    return {"psi": values, "alerta": [f for f, v in values.items() if v > 0.25]}
