# -*- coding: utf-8 -*-
"""La app publica no debe mostrar trazas ni mensajes internos al visitante."""

from pathlib import Path
from unittest import mock

from streamlit.testing.v1 import AppTest


def test_error_de_inicio_no_expone_detalles():
    app = AppTest.from_file(str(Path(__file__).parent.parent / "app.py"), default_timeout=30)
    with mock.patch("config.nav_registry.construir_navegacion",
                    side_effect=RuntimeError("ruta-interna-secreta")):
        app.run()
    visible = " ".join(str(e.value) for e in [*app.error, *app.warning, *app.code, *app.exception])
    assert "No se pudo cargar" in visible
    assert "ruta-interna-secreta" not in visible
    assert "Traceback" not in visible
