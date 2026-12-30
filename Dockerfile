# 1. Image de base : un Linux minimal avec Python 3.11
FROM python:3.11-slim

# 2. Dossier de travail dans l'image
WORKDIR /app

# 3. Les bibliothèques d'abord : cette couche reste en cache
#    tant que requirements.txt ne change pas
COPY requirements.txt .
RUN pip install -r requirements.txt

# 4. Le code et le modèle ensuite (ils changent plus souvent)
COPY api/app.py .
COPY api/model/ model/

# 5. Par défaut, charger le modèle copié dans l'image
ENV MODEL_URI=model

# 6. Port utilisé par l'API (information, ne publie rien)
EXPOSE 8000

# 7. 0.0.0.0 : l'API est joignable depuis l'extérieur du conteneur
CMD ["uvicorn", "app:app", "--host", "0.0.0.0", "--port", "8000"]
