# -*- coding: utf-8 -*-
"""Regresion: el portal entrega 'Atlantida' y 'Pacifico' con tilde en NFD."""

import sys
import unicodedata
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent.parent / "scripts"))
from fuente_bancos import nombre_canonico  # noqa: E402


@pytest.mark.parametrize("forma", ["NFC", "NFD"])
@pytest.mark.parametrize("portal, esperado", [
    ("Atl\u00e1ntida", "Atlantida"),
    ("Pac\u00edfico", "Pacifico"),
    ("VisionFund Ecuador", "VisionFund"),
    ("General Rumi\u00f1ahui", "General Rumi\u00f1ahui"),
    ("Comercial de Manab\u00ed ", "Comercial de Manab\u00ed"),
    ("Pichincha", "Pichincha"),
])
def test_nombre_canonico(forma, portal, esperado):
    assert nombre_canonico(unicodedata.normalize(forma, portal)) == esperado
