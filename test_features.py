from fastapi.testclient import TestClient

from api import app
from model import synthetic
from monitoring import drift_report

client = TestClient(app)


def matriz(dias, temp):
    return {"paridade": 3, "dias_desmame_cio": dias, "escore_corporal": 3.0, "temperatura_c": temp}


def test_ranking_poe_o_pior_primeiro():
    r = client.post("/rank", json=[{"id": "boa", "matriz": matriz(5, 24)}, {"id": "ruim", "matriz": matriz(14, 36)}]).json()
    assert r[0]["id"] == "ruim"


def test_drift_detecta_calor():
    ref = synthetic()[0]
    quente = ref.copy()
    quente[:, 3] += 8
    assert drift_report(ref, ref)["alerta"] == []
    assert drift_report(ref, quente)["alerta"] == ["temperatura_c"]


def test_relatorio_e_pagina():
    assert client.get("/report").json()["auc"] > 0.6
    assert "prioridade" in client.get("/").text
    assert client.post("/drift", json=[matriz(5, 24)]).status_code == 422
