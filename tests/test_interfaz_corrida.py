"""G11 - correr los experimentos desde la interfaz (Avance 10): benchmark -> gráficos -> ajustes."""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import pytest

from rsa_edu.interfaz.pestana_experimentos import (MODOS, ajustes_coinciden,
                                                   cargar_experimento, comando_corrida,
                                                   correr_experimentos)

RAIZ = Path(__file__).resolve().parents[1]
MINI = {   # los seis experimentos con tamaños mínimos: pocos segundos
    "nombre": "mini", "semilla": 2026, "repeticiones": 1, "calentamiento": 0,
    "instancias": "data/instancias",
    "E1_primalidad": {"algoritmos": ["division_tentativa", "miller_rabin",
                                     "miller_rabin_determinista"],
                      "rondas_mr": 10, "max_bits_tentativa": 28, "max_bits": 64},
    "E2_factorizacion": {"algoritmos": ["tentativa", "rho", "brent"],
                         "max_bits_tentativa": 28, "max_bits": 40},
    "E3_exponenciacion": {"algoritmos": ["binaria", "ventana"], "bits": [128, 256, 512],
                          "instancias_por_tamano": 1},
    "E4_descifrado": {"bits": [256, 512, 768], "claves_por_tamano": 1, "mensajes_por_clave": 2},
    "E5_generacion_primos": {"bits": [128], "instancias_por_tamano": 1},
    "E6_pipeline": {"bits": [256, 384, 512], "semillas_por_tamano": 1, "mensajes": 2},
}


def test_G11_configuracion_rapida_existe():
    cfg = json.loads((RAIZ / "config" / "rapido.json").read_text(encoding="utf-8"))
    assert cfg["semilla"] == 2026 and cfg["nombre"] == "corrida_rapida"
    assert {k.split("_")[0] for k in cfg if k.startswith("E")} == {f"E{i}" for i in range(1, 7)}
    assert set(MODOS) == {"rapida", "completa"}


def test_G11_comando():
    cmd = comando_corrida("rapida", RAIZ)
    assert cmd[0] == sys.executable and cmd[-2:] == ["--modo", "rapida"]
    assert cmd[2].endswith("corrida_experimentos.py")
    with pytest.raises(ValueError):
        comando_corrida("otra", RAIZ)


def test_G11_corrida_desde_la_interfaz(tmp_path):
    for m in ("sympy", "pandas", "matplotlib"):
        pytest.importorskip(m)
    config = tmp_path / "mini.json"
    config.write_text(json.dumps(MINI), encoding="utf-8")
    salida = tmp_path / "resultados" / "mini"
    lineas: list[str] = []
    carpeta = correr_experimentos("rapida", lineas.append, RAIZ, str(config), salida)
    assert carpeta == salida
    assert any(l.startswith("[paso 1/3]") for l in lineas) and lineas[-1].startswith("FIN:")
    for archivo in ("E1.csv", "E6.csv", "metadatos.json", "ajustes.csv", "ajustes.md",
                    "figuras/E6_pipeline.png", "tablas/E6.md"):
        assert (salida / archivo).exists(), archivo
    meta = json.loads((salida / "metadatos.json").read_text(encoding="utf-8"))
    assert sum(e["fallas"] for e in meta["experimentos"].values()) == 0
    ok, total = ajustes_coinciden(tmp_path, "mini")
    assert total > 0
    exp = cargar_experimento("E6", tmp_path, "mini")
    assert exp.figura is not None and exp.fallas == 0


def test_G11_script_rechaza_modo_invalido():
    r = subprocess.run([sys.executable, str(RAIZ / "scripts" / "corrida_experimentos.py"),
                        "--modo", "otra"], capture_output=True, text=True)
    assert r.returncode != 0
