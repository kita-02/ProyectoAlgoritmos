"""Pestaña «Validación (Avance 9)»: técnica avanzada y pruebas automatizadas."""
from __future__ import annotations

import random
import subprocess
import sys
import tempfile
import time
import xml.etree.ElementTree as ET
from dataclasses import dataclass, field
from pathlib import Path

from .. import primalidad
from ..primalidad import (BASES_DETERMINISTAS, LIMITE_DETERMINISTA, descomponer, es_primo,
                          es_testigo, generar_primo, miller_rabin, miller_rabin_determinista)
from .comun import raiz_proyecto

# Grupos de pruebas que se pueden ejecutar desde la ventana (archivos o marca).
GRUPOS = {
    "Básicas: unitarias por módulo": ["tests/test_aritmetica.py", "tests/test_primalidad.py",
                                      "tests/test_factorizacion.py", "tests/test_rsa.py"],
    "Integración, propiedades y formatos": ["tests/test_integracion.py",
                                            "tests/test_propiedades.py",
                                            "tests/test_formatos.py"],
    "Modelo e interoperabilidad (A8, A9)": ["tests/test_modelo.py",
                                            "tests/test_interoperabilidad.py"],
    "Experimentos y demostraciones": ["tests/test_experimentos.py",
                                      "tests/test_demo_optimizacion.py",
                                      "tests/test_demo_completa.py"],
    "Escala: números grandes (unos minutos)": ["-m", "escala"],
    "Todas las rápidas (sin escala, ~1 min)": ["-m", "not escala"],
}
COLUMNAS_PRUEBAS = (
    ("archivo", "Archivo de pruebas", 330, "w"),
    ("pasaron", "Pasaron", 90, "e"),
    ("fallaron", "Fallaron", 90, "e"),
    ("omitidas", "Omitidas", 90, "e"),
    ("tiempo", "Tiempo (s)", 100, "e"),
)
COLUMNAS_TECNICA = (
    ("caso", "Caso", 290, "w"),
    ("resultado", "Qué se observa", 720, "w"),
    ("ok", "¿Correcto?", 90, "center"),
)

REQUISITOS = ("exponenciación modular rápida; n impar > 3; fuente aleatoria para las bases")
LIMITACIONES = ("probabilístico por encima de 3,18·10²³ (error ≤ 4⁻ʳ); no da certificado de "
                "primalidad; no factoriza; con bases fijas un adversario puede construir "
                "compuestos que pasan")
APLICACION = ("generar p y q de RSA; validar primos recibidos; filtrar candidatos en "
              "factorización")


# ---------------------------------------------------------------- lógica: técnica avanzada
@dataclass
class Caso:
    caso: str
    resultado: str
    ok: bool


def _fermat(n: int, a: int) -> bool:
    return pow(a, n - 1, n) == 1


def _generar_contando(bits: int, semilla: int, criba: bool) -> tuple[int, int]:
    """Genera un primo y cuenta las llamadas a Miller-Rabin (es_primo)."""
    original, llamadas = primalidad.es_primo, [0]

    def contar(*args, **kw):
        llamadas[0] += 1
        return original(*args, **kw)
    primalidad.es_primo = contar
    try:
        return generar_primo(bits, random.Random(semilla), criba=criba), llamadas[0]
    finally:
        primalidad.es_primo = original


def demostrar_tecnica(bits: tuple[int, ...] = (1024,), semilla: int = 2026) -> list[Caso]:
    """Miller-Rabin: por qué funciona, dónde falla una base y su límite determinista."""
    casos = []
    s, d = descomponer(561)
    fermat = all(_fermat(561, b) for b in (2, 5, 7, 13))
    testigo = es_testigo(2, s, d, 561)
    casos.append(Caso("561 = 3·11·17 (Carmichael)",
                      f"Fermat con bases 2, 5, 7, 13: {'cree que es primo' if fermat else 'no'}; "
                      f"Miller-Rabin base 2: {'testigo → compuesto' if testigo else 'pasa'}",
                      fermat and testigo))
    s, d = descomponer(2047)
    miente2, testigo3 = not es_testigo(2, s, d, 2047), es_testigo(3, s, d, 2047)
    casos.append(Caso("2047 = 23·89 (pseudoprimo fuerte)",
                      f"base 2 {'miente' if miente2 else 'es testigo'}; "
                      f"base 3 {'es testigo → compuesto' if testigo3 else 'miente'}",
                      miente2 and testigo3))
    L = LIMITE_DETERMINISTA
    s, d = descomponer(L)
    mienten = sum(not es_testigo(b, s, d, L) for b in BASES_DETERMINISTAS)
    try:
        miller_rabin_determinista(L)
        rechaza = False
    except ValueError:
        rechaza = True
    aleatorio = miller_rabin(L, rng=random.Random(semilla))
    casos.append(Caso("ψ₁₂ = 3,18·10²³ (límite del modo determinista)",
                      f"mienten {mienten}/12 bases fijas; el modo determinista "
                      f"{'se niega a responder' if rechaza else 'respondería mal'}; "
                      f"MR aleatorio: {'compuesto' if not aleatorio else 'primo'}",
                      mienten == 12 and rechaza and not aleatorio))
    for b in bits:
        p, mr_con = _generar_contando(b, semilla, criba=True)
        q, candidatos = _generar_contando(b, semilla, criba=False)
        mismo = p == q and p.bit_length() == b and es_primo(p, rng=random.Random(1))
        casos.append(Caso(f"Generar un primo de {b} bits para RSA",
                              f"{candidatos} candidatos; con criba solo {mr_con} van a MR "
                          f"({1 - mr_con / candidatos:.0%} evitados); error ≤ 4⁻²⁰; "
                          f"{'mismo primo con y sin criba' if mismo else 'primos distintos'}",
                          mismo))
    return casos


# ---------------------------------------------------------------- lógica: pruebas
@dataclass
class ResumenArchivo:
    archivo: str
    pasaron: int = 0
    fallaron: int = 0
    omitidas: int = 0
    segundos: float = 0.0


@dataclass
class ResultadoPruebas:
    grupo: str
    archivos: list[ResumenArchivo] = field(default_factory=list)
    segundos: float = 0.0
    salida: str = ""

    @property
    def pasaron(self) -> int:
        return sum(a.pasaron for a in self.archivos)

    @property
    def fallaron(self) -> int:
        return sum(a.fallaron for a in self.archivos)

    @property
    def omitidas(self) -> int:
        return sum(a.omitidas for a in self.archivos)

    @property
    def correcto(self) -> bool:
        return self.fallaron == 0 and self.pasaron > 0


def leer_junit(ruta: Path) -> list[ResumenArchivo]:
    """Agrupa por archivo los resultados de un informe JUnit XML de pytest."""
    por_archivo: dict[str, ResumenArchivo] = {}
    for caso in ET.parse(ruta).getroot().iter("testcase"):
        clase = caso.get("classname", "")
        archivo = "tests/" + clase.split(".")[1] + ".py" if clase.startswith("tests.") \
            else clase.split(".")[0] + ".py"
        r = por_archivo.setdefault(archivo, ResumenArchivo(archivo))
        r.segundos += float(caso.get("time", 0))
        if caso.find("skipped") is not None:
            r.omitidas += 1
        elif caso.find("failure") is not None or caso.find("error") is not None:
            r.fallaron += 1
        else:
            r.pasaron += 1
    return sorted(por_archivo.values(), key=lambda r: r.archivo)


def ejecutar_pruebas(grupo: str, raiz: Path | None = None) -> ResultadoPruebas:
    """Ejecuta un grupo de pruebas con pytest en un proceso aparte."""
    if grupo not in GRUPOS:
        raise ValueError(f"Grupo de pruebas desconocido: {grupo}")
    raiz = raiz or raiz_proyecto()
    if not (raiz / "tests").is_dir():
        raise ValueError(f"No se encontró la carpeta tests/ en {raiz}.")
    with tempfile.TemporaryDirectory() as tmp:
        xml = Path(tmp) / "resultado.xml"
        orden = [sys.executable, "-m", "pytest", "-q", "-o", "addopts=", "-p", "no:cacheprovider",
                 f"--junitxml={xml}", "--ignore=tests/test_interfaz_ventana.py",
                 *GRUPOS[grupo]]
        t0 = time.perf_counter()
        proc = subprocess.run(orden, cwd=raiz, capture_output=True, text=True,
                              encoding="utf-8", errors="replace")
        segundos = time.perf_counter() - t0
        if not xml.exists():
            raise RuntimeError("pytest no se pudo ejecutar:\n" + (proc.stderr or proc.stdout)[-800:])
        archivos = leer_junit(xml)
    ultima = (proc.stdout.strip().splitlines() or [""])[-1]
    return ResultadoPruebas(grupo, archivos, segundos, ultima)


# ---------------------------------------------------------------- ventana
class PestanaValidacion:
    titulo = "Validación (A9)"

    def __init__(self, padre, app) -> None:
        import tkinter as tk
        from tkinter import ttk

        from . import componentes as ui

        self.app, self.ui = app, ui
        self.marco = ttk.Frame(padre)
        ui.descripcion(self.marco, "Avance 9. Técnica avanzada central: Miller-Rabin para "
                       "generar los primos de RSA, con sus requisitos, limitaciones y "
                       "situaciones de aplicación. Debajo se ejecutan las pruebas finales "
                       "(básicas, límite, adversas, de integración y de escala).")

        t = ui.seccion(self.marco, "Técnica avanzada: Miller-Rabin")
        self.tabla_tecnica = ui.Tabla(t, COLUMNAS_TECNICA, alto=5)
        self.tabla_tecnica.marco.grid(row=0, column=0, columnspan=4, sticky="we")
        for i, (titulo, texto) in enumerate((("Requisitos", REQUISITOS),
                                             ("Limitaciones", LIMITACIONES),
                                             ("Aplicación", APLICACION)), start=1):
            ttk.Label(t, text=titulo + ":", font=("TkDefaultFont", 9, "bold")).grid(
                row=i, column=0, sticky="nw", pady=(6, 0))
            ttk.Label(t, text=texto, wraplength=800, justify="left").grid(
                row=i, column=1, columnspan=3, sticky="w", pady=(6, 0))
        self.botones_tecnica = ui.botones(t, ("Demostrar la técnica", self.demostrar))
        self.veredicto_tecnica = ui.Veredicto(t)
        self.veredicto_tecnica.etiqueta.grid(row=100, column=0, columnspan=4, sticky="w",
                                             pady=(8, 0))
        t.columnconfigure(1, weight=1)

        p = ui.seccion(self.marco, "Pruebas automatizadas")
        ttk.Label(p, text="Grupo").grid(row=0, column=0, sticky="w", padx=(0, 6))
        self.grupo = tk.StringVar(value=list(GRUPOS)[0])
        ttk.Combobox(p, textvariable=self.grupo, values=list(GRUPOS), state="readonly",
                     width=42).grid(row=0, column=1, sticky="w")
        self.botones_pruebas = ui.botones(p, ("Ejecutar pruebas", self.ejecutar))
        self.tabla = ui.Tabla(p, COLUMNAS_PRUEBAS, alto=6)
        self.tabla.marco.grid(row=100, column=0, columnspan=4, sticky="we", pady=(10, 0))
        self.veredicto = ui.Veredicto(p)
        self.veredicto.etiqueta.grid(row=101, column=0, columnspan=4, sticky="w", pady=(8, 0))
        p.columnconfigure(3, weight=1)

    def demostrar(self) -> None:
        try:
            semilla = self.app.semilla()
        except ValueError as exc:
            self.ui.mostrar_error(exc)
            return
        self.ui.ejecutar(self.app.raiz, self.app.estado, "Demostrando Miller-Rabin…",
                         lambda: demostrar_tecnica((1024,), semilla), self.mostrar_tecnica,
                         self.botones_tecnica)

    def mostrar_tecnica(self, casos: list[Caso]) -> None:
        self.tabla_tecnica.limpiar()
        for c in casos:
            self.tabla_tecnica.agregar((c.caso, c.resultado, "✓" if c.ok else "✗"),
                                       None if c.ok else "falla")
        if all(c.ok for c in casos):
            self.veredicto_tecnica.mostrar(f"{len(casos)}/{len(casos)} comprobaciones correctas.")
        else:
            self.veredicto_tecnica.mostrar("Alguna comprobación falló.", ok=False)

    def ejecutar(self) -> None:
        grupo = self.grupo.get()
        self.ui.ejecutar(self.app.raiz, self.app.estado, f"Ejecutando pruebas: {grupo}…",
                         lambda: ejecutar_pruebas(grupo), self.mostrar, self.botones_pruebas)

    def mostrar(self, res: ResultadoPruebas) -> None:
        self.tabla.limpiar()
        for a in res.archivos:
            self.tabla.agregar((a.archivo, a.pasaron, a.fallaron, a.omitidas, f"{a.segundos:.1f}"),
                               "falla" if a.fallaron else None)
        texto = (f"{res.pasaron} pasaron, {res.fallaron} fallaron, {res.omitidas} omitidas "
                 f"({res.segundos:.0f} s).")
        if res.omitidas:
            texto += " Las omitidas necesitan algo que no está instalado (por ejemplo cryptography)."
        self.veredicto.mostrar(texto, ok=res.correcto)
