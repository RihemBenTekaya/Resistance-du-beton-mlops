import os

import mlflow
import mlflow.sklearn
import pandas as pd
from fastapi import FastAPI
from pydantic import BaseModel, Field

app = FastAPI(title="API Résistance du béton")

# Configuration : variables d'environnement, avec une valeur par défaut locale
TRACKING_URI = os.getenv("MLFLOW_TRACKING_URI", "sqlite:///mlflow.db")
MODEL_URI = os.getenv("MODEL_URI", "models:/beton-model@champion")

# Le modèle est chargé une seule fois, au démarrage
mlflow.set_tracking_uri(TRACKING_URI)
model = mlflow.sklearn.load_model(MODEL_URI)
print(f"Modèle chargé depuis : {MODEL_URI}")


class Melange(BaseModel):
    """Composition du béton en kg/m3, âge en jours."""
    ciment: float = Field(gt=0, examples=[540])
    laitier: float = Field(ge=0, examples=[0])
    cendres: float = Field(ge=0, examples=[0])
    eau: float = Field(gt=0, examples=[162])
    superplastifiant: float = Field(ge=0, examples=[2.5])
    gravier: float = Field(ge=0, examples=[1040])
    sable: float = Field(ge=0, examples=[676])
    age: int = Field(ge=1, le=365, examples=[28])


@app.get("/health")
def health():
    return {"status": "ko"}


@app.post("/predict")
def predict(melange: Melange):
    ligne = pd.DataFrame([melange.model_dump()])
    # Mêmes colonnes et même ordre qu'à l'entraînement
    ligne = ligne[list(model.feature_names_in_)]
    resistance = float(model.predict(ligne)[0])
    return {"resistance_mpa": round(resistance, 2)}