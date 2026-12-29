import mlflow
from mlflow import MlflowClient

mlflow.set_tracking_uri("sqlite:///mlflow.db")

# 1. Le meilleur run : la plus petite RMSE
runs = mlflow.search_runs(
    experiment_names=["beton-resistance"],
    filter_string="metrics.rmse > 0",
    order_by=["metrics.rmse ASC"])
meilleur = runs.iloc[0]
print("Meilleur run :", meilleur["tags.mlflow.runName"])

# 2. L'enregistrer dans le registry, puis poser l'alias champion
version = mlflow.register_model(
    f"runs:/{meilleur['run_id']}/model", "beton-model").version
MlflowClient().set_registered_model_alias("beton-model", "champion", version)
print("beton-model@champion -> version", version)