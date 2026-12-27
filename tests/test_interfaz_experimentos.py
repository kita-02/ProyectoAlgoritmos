"""G9 - pestaña Experimentos (Avance 10): lectura de los resultados definitivos."""
from __future__ import annotations

from pathlib import Path

import pytest

from rsa_edu.interfaz.pestana_experimentos import (EXPERIMENTOS, ajustes_coinciden,
                                                   cargar_experimento, leer_tabla_md,
                                                   resumen_corrida)

RAIZ = Path(__file__).resolve().parents[1]


def test_G9_resumen_de_la_corrida():
    r = resumen_corrida(RAIZ)
    assert (r["mediciones"], r["fallas"], r["semilla"], r["repeticiones"]) == (373, 0, 2026, 5)
    assert ajustes_coinciden(RAIZ) == (20, 20)


@pytest.mark.parametrize("clave", list(EXPERIMENTOS))
def test_G9_cada_experimento(clave):
    exp = cargar_experimento(clave, RAIZ)
    assert exp.filas and exp.encabezado and exp.figura is not None
    assert exp.mediciones > 0 and exp.fallas == 0
    assert all(r["coincide"] == "sí" for r in exp.ajustes)


def test_G9_tabla_e6_coincide_con_el_documento():
    exp = cargar_experimento("E6", RAIZ)
    total_2048 = [f for f in exp.filas if f[0] == "2048" and f[1] == "TOTAL"][0]
    assert total_2048[-1] == "5.64x"


def test_G9_errores(tmp_path):
    with pytest.raises(ValueError):
        cargar_experimento("E9", RAIZ)
    with pytest.raises(ValueError):
        cargar_experimento("E1", tmp_path)
    (tmp_path / "x.md").write_text("sin tabla", encoding="utf-8")
    with pytest.raises(ValueError):
        leer_tabla_md(tmp_path / "x.md")
