"""Reporte de calidad de datos por fuente (nulos, duplicados, fuera de rango,
corregidos y descartados), con un ejemplo de cada problema para el linaje."""

from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass, field


@dataclass
class Incidencia:
    fuente: str
    regla: str
    campo: str
    accion: str
    """corregido | imputado | descartado | no_mapeado"""
    registros: int = 0
    ejemplo: str = ""


@dataclass
class ReporteCalidad:
    leidos: dict[str, int] = field(default_factory=lambda: defaultdict(int))
    cargados: dict[str, int] = field(default_factory=lambda: defaultdict(int))
    incidencias: dict[tuple[str, str, str, str], Incidencia] = field(default_factory=dict)

    def leido(self, fuente: str, n: int = 1) -> None:
        self.leidos[fuente] += n

    def cargado(self, fuente: str, n: int = 1) -> None:
        self.cargados[fuente] += n

    def registrar(self, fuente: str, regla: str, campo: str, accion: str, ejemplo: object = "") -> None:
        clave = (fuente, regla, campo, accion)
        inc = self.incidencias.get(clave)
        if inc is None:
            inc = self.incidencias[clave] = Incidencia(fuente, regla, campo, accion, ejemplo=str(ejemplo)[:80])
        inc.registros += 1

    def resumen(self) -> list[dict]:
        """Una fila por fuente con los totales que pide B8."""
        fuentes = sorted(set(self.leidos) | {i.fuente for i in self.incidencias.values()})
        filas = []
        for f in fuentes:
            incs = [i for i in self.incidencias.values() if i.fuente == f]

            def contar(pred, incs=incs) -> int:
                return sum(i.registros for i in incs if pred(i))

            filas.append({
                "fuente": f,
                "leidos": self.leidos.get(f, 0),
                "cargados": self.cargados.get(f, 0),
                "corregidos": contar(lambda i: i.accion == "corregido"),
                "imputados": contar(lambda i: i.accion == "imputado"),
                "descartados": contar(lambda i: i.accion == "descartado"),
                "no_mapeados": contar(lambda i: i.accion == "no_mapeado"),
                "nulos": contar(lambda i: "nulo" in i.regla or "vacío" in i.regla),
                "duplicados": contar(lambda i: "duplicado" in i.regla),
                "fuera_de_rango": contar(lambda i: "rango" in i.regla),
            })
        return filas

    def detalle(self) -> list[dict]:
        return [vars(i) for i in sorted(self.incidencias.values(), key=lambda i: (i.fuente, -i.registros))]
