"""Entraîne le champion et l'enregistre dans le serveur MLflow de Docker Compose."""
import os
import sys

import mlflow
import mlflow.sklearn
import pandas as pd
from mlflow import MlflowClient
from mlflow.exceptions import MlflowException
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, r2_score, root_mean_squared_error
from sklearn.model_selection import train_test_split

NOM = "beton-model"

# Le serveur est joignable depuis le poste grâce au port publié
mlflow.set_tracking_uri(os.getenv("MLFLOW_TRACKING_URI", "http://localhost:5000"))

# Un champion existe déjà : rien à faire
try:
    actuel = MlflowClient().get_model_version_by_alias(NOM, "champion")
    print("Champion déjà présent : version", actuel.version)
    sys.exit()
except MlflowException:
    pass

mlflow.set_experiment("beton-docker")

df = pd.read_csv("data/beton_data.csv")
X_train, X_test, y_train, y_test = train_test_split(
    df.drop(columns=["resistance"]), df["resistance"],
    test_size=0.2, random_state=42)

# Mêmes réglages que l'essai-3, le meilleur des TP2 et TP3
parametres = {"n_estimators": 200, "max_depth": None}
modele = RandomForestRegressor(**parametres, random_state=42)

with mlflow.start_run(run_name="champion-docker"):
    modele.fit(X_train, y_train)
    pred = modele.predict(X_test)
    mlflow.log_params(parametres)
    mlflow.log_metrics({
        "mae": mean_absolute_error(y_test, pred),
        "rmse": root_mean_squared_error(y_test, pred),
        "r2": r2_score(y_test, pred),
    })
    infos = mlflow.sklearn.log_model(
        modele, name="model", registered_model_name=NOM,
        serialization_format="cloudpickle")

version = infos.registered_model_version
MlflowClient().set_registered_model_alias(NOM, "champion", version)
print(f"Version {version} de {NOM} enregistrée avec l'alias champion")
