"""Test manuel : l'API doit déjà tourner sur le port 8000."""
import requests

URL = "http://localhost:8000"
melange = {"ciment": 540, "laitier": 0, "cendres": 0, "eau": 162,
           "superplastifiant": 2.5, "gravier": 1040, "sable": 676, "age": 28}

if __name__ == "__main__":
    print("GET /health ->", requests.get(URL + "/health").json())
    for age in (3, 28):
        r = requests.post(URL + "/predict", json=dict(melange, age=age))
        print(f"POST /predict (âge {age} jours) ->", r.status_code, r.json())
    r = requests.post(URL + "/predict", json=dict(melange, eau=-5))
    print("POST /predict (eau = -5) ->", r.status_code)