"""Entraîne le modèle « station vide dans l'heure »."""
import pickle
from pathlib import Path

import pandas as pd
import yaml
from sklearn.ensemble import RandomForestClassifier

ROOT = Path(__file__).resolve().parents[1]
params = yaml.safe_load((ROOT / "params.yaml").read_text())["train"]

train = pd.read_csv(ROOT / "data/processed/train.csv")
X = train.drop(columns=["vide_dans_1h"])
y = train["vide_dans_1h"]

model = RandomForestClassifier(n_estimators=params["n_estimators"], max_depth=params["max_depth"],
                               class_weight="balanced", n_jobs=1, random_state=params["seed"])
model.fit(X, y)

(ROOT / "models").mkdir(exist_ok=True)
with (ROOT / "models/model.pkl").open("wb") as fichier:
    pickle.dump(model, fichier)
print("Modèle enregistré dans models/model.pkl")
