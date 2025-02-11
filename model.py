"""Prevê a chance de fecundação de uma matriz. Dados 100% sintéticos."""
import numpy as np
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.metrics import roc_auc_score

FEATURES = ["paridade", "dias_desmame_cio", "escore_corporal", "temperatura_c"]


def synthetic(n: int = 6000, seed: int = 42):
    rng = np.random.default_rng(seed)
    paridade = rng.integers(1, 9, n)
    dias = rng.integers(3, 15, n)
    escore = rng.normal(3.0, 0.5, n).clip(1, 5)
    temp = rng.normal(26, 4, n)
    logit = (2.2 - 0.22 * (dias - 5).clip(0) - 0.9 * np.abs(escore - 3)
             - 0.10 * (temp - 27).clip(0) - 0.15 * (paridade - 5).clip(0))
    y = rng.random(n) < 1 / (1 + np.exp(-logit))
    return np.column_stack([paridade, dias, escore, temp]), y


def train():
    X, y = synthetic()
    cut = int(len(y) * 0.8)  # separa o final como validação
    model = HistGradientBoostingClassifier(max_depth=3, learning_rate=0.05, random_state=42)
    model.fit(X[:cut], y[:cut])
    auc = roc_auc_score(y[cut:], model.predict_proba(X[cut:])[:, 1])
    return model, float(auc)
