"""Testes de desempenho do modelo e da rota /predict.

Os limiares abaixo foram definidos a partir do desempenho no conjunto de teste (notebook, seção 11):
acurácia 0,573, precisão 0,361, recall 0,762 e F1 0,490.

- MIN_RECALL: recall é a métrica principal. Deixei uma folga de cerca de 0,05, que é o desvio-padrão
  observado na validação cruzada, para que pequenas variações de retreino não reprovem o modelo.
- MIN_PRECISION e MIN_F1: ficam acima do modelo trivial que responde sempre "Yes" (precisão 0,269 e
  F1 0,424), que teria recall 1,0 e passaria no teste de recall.
- MIN_ACCURACY: é só uma checagem fraca. Sozinha ela não distingue o modelo dos triviais: o que responde
  sempre "No" tem acurácia 0,731.
"""

import pandas as pd
import pytest
from sklearn.metrics import accuracy_score, f1_score, precision_score, recall_score

from app import app
from model import ARTIFACTS_DIR, load_model, predict

MIN_RECALL = 0.70
MIN_PRECISION = 0.30
MIN_F1 = 0.45
MIN_ACCURACY = 0.50

VALID_STUDENT = {
    "Age": 21,
    "Current_semester": 5,
    "CGPA": 3.2,
    "Cost_without_study": 8000,
    "Gender": "Female",
    "Family_background": "Middle class",
    "Relationship_status": "Single",
    "Marital_status": "Unmarried",
    "Living_style": "Family",
    "friend_circle": "Yes",
    "Home_division": "Dhaka",
}


@pytest.fixture(scope="module")
def model():
    return load_model()


@pytest.fixture(scope="module")
def test_metrics(model):
    X_test = pd.read_csv(ARTIFACTS_DIR / "X_test.csv")
    y_test = pd.read_csv(ARTIFACTS_DIR / "y_test.csv")["Depression"]
    y_pred = model.predict(X_test)
    return {
        "recall": recall_score(y_test, y_pred),
        "precision": precision_score(y_test, y_pred, zero_division=0),
        "f1": f1_score(y_test, y_pred, zero_division=0),
        "accuracy": accuracy_score(y_test, y_pred),
    }


@pytest.fixture
def client():
    return app.test_client()


def test_recall(test_metrics):
    assert test_metrics["recall"] >= MIN_RECALL, (
        f"Recall mínimo ({MIN_RECALL}) não atingido. Recall atual: {test_metrics['recall']}"
    )


def test_precision(test_metrics):
    assert test_metrics["precision"] >= MIN_PRECISION, (
        f"Precisão {test_metrics['precision']:.3f} abaixo do mínimo de {MIN_PRECISION}"
    )


def test_f1(test_metrics):
    assert test_metrics["f1"] >= MIN_F1, f"F1 {test_metrics['f1']:.3f} abaixo do mínimo de {MIN_F1}"


def test_accuracy(test_metrics):
    assert test_metrics["accuracy"] >= MIN_ACCURACY, (
        f"Acurácia {test_metrics['accuracy']:.3f} abaixo do mínimo de {MIN_ACCURACY}"
    )


def test_prediction_format(model):
    result = predict(model, VALID_STUDENT)
    assert set(result) == {"prediction", "label", "probability"}
    assert result["prediction"] in (0, 1)
    assert result["label"] == ("Yes" if result["prediction"] == 1 else "No")
    assert 0 <= result["probability"] <= 1


def test_prediction_without_predict_proba(model):
    class ModelWithoutProba:
        feature_names_in_ = model.feature_names_in_

        def predict(self, features):
            return [1]

    result = predict(ModelWithoutProba(), VALID_STUDENT)
    assert result == {"prediction": 1, "label": "Yes"}


def test_predict_route_valid(client):
    response = client.post("/predict", json=VALID_STUDENT)
    assert response.status_code == 200
    body = response.get_json()
    assert body["label"] in ("No", "Yes")
    assert 0 <= body["probability"] <= 1


@pytest.mark.parametrize(
    "changes",
    [
        {"CGPA": 5},
        {"Age": 90},
        {"Gender": "Other"},
        {"Home_division": "Rio de Janeiro"},
        {"Health_condition": "Good"},
    ],
)
def test_predict_route_invalid(client, changes):
    response = client.post("/predict", json={**VALID_STUDENT, **changes})
    assert response.status_code == 422


def test_predict_route_missing_field(client):
    student = {key: value for key, value in VALID_STUDENT.items() if key != "Age"}
    response = client.post("/predict", json=student)
    assert response.status_code == 422
