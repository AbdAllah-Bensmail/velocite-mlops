# Historique

## 1.1.0 - 6 décembre 2026

- Un seul réglage changé : `train.max_depth` passe de 8 à 10.
- Sur le même jeu de test : accuracy 0.8290 (avant 0.8104), F1 0.5893 (avant 0.5641), ROC AUC 0.8503 (avant 0.8493).
- La porte de qualité et les 12 tests passent localement et dans l'image Docker. Le retour arrière Docker 1.1.0 → 1.0.0 → 1.1.0 a été vérifié. CI GitHub à confirmer.

## 1.0.0 - 6 décembre 2026

- Prototype corrigé : données, entraînement et métriques reproductibles, seuils de qualité, tests, validation de l'API, CI et conteneur.
- Sur les données simulées du kit : accuracy 0.8104, F1 0.5641, ROC AUC 0.8493.
