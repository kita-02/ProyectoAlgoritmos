"""G10 - pestaña Flujo de ejecución: flujo completo validado."""
from __future__ import annotations

import pytest

from rsa_edu.formatos import cargar_claves
from rsa_edu.interfaz.pestana_flujo import PASOS, flujo_completo


def test_G10_flujo_completo_valida(tmp_path):
    res = flujo_completo(bits=512, semilla=2026, mensajes=3, salida=tmp_path)
    assert res.validado and res.correctas == len(res.verificaciones) == 10 + 3
    assert {p for p, _, _ in res.verificaciones} == set(PASOS)
    assert (tmp_path / "metricas.csv").exists()
    pub, _ = cargar_claves(tmp_path / "clave.json")
    assert pub.n.bit_length() == 512
    assert res.mediana("descifrado", "tcr") < res.mediana("descifrado", "directo")


def test_G10_reproducible(tmp_path):
    a = flujo_completo(256, 7, 2, tmp_path / "a")
    b = flujo_completo(256, 7, 2, tmp_path / "b")
    assert (tmp_path / "a" / "clave.json").read_text() == (tmp_path / "b" / "clave.json").read_text()
    assert a.validado and b.validado and len(a.verificaciones) == len(b.verificaciones)


@pytest.mark.parametrize("bits, mensajes", [(63, 3), (8192, 3), (512, 0)])
def test_G10_argumentos_invalidos(tmp_path, bits, mensajes):
    with pytest.raises(ValueError):
        flujo_completo(bits, 1, mensajes, tmp_path)


def test_G10_flujo_avisa_cada_etapa(tmp_path):
    eventos = []
    res = flujo_completo(256, 3, 2, tmp_path, avisar=lambda *a: eventos.append(a))
    assert [e[:2] for e in eventos] == [(p, ev) for p in range(1, 7) for ev in ("inicio", "fin")]
    assert all(e[3] for e in eventos if e[1] == "fin") and res.validado
    assert set(res.detalles) == set(range(1, 7))
