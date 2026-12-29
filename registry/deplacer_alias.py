import mlflow
from mlflow import MlflowClient

mlflow.set_tracking_uri("sqlite:///mlflow.db")
client = MlflowClient()
NOM = "beton-model"

# 1. Enregistrer l'essai-2 comme nouvelle version
run = mlflow.search_runs(
    experiment_names=["beton-resistance"],
    filter_string="tags.mlflow.runName = 'essai-2'").iloc[0]
nouvelle = mlflow.register_model(f"runs:/{run['run_id']}/model", NOM).version

# 2. Déplacer l'alias, puis revenir au vrai champion
actuel = client.get_model_version_by_alias(NOM, "champion").version
for version in (nouvelle, actuel):
    client.set_registered_model_alias(NOM, "champion", version)
    lu = client.get_model_version_by_alias(NOM, "champion").version
    print("champion -> version", lu)