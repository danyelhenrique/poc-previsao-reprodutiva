import os
from pathlib import Path

import numpy as np
from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from pydantic import BaseModel, Field

import databricks
from llm import llm, llm_on
from model import FEATURES, synthetic, train
from monitoring import drift_report
from report import evaluate
from tracking import log_run

app = FastAPI(title="POC previsão reprodutiva (dados sintéticos)")
model, auc = train()
log_run("previsao-reprodutiva", {"auc": auc})


class Matriz(BaseModel):
    paridade: int = Field(ge=1, le=12)
    dias_desmame_cio: int = Field(ge=0, le=60)
    escore_corporal: float = Field(ge=1, le=5)
    temperatura_c: float = Field(ge=-5, le=50)


@app.get("/health")
def health():
    return {"status": "ok", "auc_validacao": round(auc, 3)}


@app.post("/predict")
def predict(m: Matriz):
    x = [[getattr(m, f) for f in FEATURES]]
    p = float(model.predict_proba(x)[0, 1])
    return {"prob_fecundacao": round(p, 3), "alerta": p < 0.6}


@app.post("/explain")
def explain(m: Matriz):
    result = predict(m)
    if not llm_on():
        return {**result, "explicacao": "Defina LLM_BASE_URL para gerar a explicação."}
    text = llm("Explique a previsão a um técnico de granja em até 3 frases. Não invente dados.",
               f"Dados: {m.model_dump()}. Resultado: {result}.")
    return {**result, "explicacao": text}


class Item(BaseModel):
    id: str
    matriz: Matriz


@app.get("/", response_class=HTMLResponse)
def page():
    return Path(__file__).with_name("static.html").read_text(encoding="utf-8")


@app.post("/rank")
def rank(items: list[Item]):
    """Ordena as matrizes da menor para a maior probabilidade, para priorizar o campo."""
    return sorted(({"id": i.id, **predict(i.matriz)} for i in items), key=lambda r: r["prob_fecundacao"])


@app.post("/drift")
def drift(matrizes: list[Matriz]):
    if len(matrizes) < 30:
        raise HTTPException(422, "envie ao menos 30 registros")
    current = np.array([[getattr(m, f) for f in FEATURES] for m in matrizes], dtype=float)
    return drift_report(synthetic()[0], current)


@app.get("/report")
def report():
    return evaluate()


@app.get("/golden")
def golden():
    """Prioriza as matrizes lidas da golden table do Databricks."""
    if not databricks.configured():
        raise HTTPException(503, "configure as variáveis DATABRICKS_*")
    rows = databricks.query(os.getenv("GOLDEN_TABLE", "main.gold.matrizes"))
    return rank([Item(id=str(r["id"]), matriz=Matriz(**{f: r[f] for f in FEATURES})) for r in rows])
