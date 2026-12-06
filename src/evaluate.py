"""Évalue le modèle et arrête le pipeline si les seuils ne sont pas atteints."""
import json
import pickle
from pathlib import Path

import pandas as pd
import yaml
from sklearn.metrics import accuracy_score, f1_score, roc_auc_score

ROOT = Path(__file__).resolve().parents[1]


def evaluer():
    with (ROOT / "models/model.pkl").open("rb") as fichier:
        model = pickle.load(fichier)
    test = pd.read_csv(ROOT / "data/processed/test.csv")
    X = test.drop(columns=["vide_dans_1h"])
    y = test["vide_dans_1h"]
    pred = model.predict(X)
    proba = model.predict_proba(X)[:, 1]
    metrics = {
        "accuracy": round(accuracy_score(y, pred), 4),
        "f1": round(f1_score(y, pred), 4),
        "roc_auc": round(roc_auc_score(y, proba), 4),
    }
    (ROOT / "metrics.json").write_text(json.dumps(metrics, indent=2) + "\n")
    return metrics


def verifier_qualite(metrics, seuils):
    for metrique in ("roc_auc", "f1"):
        if metrics[metrique] < seuils[f"min_{metrique}"]:
            raise ValueError(
                f"Qualité insuffisante : {metrique}={metrics[metrique]} "
                f"< {seuils[f'min_{metrique}']}"
            )


if __name__ == "__main__":
    metrics = evaluer()
    print(metrics)
    params = yaml.safe_load((ROOT / "params.yaml").read_text())
    verifier_qualite(metrics, params["quality"])
