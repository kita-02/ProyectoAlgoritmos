"""G7 - pestaña Modelo (Avance 8): lógica, sin pantalla."""
from __future__ import annotations

from rsa_edu.interfaz.pestana_modelo import (filas_comprobacion, filas_correspondencia,
                                             filas_requisitos, formatear, verificar)
from rsa_edu.modelo import MODELO, REQUISITOS


def test_G7_instancia_del_informe():
    res = verificar(61, 53, 17, 65)
    assert res.valido and res.resultado.correcto
    assert res.resumen.startswith("Componentes comprobados: 33/33")
    filas = filas_comprobacion(res.resultado)
    assert len(filas) == 33 and all(f[-1] == "✓" for f in filas)
    assert ("variable", "d = e⁻¹ mod φ(n)", "2753", "2753", "✓") in filas


def test_G7_entrada_invalida_se_rechaza():
    res = verificar(61, 51, 17, 65)
    assert not res.valido and "51 no es primo" in res.resumen


def test_G7_otra_instancia_pequena():
    res = verificar(89, 97, None, 1234)
    assert res.valido and res.resultado.correcto


def test_G7_tablas_de_correspondencia_y_requisitos():
    assert len(filas_correspondencia()) == len(MODELO)
    assert len(filas_requisitos()) == len(REQUISITOS)
    assert formatear(True) == "sí" and formatear(False) == "no" and formatear(7) == "7"
