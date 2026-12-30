"""Tests automatiques : l'API est appelée sans serveur ni port."""
import os

# app.py lit MODEL_URI à l'import : à définir avant
os.environ["MODEL_URI"] = "api/model"

import pandas as pd
import pytest
from fastapi.testclient import TestClient
from sklearn.metrics import r2_score
from sklearn.model_selection import train_test_split

from api.app import app, model

client = TestClient(app)
MELANGE = {"ciment": 540, "laitier": 0, "cendres": 0, "eau": 162,
           "superplastifiant": 2.5, "gravier": 1040, "sable": 676, "age": 28}


def predire(**changements):
    reponse = client.post("/predict", json=dict(MELANGE, **changements))
    assert reponse.status_code == 200
    return reponse.json()["resistance_mpa"]


def test_health():
    reponse = client.get("/health")
    assert reponse.status_code == 200
    assert reponse.json() == {"status": "ok"}


def test_beton_riche_en_ciment_est_resistant():
    # Les mesures réelles de ce mélange sont entre 60 et 80 MPa
    assert 60 < predire() < 85


def test_resistance_augmente_avec_age():
    assert predire(age=3) < predire(age=28)


@pytest.mark.parametrize("champ, valeur", [
    ("eau", -5), ("age", 400), ("ciment", "abc")])
def test_donnee_invalide_refusee(champ, valeur):
    reponse = client.post("/predict", json=dict(MELANGE, **{champ: valeur}))
    assert reponse.status_code == 422


def test_qualite_du_modele():
    # Même découpage qu'à l'entraînement : données jamais vues par le modèle
    df = pd.read_csv("data/beton_data.csv")
    _, X_test, _, y_test = train_test_split(
        df.drop(columns=["resistance"]), df["resistance"],
        test_size=0.2, random_state=42)
    assert r2_score(y_test, model.predict(X_test)) > 0.85
