# -*- coding: utf-8 -*-
"""Pruebas del ciclo 13-22 contra un remoto Git temporal (sin red)."""

import subprocess
import sys
from datetime import datetime
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent.parent / "scripts"))
from ciclo_mensual import Ciclo, Comandos, ErrorCiclo, GUAYAQUIL  # noqa: E402


def git(cwd, *args):
    return subprocess.run(["git", *args], cwd=cwd, check=True, text=True,
                          capture_output=True).stdout.strip()


def py(codigo: str) -> list[str]:
    return [sys.executable, "-c", codigo]


PUBLICA = py("open('master_data/dato.txt', 'w').write('nuevo')")
SIN_DATOS = py("raise SystemExit(2)")
FALLA = py("raise SystemExit(1)")
OK = py("pass")

# Sustituto del validador real: aprueba salvo que exista master_data/invalido.
VALIDADOR = """
import pathlib, sys
if '--capturar-estado' in sys.argv:
    pathlib.Path(sys.argv[sys.argv.index('--capturar-estado') + 1]).write_text('{}')
    raise SystemExit(0)
raise SystemExit(1 if pathlib.Path('master_data/invalido').exists() else 0)
"""


@pytest.fixture
def entorno(tmp_path, monkeypatch):
    for var in ("AUTHOR", "COMMITTER"):
        monkeypatch.setenv(f"GIT_{var}_NAME", "prueba")
        monkeypatch.setenv(f"GIT_{var}_EMAIL", "prueba@example.invalid")
    remoto = tmp_path / "remoto.git"
    git(tmp_path, "init", "-q", "--bare", "-b", "principal", str(remoto))
    semilla = tmp_path / "semilla"
    git(tmp_path, "clone", "-q", str(remoto), str(semilla))
    git(semilla, "switch", "-q", "-c", "principal")
    (semilla / "master_data").mkdir()
    (semilla / "scripts").mkdir()
    (semilla / "master_data" / "dato.txt").write_text("viejo")
    (semilla / "scripts" / "validar_actualizacion.py").write_text(VALIDADOR)
    git(semilla, "add", ".")
    git(semilla, "commit", "-q", "-m", "inicial")
    git(semilla, "push", "-q", "origin", "principal")
    contador = iter(range(1000))

    def correr(dia, actualizar=PUBLICA, probar=OK, fase="auto"):
        # Cada ejecucion parte de un clon limpio, como un runner nuevo.
        copia = tmp_path / f"run{next(contador)}"
        git(tmp_path, "clone", "-q", str(remoto), str(copia))
        Ciclo(copia, datetime(2026, 12, dia, 9, tzinfo=GUAYAQUIL), "principal",
              Comandos(actualizar, probar), lambda _: None).ejecutar(fase)

    correr.ramas = lambda: set(git(remoto, "for-each-ref", "--format=%(refname:short)",
                                   "refs/heads").split())
    correr.publicado = lambda: git(remoto, "show", "principal:master_data/dato.txt")
    correr.sha = lambda ref: git(remoto, "rev-parse", ref)
    return correr


RAMA = "release/datos-2026-12"


@pytest.mark.parametrize("dia", [1, 12, 23, 31])
def test_fuera_de_la_ventana_no_hace_nada(entorno, dia):
    entorno(dia, actualizar=FALLA)
    assert entorno.ramas() == {"principal"}


def test_dia_13_prepara_sin_tocar_la_rama_principal(entorno):
    entorno(13)
    assert entorno.ramas() == {"principal", RAMA}
    assert entorno.publicado() == "viejo"


def test_fuente_sin_publicar_no_es_un_error(entorno):
    entorno(13, actualizar=SIN_DATOS)
    assert entorno.ramas() == {"principal"}


def test_ventana_cerrada_sin_datos_si_es_un_error(entorno):
    with pytest.raises(ErrorCiclo, match="se cerro"):
        entorno(22, actualizar=SIN_DATOS)


def test_con_candidata_no_vuelve_a_descargar(entorno):
    entorno(13)
    sha = entorno.sha(RAMA)
    entorno(14, actualizar=FALLA)
    assert entorno.sha(RAMA) == sha


def test_dia_21_valida_pero_no_publica(entorno):
    entorno(13)
    entorno(21)
    assert entorno.publicado() == "viejo"


def test_dia_22_publica(entorno):
    entorno(13)
    entorno(22, actualizar=FALLA)
    assert entorno.publicado() == "nuevo"


def test_repetir_el_dia_22_es_idempotente(entorno):
    entorno(13)
    entorno(22)
    sha = entorno.sha("principal")
    entorno(22, actualizar=FALLA)
    assert entorno.sha("principal") == sha


def test_fuente_que_publica_el_22_cierra_en_la_misma_corrida(entorno):
    entorno(22)
    assert entorno.publicado() == "nuevo"


def test_sin_cambios_no_hay_commit_ni_rama(entorno):
    entorno(13, actualizar=OK)
    assert entorno.ramas() == {"principal"}


def test_fallo_de_descarga_no_sube_nada(entorno):
    with pytest.raises(ErrorCiclo, match="fallo"):
        entorno(13, actualizar=FALLA)
    assert entorno.ramas() == {"principal"}


def test_pruebas_en_rojo_no_suben_candidata(entorno):
    with pytest.raises(ErrorCiclo, match="pruebas"):
        entorno(13, probar=FALLA)
    assert entorno.ramas() == {"principal"}


def test_pruebas_en_rojo_el_22_no_publican(entorno):
    entorno(13)
    with pytest.raises(ErrorCiclo, match="pruebas"):
        entorno(22, probar=FALLA)
    assert entorno.publicado() == "viejo"


def test_candidata_invalida_no_se_publica(entorno):
    entorno(13, actualizar=py(
        "open('master_data/dato.txt','w').write('malo'); open('master_data/invalido','w')"))
    with pytest.raises(ErrorCiclo, match="integridad"):
        entorno(22)
    assert entorno.publicado() == "viejo"
