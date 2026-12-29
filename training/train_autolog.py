import mlflow
import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import train_test_split

mlflow.set_tracking_uri("sqlite:///mlflow.db")
mlflow.set_experiment("beton-resistance")
# MLflow note seul les paramètres, les métriques et le modèle
mlflow.sklearn.autolog(serialization_format="cloudpickle")

df = pd.read_csv("data/beton_data.csv")
X_train, X_test, y_train, y_test = train_test_split(
    df.drop(columns=["resistance"]), df["resistance"],
    test_size=0.2, random_state=42)

with mlflow.start_run(run_name="essai-auto"):
    modele = RandomForestRegressor(n_estimators=200, max_depth=10, random_state=42)
    modele.fit(X_train, y_train)
    print("R2 sur le test :", round(modele.score(X_test, y_test), 3))