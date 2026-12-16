#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Sistema Financiero Privado
Punto de entrada con diagnostico de errores de inicio.
"""

import logging

import streamlit as st

try:
    from config.nav_registry import construir_navegacion
    pagina_actual = construir_navegacion()
    pagina_actual.run()
except Exception:
    # El detalle va al log del servidor; al visitante no se le muestran rutas
    # ni codigo interno.
    logging.getLogger(__name__).exception("Error de inicio de la aplicacion")
    st.error("No se pudo cargar esta seccion. Intenta recargar la pagina en unos minutos.")
