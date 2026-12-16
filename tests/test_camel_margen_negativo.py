# -*- coding: utf-8 -*-
"""Regresion: un margen financiero negativo no puede puntuar como buena gestion.

GO_MNF = gastos de operacion / margen neto financiero. Si el margen es
negativo el ratio tambien lo es, y "menor es mejor" lo premiaba con 100.
"""

import math

import numpy as np
import pandas as pd
import pytest

from analytics.camel_scoring import (
    calcular_score_camel, calcular_score_promedio_sistema, valores_para_color,
)

FECHA = pd.Timestamp('2026-08-31')


def _df(valores: dict) -> pd.DataFrame:
    return pd.DataFrame([
        {'banco': b, 'fecha': FECHA, 'codigo': c, 'valor': v}
        for b, indicadores in valores.items() for c, v in indicadores.items()
    ])


@pytest.mark.parametrize('ratio', [-0.01, -2.914, -9.085, -20.615])
def test_ratio_negativo_puntua_cero(ratio):
    df = _df({'X': {'GO_MNF': ratio}})
    assert calcular_score_camel(df, 'X', FECHA)['M'] == 0.0


@pytest.mark.parametrize('ratio, esperado', [(0.0, 100.0), (1.0, 50.0), (2.0, 0.0), (3.0, 0.0)])
def test_ratio_no_negativo_conserva_la_escala(ratio, esperado):
    df = _df({'X': {'GO_MNF': ratio}})
    assert calcular_score_camel(df, 'X', FECHA)['M'] == pytest.approx(esperado)


def test_ratio_negativo_no_mejora_el_promedio_del_sistema():
    sano = _df({'A': {'GO_MNF': 1.0}, 'B': {'GO_MNF': 1.0}})
    con_perdida = _df({'A': {'GO_MNF': 1.0}, 'B': {'GO_MNF': -9.0}})
    assert calcular_score_promedio_sistema(con_perdida, FECHA)['M'] == pytest.approx(25.0)
    assert (calcular_score_promedio_sistema(con_perdida, FECHA)['M']
            < calcular_score_promedio_sistema(sano, FECHA)['M'])


def test_un_ratio_extremo_no_hunde_el_promedio_del_sistema():
    # Caso real, nov-2026: un banco con margen casi nulo (5.615 %) llevaba a 0
    # la nota de Gestion de los 23.
    df = _df({'A': {'GO_MNF': 0.8}, 'B': {'GO_MNF': 0.8}, 'C': {'GO_MNF': 0.8}, 'D': {'GO_MNF': 56.15}})
    assert calcular_score_promedio_sistema(df, FECHA)['M'] == pytest.approx(45.0)


def test_roe_negativo_no_se_ve_afectado_por_la_regla():
    df = _df({'X': {'ROE': -0.10}})
    assert calcular_score_camel(df, 'X', FECHA)['E'] == pytest.approx(20.0)


def test_indicador_ausente_es_sin_dato_y_no_cero():
    scores = calcular_score_camel(_df({'X': {'SOL': 0.10}}), 'X', FECHA)
    assert scores['C'] == pytest.approx(50.0)
    assert all(math.isnan(scores[d]) for d in 'AMEL')


def test_heatmap_colorea_el_ratio_negativo_como_peor():
    z = np.array([[-908.5, 80.0, np.nan]])
    color = valores_para_color(z, 'GO_MNF', (0, 200))
    assert color[0, 0] == 200 and color[0, 1] == 80 and np.isnan(color[0, 2])
    assert z[0, 0] == -908.5  # no muta los valores que se muestran


def test_heatmap_no_toca_otros_indicadores():
    z = np.array([[-5.0, 3.0]])
    assert (valores_para_color(z, 'ROE', (-20, 30)) == z).all()
