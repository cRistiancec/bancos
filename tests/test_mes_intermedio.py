# -*- coding: utf-8 -*-
"""Regresion: una fuente atrasada dos meses debe publicar el mes intermedio."""

import json
import sys
from pathlib import Path

import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).parent.parent / "scripts"))
from fuente_bancos import fecha_publicada, hay_mes_nuevo  # noqa: E402


@pytest.mark.parametrize("fuente, publicada, esperado", [
    ("2026-10-31", "2026-08-31", True),   # mes intermedio (objetivo: noviembre)
    ("2026-11-30", "2026-08-31", True),   # al dia
    ("2026-08-31", "2026-08-31", False),  # nada nuevo
    ("2026-07-31", "2026-08-31", False),  # la fuente retrocedio
    ("2027-01-31", "2026-12-31", True),   # cambio de anio
    ("2026-08-31", None, True),           # primera carga
])
def test_hay_mes_nuevo(fuente, publicada, esperado):
    assert hay_mes_nuevo(pd.Timestamp(fuente), publicada and pd.Timestamp(publicada)) is esperado


def test_fecha_publicada(tmp_path):
    ruta = tmp_path / "metadata.json"
    assert fecha_publicada(ruta) is None
    ruta.write_text(json.dumps({"fecha_max": "2026-08-31 00:00:00"}), encoding="utf-8")
    assert fecha_publicada(ruta) == pd.Timestamp("2026-08-31")
