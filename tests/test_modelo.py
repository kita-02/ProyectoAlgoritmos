"""Casos M1-M6 (Avance 8): el código implementa el modelo computacional.

Cada componente del modelo (entradas, variables, restricciones, supuestos,
función objetivo y propiedades de corrección) se comprueba sobre instancias
pequeñas reproducibles contra referencias independientes y contra el
ejemplo resuelto a mano.
"""
from __future__ import annotations

import pytest

from rsa_edu.__main__ import main
from rsa_edu.modelo import (INSTANCIA_MANUAL, MODELO, REQUISITOS, TIPOS, VALORES_MANUALES,
                            tabla_correspondencia, tabla_requisitos, tabla_texto,
                            verificar_instancia)


# M1 - el modelo cubre todos los tipos de componente que pide el avance
def test_M1_modelo_completo():
    tipos = {c.tipo for c in MODELO}
    assert tipos == set(TIPOS)
    assert all(c.codigo and c.simbolo and c.definicion for c in MODELO)


# M1 - cada requisito del caso de uso apunta a componentes que existen en el modelo
def test_M1_requisitos_trazables():
    simbolos = {c.simbolo for c in MODELO}
    for r in REQUISITOS:
        assert r.componentes and set(r.componentes) <= simbolos, r.id
    # y todo componente sirve al menos a un requisito o es una propiedad del modelo
    usados = {s for r in REQUISITOS for s in r.componentes}
    sin_requisito = [c.simbolo for c in MODELO if c.simbolo not in usados and c.tipo != "supuesto"]
    assert sin_requisito == []
    assert tabla_requisitos().count("\n") == len(REQUISITOS) + 1


# M2 - instancia del ejemplo manual: todas las filas coinciden, incluidos los valores a mano
def test_M2_instancia_manual():
    res = verificar_instancia(**INSTANCIA_MANUAL)
    assert res.correcto, tabla_texto(res)
    a_mano = {f.componente.simbolo: f.valor for f in res.filas if "(a mano)" in f.componente.simbolo}
    assert len(a_mano) == len(VALORES_MANUALES)
    assert a_mano["d (a mano)"] == 2753 and a_mano["c (a mano)"] == 2790


# M3 - cada componente del modelo se comprueba al menos una vez
def test_M3_todo_componente_comprobado():
    res = verificar_instancia(**INSTANCIA_MANUAL)
    comprobados = {f.componente.simbolo for f in res.filas}
    faltan = [c.simbolo for c in MODELO if c.simbolo not in comprobados]
    assert faltan == []


# M4 - otras instancias pequeñas (incluida una con e elegido automáticamente)
@pytest.mark.parametrize("p,q,e,m", [(89, 97, None, 1234), (11, 13, 7, 100),
                                     (101, 103, 65537 % 101 or 3, 0), (3, 5, 3, 14)])
def test_M4_otras_instancias(p, q, e, m):
    from math import gcd
    if e is not None and gcd(e, (p - 1) * (q - 1)) != 1:
        e = None
    res = verificar_instancia(p, q, e, m)
    assert res.correcto, tabla_texto(res)


# M5 - las restricciones del modelo se hacen cumplir en el código
@pytest.mark.parametrize("p,q,e,m", [(61, 51, 17, 65), (61, 61, 17, 65),
                                     (61, 53, 3, 65), (61, 53, 17, 3233)])
def test_M5_restricciones(p, q, e, m):
    with pytest.raises(ValueError):
        verificar_instancia(p, q, e, m)


def test_M5_instancia_grande_rechazada():
    with pytest.raises(ValueError, match="pequeñas"):
        verificar_instancia(2 ** 31 - 1, 2 ** 61 - 1, 65537, 5)


# M6 - CLI: python -m rsa_edu modelo
def test_M6_cli(capsys):
    assert main(["modelo"]) == 0
    out = capsys.readouterr().out
    assert "33/33" in out and "el código implementa el modelo" in out
    assert main(["modelo", "-p", "61", "-q", "51"]) == 1
    capsys.readouterr()
    assert main(["modelo", "--correspondencia"]) == 0
    assert capsys.readouterr().out.strip() == tabla_correspondencia()
