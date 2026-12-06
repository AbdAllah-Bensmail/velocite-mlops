"""Contrôles du jeu de données livré."""
import hashlib
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
EXPECTED_MD5 = "085c66ad831a5ad760de91d04b73a920"


def test_donnees_brutes_et_empreinte():
    chemin = ROOT / "data/raw/releves.csv"
    assert hashlib.md5(chemin.read_bytes()).hexdigest() == EXPECTED_MD5
    df = pd.read_csv(chemin)
    assert len(df) == 1344
    assert df["date_heure"].is_unique
    assert set(df["vide_dans_1h"]) == {0, 1}
    assert not df.drop(columns=["evenement_nom"]).isna().any().any()


def test_decoupage_sans_chevauchement():
    train = pd.read_csv(ROOT / "data/processed/train.csv")
    test = pd.read_csv(ROOT / "data/processed/test.csv")
    assert len(train) + len(test) == 1344
    assert not train.isna().any().any()
    assert not test.isna().any().any()
    assert set(train["vide_dans_1h"]) == set(test["vide_dans_1h"]) == {0, 1}
