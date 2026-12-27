"""Pestaña «Demo completa (Avance 11)»: de la instancia al resultado validado."""
from __future__ import annotations

import random
import statistics
import time
from dataclasses import dataclass, field
from pathlib import Path

from ..aritmetica import exp_modular_rapida, exp_modular_ventana
from ..ataque import romper_clave
from ..formatos import (cargar_claves, cargar_instancias, escribir_resultados, guardar_claves,
                        guardar_instancias)
from ..primalidad import es_primo, miller_rabin, miller_rabin_determinista
from ..rsa import cifrar, descifrar, descifrar_crt, generar_claves_aleatorias
from .comun import medir, raiz_proyecto

PASOS = ("1. Preparar la instancia", "2. Cargar y validar los archivos",
         "3. Primalidad de p y q", "4. Cifrar y descifrar con cada alternativa",
         "5. Ataque a una clave pequeña", "6. Registrar métricas")
COLUMNAS_VERIF = (("paso", "Paso", 260, "w"), ("verificacion", "Verificación", 560, "w"),
                  ("ok", "Resultado", 90, "center"))
COLUMNAS_METRICAS = (("etapa", "Etapa", 140, "w"), ("alternativa", "Alternativa", 140, "w"),
                     ("ms", "Tiempo mediano (ms)", 170, "e"),
                     ("mult", "Multiplicaciones (mediana)", 220, "e"))


# ---------------------------------------------------------------- lógica
@dataclass
class ResultadoDemo:
    bits: int
    verificaciones: list[tuple[str, str, bool]] = field(default_factory=list)
    metricas: list[dict] = field(default_factory=list)
    carpeta: Path | None = None
    ms_claves: float = 0.0

    @property
    def correctas(self) -> int:
        return sum(ok for _, _, ok in self.verificaciones)

    @property
    def validado(self) -> bool:
        return self.correctas == len(self.verificaciones) > 0

    def mediana(self, etapa: str, alternativa: str, campo: str = "ms") -> float:
        return statistics.median(float(m[campo]) for m in self.metricas
                                 if m["etapa"] == etapa and m["alternativa"] == alternativa)


def demo_completa(bits: int = 1024, semilla: int = 2026, mensajes: int = 5,
                  salida: Path | None = None) -> ResultadoDemo:
    """Recorre el flujo completo del sistema y verifica cada paso (como scripts/demo_completa.py)."""
    if not 64 <= bits <= 4096 or bits % 2:
        raise ValueError("Los bits deben ser un número par entre 64 y 4096.")
    if not 1 <= mensajes <= 50:
        raise ValueError("Use entre 1 y 50 mensajes.")
    salida = Path(salida) if salida else raiz_proyecto() / "resultados" / "demo"
    rng = random.Random(semilla)
    res = ResultadoDemo(bits, carpeta=salida)

    def check(paso: int, texto: str, cond: bool) -> None:
        res.verificaciones.append((PASOS[paso - 1], texto, bool(cond)))

    t0 = time.perf_counter()
    kp = generar_claves_aleatorias(bits, rng=rng)
    res.ms_claves = (time.perf_counter() - t0) * 1000
    ms = [rng.randrange(kp.publica.n) for _ in range(mensajes)]
    guardar_claves(salida / "clave.json", kp)
    guardar_instancias(salida / "mensajes.json", [{"n": m} for m in ms], "mixto",
                       {"semilla": semilla, "bits": bits})
    check(1, f"clave FIPS 186-5 de {bits} bits y {mensajes} mensajes guardados en JSON "
             f"({res.ms_claves:.0f} ms)", (salida / "clave.json").exists())

    pub, priv = cargar_claves(salida / "clave.json")
    leidos = [x["n"] for x in cargar_instancias(salida / "mensajes.json")]
    check(2, "la clave leída es igual a la generada", pub == kp.publica and priv == kp.privada)
    check(2, "los mensajes leídos son iguales", leidos == ms)
    check(2, f"n tiene exactamente {bits} bits", pub.n.bit_length() == bits)

    for nombre, x in (("p", priv.p), ("q", priv.q)):
        check(3, f"{nombre} es primo (Miller-Rabin = es_primo)",
              miller_rabin(x, rng=random.Random(semilla)) and es_primo(x))
    check(3, "n no es primo (Miller-Rabin lo detecta como compuesto)",
          not miller_rabin(pub.n, rng=rng))
    check(3, "modo determinista exacto en 2^61 − 1", miller_rabin_determinista(2 ** 61 - 1))

    for i, m in enumerate(leidos):
        cb, ms_b, kb = medir(lambda k, m=m: exp_modular_rapida(m, pub.e, pub.n, k))
        cv, ms_v, kv = medir(lambda k, m=m: exp_modular_ventana(m, pub.e, pub.n, cont=k))
        c = cifrar(m, pub)
        md, ms_d, kd = medir(lambda k, c=c: descifrar(c, priv, cont=k))
        mt, ms_t, kt = medir(lambda k, c=c: descifrar_crt(c, priv, cont=k))
        ok = cb == cv == c == pow(m, pub.e, pub.n) and md == mt == m
        for etapa, alt, t, k in (("cifrado", "binaria", ms_b, kb), ("cifrado", "ventana", ms_v, kv),
                                 ("descifrado", "directo", ms_d, kd), ("descifrado", "tcr", ms_t, kt)):
            res.metricas.append({"etapa": etapa, "alternativa": alt, "dato": f"m{i}",
                                 "ms": f"{t:.3f}", "mult_mod": k.mult_mod, "ok": ok})
        check(4, f"mensaje {i + 1}: binaria = ventana = pow y directo = TCR = m", ok)

    chica = generar_claves_aleatorias(48, rng=random.Random(semilla))
    t0 = time.perf_counter()
    rota = romper_clave(chica.publica.n, chica.publica.e, rng=random.Random(semilla))
    ms_a = (time.perf_counter() - t0) * 1000
    check(5, f"clave de 48 bits: se factoriza n y el d recuperado descifra ({ms_a:.1f} ms)",
          pow(cifrar(12345, chica.publica), rota.d, chica.publica.n) == 12345)

    escribir_resultados(salida / "metricas.csv", res.metricas)
    check(6, f"métricas guardadas en {salida.name}/metricas.csv", (salida / "metricas.csv").exists())
    return res


# ---------------------------------------------------------------- ventana
class PestanaDemo:
    titulo = "Demo completa (A11)"

    def __init__(self, padre, app) -> None:
        import tkinter as tk
        from tkinter import ttk

        from . import componentes as ui

        self.app, self.ui = app, ui
        self.marco = ttk.Frame(padre)
        ui.descripcion(self.marco, "Avance 11. Demostración completa del sistema, desde la "
                       "preparación de una instancia hasta la producción y validación de "
                       "resultados: genera y guarda la clave, la vuelve a leer, ejecuta cada "
                       "alternativa, verifica contra referencias externas, ataca una clave "
                       "pequeña y registra las métricas en resultados/demo/.")

        f = ui.seccion(self.marco, "Configuración")
        ttk.Label(f, text="Tamaño de la clave (bits)").grid(row=0, column=0, sticky="w",
                                                            padx=(0, 6))
        self.bits = tk.StringVar(value="1024")
        ttk.Combobox(f, textvariable=self.bits, values=("512", "1024", "2048"),
                     width=8).grid(row=0, column=1, sticky="w")
        self.mensajes = ui.campo(f, 1, "Mensajes", "5", ancho=8)
        self.botones = ui.botones(f, ("Ejecutar demostración completa", self.ejecutar))

        v = ui.seccion(self.marco, "Verificaciones")
        self.tabla = ui.Tabla(v, COLUMNAS_VERIF, alto=13)
        self.tabla.marco.pack(fill="x")
        self.veredicto = ui.Veredicto(v)
        self.veredicto.etiqueta.pack(fill="x", pady=(8, 0))

        m = ui.seccion(self.marco, "Métricas registradas")
        self.metricas = ui.Tabla(m, COLUMNAS_METRICAS, alto=4)
        self.metricas.marco.pack(fill="x")

    def ejecutar(self) -> None:
        from .comun import leer_entero
        try:
            bits = leer_entero(self.bits.get(), "los bits")
            cantidad = leer_entero(self.mensajes.get(), "los mensajes", 1)
            semilla = self.app.semilla()
        except ValueError as exc:
            self.ui.mostrar_error(exc)
            return
        self.ui.ejecutar(self.app.raiz, self.app.estado,
                         f"Ejecutando la demostración completa ({bits} bits)…",
                         lambda: demo_completa(bits, semilla, cantidad), self.mostrar,
                         self.botones)

    def mostrar(self, res: ResultadoDemo) -> None:
        self.tabla.limpiar()
        for paso, texto, ok in res.verificaciones:
            self.tabla.agregar((paso, texto, "✓" if ok else "✗"), None if ok else "falla")
        self.metricas.limpiar()
        for etapa, alt in (("cifrado", "binaria"), ("cifrado", "ventana"),
                           ("descifrado", "directo"), ("descifrado", "tcr")):
            self.metricas.agregar((etapa, alt, f"{res.mediana(etapa, alt):.3f}",
                                   f"{res.mediana(etapa, alt, 'mult_mod'):,.0f}"),
                                  "destacada" if alt in ("ventana", "tcr") else None)
        mejora = res.mediana("descifrado", "directo") / res.mediana("descifrado", "tcr")
        estado = "SISTEMA VALIDADO" if res.validado else "HAY FALLAS"
        self.veredicto.mostrar(f"{res.correctas}/{len(res.verificaciones)} verificaciones "
                               f"correctas → {estado}. Descifrado con TCR {mejora:.2f} veces más "
                               f"rápido que el directo.", ok=res.validado)
