"""Pestaña «Experimentos (Avance 10)»: resultados definitivos, gráficos y ajustes."""
from __future__ import annotations

import csv
import json
from dataclasses import dataclass, field
from pathlib import Path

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
def carpeta_definitiva(raiz: Path | None = None) -> Path:
    return (raiz or raiz_proyecto()) / "resultados" / "definitivo"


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


def cargar_experimento(clave: str, raiz: Path | None = None) -> Experimento:
    if clave not in EXPERIMENTOS:
        raise ValueError(f"Experimento desconocido: {clave}")
    carpeta = carpeta_definitiva(raiz)
    if not carpeta.is_dir():
        raise ValueError(f"No se encontró {carpeta}. Ejecute la corrida definitiva primero.")
    titulo, imagen = EXPERIMENTOS[clave]
    encabezado, filas = leer_tabla_md(carpeta / "tablas" / f"{clave}.md")
    with open(carpeta / "ajustes.csv", encoding="utf-8", newline="") as f:
        ajustes = [r for r in csv.DictReader(f) if r["experimento"] == clave]
    meta = resumen_corrida(raiz)["experimentos"].get(clave, {})
    figura = carpeta / "figuras" / imagen
    return Experimento(clave, titulo, encabezado, filas, ajustes,
                       figura if figura.exists() else None,
                       meta.get("filas", 0), meta.get("fallas", 0))


def resumen_corrida(raiz: Path | None = None) -> dict:
    """Datos de metadatos.json: fecha, Python, semilla, repeticiones y filas por experimento."""
    meta = json.loads((carpeta_definitiva(raiz) / "metadatos.json").read_text(encoding="utf-8"))
    total = sum(e["filas"] for e in meta["experimentos"].values())
    fallas = sum(e["fallas"] for e in meta["experimentos"].values())
    return {"fecha": meta["fecha"][:10], "python": meta["python"], "semilla": meta["semilla"],
            "repeticiones": meta["repeticiones"], "mediciones": total, "fallas": fallas,
            "experimentos": meta["experimentos"]}


def ajustes_coinciden(raiz: Path | None = None) -> tuple[int, int]:
    with open(carpeta_definitiva(raiz) / "ajustes.csv", encoding="utf-8", newline="") as f:
        filas = list(csv.DictReader(f))
    return sum(r["coincide"] == "sí" for r in filas), len(filas)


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
        ui.descripcion(self.marco, "Avance 10. Resultados experimentales definitivos, leídos "
                       "de resultados/definitivo/ (los mismos CSV, tablas y figuras que genera "
                       "scripts/benchmark.py y scripts/graficar.py). Para cada experimento se "
                       "muestra la tabla, el gráfico y el contraste con la complejidad teórica.")

        f = ui.seccion(self.marco, "Corrida definitiva")
        self.info = ttk.Label(f, text="", justify="left")
        self.info.grid(row=0, column=0, columnspan=4, sticky="w")
        ttk.Label(f, text="Experimento").grid(row=1, column=0, sticky="w", pady=(8, 0))
        self.clave = tk.StringVar(value="E6")
        cb = ttk.Combobox(f, textvariable=self.clave, state="readonly", width=62,
                          values=[f"{k} · {v[0]}" for k, v in EXPERIMENTOS.items()])
        cb.grid(row=1, column=1, sticky="w", pady=(8, 0), padx=(6, 0))
        cb.current(5)
        cb.bind("<<ComboboxSelected>>", lambda _e: self.mostrar())
        self.botones = ui.botones(f, ("Mostrar", self.mostrar))

        t = ui.seccion(self.marco, "Tabla de resultados (tiempos en ms, mediana)")
        self.contenedor_tabla = ttk.Frame(t)
        self.contenedor_tabla.pack(fill="x")
        self.tabla = None
        self.veredicto = ui.Veredicto(t)
        self.veredicto.etiqueta.pack(fill="x", pady=(8, 0))

        g = ui.seccion(self.marco, "Gráfico")
        self.lbl_figura = ttk.Label(g)
        self.lbl_figura.pack()

        a = ui.seccion(self.marco, "Teoría frente a medición (ajuste por mínimos cuadrados)")
        self.tabla_ajustes = ui.Tabla(a, COLUMNAS_AJUSTES, alto=4)
        self.tabla_ajustes.marco.pack(fill="x")
        self.veredicto_ajustes = ui.Veredicto(a)
        self.veredicto_ajustes.etiqueta.pack(fill="x", pady=(8, 0))

        try:
            r = resumen_corrida()
            ok, total = ajustes_coinciden()
            self.info.configure(text=(
                f"Fecha {r['fecha']} · Python {r['python']} · semilla {r['semilla']} · "
                f"{r['repeticiones']} repeticiones (mediana) · {r['mediciones']} mediciones, "
                f"{r['fallas']} fallas · {ok}/{total} ajustes coinciden con la teoría"))
            self.mostrar()
        except (OSError, ValueError, KeyError) as exc:
            self.info.configure(text=f"No se encontraron los resultados definitivos ({exc}).")

    def _clave(self) -> str:
        return self.clave.get().split(" ")[0]

    def mostrar(self) -> None:
        try:
            exp = cargar_experimento(self._clave())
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
