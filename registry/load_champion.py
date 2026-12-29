import mlflow
import mlflow.sklearn
import pandas as pd

mlflow.set_tracking_uri("sqlite:///mlflow.db")
modele = mlflow.sklearn.load_model("models:/beton-model@champion")

melange = pd.DataFrame([{
    "ciment": 540, "laitier": 0, "cendres": 0, "eau": 162,
    "superplastifiant": 2.5, "gravier": 1040, "sable": 676, "age": 28}])
melange = melange[list(modele.feature_names_in_)]
print("Modèle :", type(modele).__name__)
print("Résistance prédite :", round(float(modele.predict(melange)[0]), 1), "MPa")
