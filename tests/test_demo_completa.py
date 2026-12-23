"""Caso I8 (Avance 11): la demostración completa del sistema termina validada."""
from __future__ import annotations

import csv
import subprocess
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]


def test_I8_demo_completa(tmp_path):
    r = subprocess.run([sys.executable, str(RAIZ / "scripts" / "demo_completa.py"),
                        "--bits", "256", "--mensajes", "3", "--salida", str(tmp_path)],
                       capture_output=True, text=True, encoding="utf-8")
    assert r.returncode == 0, r.stdout + r.stderr
    assert "SISTEMA VALIDADO" in r.stdout
    for archivo in ("clave.json", "mensajes.json", "metricas.csv", "resumen.md"):
        assert (tmp_path / archivo).is_file()
    with (tmp_path / "metricas.csv").open(encoding="utf-8") as f:
        filas = list(csv.DictReader(f))
    assert len(filas) == 2 + 3 * 4 and all(fila["ok"] == "True" for fila in filas)


def test_I8_demo_completa_rechaza_bits_invalidos(tmp_path):
    r = subprocess.run([sys.executable, str(RAIZ / "scripts" / "demo_completa.py"),
                        "--bits", "15", "--salida", str(tmp_path)],
                       capture_output=True, text=True, encoding="utf-8")
    assert r.returncode != 0
