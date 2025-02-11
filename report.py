"""Relatório de avaliação: AUC, Brier, calibração e importância das variáveis."""
import numpy as np
from sklearn.inspection import permutation_importance
from sklearn.metrics import brier_score_loss, roc_auc_score

from model import FEATURES, synthetic, train


def evaluate() -> dict:
    model, _ = train()
    X, y = synthetic(2000, seed=99)  # dados que o treino não viu
    p = model.predict_proba(X)[:, 1]
    faixas = np.minimum((p * 5).astype(int), 4)
    calibracao = [
        {"faixa": f"{i*20}-{(i+1)*20}%", "previsto": round(float(p[faixas == i].mean()), 3),
         "observado": round(float(y[faixas == i].mean()), 3), "n": int((faixas == i).sum())}
        for i in range(5) if (faixas == i).any()
    ]
    imp = permutation_importance(model, X, y, n_repeats=5, random_state=0, scoring="roc_auc")
    return {
        "auc": round(float(roc_auc_score(y, p)), 3),
        "brier": round(float(brier_score_loss(y, p)), 3),
        "calibracao": calibracao,
        "importancia": {f: round(float(v), 3) for f, v in zip(FEATURES, imp.importances_mean)},
    }


if __name__ == "__main__":
    import json

    print(json.dumps(evaluate(), indent=2, ensure_ascii=False))
