"""Pestaña «Modelo (Avance 8)»: el modelo computacional comprobado sobre una instancia."""
from __future__ import annotations

from dataclasses import dataclass

from ..modelo import MODELO, REQUISITOS, ResultadoModelo, verificar_instancia
from .comun import abreviar, leer_entero

COLUMNAS_COMPROBACION = (
    ("tipo", "Tipo", 95, "w"),
    ("componente", "Componente del modelo", 230, "w"),
    ("valor", "Valor calculado", 210, "w"),
    ("referencia", "Referencia independiente", 210, "w"),
    ("ok", "¿Coincide?", 85, "center"),
)
COLUMNAS_CORRESPONDENCIA = (
    ("tipo", "Tipo", 95, "w"),
    ("componente", "Componente", 210, "w"),
    ("definicion", "Definición", 260, "w"),
    ("codigo", "Dónde está en el código", 430, "w"),
)
COLUMNAS_REQUISITOS = (
    ("id", "Requisito", 75, "w"),
    ("descripcion", "Descripción", 420, "w"),
    ("evidencia", "Evidencia (pruebas)", 300, "w"),
)


# ---------------------------------------------------------------- lógica
@dataclass
class ResultadoVerificacion:
    resultado: ResultadoModelo | None
    error: str = ""

    @property
    def valido(self) -> bool:
        return self.resultado is not None

    @property
    def resumen(self) -> str:
        if self.resultado is None:
            return f"Entrada rechazada: {self.error}"
        r = self.resultado.resumen()
        estado = "el código implementa el modelo" if self.resultado.correcto else "HAY DIFERENCIAS"
        return f"Componentes comprobados: {r['ok']}/{r['total']} → {estado}."


def verificar(p: int, q: int, e: int | None, m: int, semilla: int = 2026) -> ResultadoVerificacion:
    """Comprueba el modelo; una entrada que viola una restricción se informa, no se calcula."""
    try:
        return ResultadoVerificacion(verificar_instancia(p, q, e, m, semilla))
    except ValueError as exc:
        return ResultadoVerificacion(None, str(exc))


def formatear(valor) -> str:
    """Valor de una celda: los booleanos se muestran como sí/no (no como primo/compuesto)."""
    if isinstance(valor, bool):
        return "sí" if valor else "no"
    return abreviar(valor, 34)


def filas_comprobacion(res: ResultadoModelo) -> list[tuple[str, ...]]:
    return [(f.componente.tipo, f.componente.simbolo, formatear(f.valor),
             formatear(f.referencia), "✓" if f.ok else "✗") for f in res.filas]


def filas_correspondencia() -> list[tuple[str, ...]]:
    return [(c.tipo, c.simbolo, c.definicion, c.codigo) for c in MODELO]


def filas_requisitos() -> list[tuple[str, ...]]:
    return [(r.id, r.descripcion, r.evidencia) for r in REQUISITOS]


# ---------------------------------------------------------------- ventana
class PestanaModelo:
    titulo = "Modelo (A8)"

    def __init__(self, padre, app) -> None:
        from tkinter import ttk

        from . import componentes as ui

        self.app, self.ui = app, ui
        self.marco = ttk.Frame(padre)
        ui.descripcion(self.marco, "Avance 8. El modelo matemático del problema (entradas, "
                       "variables, restricciones, supuestos, función objetivo y propiedades de "
                       "corrección) está escrito en src/rsa_edu/modelo.py. Aquí se comprueba "
                       "cada componente sobre una instancia pequeña, comparándolo con una "
                       "referencia independiente y con el ejemplo resuelto a mano.")

        f = ui.seccion(self.marco, "Instancia pequeña (reproducible)")
        self.p = ui.campo(f, 0, "p", "61", ancho=14)
        self.q = ui.campo(f, 1, "q", "53", ancho=14)
        self.e = ui.campo(f, 2, "e", "17", ancho=14)
        self.m = ui.campo(f, 3, "m (mensaje)", "65", ancho=14)
        ttk.Button(f, text="Ejemplo del informe", command=self.ejemplo).grid(
            row=0, column=2, sticky="w", padx=(24, 0))
        ttk.Button(f, text="Entrada inválida (q = 51)", command=self.invalida).grid(
            row=1, column=2, sticky="w", padx=(24, 0))
        self.botones = ui.botones(f, ("Comprobar el modelo", self.ejecutar))
        self.veredicto = ui.Veredicto(f)
        self.veredicto.etiqueta.grid(row=100, column=0, columnspan=4, sticky="w", pady=(8, 0))

        t = ui.seccion(self.marco, "Comprobación de cada componente")
        self.tabla = ui.Tabla(t, COLUMNAS_COMPROBACION, alto=12)
        self.tabla.marco.pack(fill="both", expand=True)

        c = ui.seccion(self.marco, "Correspondencia modelo → código")
        self.correspondencia = ui.Tabla(c, COLUMNAS_CORRESPONDENCIA, alto=8)
        self.correspondencia.marco.pack(fill="both", expand=True)
        for fila in filas_correspondencia():
            self.correspondencia.agregar(fila)

        r = ui.seccion(self.marco, "Requisitos del caso de uso y su evidencia")
        self.requisitos = ui.Tabla(r, COLUMNAS_REQUISITOS, alto=len(REQUISITOS))
        self.requisitos.marco.pack(fill="both", expand=True)
        for fila in filas_requisitos():
            self.requisitos.agregar(fila)

    def ejemplo(self) -> None:
        self.p.set("61"), self.q.set("53"), self.e.set("17"), self.m.set("65")

    def invalida(self) -> None:
        self.ejemplo()
        self.q.set("51")

    def ejecutar(self) -> None:
        try:
            p = leer_entero(self.p.get(), "p", 2)
            q = leer_entero(self.q.get(), "q", 2)
            e = leer_entero(self.e.get(), "e", 3) if self.e.get().strip() else None
            m = leer_entero(self.m.get(), "el mensaje", 0)
            semilla = self.app.semilla()
        except ValueError as exc:
            self.ui.mostrar_error(exc)
            return
        self.ui.ejecutar(self.app.raiz, self.app.estado, "Comprobando el modelo…",
                         lambda: verificar(p, q, e, m, semilla), self.mostrar, self.botones)

    def mostrar(self, res: ResultadoVerificacion) -> None:
        self.tabla.limpiar()
        if not res.valido:
            self.veredicto.mostrar(res.resumen + " (el sistema valida las restricciones "
                                   "del modelo antes de calcular).", ok=False)
            return
        for fila in filas_comprobacion(res.resultado):
            self.tabla.agregar(fila, None if fila[-1] == "✓" else "falla")
        self.veredicto.mostrar(res.resumen, ok=res.resultado.correcto)
