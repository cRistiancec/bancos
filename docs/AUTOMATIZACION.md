# Automatización mensual de datos

Autor: Eco. Cristian Coronel Quezada, MBA

## Ciclo

GitHub Actions ejecuta `.github/workflows/actualizar-datos.yml` todos los días del 13 al 22 a las 14:17 UTC (09:17 en Ecuador). La decisión de qué hacer cada día está en `scripts/ciclo_mensual.py`.

| Día (Ecuador) | Situación | Acción |
|---|---|---|
| 13–20 | No hay candidata | Descarga, procesa, valida, corre las pruebas y sube `release/datos-AAAA-MM` |
| 13–20 | Ya hay candidata | Nada (no vuelve a descargar) |
| 13–21 | La fuente aún no publicó | Nada; reintenta al día siguiente. No es un error |
| 21 | Hay candidata | Simula la integración: validación contra la rama principal + pruebas |
| 22 | Hay candidata | Repite validación y pruebas; si pasan, la integra en la rama principal |
| 22 | La fuente publica ese día | Prepara, valida y publica en la misma corrida |
| 22 | La fuente nunca publicó | El job falla, para que GitHub avise por correo |
| Cualquiera | Falla la descarga, la validación o una prueba | El job falla y no se publica nada |

Los datos nuevos no llegan a la rama principal (ni a Streamlit) antes del día 22. Entre el 13 y el 21 la candidata se puede revisar en GitHub.

Si la fuente va atrasada (por ejemplo, el objetivo es noviembre y solo hay octubre), se carga octubre: el criterio es "hay un corte posterior al publicado".

## Ejecución manual

En GitHub: **Actions → Actualizar Datos Bancarios → Run workflow**, y elegir la fase:

- `preparar`: descarga y sube la candidata del mes, sin publicar (valor por defecto).
- `validar`: valida la candidata del mes, sin publicar.
- `publicar`: valida e integra la candidata sin esperar al día 22.
- `auto`: lo mismo que haría el cron ese día.

En local, sin tocar Git:

```bash
pip install -r requirements-scraping.txt -r requirements-dev.txt
python scripts/actualizar_datos.py      # 0 = ok o al día, 2 = sin mes nuevo, otro = error
python scripts/validar_actualizacion.py --segun-metadata
python -m pytest
```

## Puerta de calidad

`scripts/validar_actualizacion.py` exige, para Balance, PyG y CAMEL: esquema, continuidad mensual, 23 bancos en total y en el último corte, cero claves duplicadas, fecha coherente con `metadata.json` y ninguna pérdida de meses, bancos o historia frente a lo publicado.

`scripts/actualizar_datos.py` es transaccional: si falla cualquier etapa después de la descarga, restaura los Parquet y JSON anteriores.

## Operación

- **Permisos.** El workflow usa solo `GITHUB_TOKEN` con `contents: write`. No requiere secretos. Si la rama principal se protege con reglas que impiden el push del bot, la fase `publicar` fallará y habrá que integrar la candidata con un pull request.
- **Ramas candidatas.** El ciclo nunca borra ramas. Las `release/datos-*` ya integradas se pueden eliminar a mano cuando se quiera.
- **Inactividad.** GitHub desactiva los workflows programados de un repositorio público tras 60 días sin actividad. Con una publicación mensual no ocurre; si la fuente se detiene dos meses, revisar la pestaña Actions y pulsar *Enable workflow*.
- **Retención.** Los logs de cada ejecución quedan en Actions según la política del repositorio. Los archivos descargados no se versionan.
