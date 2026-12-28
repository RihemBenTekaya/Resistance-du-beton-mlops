from pathlib import Path

import pandas as pd

URL = "https://archive.ics.uci.edu/static/public/165/data.csv"
SORTIE = Path(__file__).parent / "beton_data.csv"

# Noms courts en français, plus simples à utiliser dans l'API
NOMS = {
    "Cement": "ciment",
    "Blast Furnace Slag": "laitier",
    "Fly Ash": "cendres",
    "Water": "eau",
    "Superplasticizer": "superplastifiant",
    "Coarse Aggregate": "gravier",
    "Fine Aggregate": "sable",
    "Age": "age",
    "Concrete compressive strength": "resistance",
}


def nettoyer(df):
    """Renomme les colonnes, vérifie le contenu et retire les doublons."""
    df = df.rename(columns=lambda c: c.strip()).rename(columns=NOMS)
    manquantes = set(NOMS.values()) - set(df.columns)
    if manquantes:
        raise ValueError(f"Colonnes absentes : {manquantes}")
    df = df[list(NOMS.values())]
    if df.isnull().any().any():
        raise ValueError("Le fichier contient des valeurs manquantes")
    # Un doublon présent dans train et dans test fausserait l'évaluation
    return df.drop_duplicates().reset_index(drop=True)


if __name__ == "__main__":
    brut = pd.read_csv(URL)
    propre = nettoyer(brut)
    propre.to_csv(SORTIE, index=False)
    print("Lignes téléchargées :", len(brut))
    print("Doublons retirés :", len(brut) - len(propre))
    print("Fichier créé :", SORTIE.name, propre.shape)