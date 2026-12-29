import mlflow
import mlflow.sklearn
import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, r2_score, root_mean_squared_error
from sklearn.model_selection import train_test_split

# Base locale : le fichier mlflow.db à la racine du projet
mlflow.set_tracking_uri("sqlite:///mlflow.db")
mlflow.set_experiment("beton-resistance")

df = pd.read_csv("data/beton_data.csv")
X = df.drop(columns=["resistance"])
y = df["resistance"]
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42)


def lancer_essai(nom, modele, parametres):
    """Entraîne un modèle et enregistre l'essai dans MLflow."""
    with mlflow.start_run(run_name=nom):
        modele.fit(X_train, y_train)
        pred = modele.predict(X_test)
        scores = {
            "mae": mean_absolute_error(y_test, pred),
            "rmse": root_mean_squared_error(y_test, pred),
            "r2": r2_score(y_test, pred),
        }
        mlflow.log_param("algorithme", type(modele).__name__)
        mlflow.log_params(parametres)
        mlflow.log_metrics(scores)
        mlflow.sklearn.log_model(
            modele, name="model", serialization_format="cloudpickle")
        print(nom, {k: round(v, 3) for k, v in scores.items()})


lancer_essai("essai-1", LinearRegression(), {})

p2 = {"n_estimators": 100, "max_depth": 5}
lancer_essai("essai-2", RandomForestRegressor(**p2, random_state=42), p2)

p3 = {"n_estimators": 200, "max_depth": None}
lancer_essai("essai-3", RandomForestRegressor(**p3, random_state=42), p3)