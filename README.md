# Prédiction de la résistance du béton

Projet MLOps, École Polytechnique de Sousse, 2026-2027.
Binôme : Hiba Ibraham et Rihem Ben Tekaya.

## Problème

La résistance d'un béton se mesure en laboratoire, souvent après 28 jours.
Le modèle l'estime en MPa à partir de la composition et de l'âge du mélange.

## Données

Concrete Compressive Strength (UCI, CC BY 4.0) : 1005 mélanges après
suppression des doublons, 8 entrées.
https://archive.ics.uci.edu/dataset/165/concrete+compressive+strength

## Chaîne MLOps

```mermaid
flowchart LR
  A[Données] --> B[Entraînement]
  B --> C[MLflow]
  C --> D[Registry : champion]
  D --> E[API FastAPI]
  E --> F[Image Docker]
  F --> G[GitHub Actions et Jenkins]
  G --> H[GHCR]
```

## Résultats

| Essai | MAE | RMSE | R2 |
| --- | --- | --- | --- |
| Régression linéaire | 8,895 | 11,191 | 0,580 |
| Forêt, profondeur 5 | 5,467 | 7,153 | 0,828 |
| **Forêt, profondeur libre** | **3,527** | **5,204** | **0,909** |

## Lancer le projet

```powershell
docker compose -f docker/docker-compose.yml up -d --build
```

MLflow démarre, le modèle est enregistré, puis l'API se lance.

API : http://localhost:8000/docs, MLflow : http://localhost:5000

## Organisation

- data/ : données
- notebooks/ : premier modèle
- training/ : entraînement et suivi MLflow
- registry/ : modèle champion
- api/ : API FastAPI
- tests/ : tests
- ci/ : entraînement dans le pipeline
- docker/ : Dockerfile et Docker Compose
- k8s/ : manifestes Kubernetes
- jenkins/ : serveur Jenkins
- docs/ : réflexion et captures