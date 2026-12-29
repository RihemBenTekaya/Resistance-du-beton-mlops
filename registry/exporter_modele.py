import shutil

import mlflow
import mlflow.sklearn

mlflow.set_tracking_uri("sqlite:///mlflow.db")
modele = mlflow.sklearn.load_model("models:/beton-model@champion")

# save_model refuse un dossier déjà rempli : on supprime l'ancien
shutil.rmtree("api/model", ignore_errors=True)
mlflow.sklearn.save_model(modele, "api/model", serialization_format="cloudpickle")
print("Champion exporté dans api/model/")