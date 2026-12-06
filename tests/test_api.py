"""Tests HTTP de l'API après ./run.sh."""
import sys
from pathlib import Path

import pytest

sys.path.insert(0, ".")          # pour que « from app.main import app » fonctionne

# Un relevé valide : sortie de concert, mardi soir de pluie, 3 vélos restants.
# Pour fabriquer un cas invalide : RELEVE | {"meteo": "neige"}
RELEVE = {"heure": 22, "jour_semaine": "mardi", "vacances_scolaires": 0, "jour_ferie": 0,
          "meteo": "pluie", "temperature": 9.5, "velos_dispo": 3,
          "evenement_arena": "concert"}


@pytest.fixture(scope="module")
def api():
    """Un faux client HTTP qui appelle l'API sans lancer uvicorn."""
    from fastapi.testclient import TestClient

    from app.main import app
    return TestClient(app)


def test_health(api):
    reponse = api.get("/health")
    assert reponse.status_code == 200
    assert reponse.json()["status"] == "ok"
    assert reponse.json()["version"] == Path("VERSION").read_text().strip()


def test_predict(api):
    reponse = api.post("/predict", json=RELEVE)
    assert reponse.status_code == 200
    assert 0 <= reponse.json()["risque"] <= 1
    assert isinstance(reponse.json()["vide_dans_1h"], bool)


def test_refuse_une_meteo_inconnue(api):
    assert api.post("/predict", json=RELEVE | {"meteo": "neige"}).status_code == 422


@pytest.mark.parametrize("modification", [
    {"heure": 25}, {"velos_dispo": -1}, {"velos_dispo": 36},
    {"jour_semaine": "freeday"}, {"champ_inconnu": 1},
])
def test_refuse_releve_invalide(api, modification):
    assert api.post("/predict", json=RELEVE | modification).status_code == 422
