[![Open in Streamlit](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://bancos-dqebh5jqc3r5scsjrlwfxp.streamlit.app)  [![Actualizar Datos](https://github.com/cRistiancec/bancos/actions/workflows/actualizar-datos.yml/badge.svg)](https://github.com/cRistiancec/bancos/actions/workflows/actualizar-datos.yml)

# Sistema Financiero Privado

**Sistema Inteligente para el Monitoreo Integral del Sistema Bancario Privado del Ecuador**

Plataforma institucional de inteligencia de riesgos construida sobre datos públicos de la Superintendencia de Bancos del Ecuador.

**Autor institucional:** Eco. Cristian Coronel Quezada, MBA  
**Solución de:** DATAMETRICS — Business Intelligence and Analytics

> Este proyecto es la evolución institucional de "Radar Bancario Ecuador"
> (desarrollo original: Juan Pablo Erráez T., [jp1309/bancos](https://github.com/jp1309/bancos),
> bajo licencia MIT). Se mantiene la atribución al autor original conforme a los
> términos de dicha licencia.

---

## 🌐 Dashboard en vivo

**[→ Abrir el dashboard en Streamlit](https://bancos-dqebh5jqc3r5scsjrlwfxp.streamlit.app)**

La plataforma se actualiza automáticamente cada mes mediante el pipeline ETL de GitHub Actions.

---

## 🎯 ¿Qué hace este sistema?

Monitorea el estado financiero de los **23 bancos privados del Ecuador** con datos oficiales de la Superintendencia de Bancos (SBS), procesando más de **8 millones de registros** históricos desde 2003.

### Módulos principales

| Módulo | Descripción |
|---|---|
| **Resumen Ejecutivo** | Vista consolidada del sistema: activos, cartera, depósitos y alertas |
| **Indicadores CAMEL** | Capital, Activos, Gestión, Rentabilidad y Liquidez por banco |
| **Alertas Tempranas** | Semáforo automático de riesgo por institución |
| **Riesgo de Crédito** | Morosidad, cobertura y calidad de cartera |
| **Riesgo de Liquidez** | Fondos disponibles y cobertura de depósitos |
| **Riesgo de Solvencia** | Patrimonio técnico e índice de solvencia |
| **Balance General** | Estados financieros por banco y fecha |
| **Pérdidas y Ganancias** | Resultados acumulados y desacumulados por mes |
| **Ranking de Bancos** | Clasificación por indicador y periodo |
| **Calidad de Datos** | Integridad y completitud del dataset |

---

## 🗂️ Estructura del repositorio

```
bancos/
├── app.py                     # Punto de entrada Streamlit
├── pages/                     # Módulos del dashboard
│   ├── resumen_ejecutivo.py
│   ├── indicadores_camel.py
│   ├── alertas_tempranas.py
│   ├── riesgo_credito.py
│   └── ...
├── services/
│   └── data_service.py        # Carga centralizada de datos
├── scripts/
│   ├── descargar.py           # ETL: descarga desde SBS
│   └── actualizar_datos.py    # Orquestador del pipeline
├── master_data/               # Datos procesados (parquet)
│   ├── balance.parquet        # Estados de cuenta (BAL)
│   ├── pyg.parquet            # Pérdidas y Ganancias
│   ├── camel.parquet          # Indicadores CAMEL
│   └── metadata.json          # Metadatos de la última actualización
├── config/                    # Configuración y mapeos
├── analytics/                 # Módulos analíticos (alertas, CAMEL)
├── charts/                    # Constructores de gráficos
├── ui/                        # Componentes de interfaz
└── .github/workflows/
    └── actualizar-datos.yml   # Pipeline CI/CD de actualización mensual
```

---

## ⚙️ Actualización mensual

GitHub Actions ejecuta un ciclo del día 13 al 22 de cada mes (hora de Ecuador):

1. **13–20:** descarga de la SBS, procesa Balance, P&G y CAMEL, valida y deja el resultado en una rama `release/datos-AAAA-MM`. Si la fuente aún no publicó, reintenta al día siguiente.
2. **21:** validación contra los datos publicados y pruebas.
3. **22:** si todo pasa, integra los datos en la rama principal.

Detalle y ejecución manual: [docs/AUTOMATIZACION.md](docs/AUTOMATIZACION.md).

**Cobertura temporal:** enero 2003 – presente  
**Fuente de datos:** [SBS Ecuador – Series Históricas](https://www.superbancos.gob.ec/estadisticas/)

---

## 🚀 Ejecución local

Requiere Python 3.12.

```bash
python -m venv .venv
source .venv/bin/activate            # Windows: .venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
```

### Pruebas

```bash
pip install -r requirements-dev.txt
python -m pytest
```

### Actualizar datos manualmente

Requiere Google Chrome. Tarda unos 25 minutos.

```bash
pip install -r requirements-scraping.txt
python scripts/actualizar_datos.py
```

---

## 📊 Datos

| Archivo | Contenido | Registros aprox. |
|---|---|---|
| `balance.parquet` | Cuentas contables por banco y fecha | ~6.5M |
| `pyg.parquet` | P&G acumulado y mensualizado | ~1M |
| `camel.parquet` | Indicadores CAMEL calculados | ~700K |

Todos los datos son **públicos** y provienen del portal oficial de la SBS.

---

## 📄 Licencia

Este proyecto se distribuye bajo la **licencia MIT** del proyecto original.  
Ver [LICENSE](LICENSE) para los términos completos.
