"""Entraîne le champion sans serveur MLflow, pour les pipelines CI/CD."""
import shutil

import mlflow.sklearn
import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import train_test_split

df = pd.read_csv("data/beton_data.csv")
X_train, X_test, y_train, y_test = train_test_split(
    df.drop(columns=["resistance"]), df["resistance"],
    test_size=0.2, random_state=42)

# Mêmes réglages que l'essai-3 ; random_state fixe le résultat
modele = RandomForestRegressor(n_estimators=200, random_state=42)
modele.fit(X_train, y_train)
print("R2 sur le test :", round(modele.score(X_test, y_test), 3))

# save_model refuse un dossier déjà rempli : on supprime l'ancien
shutil.rmtree("api/model", ignore_errors=True)
mlflow.sklearn.save_model(modele, "api/model", serialization_format="cloudpickle")
print("Modèle entraîné et écrit dans api/model/")
