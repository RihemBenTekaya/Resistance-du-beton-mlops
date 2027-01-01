# Étape 1 : Python, les bibliothèques et le code (utilisée par Compose)
FROM python:3.11-slim AS base
WORKDIR /app
# Les bibliothèques d'abord : cette couche reste en cache
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY api/app.py .
EXPOSE 8000
CMD ["uvicorn", "app:app", "--host", "0.0.0.0", "--port", "8000"]

# Étape 2 : la même image avec le modèle dedans (CI, GHCR, Kubernetes)
FROM base
COPY api/model/ model/
ENV MODEL_URI=model