# -*- coding: utf-8 -*-
"""La hoja CAMEL se lee por numero de fila: un desplazamiento debe detectarse."""

import importlib.util
import sys
from pathlib import Path
from unittest import mock

import pandas as pd
import pytest

SCRIPTS = Path(__file__).parent.parent / "scripts"


def _cargar(nombre: str, alias: str):
    spec = importlib.util.spec_from_file_location(alias, SCRIPTS / f"{nombre}.py")
    modulo = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modulo)
    return modulo


# scripts/config.py comparte nombre con el paquete config/ de la app.
with mock.patch.dict(sys.modules, {"config": _cargar("config", "config")}), \
        mock.patch.object(sys, "path", [str(SCRIPTS), *sys.path]):
    _camel = _cargar("procesar_camel", "procesar_camel_bajo_prueba")

ETIQUETAS_ESPERADAS = _camel.ETIQUETAS_ESPERADAS
INDICADORES_CAMEL = _camel.INDICADORES_CAMEL
validar_etiquetas = _camel.validar_etiquetas


def _hoja() -> pd.DataFrame:
    df = pd.DataFrame(None, index=range(54), columns=range(4), dtype=object)
    for fila, (_, _, columna, _) in INDICADORES_CAMEL.items():
        df.iloc[fila - 1, {"B": 1, "C": 2}[columna]] = ETIQUETAS_ESPERADAS[fila]
    return df


def test_toda_fila_extraida_tiene_etiqueta():
    assert set(ETIQUETAS_ESPERADAS) == set(INDICADORES_CAMEL)


def test_estructura_correcta():
    validar_etiquetas(_hoja())


def test_tolera_tildes_y_espaciado():
    df = _hoja()
    df.iloc[21, 2] = "  Morosidad   Tot\u00e1l "
    validar_etiquetas(df)


@pytest.mark.parametrize("posicion", [0, 20, 42])
def test_detecta_una_fila_insertada(posicion):
    df = _hoja()
    vacia = pd.DataFrame(None, index=[0], columns=df.columns, dtype=object)
    desplazada = pd.concat([df.iloc[:posicion], vacia, df.iloc[posicion:]], ignore_index=True)
    with pytest.raises(ValueError, match="estructura inesperada"):
        validar_etiquetas(desplazada)


def test_detecta_dos_indicadores_intercambiados():
    df = _hoja()
    df.iloc[47, 1], df.iloc[48, 1] = df.iloc[48, 1], df.iloc[47, 1]
    with pytest.raises(ValueError, match="ROA"):
        validar_etiquetas(df)
