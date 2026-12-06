"""Prépare les données : encodage, découpage entraînement / test."""
from pathlib import Path

import pandas as pd
import yaml
from sklearn.model_selection import train_test_split
from predict import preparer

ROOT = Path(__file__).resolve().parents[1]
params = yaml.safe_load((ROOT / "params.yaml").read_text())["prepare"]

df = pd.read_csv(ROOT / "data/raw/releves.csv")
if df.drop(columns=["evenement_nom"]).isna().any().any():
    raise ValueError("Les données brutes contiennent des valeurs manquantes")
if not set(df["vide_dans_1h"].unique()) <= {0, 1}:
    raise ValueError("La cible doit être binaire")

X = preparer(df, ["heure", "jour_semaine", "vacances_scolaires", "jour_ferie",
                  "meteo", "temperature", "velos_dispo", "evenement_arena"])
df = X.assign(vide_dans_1h=df["vide_dans_1h"])

train, test = train_test_split(df, test_size=params["test_size"],
                               stratify=df["vide_dans_1h"], random_state=params["seed"])

(ROOT / "data/processed").mkdir(parents=True, exist_ok=True)
train.to_csv(ROOT / "data/processed/train.csv", index=False)
test.to_csv(ROOT / "data/processed/test.csv", index=False)
print("train :", train.shape, "test :", test.shape)
