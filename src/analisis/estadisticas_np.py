"""Estadística descriptiva y proyecciones vectorizadas con NumPy."""

from __future__ import annotations

import numpy as np
import pandas as pd


def calcular_metricas_salud(df: pd.DataFrame) -> dict[str, float]:
    """Calcula métricas clave con arreglos NumPy y manejo seguro de casos borde."""
    vacias = {
        "n": 0, "sueno_media": 0.0, "sueno_mediana": 0.0,
        "actividad_media": 0.0, "agua_media": 0.0, "estres_media": 0.0,
        "imc_media": 0.0, "puntaje_media": 0.0, "puntaje_p25": 0.0,
        "puntaje_p75": 0.0, "pct_riesgo": 0.0, "correlacion_sueno_puntaje": 0.0,
    }
    if df.empty:
        return vacias

    sueno = df["horas_sueno"].to_numpy(dtype=float)
    actividad = df["minutos_actividad"].to_numpy(dtype=float)
    agua = df["litros_agua"].to_numpy(dtype=float)
    estres = df["nivel_estres"].to_numpy(dtype=float)
    imc = df["imc"].to_numpy(dtype=float)
    puntaje = df["puntaje_habitos"].to_numpy(dtype=float)

    correlacion = 0.0
    if len(sueno) > 1 and np.std(sueno) > 0 and np.std(puntaje) > 0:
        correlacion = float(np.corrcoef(sueno, puntaje)[0, 1])

    p25, p75 = np.percentile(puntaje, [25, 75])
    return {
        "n": int(len(sueno)),
        "sueno_media": round(float(np.mean(sueno)), 2),
        "sueno_mediana": round(float(np.median(sueno)), 2),
        "actividad_media": round(float(np.mean(actividad)), 2),
        "agua_media": round(float(np.mean(agua)), 2),
        "estres_media": round(float(np.mean(estres)), 2),
        "imc_media": round(float(np.mean(imc)), 2),
        "puntaje_media": round(float(np.mean(puntaje)), 2),
        "puntaje_p25": round(float(p25), 2),
        "puntaje_p75": round(float(p75), 2),
        "pct_riesgo": round(float(np.mean(puntaje < 60.0) * 100.0), 2),
        "correlacion_sueno_puntaje": round(correlacion, 3),
    }


def proyectar_mejora(
    puntaje_actual: float,
    semanas: int = 12,
    mejora_semanal: float = 2.5,
) -> dict[str, list[int] | list[float]]:
    """Proyecta la mejora del puntaje de hábitos semana a semana."""
    if semanas <= 0:
        return {"semanas": [], "proyectado": [], "meta": []}
    indices = np.arange(1, semanas + 1, dtype=int)
    proyectado = np.round(np.minimum(100.0, puntaje_actual + indices * mejora_semanal), 2)
    meta = np.full(semanas, 75.0)
    return {
        "semanas": indices.tolist(),
        "proyectado": proyectado.tolist(),
        "meta": meta.tolist(),
    }
