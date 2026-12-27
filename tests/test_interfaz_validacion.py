"""G8 - pestaña Validación (Avance 9): técnica avanzada y ejecución de pruebas."""
from __future__ import annotations

from pathlib import Path

import pytest

from rsa_edu.interfaz.pestana_validacion import (GRUPOS, demostrar_tecnica, ejecutar_pruebas,
                                                 leer_junit)

RAIZ = Path(__file__).resolve().parents[1]


def test_G8_tecnica_avanzada():
    casos = demostrar_tecnica((256,), 2026)
    assert len(casos) == 4 and all(c.ok for c in casos)
    assert "testigo" in casos[0].resultado and "se niega" in casos[2].resultado


def test_G8_leer_junit(tmp_path):
    xml = tmp_path / "r.xml"
    xml.write_text("""<testsuites><testsuite>
      <testcase classname="tests.test_a" name="t1" time="0.5"/>
      <testcase classname="tests.test_a" name="t2" time="0.1"><failure/></testcase>
      <testcase classname="tests.test_b" name="t3" time="0.2"><skipped/></testcase>
    </testsuite></testsuites>""", encoding="utf-8")
    a, b = leer_junit(xml)
    assert (a.archivo, a.pasaron, a.fallaron) == ("tests/test_a.py", 1, 1)
    assert (b.archivo, b.omitidas) == ("tests/test_b.py", 1)


def test_G8_ejecutar_un_grupo_de_pruebas(monkeypatch):
    monkeypatch.setitem(GRUPOS, "solo formatos", ["tests/test_formatos.py"])
    res = ejecutar_pruebas("solo formatos", RAIZ)
    assert res.correcto and [a.archivo for a in res.archivos] == ["tests/test_formatos.py"]


def test_G8_grupo_desconocido():
    with pytest.raises(ValueError):
        ejecutar_pruebas("no existe", RAIZ)
