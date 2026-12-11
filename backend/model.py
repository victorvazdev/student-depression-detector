"""Carga do pipeline treinado no notebook e geração de previsões."""

from pathlib import Path

import joblib
import pandas as pd

ARTIFACTS_DIR = Path(__file__).resolve().parent / "ml_artifacts"
MODEL_PATH = ARTIFACTS_DIR / "model.joblib"

LABELS = {0: "No", 1: "Yes"}


def load_model(path=MODEL_PATH):
    # O joblib usa pickle, que executa código ao carregar: só carrego o arquivo gerado pelo meu notebook.
    return joblib.load(path)


def predict(model, student):
    """Recebe os atributos de um estudante (dict) e devolve a classe prevista e, se houver, a probabilidade."""
    features = pd.DataFrame([student])[list(model.feature_names_in_)]
    prediction = int(model.predict(features)[0])

    result = {"prediction": prediction, "label": LABELS[prediction]}
    if hasattr(model, "predict_proba"):
        result["probability"] = float(model.predict_proba(features)[0][1])
    return result
