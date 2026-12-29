import mlflow

mlflow.set_tracking_uri("sqlite:///mlflow.db")

# RMSE croissante : la plus petite erreur en premier
runs = mlflow.search_runs(
    experiment_names=["beton-resistance"],
    filter_string="metrics.rmse > 0",
    order_by=["metrics.rmse ASC"])

colonnes = ["tags.mlflow.runName", "params.algorithme",
            "metrics.mae", "metrics.rmse", "metrics.r2"]
print(runs[colonnes].round(3).to_string(index=False))

meilleur = runs.iloc[0]
print("\nMeilleur run :", meilleur["tags.mlflow.runName"],
      "| id :", meilleur["run_id"][:8])