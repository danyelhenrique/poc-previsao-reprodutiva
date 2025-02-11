from fastapi.testclient import TestClient

from api import app, auc

client = TestClient(app)


def predict(dias, escore, temp):
    body = {"paridade": 3, "dias_desmame_cio": dias, "escore_corporal": escore, "temperatura_c": temp}
    return client.post("/predict", json=body).json()["prob_fecundacao"]


def test_modelo_melhor_que_acaso():
    assert auc > 0.65


def test_condicoes_ruins_reduzem_a_probabilidade():
    assert predict(5, 3.0, 24) > predict(13, 1.8, 34)


def test_entrada_invalida():
    assert client.post("/predict", json={"paridade": 0}).status_code == 422
