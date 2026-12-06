# VéloCité : la station de vélos de l'Accor Arena sera-t-elle vide dans l'heure ?

[![CI](https://github.com/AbdAllah-Bensmail/velocite-mlops/actions/workflows/ci.yml/badge.svg)](https://github.com/AbdAllah-Bensmail/velocite-mlops/actions/workflows/ci.yml)

TP maison du cours MLOps (aivancity, PGE3), réalisé individuellement. La version
1.1.0 rend le prototype reproductible, testé, intégré en continu et conteneurisé.
Le sujet demande normalement un binôme ; le travail individuel ne remplit pas ce critère.

## Le cas

VéloCité est une équipe **fictive** d'exploitation de vélos en libre-service. Elle
s'occupe d'une station bien réelle : celle de **Paris-Bercy, devant l'Accor Arena**
(12e). À la sortie d'un concert, des centaines de spectateurs cherchent un vélo
en même temps ; le week-end, Bercy Village et le parc de Bercy attirent du monde.
L'équipe veut prévoir **si la station sera vide dans l'heure** pour y envoyer à
l'avance un camion de vélos.

## Les données (`data/raw/`)

`releves.csv` : un relevé par heure, du 1er octobre au 25 novembre 2026 (1344 lignes).

- **Réel** : dates, vacances de la Toussaint (zone C), 1er et 11 Novembre, programmation
  de l'Accor Arena (relevée sur des billetteries en ligne, une date a pu changer),
  météo heure par heure à Bercy (`meteo_bercy.csv`, Open-Meteo, licence CC BY 4.0).
- **Simulé** : le nombre de vélos et la cible. Ce ne sont **pas** des données d'un
  opérateur de vélos. Le script `src/generer_donnees.py` les recrée à l'identique.

| Colonne | Signification |
|---|---|
| `date_heure` | date et heure du relevé (heure de Paris) |
| `heure` | 0 à 23 |
| `jour_semaine` | `lundi` … `dimanche` |
| `vacances_scolaires` | 1 pendant les vacances de la Toussaint |
| `jour_ferie` | 1 le 1er et le 11 novembre |
| `meteo` | `soleil`, `nuageux` ou `pluie` (vraie météo de l'heure) |
| `temperature` | température de l'heure, en °C (Open-Meteo) |
| `velos_dispo` | vélos présents au moment du relevé (0 à 35) |
| `evenement_arena` | `aucun`, `concert` ou `spectacle` (de 18 h à 23 h les soirs d'événement) |
| `evenement_nom` | nom de l'artiste ou du spectacle (vide sinon) |
| `vide_dans_1h` | **cible** : 1 si la station a été vide dans l'heure suivante |

## Structure

```
data/raw/releves.csv       données (cible incluse)
data/raw/meteo_bercy.csv   vraie météo horaire à Bercy
params.yaml                paramètres
src/generer_donnees.py     recrée releves.csv (déjà fait)
src/prepare.py             encodage + découpage -> data/processed/
src/train.py               entraînement -> models/model.pkl
src/evaluate.py            évaluation -> metrics.json
src/predict.py             prédiction sur un CSV
app/main.py                API FastAPI (/health, /predict)
tests/                     tests pytest des données, de la qualité et de l'API
```

## Installation (Python 3.12 conseillé)

```bash
git clone https://github.com/AbdAllah-Bensmail/velocite-mlops.git
cd velocite-mlops
python -m venv .venv
source .venv/bin/activate          # Windows : .venv\Scripts\activate
pip install -r requirements.txt
./run.sh
pytest
```

Sur Mac, `md5sum` n'existe pas : `md5 -r fichier` donne la même empreinte.

## Utilisation (toujours depuis la racine du projet)

```bash
./run.sh                       # préparation, entraînement, qualité
python src/predict.py data/raw/releves.csv
pytest
uvicorn app.main:app --port 8000   # puis http://127.0.0.1:8000/docs
```

Exemple : sortie de concert, un mardi soir de pluie, 3 vélos restants :

```bash
curl -X POST http://127.0.0.1:8000/predict -H "Content-Type: application/json" \
  -d '{"heure":22,"jour_semaine":"mardi","vacances_scolaires":0,"jour_ferie":0,"meteo":"pluie","temperature":9.5,"velos_dispo":3,"evenement_arena":"concert"}'
```

## Reproductibilité et qualité

Empreinte MD5 de `data/raw/releves.csv` : `085c66ad831a5ad760de91d04b73a920`.
Avec les paramètres de `params.yaml`, deux exécutions de `./run.sh` donnent les mêmes
métriques : accuracy 0.8290, F1 0.5893, ROC AUC 0.8503. Les seuils de 0.55 pour
F1 et de 0.75 pour ROC AUC sont placés sous le résultat initial, tout en bloquant
un modèle sensiblement dégradé. Ces données étant partiellement simulées, ces
scores ne prouvent pas la performance sur un vrai opérateur.

Contrôle effectué deux fois de suite, sans modifier les fichiers du projet :

```text
$ ./run.sh
MD5 données : 085c66ad831a5ad760de91d04b73a920
{'accuracy': 0.829, 'f1': 0.5893, 'roc_auc': 0.8503}
$ shasum -a 256 metrics.json
081a0c92512032504330568a7fa6b8228ebde6989d53bc69db2533af6e7b5c48  metrics.json
$ ./run.sh
MD5 données : 085c66ad831a5ad760de91d04b73a920
{'accuracy': 0.829, 'f1': 0.5893, 'roc_auc': 0.8503}
$ shasum -a 256 metrics.json
081a0c92512032504330568a7fa6b8228ebde6989d53bc69db2533af6e7b5c48  metrics.json
$ git status --short
(aucune sortie)
```

## Défauts trouvés

- Découpage train/test sans graine : résultat variable ; `prepare.seed` est désormais appliqué.
- Forêt aléatoire sans graine : arbres et scores variables ; `train.seed` est désormais appliqué.
- Dépendances non figées : installation future incertaine ; versions exactes dans `requirements.txt`.
- Encodage dupliqué : risque de divergence entre entraînement et prédiction ; fonction commune `preparer`.
- Aucune porte de qualité : un mauvais modèle pouvait être livré ; `evaluate.py` échoue sous les seuils.
- API trop permissive : `neige` causait une erreur serveur et `heure: 25` passait ; validation Pydantic et erreur 422.
- Tests API incomplets : deux tests ignorés ; tests HTTP, données et qualité ajoutés.
- Modèle absent du dépôt : il faut exécuter `./run.sh` avant de démarrer l'API ; le Dockerfile le fait pendant la construction.

## Conteneur

`docker compose up --build -d` construit le modèle et lance l'API. `docker compose ps`
affiche `healthy` ; `docker compose down` l'arrête. L'image exécute l'API
avec un utilisateur non-root (`appuser`).
Cela limite les droits du service dans le conteneur si l'API rencontre un défaut ;
la commande `docker exec velocite-api-1 whoami` prouve ce réglage.

Vérifications effectuées sur Docker Desktop le 6 décembre 2026 :

```text
$ docker compose ps
NAME             IMAGE            COMMAND                  SERVICE   CREATED       STATUS                 PORTS
velocite-api-1   velocite:1.1.0   "uvicorn app.main:ap…"   api       2 hours ago   Up 2 hours (healthy)   0.0.0.0:8000->8000/tcp, [::]:8000->8000/tcp
$ docker exec velocite-api-1 whoami
appuser
$ curl http://127.0.0.1:8000/health
{"status":"ok","version":"1.1.0"}
```

Réponses de `/predict` au relevé de concert donné plus haut, puis au même relevé
avec `"meteo":"neige"` :

```text
{"risque":0.61,"vide_dans_1h":true}
HTTP 200
{"detail":[{"type":"literal_error","loc":["body","meteo"],"msg":"Input should be 'soleil', 'nuageux' or 'pluie'","input":"neige","ctx":{"expected":"'soleil', 'nuageux' or 'pluie'"}}]}
HTTP 422
```

## Versions et décision

| Version | max_depth | Accuracy | F1 | ROC AUC |
| --- | ---: | ---: | ---: | ---: |
| 1.0.0 | 8 | 0.8104 | 0.5641 | 0.8493 |
| 1.1.0 | 10 | 0.8290 | 0.5893 | 0.8503 |

La 1.1.0 est meilleure sur les trois métriques du même jeu de test. Je la garderais
en service pour cette démonstration ; une validation sur des données réelles serait
nécessaire avant un usage opérationnel.

Pour comparer les deux versions localement : `git checkout v1.0.0`, puis `./run.sh`
et `pytest` ; refaire avec `git checkout v1.1.0`. Revenir ensuite à `git switch main`.
Avec Docker installé, construire chaque image depuis son étiquette avec
`docker build -t velocite:1.0.0 .` puis `docker build -t velocite:1.1.0 .` dans
chaque version respective. Lancer `docker run --rm -p 8000:8000 velocite:1.1.0`,
vérifier `curl http://localhost:8000/health`, arrêter, puis faire de même avec
`velocite:1.0.0`. Les deux images ont été construites depuis leurs étiquettes Git,
et le retour arrière a été vérifié :

```text
velocite:1.1.0  /health -> {"status":"ok","version":"1.1.0"}  (healthy)
velocite:1.0.0  /health -> {"status":"ok","version":"1.0.0"}  (healthy)
velocite:1.1.0  /health -> {"status":"ok","version":"1.1.0"}  (healthy)
```

## Intégration continue

Le workflow `.github/workflows/ci.yml` lance `./run.sh` puis `pytest` à chaque push
et pull request. Le badge ci-dessus montre le résultat du dernier passage sur GitHub.
Une exécution locale des mêmes commandes a réussi sur les deux versions.
