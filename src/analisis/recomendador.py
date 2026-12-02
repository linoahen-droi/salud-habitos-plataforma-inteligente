"""Motor de recomendaciones inteligente para salud y hábitos.

Puntaje de riesgo 0–100, detección de anomalías por IQR, metas de hábitos
y planes de acción priorizados por impacto y esfuerzo.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from functools import reduce
import math
from typing import Iterable

import numpy as np
import pandas as pd

from src.modelos.persona import CATEGORIAS_HABITO, NOMBRES_HABITO_ES, Persona


@dataclass(frozen=True)
class AccionSalud:
    """Acción recomendada con impacto estimado en puntos de hábito."""

    codigo: str
    titulo: str
    descripcion: str
    impacto_puntos: float
    esfuerzo: str
    orden: int = 0


@dataclass(frozen=True)
class AnomaliaHabito:
    """Desviación atípica de un hábito frente a la cohorte."""

    habito: str
    valor: float
    esperado: float
    desviacion_pct: float
    tipo: str

    @property
    def nombre_legible(self) -> str:
        return NOMBRES_HABITO_ES.get(self.habito, self.habito)


@dataclass
class PerfilRiesgoSalud:
    """Evaluación integral de riesgo de una persona."""

    id_persona: int
    puntaje_riesgo: float
    nivel_riesgo: str
    factores: dict[str, float] = field(default_factory=dict)
    anomalias: list[AnomaliaHabito] = field(default_factory=list)
    meta_puntaje: float = 75.0
    semanas_objetivo: int | None = None
    plan_accion: list[AccionSalud] = field(default_factory=list)

    def resumen(self) -> str:
        return (
            f"#{self.id_persona} | Riesgo {self.puntaje_riesgo:.1f}/100 [{self.nivel_riesgo}] | "
            f"Meta {self.meta_puntaje:.0f} pts en {self.semanas_objetivo} sem"
        )


@dataclass
class InformeSaludCohorte:
    """Agregado de riesgo y hallazgos del grupo."""

    total_personas: int
    riesgo_promedio: float
    distribucion: dict[str, int]
    impacto_total_puntos: float
    anomalias_detectadas: int
    perfiles: list[PerfilRiesgoSalud] = field(default_factory=list)

    def conclusiones(self) -> list[str]:
        if not self.perfiles:
            return ["No hay personas para analizar."]
        criticos = self.distribucion.get("CRÍTICO", 0)
        altos = self.distribucion.get("ALTO", 0)
        resultados = [
            f"Riesgo promedio del grupo: {self.riesgo_promedio:.1f}/100.",
            f"{criticos} personas críticas y {altos} en riesgo alto.",
            f"Impacto potencial del plan: {self.impacto_total_puntos:.1f} puntos de hábito.",
        ]
        if self.anomalias_detectadas:
            resultados.append(f"Se detectaron {self.anomalias_detectadas} hábitos atípicos.")
        resultados.append(
            "Priorice intervenciones en sueño y actividad si el grupo supera el 50% de riesgo."
            if self.riesgo_promedio >= 50
            else "El grupo es estable; mantener registros y reforzar las metas."
        )
        return resultados


COLUMNA_HABITO = {
    "sueno": "horas_sueno",
    "alimentacion": "comidas_saludables",
    "actividad": "minutos_actividad",
    "hidratacion": "litros_agua",
    "descanso": "horas_descanso",
    "estres": "nivel_estres",
    "pantallas": "horas_pantalla",
}


def _nivel(puntaje: float) -> str:
    if puntaje >= 75:
        return "CRÍTICO"
    if puntaje >= 50:
        return "ALTO"
    if puntaje >= 25:
        return "MODERADO"
    return "BAJO"


def calcular_riesgo(persona: Persona, anomalias: list[AnomaliaHabito] | None = None) -> tuple[float, dict[str, float]]:
    """Calcula riesgo 0–100 con factores ponderados y acotados."""
    factores: dict[str, float] = {}
    registro = persona.registro

    if registro.horas_sueno <= 0:
        factores["sin_sueno"] = 25.0
    elif registro.horas_sueno < 7:
        factores["sin_sueno"] = round(min(25.0, (7 - registro.horas_sueno) * 6.0), 2)
    else:
        factores["sin_sueno"] = 0.0

    factores["actividad"] = round(min(20.0, max(0.0, (30 - registro.minutos_actividad) * 0.4)), 2)
    factores["hidratacion"] = round(min(12.0, max(0.0, (2 - registro.litros_agua) * 6.0)), 2)
    factores["estres"] = round(max(0.0, (registro.nivel_estres - 2.0) * 6.0), 2)
    factores["pantallas"] = round(min(10.0, max(0.0, (registro.horas_pantalla - 6.0) * 1.5)), 2)
    factores["sustancias"] = 12.0 if (registro.tabaco or registro.alcohol) else 0.0
    factores["imc"] = 8.0 if (persona.imc < 18.5 or persona.imc >= 25) else 0.0
    factores["anomalias"] = round(min(10.0, 5.0 * len(anomalias or [])), 2)

    return round(min(100.0, max(0.0, sum(factores.values()))), 2), factores


def detectar_anomalias(persona: Persona, df: pd.DataFrame | None) -> list[AnomaliaHabito]:
    """Detecta hábitos atípicos con IQR, usando media ± 2σ si IQR es cero."""
    if df is None or df.empty:
        return []
    hallazgos: list[AnomaliaHabito] = []
    for clave in CATEGORIAS_HABITO:
        columna = COLUMNA_HABITO[clave]
        if columna not in df.columns:
            continue
        serie = pd.to_numeric(df[columna], errors="coerce").dropna().to_numpy(dtype=float)
        if serie.size == 0:
            continue
        valor = float(getattr(persona.registro, columna))
        q1, q3 = (float(x) for x in np.percentile(serie, [25, 75]))
        iqr = q3 - q1
        if serie.size >= 4 and iqr > 0:
            esperado = float(np.median(serie))
            alto = valor > q3 + 1.5 * iqr
            bajo = valor < q1 - 1.5 * iqr
        else:
            media = float(np.mean(serie))
            desviacion = float(np.std(serie))
            if desviacion == 0:
                continue
            esperado = media
            alto = valor > media + 2 * desviacion
            bajo = valor < media - 2 * desviacion
        if alto or bajo:
            hallazgos.append(
                AnomaliaHabito(
                    habito=clave,
                    valor=round(valor, 2),
                    esperado=round(esperado, 2),
                    desviacion_pct=round((valor - esperado) / esperado * 100, 2) if esperado else 100.0,
                    tipo="atípico_alto" if alto else "atípico_bajo",
                )
            )
    return sorted(hallazgos, key=lambda a: abs(a.desviacion_pct), reverse=True)


def calcular_meta(persona: Persona) -> tuple[float, int | None]:
    """Calcula meta de puntaje y semanas estimadas para alcanzarla."""
    actual = persona.puntaje_habitos()
    meta = 75.0
    diferencia = meta - actual
    if diferencia <= 0:
        return meta, 0
    semanas = math.ceil(diferencia / 3.0)
    return meta, semanas


def generar_plan(persona: Persona, factores: dict[str, float], anomalias: list[AnomaliaHabito]) -> list[AccionSalud]:
    """Genera un plan de acción ordenado por impacto."""
    registro = persona.registro
    acciones: list[AccionSalud] = []

    if factores.get("sin_sueno", 0) > 0:
        acciones.append(AccionSalud("A01", "Regular el sueño", "Fija horario de acuesto y reduce pantallas 1 h antes de dormir.", factores["sin_sueno"], "MEDIO"))
    if factores.get("actividad", 0) > 0:
        acciones.append(AccionSalud("A02", "Mover el cuerpo", "Camina 30 minutos diarios o entrena 3 veces por semana.", factores["actividad"], "MEDIO"))
    if factores.get("hidratacion", 0) > 0:
        acciones.append(AccionSalud("A03", "Beber más agua", "Lleva una botella y distribuye 2.5 L durante el día.", factores["hidratacion"], "BAJO"))
    if factores.get("estres", 0) > 0:
        acciones.append(AccionSalud("A04", "Gestionar el estrés", "Respiración guiada 10 min y pausas activas cada 2 h.", factores["estres"], "BAJO"))
    if factores.get("pantallas", 0) > 0:
        acciones.append(AccionSalud("A05", "Limitar pantallas", "Establece un toque de silencio digital y descansos visuales.", factores["pantallas"], "MEDIO"))
    if factores.get("sustancias", 0) > 0:
        acciones.append(AccionSalud("A06", "Reducir sustancias", "Busca apoyo profesional y sustituye el hábito por actividad física.", factores["sustancias"], "ALTO"))
    if factores.get("imc", 0) > 0:
        acciones.append(AccionSalud("A07", "Cuidar el peso", "Combina alimentación equilibrada con actividad moderada.", factores["imc"], "ALTO"))

    for indice, anomalia in enumerate(anomalias[:2], start=1):
        impacto = round(abs(anomalia.valor - anomalia.esperado) * 0.5, 2)
        if impacto > 0:
            acciones.append(AccionSalud(f"A{6 + indice:02d}", f"Revisar {anomalia.nombre_legible}", f"Valor {anomalia.valor} vs esperado {anomalia.esperado}.", impacto, "MEDIO"))

    if not acciones:
        acciones.append(AccionSalud("A00", "Mantener el equilibrio", "Tus hábitos son saludables. Mantén la rutina y registra tu progreso.", 0.0, "BAJO"))

    ordenadas = sorted(acciones, key=lambda a: a.impacto_puntos, reverse=True)
    return [
        AccionSalud(a.codigo, a.titulo, a.descripcion, a.impacto_puntos, a.esfuerzo, indice)
        for indice, a in enumerate(ordenadas, start=1)
    ]


def evaluar_persona(persona: Persona, df: pd.DataFrame | None = None) -> PerfilRiesgoSalud:
    """Pipeline completo de analítica inteligente para una persona."""
    anomalias = detectar_anomalias(persona, df)
    puntaje, factores = calcular_riesgo(persona, anomalias)
    meta, semanas = calcular_meta(persona)
    return PerfilRiesgoSalud(
        id_persona=persona.id_persona,
        puntaje_riesgo=puntaje,
        nivel_riesgo=_nivel(puntaje),
        factores=factores,
        anomalias=anomalias,
        meta_puntaje=meta,
        semanas_objetivo=semanas,
        plan_accion=generar_plan(persona, factores, anomalias),
    )


def evaluar_cohorte(personas: Iterable[Persona], df: pd.DataFrame | None = None) -> InformeSaludCohorte:
    """Evalúa a todas las personas y agrega los hallazgos del grupo."""
    lista = list(personas)
    perfiles = [evaluar_persona(p, df) for p in lista]
    if not perfiles:
        return InformeSaludCohorte(0, 0.0, {n: 0 for n in ("BAJO", "MODERADO", "ALTO", "CRÍTICO")}, 0.0, 0, [])
    return InformeSaludCohorte(
        total_personas=len(perfiles),
        riesgo_promedio=round(float(np.mean([p.puntaje_riesgo for p in perfiles])), 2),
        distribucion={n: sum(1 for p in perfiles if p.nivel_riesgo == n) for n in ("BAJO", "MODERADO", "ALTO", "CRÍTICO")},
        impacto_total_puntos=round(reduce(lambda acc, p: acc + sum(a.impacto_puntos for a in p.plan_accion), perfiles, 0.0), 2),
        anomalias_detectadas=sum(len(p.anomalias) for p in perfiles),
        perfiles=perfiles,
    )


def perfiles_a_dataframe(perfiles: Iterable[PerfilRiesgoSalud]) -> pd.DataFrame:
    """Convierte perfiles en un DataFrame exportable."""
    return pd.DataFrame(
        [
            {
                "id_persona": p.id_persona,
                "puntaje_riesgo": p.puntaje_riesgo,
                "nivel_riesgo": p.nivel_riesgo,
                "meta_puntaje": p.meta_puntaje,
                "semanas_objetivo": p.semanas_objetivo,
                "cantidad_anomalias": len(p.anomalias),
                "impacto_plan_puntos": round(sum(a.impacto_puntos for a in p.plan_accion), 2),
            }
            for p in perfiles
        ]
    )
