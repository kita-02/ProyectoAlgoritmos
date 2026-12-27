"""Pestaña «Experimentos (Avance 10)»: correr los experimentos y ver tablas, gráficos y ajustes."""
from __future__ import annotations

import csv
import json
import os
import subprocess
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable

from .comun import raiz_proyecto

EXPERIMENTOS = {
    "E1": ("Primalidad: división de prueba frente a Miller-Rabin", "E1_primalidad.png"),
    "E2": ("Factorización: división de prueba, Pollard Rho y Brent", "E2_factorizacion.png"),
    "E3": ("Exponenciación modular: binaria frente a ventana deslizante",
           "E3_exponenciacion.png"),
    "E4": ("Descifrado: directo frente a Teorema Chino del Resto", "E4_descifrado.png"),
    "E5": ("Generación de primos: sin criba frente a con criba", "E5_generacion_primos.png"),
    "E6": ("Pipeline RSA completo: base frente a optimizado", "E6_pipeline.png"),
}
# Corridas que se pueden lanzar desde la ventana (las mismas de scripts/corrida_experimentos.py)
MODOS = {
    "rapida": ("Rápida: los 6 experimentos con tamaños reducidos (2 a 3 min)", "corrida_rapida"),
    "completa": ("Completa: la corrida definitiva del informe (unos 55 min)", "corrida_completa"),
}
# Carpetas de resultados que se pueden mostrar, en este orden
CARPETAS = {
    "definitivo": "definitivo: corrida definitiva del informe",
    "corrida_rapida": "corrida_rapida: última corrida rápida desde la interfaz",
    "corrida_completa": "corrida_completa: última corrida completa desde la interfaz",
}
COLUMNAS_AJUSTES = (
    ("algoritmo", "Algoritmo", 170, "w"),
    ("modelo", "Modelo ajustado", 190, "w"),
    ("observado", "Medido", 90, "e"),
    ("teorico", "Teoría", 110, "e"),
    ("r2", "R²", 70, "e"),
    ("coincide", "¿Coincide?", 85, "center"),
    ("nota", "Interpretación", 330, "w"),
)


# ---------------------------------------------------------------- lógica
def carpeta_resultados(nombre: str = "definitivo", raiz: Path | None = None) -> Path:
    return (raiz or raiz_proyecto()) / "resultados" / nombre


def carpeta_definitiva(raiz: Path | None = None) -> Path:
    return carpeta_resultados("definitivo", raiz)


def carpetas_disponibles(raiz: Path | None = None) -> list[str]:
    """Carpetas de CARPETAS que ya tienen una corrida terminada (con ajustes.csv)."""
    return [n for n in CARPETAS if (carpeta_resultados(n, raiz) / "ajustes.csv").exists()]


def leer_tabla_md(ruta: Path) -> tuple[list[str], list[list[str]]]:
    """Lee una tabla Markdown (encabezado | separador | filas)."""
    lineas = [l.strip() for l in ruta.read_text(encoding="utf-8").splitlines()
              if l.strip().startswith("|")]
    if len(lineas) < 2:
        raise ValueError(f"{ruta.name} no contiene una tabla.")

    def celdas(l: str) -> list[str]:
        return [c.strip() for c in l.strip("|").split("|")]
    return celdas(lineas[0]), [celdas(l) for l in lineas[2:]]


@dataclass
class Experimento:
    clave: str
    titulo: str
    encabezado: list[str]
    filas: list[list[str]]
    ajustes: list[dict] = field(default_factory=list)
    figura: Path | None = None
    mediciones: int = 0
    fallas: int = 0


def cargar_experimento(clave: str, raiz: Path | None = None,
                       carpeta: str = "definitivo") -> Experimento:
    if clave not in EXPERIMENTOS:
        raise ValueError(f"Experimento desconocido: {clave}")
    ruta = carpeta_resultados(carpeta, raiz)
    if not ruta.is_dir():
        raise ValueError(f"No se encontró {ruta}. Ejecute la corrida primero.")
    titulo, imagen = EXPERIMENTOS[clave]
    encabezado, filas = leer_tabla_md(ruta / "tablas" / f"{clave}.md")
    with open(ruta / "ajustes.csv", encoding="utf-8", newline="") as f:
        ajustes = [r for r in csv.DictReader(f) if r["experimento"] == clave]
    meta = resumen_corrida(raiz, carpeta)["experimentos"].get(clave, {})
    figura = ruta / "figuras" / imagen
    return Experimento(clave, titulo, encabezado, filas, ajustes,
                       figura if figura.exists() else None,
                       meta.get("filas", 0), meta.get("fallas", 0))


def resumen_corrida(raiz: Path | None = None, carpeta: str = "definitivo") -> dict:
    """Datos de metadatos.json: fecha, Python, semilla, repeticiones y filas por experimento."""
    meta = json.loads((carpeta_resultados(carpeta, raiz) / "metadatos.json")
                      .read_text(encoding="utf-8"))
    total = sum(e["filas"] for e in meta["experimentos"].values())
    fallas = sum(e["fallas"] for e in meta["experimentos"].values())
    return {"fecha": meta["fecha"][:16].replace("T", " "), "python": meta["python"],
            "semilla": meta["semilla"], "repeticiones": meta["repeticiones"],
            "mediciones": total, "fallas": fallas, "experimentos": meta["experimentos"],
            "segundos": meta.get("segundos_total", 0)}


def ajustes_coinciden(raiz: Path | None = None, carpeta: str = "definitivo") -> tuple[int, int]:
    with open(carpeta_resultados(carpeta, raiz) / "ajustes.csv", encoding="utf-8",
              newline="") as f:
        filas = list(csv.DictReader(f))
    return sum(r["coincide"] == "sí" for r in filas), len(filas)


def comando_corrida(modo: str, raiz: Path | None = None, config: str | None = None,
                    salida: Path | None = None) -> list[str]:
    """Comando que corre scripts/corrida_experimentos.py con el mismo Python de la ventana."""
    if modo not in MODOS:
        raise ValueError(f"Modo de corrida desconocido: {modo}")
    raiz = raiz or raiz_proyecto()
    cmd = [sys.executable, "-u", str(raiz / "scripts" / "corrida_experimentos.py"),
           "--modo", modo]
    if config:
        cmd += ["--config", str(config)]
    if salida:
        cmd += ["--salida", str(salida)]
    return cmd


def correr_experimentos(modo: str, avisar: Callable[[str], None] = print,
                        raiz: Path | None = None, config: str | None = None,
                        salida: Path | None = None) -> Path:
    """Corre la corrida en otro proceso y pasa cada línea que imprime a ``avisar``.

    Devuelve la carpeta donde quedaron los resultados.
    """
    raiz = raiz or raiz_proyecto()
    if not (raiz / "scripts" / "corrida_experimentos.py").exists():
        raise ValueError(f"No se encontró scripts/corrida_experimentos.py en {raiz}.")
    entorno = dict(os.environ, PYTHONIOENCODING="utf-8", PYTHONUNBUFFERED="1")
    entorno["PYTHONPATH"] = os.pathsep.join(
        [str(raiz / "src")] + ([entorno["PYTHONPATH"]] if entorno.get("PYTHONPATH") else []))
    proceso = subprocess.Popen(comando_corrida(modo, raiz, config, salida), cwd=str(raiz),
                               stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                               text=True, encoding="utf-8", errors="replace", env=entorno)
    ultimas: list[str] = []
    assert proceso.stdout is not None
    for linea in proceso.stdout:
        linea = linea.rstrip()
        if linea:
            ultimas = (ultimas + [linea])[-3:]
            avisar(linea)
    if proceso.wait() != 0:
        raise RuntimeError("La corrida no terminó: " + " / ".join(ultimas))
    return Path(salida) if salida else carpeta_resultados(MODOS[modo][1], raiz)


# ---------------------------------------------------------------- ventana
class PestanaExperimentos:
    titulo = "Experimentos (A10)"

    def __init__(self, padre, app) -> None:
        import tkinter as tk
        from tkinter import ttk

        from . import componentes as ui

        self.app, self.ui, self.tk = app, ui, tk
        self.imagen = None
        self.marco = ttk.Frame(padre)
        ui.descripcion(self.marco, "Avance 10. Aquí se corren los experimentos E1 a E6 "
                       "(scripts/corrida_experimentos.py: benchmark.py → graficar.py → "
                       "ajuste_complejidad.py) y se ven sus resultados: dónde se guardan, "
                       "la tabla, el gráfico y el contraste con la complejidad teórica.")

        # 1. Correr
        c = ui.seccion(self.marco, "1. Correr los experimentos")
        ttk.Label(c, text="Corrida").grid(row=0, column=0, sticky="w", padx=(0, 6))
        self.modo = tk.StringVar()
        cb_modo = ttk.Combobox(c, textvariable=self.modo, state="readonly", width=62,
                               values=[v[0] for v in MODOS.values()])
        cb_modo.grid(row=0, column=1, sticky="w")
        cb_modo.current(0)
        self.destino = ttk.Label(c, text="", foreground=ui.COLOR_TEXTO_SUAVE)
        self.destino.grid(row=1, column=0, columnspan=4, sticky="w", pady=(6, 0))
        cb_modo.bind("<<ComboboxSelected>>", lambda _e: self._mostrar_destino())
        self.botones_corrida = ui.botones(c, ("Correr experimentos", self.correr),
                                          ("Abrir carpeta de resultados", self.abrir))
        self.registro = tk.Text(c, height=10, width=120, wrap="none", font=("Courier", 9),
                                background="#f8f9fa", relief="flat")
        self.registro.grid(row=100, column=0, columnspan=4, sticky="we", pady=(8, 0))
        self.registro.configure(state="disabled")
        self.veredicto_corrida = ui.Veredicto(c)
        self.veredicto_corrida.etiqueta.grid(row=101, column=0, columnspan=4, sticky="w",
                                             pady=(6, 0))
        self._mostrar_destino()

        # 2. Ver resultados
        f = ui.seccion(self.marco, "2. Resultados")
        ttk.Label(f, text="Carpeta").grid(row=0, column=0, sticky="w")
        self.carpeta = tk.StringVar()
        self.cb_carpeta = ttk.Combobox(f, textvariable=self.carpeta, state="readonly",
                                       width=62)
        self.cb_carpeta.grid(row=0, column=1, sticky="w", padx=(6, 0))
        self.cb_carpeta.bind("<<ComboboxSelected>>", lambda _e: self.cambiar_carpeta())
        ttk.Label(f, text="Experimento").grid(row=1, column=0, sticky="w", pady=(6, 0))
        self.clave = tk.StringVar(value="E6")
        cb = ttk.Combobox(f, textvariable=self.clave, state="readonly", width=62,
                          values=[f"{k} · {v[0]}" for k, v in EXPERIMENTOS.items()])
        cb.grid(row=1, column=1, sticky="w", pady=(6, 0), padx=(6, 0))
        cb.current(5)
        cb.bind("<<ComboboxSelected>>", lambda _e: self.mostrar())
        self.info = ttk.Label(f, text="", justify="left", wraplength=900)
        self.info.grid(row=2, column=0, columnspan=4, sticky="w", pady=(8, 0))
        self.botones = ui.botones(f, ("Mostrar", self.mostrar))

        t = ui.seccion(self.marco, "Tabla de resultados (tiempos en ms, mediana)")
        self.contenedor_tabla = ttk.Frame(t)
        self.contenedor_tabla.pack(fill="x")
        self.tabla = None
        self.veredicto = ui.Veredicto(t)
        self.veredicto.etiqueta.pack(fill="x", pady=(8, 0))

        g = ui.seccion(self.marco, "Gráfico")
        self.lbl_ruta_figura = ttk.Label(g, text="", foreground=ui.COLOR_TEXTO_SUAVE)
        self.lbl_ruta_figura.pack(anchor="w")
        self.lbl_figura = ttk.Label(g)
        self.lbl_figura.pack()

        a = ui.seccion(self.marco, "Teoría frente a medición (ajuste por mínimos cuadrados)")
        self.tabla_ajustes = ui.Tabla(a, COLUMNAS_AJUSTES, alto=4)
        self.tabla_ajustes.marco.pack(fill="x")
        self.veredicto_ajustes = ui.Veredicto(a)
        self.veredicto_ajustes.etiqueta.pack(fill="x", pady=(8, 0))

        self.actualizar_carpetas("definitivo")

    # ----------------------------------------------------------- correr
    def _modo(self) -> str:
        return next((k for k, v in MODOS.items() if v[0] == self.modo.get()), "rapida")

    def _mostrar_destino(self) -> None:
        ruta = carpeta_resultados(MODOS[self._modo()][1])
        self.destino.configure(text=f"Se guarda en: {ruta}  (CSV, metadatos.json, figuras/, "
                                    f"tablas/, ajustes.csv y ajustes.md)")

    def _escribir(self, linea: str) -> None:
        self.registro.configure(state="normal")
        self.registro.insert("end", linea + "\n")
        self.registro.see("end")
        self.registro.configure(state="disabled")

    def correr(self) -> None:
        modo = self._modo()
        if modo == "completa" and not self.ui.SINCRONO:
            from tkinter import messagebox
            if not messagebox.askyesno("rsa_edu", "La corrida completa tarda unos 55 minutos. "
                                       "¿Continuar?"):
                return
        self.registro.configure(state="normal")
        self.registro.delete("1.0", "end")
        self.registro.configure(state="disabled")
        self.veredicto_corrida.limpiar()
        self.ui.ejecutar_con_avance(self.app.raiz, self.app.estado,
                                    f"Corriendo los experimentos ({modo})…",
                                    lambda avisar: correr_experimentos(modo, avisar),
                                    self._escribir, self.terminar_corrida,
                                    self.botones_corrida + self.botones)

    def terminar_corrida(self, carpeta: Path) -> None:
        r = resumen_corrida(carpeta=carpeta.name)
        ok, total = ajustes_coinciden(carpeta=carpeta.name)
        self.veredicto_corrida.mostrar(
            f"Corrida terminada en {r['segundos']:.0f} s: {r['mediciones']} mediciones, "
            f"{r['fallas']} fallas, {ok}/{total} ajustes coinciden con la teoría. "
            f"Resultados en {carpeta}.", ok=r["fallas"] == 0)
        self.actualizar_carpetas(carpeta.name)

    def abrir(self) -> None:
        from .comun import abrir_carpeta
        try:
            abrir_carpeta(carpeta_resultados(self._carpeta() if self.carpeta.get()
                                             else MODOS[self._modo()][1]))
        except (OSError, ValueError) as exc:
            self.ui.mostrar_error(ValueError(str(exc)))

    # ----------------------------------------------------------- mostrar
    def _carpeta(self) -> str:
        return self.carpeta.get().split(":")[0] or "definitivo"

    def actualizar_carpetas(self, elegir: str) -> None:
        disponibles = carpetas_disponibles()
        self.cb_carpeta.configure(values=[CARPETAS[n] for n in disponibles])
        if elegir in disponibles:
            self.carpeta.set(CARPETAS[elegir])
        elif disponibles:
            self.carpeta.set(CARPETAS[disponibles[0]])
        self.cambiar_carpeta()

    def cambiar_carpeta(self) -> None:
        try:
            nombre = self._carpeta()
            r = resumen_corrida(carpeta=nombre)
            ok, total = ajustes_coinciden(carpeta=nombre)
            self.info.configure(text=(
                f"{carpeta_resultados(nombre)} · {r['fecha']} · Python {r['python']} · "
                f"semilla {r['semilla']} · {r['repeticiones']} repeticiones (mediana) · "
                f"{r['mediciones']} mediciones, {r['fallas']} fallas · {ok}/{total} ajustes "
                f"coinciden con la teoría"))
            self.mostrar()
        except (OSError, ValueError, KeyError) as exc:
            self.info.configure(text=f"No se encontraron resultados ({exc}).")

    def _clave(self) -> str:
        return self.clave.get().split(" ")[0]

    def mostrar(self) -> None:
        try:
            exp = cargar_experimento(self._clave(), carpeta=self._carpeta())
        except (OSError, ValueError, KeyError) as exc:
            self.ui.mostrar_error(ValueError(str(exc)))
            return
        if self.tabla is not None:
            self.tabla.marco.destroy()
        anchos = max(70, min(160, 900 // max(len(exp.encabezado), 1)))
        columnas = [(f"c{i}", h, anchos, "e" if i else "w") for i, h in enumerate(exp.encabezado)]
        self.tabla = self.ui.Tabla(self.contenedor_tabla, columnas, alto=min(len(exp.filas), 12))
        self.tabla.marco.pack(fill="x")
        for fila in exp.filas:
            self.tabla.agregar(fila)
        self.veredicto.mostrar(f"{exp.clave}: {exp.titulo}. {exp.mediciones} mediciones, "
                               f"{exp.fallas} fallas (cada resultado verificado contra una "
                               f"referencia externa).", ok=exp.fallas == 0)
        if exp.figura is not None:
            self.lbl_ruta_figura.configure(text=f"Archivo: {exp.figura}")
            img = self.tk.PhotoImage(file=str(exp.figura))
            factor = max(1, -(-img.width() // 900))
            self.imagen = img.subsample(factor, factor) if factor > 1 else img
            self.lbl_figura.configure(image=self.imagen)
        self.tabla_ajustes.limpiar()
        for r in exp.ajustes:
            self.tabla_ajustes.agregar((r["algoritmo"], r["modelo"], r["observado"], r["teorico"],
                                        r["r2"], "✓" if r["coincide"] == "sí" else "✗", r["nota"]),
                                       None if r["coincide"] == "sí" else "falla")
        coinciden = sum(r["coincide"] == "sí" for r in exp.ajustes)
        self.veredicto_ajustes.mostrar(f"{coinciden}/{len(exp.ajustes)} ajustes de {exp.clave} "
                                       f"coinciden con la complejidad teórica.",
                                       ok=coinciden == len(exp.ajustes))
