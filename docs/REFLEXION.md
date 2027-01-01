# Réflexion — TP2 (Projet : Prédiction de la résistance du béton)

1. **Quel est le meilleur des 3 modèles ? Peut-on le prouver ?**
   -> **Oui.** Grâce à Git, chaque essai est conservé dans un commit distinct sur la branche `develop`, avec son code, ses sorties exécutées et un message explicite (`git log --oneline` et `git diff HEAD~1 HEAD`) :

   | Commit | Essai | Modèle | MAE (MPa) | RMSE (MPa) | R² |
   |---|---|---|---:|---:|---:|
   | `0d6466c` | Essai 1 | `LinearRegression()` | 8.895 | 11.191 | 0.580 |
   | `19f832d` | Essai 2 | `RandomForestRegressor(n_estimators=100, max_depth=5, random_state=42)` | 5.462 | 7.149 | 0.829 |
   | `ec4e04a` | Essai 3 | `RandomForestRegressor(n_estimators=200, random_state=42)` | **3.533** | **5.203** | **0.909** |

   L'**Essai 3** (forêt aléatoire, 200 arbres, profondeur libre, commit `ec4e04a`) est clairement le meilleur des trois modèles sur le jeu de test (RMSE le plus bas à `5.203` MPa et R² le plus élevé à `0.909`). La régression linéaire reste limitée car la relation entre la composition/l'âge du béton et sa résistance n'est pas linéaire, et la forêt de l'Essai 2 est bridée par `max_depth=5`.

2. **Peut-on redonner exactement le modèle de l'Essai 1 ?**
   -> **Oui, pour le code et les données.** Avec la commande :
   ```bash
   git checkout 0d6466c -- notebooks/beton_model.ipynb
   ```
   on retrouve immédiatement le notebook exact de l'Essai 1 (`LinearRegression()` avec les métriques `MAE: 8.895, RMSE: 11.191, R2: 0.580`), puis on peut revenir à la version la plus récente (`ec4e04a`) avec :
   ```bash
   git restore --staged notebooks/beton_model.ipynb
   git checkout HEAD -- notebooks/beton_model.ipynb
   ```
   En revanche, le fichier binaire `model.pkl` étant exclu par `.gitignore` (`*.pkl`), il faut ré-exécuter le notebook pour régénérer le modèle entraîné.

3. **Un camarade peut-il reproduire notre travail sur une autre machine ?**
   -> **Oui pour le code, les données et l'historique (partiellement pour l'environnement et le modèle binaire).** En clonant le dépôt (`git clone https://github.com/RihemBenTekaya/Resistance-du-beton-mlops.git`), un collègue récupère immédiatement :
   - le code (`data/telecharger_data.py`, `notebooks/beton_model.ipynb`),
   - le jeu de données nettoyé (`data/beton_data.csv`, 1005 lignes × 9 colonnes),
   - le `.gitignore` et l'historique complet des 3 essais (`git log --oneline`).

   Cependant, `model.pkl` et `venv/` sont volontairement exclus de Git : le collègue doit recréer son environnement virtuel et réentraîner le modèle. De plus, de légères différences de versions (par exemple Python `3.11.9` vs `3.14.2` / `scikit-learn 1.8.0`) peuvent légèrement modifier les décimales des métriques (ex. Essai 2 : RMSE `7.153` vs `7.149`, Essai 3 : RMSE `5.204` vs `5.203`). Le suivi complet des artefacts (`model.pkl`), des paramètres, des métriques et de l'environnement sera résolu avec **MLflow** dans les TP3–4.


## TP3 : MLflow

- Meilleur modèle : essai-3, prouvé par le tri des runs sur la RMSE (5,204 MPa).
- Git garde le code ; MLflow garde aussi les paramètres, les scores et le modèle de chaque essai.
- Limite : mlflow.db reste sur mon PC, une autre personne doit relancer le script.
- Métriques : la cible est un nombre, donc l'accuracy n'a pas de sens. La MAE donne l'erreur moyenne en MPa, la RMSE pénalise les grosses erreurs, le R² mesure la part de variation expliquée.


## TP4 : registry et API

- Le modèle officiel est beton-model@champion (essai-3).
- Pour changer de modèle, on déplace l'alias et on redémarre l'API, sans modifier le code.
- Une application envoie un mélange en JSON à /predict et reçoit la résistance en MPa.
- Les données invalides (eau négative, âge supérieur à 365 jours) sont refusées avec le code 422.


## TP5 : Docker et Docker Compose

- L'image contient Python, les bibliothèques, le code et le modèle ; un conteneur est cette image en cours d'exécution.
- `requirements.txt` est copié avant `app.py` : modifier le code ne relance pas l'installation des bibliothèques (cache).
- La même API donne les mêmes prédictions sans Docker, dans un conteneur et sous Compose (38,63 MPa à 3 jours, 73,35 MPa à 28 jours). Seule la variable `MODEL_URI` change.
- Sous Compose, l'API appelle `http://mlflow:5000` : dans un conteneur, `localhost` désigne le conteneur lui-même.
- `docker compose down` garde le volume `mlflow-data` donc le modèle ; `down -v` efface tout et il faut relancer `registry/enregistrer_modele.py`.
- Le dossier `api/model/` n'est pas dans Git : c'est un fichier binaire que `registry/exporter_modele.py` sait recréer.


## TP6 : CI/CD avec GitHub Actions et Jenkins

- CI : chaque push est testé sur une machine neuve. CD : l'image Docker est publiée automatiquement depuis `develop`.
- Le pipeline réentraîne le modèle, car `api/model/` n'est pas dans Git ; `random_state=42` rend le résultat reproductible.
- Les tests vérifient l'API et aussi le modèle : R² supérieur à 0,85 sur le jeu de test, et résistance plus élevée à 28 jours qu'à 3 jours.
- Une erreur volontaire dans `/health` a rendu la CI rouge : le job `image` n'a pas démarré (`needs: tests`), donc aucune image cassée n'a été construite.
- La publication est réservée à `develop`, pour que `latest` soit toujours une version validée.
- GitHub Actions ne demande aucune installation ; Jenkins tourne sur notre poste et a besoin d'un webhook et d'une adresse publique (ngrok).
- Le jeton GitHub est stocké dans les Credentials de Jenkins, jamais dans le Jenkinsfile.
- Le socket Docker donne à Jenkins le contrôle complet du Docker du poste : à réserver à un poste personnel et à un dépôt de confiance.
- Pour publier sur GHCR, le jeton de Jenkins doit avoir le droit `write:packages` : sans lui, la connexion réussit mais l'envoi de l'image est refusé (`permission_denied`).
- Le webhook prévient Jenkins à chaque push : le build démarre tout seul. Si ngrok est arrêté, le push n'est pas signalé et il reste le scan quotidien ou un lancement manuel.


## TP7 : Kubernetes

- Deux copies de l'API tournent en même temps ; le Service leur donne une adresse stable.
- Mise à jour progressive : avec `maxUnavailable: 0`, un ancien Pod n'est arrêté que lorsqu'un nouveau est prêt.
- La sonde readiness dit si un Pod peut recevoir des requêtes ; la sonde liveness redémarre un Pod bloqué.
- Une image inexistante n'a pas coupé l'API ; `kubectl rollout undo` a rétabli la version précédente.
