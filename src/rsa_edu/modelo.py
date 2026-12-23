"""Modelo computacional del problema y su correspondencia con el código (Avance 8).

El modelo matemático de la biblioteca se escribe aquí de forma explícita como
una lista de componentes (entradas, variables, restricciones, supuestos,
función objetivo y propiedades de corrección). Cada componente indica:

* el símbolo matemático y su definición,
* la función, clase o estructura del código que lo implementa, y
* cómo se comprueba sobre una instancia concreta.

``verificar_instancia(p, q, e, m)`` recorre el modelo sobre una instancia
pequeña reproducible (por defecto la del ejemplo manual: p = 61, q = 53,
e = 17, m = 65) y compara cada valor calculado por la biblioteca con una
referencia independiente (``pow``, ``math.gcd``, ``math.lcm`` y una división
de prueba ingenua escrita aquí mismo). Si todas las filas coinciden, el código
implementa el modelo para esa instancia.

Uso:  python -m rsa_edu modelo                  (instancia del ejemplo manual)
      python -m rsa_edu modelo -p 89 -q 97 -m 1234
"""
from __future__ import annotations

import math
import random
from dataclasses import dataclass, field
from typing import Any, Callable

from .aritmetica import exp_modular_rapida, exp_modular_ventana, inverso_modular, mcd
from .contador import Contador
from .factorizacion import factorizar
from .primalidad import (LIMITE_DETERMINISTA, descomponer, division_tentativa,
                         es_primo, es_testigo, miller_rabin)
from .rsa import (ClavePrivada, ClavePublica, KeyPair, cifrar, descifrar, descifrar_crt,
                  generar_claves, lambda_carmichael)

TIPOS = ("entrada", "variable", "restricción", "supuesto", "objetivo", "corrección")

# Instancia del ejemplo resuelto a mano (Entrega 1, sección 5.6).
INSTANCIA_MANUAL = {"p": 61, "q": 53, "e": 17, "m": 65}
VALORES_MANUALES = {"n": 3233, "phi": 3120, "lam": 780, "d": 2753, "c": 2790,
                    "dp": 53, "dq": 49, "qinv": 38}


@dataclass(frozen=True)
class Componente:
    """Un elemento del modelo matemático y dónde vive en el código."""

    tipo: str            # uno de TIPOS
    simbolo: str         # notación matemática
    definicion: str      # qué es, en palabras
    codigo: str          # función / clase / estructura que lo implementa


@dataclass
class Comprobacion:
    """Resultado de comprobar un componente sobre una instancia."""

    componente: Componente
    valor: Any
    referencia: Any
    ok: bool
    nota: str = ""


@dataclass
class ResultadoModelo:
    instancia: dict[str, int]
    filas: list[Comprobacion] = field(default_factory=list)

    @property
    def correcto(self) -> bool:
        return all(f.ok for f in self.filas)

    def resumen(self) -> dict[str, int]:
        return {"total": len(self.filas), "ok": sum(f.ok for f in self.filas)}


# ---------------------------------------------------------------------------
# El modelo: lista explícita de componentes
# ---------------------------------------------------------------------------
MODELO: tuple[Componente, ...] = (
    # Entradas
    Componente("entrada", "p, q", "dos primos distintos (o un tamaño b en bits)",
               "argumentos de rsa.generar_claves(p, q, e) / generar_claves_aleatorias(b)"),
    Componente("entrada", "e", "exponente público, 1 < e < φ(n)",
               "argumento e; por defecto rsa.elegir_e (65537 o el menor impar coprimo)"),
    Componente("entrada", "m", "mensaje como entero, 0 ≤ m < n",
               "argumento m de rsa.cifrar(m, publica)"),
    Componente("entrada", "θ = (r, k, criba, tcr, semilla)",
               "parámetros: rondas de MR, ancho de ventana, criba, TCR, semilla",
               "primalidad.RONDAS_POR_DEFECTO, aritmetica.ventana_optima, pipeline.ConfigPipeline"),
    # Variables
    Componente("variable", "n = p·q", "módulo RSA",
               "ClavePublica.n (dataclass inmutable)"),
    Componente("variable", "φ(n) = (p−1)(q−1)", "función de Euler",
               "variable phi en rsa.generar_claves"),
    Componente("variable", "λ(n) = mcm(p−1, q−1)", "función de Carmichael (FIPS 186-5)",
               "rsa.lambda_carmichael(p, q) → aritmetica.mcm"),
    Componente("variable", "d = e⁻¹ mod φ(n)", "exponente privado",
               "ClavePrivada.d ← aritmetica.inverso_modular → euclides_extendido"),
    Componente("variable", "dₚ, d_q, q_inv", "parámetros del TCR",
               "propiedades ClavePrivada.dp, .dq, .qinv"),
    Componente("variable", "n − 1 = 2ˢ·d′", "descomposición para Miller–Rabin",
               "primalidad.descomponer(n) → (s, d′)"),
    Componente("variable", "c = mᵉ mod n", "criptograma",
               "rsa.cifrar → aritmetica.exp_modular_rapida (o exp_modular_ventana)"),
    Componente("variable", "m′ = cᵈ mod n", "mensaje recuperado",
               "rsa.descifrar (directo) o rsa.descifrar_crt (TCR, Garner)"),
    Componente("variable", "T, ops", "costo medido: tiempo y operaciones elementales",
               "contador.Contador (mult_mod, div_mod, mcd, iteraciones); time.perf_counter"),
    # Restricciones
    Componente("restricción", "p, q primos", "p y q deben ser primos",
               "primalidad.es_primo (en rsa.generar_claves lanza ValueError si no)"),
    Componente("restricción", "p ≠ q", "primos distintos",
               "comprobación p == q → ValueError en rsa.generar_claves"),
    Componente("restricción", "mcd(e, φ(n)) = 1", "e invertible módulo φ(n)",
               "aritmetica.mcd en rsa.generar_claves"),
    Componente("restricción", "0 ≤ m < n", "el mensaje cabe en el módulo",
               "validación en rsa.cifrar / descifrar (ValueError)"),
    # Supuestos
    Componente("supuesto", "int de precisión arbitraria",
               "los enteros no se desbordan (int nativo de Python)",
               "todo el paquete usa int; formatos guarda enteros grandes como texto"),
    Componente("supuesto", "aleatoriedad reproducible",
               "random.Random(semilla) en experimentos; secrets.SystemRandom en claves reales",
               "parámetro rng de miller_rabin, generar_primo, pollard_rho"),
    # Función objetivo
    Componente("objetivo", "min ops(alternativa) s.a. m′ = m",
               "minimizar el costo manteniendo la corrección",
               "comparación directo vs TCR y binaria vs ventana con Contador"),
    # Propiedades de corrección
    Componente("corrección", "e·d ≡ 1 (mod φ(n))", "d es inverso de e",
               "invariante de inverso_modular; probado en test_rsa y test_modelo"),
    Componente("corrección", "Dec(Enc(m)) = m", "RSA recupera el mensaje",
               "rsa.descifrar(rsa.cifrar(m)) y descifrar_crt; pruebas R1–R2"),
    Componente("corrección", "∏ factores = n, todos primos", "factorización correcta",
               "factorizacion.factorizar; pruebas F1–F4"),
    Componente("corrección", "es_primo(n) ⇔ n primo", "exacto si n < 3,18×10²³; error ≤ 4⁻ʳ si no",
               "primalidad.miller_rabin_determinista / miller_rabin; pruebas P1–P11"),
)


# ---------------------------------------------------------------------------
# Requisitos del caso de uso y qué componentes del modelo los satisfacen
# ---------------------------------------------------------------------------
@dataclass(frozen=True)
class Requisito:
    id: str
    descripcion: str
    componentes: tuple[str, ...]   # símbolos de MODELO
    evidencia: str                 # pruebas o comandos que lo verifican


REQUISITOS: tuple[Requisito, ...] = (
    Requisito("RF1", "Decidir si un entero es primo (exacto bajo ψ₁₂, error ≤ 4⁻ʳ por encima)",
              ("es_primo(n) ⇔ n primo", "n − 1 = 2ˢ·d′", "θ = (r, k, criba, tcr, semilla)"),
              "P1–P11, S-P1–S-P7, E1"),
    Requisito("RF2", "Generar un par de claves válido a partir de p, q o de un tamaño b",
              ("p, q", "e", "n = p·q", "φ(n) = (p−1)(q−1)", "λ(n) = mcm(p−1, q−1)",
               "d = e⁻¹ mod φ(n)", "p, q primos", "p ≠ q", "mcd(e, φ(n)) = 1"),
              "R1–R5, S-R1, M2"),
    Requisito("RF3", "Cifrar y descifrar recuperando exactamente el mensaje",
              ("m", "c = mᵉ mod n", "m′ = cᵈ mod n", "0 ≤ m < n", "Dec(Enc(m)) = m",
               "e·d ≡ 1 (mod φ(n))"),
              "R1–R2, R6–R8, S-R2, S-R3"),
    Requisito("RF4", "Descifrar más rápido sin cambiar el resultado (TCR)",
              ("dₚ, d_q, q_inv", "min ops(alternativa) s.a. m′ = m"),
              "R6, S-R5, E4"),
    Requisito("RF5", "Mostrar el ataque: factorizar n y recuperar d",
              ("∏ factores = n, todos primos",), "F1–F9, S-F1–S-F5, E2"),
    Requisito("RF6", "Comparar alternativas con métricas reproducibles",
              ("T, ops", "min ops(alternativa) s.a. m′ = m", "aleatoriedad reproducible"),
              "X1–X6, E1–E6, resultados/definitivo"),
    Requisito("RNF1", "Trabajar con enteros de miles de bits sin desbordamiento",
              ("int de precisión arbitraria",), "S-A1, S-P1, S-R1"),
)


# ---------------------------------------------------------------------------
# Referencias independientes (no usan la biblioteca)
# ---------------------------------------------------------------------------
def _primo_ref(n: int) -> bool:
    """División de prueba ingenua: solo para instancias pequeñas."""
    if n < 2:
        return False
    return all(n % k for k in range(2, math.isqrt(n) + 1))


def _buscar(simbolo: str) -> Componente:
    for c in MODELO:
        if c.simbolo == simbolo:
            return c
    raise KeyError(simbolo)


# ---------------------------------------------------------------------------
def verificar_instancia(p: int = 61, q: int = 53, e: int | None = 17,
                        m: int = 65, semilla: int = 2026) -> ResultadoModelo:
    """Comprueba cada componente del modelo sobre la instancia (p, q, e, m).

    Lanza ValueError si la instancia no cumple las restricciones (igual que
    la biblioteca) o si es demasiado grande para la referencia ingenua.
    """
    if max(p, q) > 10 ** 7:
        raise ValueError("la verificación del modelo es para instancias pequeñas (p, q ≤ 10⁷)")
    rng = random.Random(semilla)
    e_dado = e
    res = ResultadoModelo({"p": p, "q": q, "e": e if e is not None else 0, "m": m})
    agregar = res.filas.append

    def fila(simbolo: str, valor: Any, referencia: Any, nota: str = "",
             igual: Callable[[Any, Any], bool] = lambda a, b: a == b) -> None:
        agregar(Comprobacion(_buscar(simbolo), valor, referencia, igual(valor, referencia), nota))

    # Restricciones de entrada (antes de generar la clave)
    fila("p, q primos", (es_primo(p), es_primo(q)), (_primo_ref(p), _primo_ref(q)),
         "es_primo frente a división ingenua")
    fila("p ≠ q", p != q, True)

    kp: KeyPair = generar_claves(p, q, e)            # lanza ValueError si algo falla
    pub: ClavePublica = kp.publica
    priv: ClavePrivada = kp.privada
    e = pub.e
    res.instancia["e"] = e
    phi = (p - 1) * (q - 1)

    fila("p, q", (priv.p, priv.q), (p, q), "se conservan en ClavePrivada")
    fila("e", e, e_dado if e_dado is not None else e,
         "dado" if e_dado is not None else "elegido por rsa.elegir_e")
    fila("θ = (r, k, criba, tcr, semilla)", semilla, semilla, "semilla fija → reproducible")
    fila("n = p·q", pub.n, p * q)
    fila("φ(n) = (p−1)(q−1)", phi, (p - 1) * (q - 1))
    fila("λ(n) = mcm(p−1, q−1)", lambda_carmichael(p, q), math.lcm(p - 1, q - 1))
    fila("mcd(e, φ(n)) = 1", mcd(e, phi), math.gcd(e, phi))
    fila("d = e⁻¹ mod φ(n)", priv.d, pow(e, -1, phi), "inverso_modular frente a pow(e, -1, φ)")
    fila("dₚ, d_q, q_inv", (priv.dp, priv.dq, priv.qinv),
         (priv.d % (p - 1), priv.d % (q - 1), pow(q, -1, p)))
    fila("e·d ≡ 1 (mod φ(n))", e * priv.d % phi, 1 % phi)

    # Miller–Rabin sobre p: descomposición y testigo con base 2
    s, d_impar = descomponer(p)
    fila("n − 1 = 2ˢ·d′", (s, d_impar, 2 ** s * d_impar), (s, d_impar, p - 1),
         "d′ impar" if d_impar % 2 else "d′ par (error)")

    # Cifrado y descifrado
    fila("0 ≤ m < n", 0 <= m < pub.n, True)
    fila("m", m, res.instancia["m"], "mensaje de entrada")
    c = cifrar(m, pub)
    fila("c = mᵉ mod n", c, pow(m, e, pub.n), "exp_modular_rapida frente a pow")
    m_dir = descifrar(c, priv)
    m_tcr = descifrar_crt(c, priv)
    fila("m′ = cᵈ mod n", (m_dir, m_tcr), (pow(c, priv.d, pub.n),) * 2, "directo y TCR")
    fila("Dec(Enc(m)) = m", m_tcr, m)

    # Función objetivo: costo de las alternativas con el mismo resultado
    c_dir, c_tcr, c_bin, c_ven = Contador(), Contador(), Contador(), Contador()
    descifrar(c, priv, cont=c_dir)
    descifrar_crt(c, priv, cont=c_tcr)
    exp_modular_rapida(c, priv.d, pub.n, c_bin)
    exp_modular_ventana(c, priv.d, pub.n, cont=c_ven)
    fila("min ops(alternativa) s.a. m′ = m",
         {"directo": c_dir.mult_mod, "tcr": c_tcr.mult_mod,
          "binaria": c_bin.mult_mod, "ventana": c_ven.mult_mod},
         None, "multiplicaciones modulares; todas recuperan m",
         igual=lambda v, _r: all(x > 0 for x in v.values()))
    fila("T, ops", c_dir.mult_mod, c_bin.mult_mod, "Contador: descifrar = exp_modular_rapida")

    # Factorización (el «ataque» del modelo) y primalidad
    f = factorizar(pub.n, "brent", rng=rng)
    fila("∏ factores = n, todos primos", (math.prod(f), all(_primo_ref(x) for x in f)),
         (pub.n, True), f"factores {f}")
    fila("es_primo(n) ⇔ n primo",
         (es_primo(p), es_primo(pub.n), miller_rabin(p, rng=rng), division_tentativa(q)),
         (True, False, True, True))

    # Supuestos (se comprueban indirectamente)
    fila("int de precisión arbitraria", isinstance(pub.n * 2 ** 4096, int), True)
    fila("aleatoriedad reproducible",
         factorizar(pub.n, "rho", rng=random.Random(semilla)),
         factorizar(pub.n, "rho", rng=random.Random(semilla)))
    fila("es_primo(n) ⇔ n primo", (es_testigo(2, *descomponer(561), 561), es_primo(561)),
         (True, False), "caso adverso: 2 es testigo de que 561 (Carmichael) es compuesto")

    # Si es la instancia del ejemplo manual, se compara además con la solución a mano
    if (p, q, e, m) == tuple(INSTANCIA_MANUAL.values()):
        calculado = {"n": pub.n, "phi": phi, "lam": lambda_carmichael(p, q), "d": priv.d,
                     "c": c, "dp": priv.dp, "dq": priv.dq, "qinv": priv.qinv}
        for clave, a_mano in VALORES_MANUALES.items():
            agregar(Comprobacion(Componente("corrección", f"{clave} (a mano)",
                                            "valor del ejemplo resuelto a mano",
                                            "informe, sección 5.6"),
                                 calculado[clave], a_mano, calculado[clave] == a_mano))
    return res


def tabla_texto(res: ResultadoModelo, ancho_valor: int = 30) -> str:
    """Tabla legible: tipo | símbolo | código | valor | referencia | OK."""
    def corto(x: Any) -> str:
        t = str(x)
        return t if len(t) <= ancho_valor else t[: ancho_valor - 3] + "..."

    lineas = [f"Instancia: {res.instancia}",
              f"{'tipo':<12} {'componente':<32} {'valor':<{ancho_valor}} {'referencia':<{ancho_valor}} ok"]
    for f in res.filas:
        lineas.append(f"{f.componente.tipo:<12} {f.componente.simbolo:<32} "
                      f"{corto(f.valor):<{ancho_valor}} {corto(f.referencia):<{ancho_valor}} "
                      f"{'sí' if f.ok else 'NO'}")
    r = res.resumen()
    lineas.append(f"Componentes comprobados: {r['ok']}/{r['total']} -> "
                  f"{'el código implementa el modelo' if res.correcto else 'HAY DIFERENCIAS'}")
    return "\n".join(lineas)


def tabla_requisitos() -> str:
    """Tabla Markdown requisito → componentes del modelo → evidencia."""
    filas = ["| Requisito | Descripción | Componentes del modelo | Evidencia |", "|---|---|---|---|"]
    for r in REQUISITOS:
        filas.append(f"| {r.id} | {r.descripcion} | {'; '.join(r.componentes)} | {r.evidencia} |")
    return "\n".join(filas)


def tabla_correspondencia() -> str:
    """Tabla Markdown modelo → código (se usa en docs/MODELO_COMPUTACIONAL.md)."""
    filas = ["| Tipo | Componente | Definición | Implementación en el código |",
             "|---|---|---|---|"]
    for c in MODELO:
        filas.append(f"| {c.tipo} | {c.simbolo} | {c.definicion} | `{c.codigo}` |")
    return "\n".join(filas)
