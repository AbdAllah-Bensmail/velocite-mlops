"""La porte de qualité accepte et refuse aux bons seuils."""
import sys
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from evaluate import verifier_qualite  # noqa: E402


def test_seuils_reels_et_echec():
    seuils = yaml.safe_load((ROOT / "params.yaml").read_text())["quality"]
    verifier_qualite({"roc_auc": 0.8493, "f1": 0.5641}, seuils)
    with pytest.raises(ValueError, match="roc_auc"):
        verifier_qualite({"roc_auc": 0.5, "f1": 0.8}, seuils)
    with pytest.raises(ValueError, match="f1"):
        verifier_qualite({"roc_auc": 0.9, "f1": 0.2}, seuils)
