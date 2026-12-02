"""Transformaciones tabulares y agregaciones con Pandas."""

from __future__ import annotations

import pandas as pd

from src.modelos.persona import CATEGORIAS_HABITO, NOMBRES_HABITO_ES


def enriquecer_dataframe(df: pd.DataFrame) -> pd.DataFrame:
    """Agrega columnas derivadas usando transformaciones vectorizadas y lambda."""
    if df.empty:
        return df.copy()
    res = df.copy()

    if "imc" not in res.columns:
        res["imc"] = (res["peso"] / (res["altura"] ** 2)).round(2)
    res["categoria_imc"] = res["imc"].apply(
        lambda v: "Bajo peso" if v < 18.5 else ("Normal" if v < 25 else ("Sobrepeso" if v < 30 else "Obesidad"))
    )

    columnas_meta = {
        "sueno": ("horas_sueno", 8.0, True),
        "alimentacion": ("comidas_saludables", 3.0, True),
        "actividad": ("minutos_actividad", 45.0, True),
        "hidratacion": ("litros_agua", 2.5, True),
        "descanso": ("horas_descanso", 1.0, True),
        "estres": ("nivel_estres", 2.0, False),
        "pantallas": ("horas_pantalla", 4.0, False),
    }
    for clave, (columna, meta, mayor_es_mejor) in columnas_meta.items():
        if mayor_es_mejor:
            res[f"cumplimiento_{clave}"] = (
                res[columna].apply(lambda v: round(min(100.0, max(0.0, v / meta * 100.0)), 2))
            )
        else:
            res[f"cumplimiento_{clave}"] = res[columna].apply(
                lambda v: round(100.0 if v <= meta else max(0.0, meta / v * 100.0), 2) if v > 0 else 0.0
            )

    columnas_cumplimiento = [f"cumplimiento_{c}" for c in CATEGORIAS_HABITO]
    res["puntaje_habitos"] = res[columnas_cumplimiento].mean(axis=1).round(2)
    res["estado_habitos"] = res["puntaje_habitos"].apply(
        lambda p: "CRÍTICO" if p < 40 else ("EN RIESGO" if p < 60 else ("ESTABLE" if p < 75 else "SALUDABLE"))
    )
    res["en_riesgo"] = res["puntaje_habitos"].apply(lambda p: p < 60.0)
    return res


def filtrar_dataframe(
    df: pd.DataFrame,
    ocupacion: str | None = None,
    sexo: str | None = None,
    estado: str | None = None,
    solo_riesgo: bool = False,
) -> pd.DataFrame:
    """Aplica filtros combinables sobre un DataFrame enriquecido."""
    filtrado = df.copy()
    if ocupacion:
        filtrado = filtrado[filtrado["ocupacion"].str.lower() == ocupacion.strip().lower()]
    if sexo:
        filtrado = filtrado[filtrado["sexo"].str.lower() == sexo.strip().lower()]
    if estado and "estado_habitos" in filtrado:
        filtrado = filtrado[filtrado["estado_habitos"].str.lower() == estado.strip().lower()]
    if solo_riesgo and "en_riesgo" in filtrado:
        filtrado = filtrado[filtrado["en_riesgo"]]
    return filtrado.reset_index(drop=True)


def _resumen_agrupado(df: pd.DataFrame, columna: str) -> pd.DataFrame:
    """Helper reutilizable para resumir métricas por una columna categórica."""
    if df.empty:
        return pd.DataFrame()
    resumen = (
        df.groupby(columna, as_index=False)
        .agg(
            personas=("id_persona", "count"),
            puntaje_promedio=("puntaje_habitos", "mean"),
            sueno_promedio=("horas_sueno", "mean"),
            actividad_promedio=("minutos_actividad", "mean"),
            estres_promedio=("nivel_estres", "mean"),
            en_riesgo=("en_riesgo", "sum"),
        )
        .sort_values(by="puntaje_promedio", ascending=False)
        .reset_index(drop=True)
    )
    for columna_num in ("puntaje_promedio", "sueno_promedio", "actividad_promedio", "estres_promedio"):
        resumen[columna_num] = resumen[columna_num].round(2)
    return resumen


def resumen_por_ocupacion(df: pd.DataFrame) -> pd.DataFrame:
    """Agrupa métricas por ocupación."""
    return _resumen_agrupado(df, "ocupacion")


def resumen_por_sexo(df: pd.DataFrame) -> pd.DataFrame:
    """Agrupa métricas por sexo."""
    return _resumen_agrupado(df, "sexo")


def tabla_cumplimiento_habitos(df: pd.DataFrame) -> pd.DataFrame:
    """Promedio de cumplimiento por hábito con nombres legibles."""
    if df.empty:
        return pd.DataFrame(columns=["habito", "cumplimiento_promedio_pct"])
    filas = [
        {
            "habito": NOMBRES_HABITO_ES[clave],
            "clave": clave,
            "cumplimiento_promedio_pct": round(float(df[f"cumplimiento_{clave}"].mean()), 2),
        }
        for clave in CATEGORIAS_HABITO
    ]
    return pd.DataFrame(filas).sort_values(by="cumplimiento_promedio_pct", ascending=False).reset_index(drop=True)
