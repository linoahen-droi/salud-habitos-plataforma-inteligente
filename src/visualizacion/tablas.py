"""Presentación en consola y exportación de reportes."""

from __future__ import annotations

from pathlib import Path

import pandas as pd

from src.datos.cargador import ReporteCarga
from src.modelos.persona import DiagnosticoSalud, Persona


def imprimir_titulo(texto: str) -> None:
    """Imprime un encabezado uniforme en consola."""
    linea = "=" * 78
    print(f"\n{linea}\n{texto}\n{linea}")


def formatear_reporte_carga(reporte: ReporteCarga) -> str:
    """Resume la validación del CSV."""
    lineas = [
        f"Archivo analizado          : {reporte.ruta_archivo}",
        f"Registros leídos / válidos : {reporte.registros_totales} / {reporte.registros_validos}",
        f"Valores nulos corregidos   : {reporte.valores_nulos_corregidos}",
        f"Valores negativos ajustados: {reporte.valores_negativos_corregidos}",
    ]
    if reporte.columnas_faltantes_agregadas:
        lineas.append(f"Columnas completadas       : {', '.join(reporte.columnas_faltantes_agregadas)}")
    return "\n".join(lineas)


def formatear_metricas(metricas: dict[str, float]) -> str:
    """Formatea las métricas de NumPy."""
    return (
        f"Personas evaluadas          : {metricas['n']}\n"
        f"Sueño (media / mediana)     : {metricas['sueno_media']:.2f} h / {metricas['sueno_mediana']:.2f} h\n"
        f"Actividad física promedio   : {metricas['actividad_media']:.2f} min/día\n"
        f"Agua promedio               : {metricas['agua_media']:.2f} L/día\n"
        f"Estrés promedio             : {metricas['estres_media']:.2f} / 5\n"
        f"IMC promedio                : {metricas['imc_media']:.2f}\n"
        f"Puntaje de hábitos promedio : {metricas['puntaje_media']:.2f} / 100\n"
        f"Percentiles (P25 / P75)     : {metricas['puntaje_p25']:.2f} / {metricas['puntaje_p75']:.2f}\n"
        f"% en riesgo                 : {metricas['pct_riesgo']:.2f}%\n"
        f"Correlación sueño-puntaje   : {metricas['correlacion_sueno_puntaje']:.3f}"
    )


def formatear_diagnostico(persona: Persona, diagnostico: DiagnosticoSalud) -> str:
    """Formatea la ficha de una persona con sus recomendaciones."""
    lineas = [
        f"Persona #{persona.id_persona} | {persona.nombre} | {persona.edad} años | {persona.ocupacion}",
        f"IMC: {persona.imc:.2f} ({persona.categoria_imc}) |Estado: [{diagnostico.estado_salud}] | "
        f"Puntaje: {diagnostico.puntaje_habitos:.2f}/100",
        f"Sueño: {persona.registro.horas_sueno:.1f} h | Actividad: {persona.registro.minutos_actividad:.0f} min | "
        f"Agua: {persona.registro.litros_agua:.1f} L | Estrés: {persona.registro.nivel_estres:.0f}/5",
        "Recomendaciones lógicas:",
    ]
    for rec in diagnostico.recomendaciones:
        impacto = f" (+{rec.impacto_puntos:.1f} pts)" if rec.impacto_puntos > 0 else ""
        lineas.append(f"  - [{rec.prioridad}][{rec.codigo}] {rec.regla}: {rec.mensaje}{impacto}")
    return "\n".join(lineas)


def exportar_reportes(
    df: pd.DataFrame,
    resumen_ocupacion: pd.DataFrame,
    tabla_habitos: pd.DataFrame,
    diagnosticos: list[DiagnosticoSalud],
    metricas: dict[str, float],
    resumen_funcional: dict[str, float | int],
    informe_riesgo=None,
    carpeta: str | Path = "output/reportes",
) -> list[Path]:
    """Exporta tablas, diagnósticos y resumen ejecutivo a disco."""
    destino = Path(carpeta)
    destino.mkdir(parents=True, exist_ok=True)

    ruta_df = destino / "dataset_enriquecido.csv"
    df.to_csv(ruta_df, index=False, encoding="utf-8")

    filas = [
        {
            "id_persona": d.id_persona,
            "estado_salud": d.estado_salud,
            "puntaje_habitos": d.puntaje_habitos,
            "codigo_regla": r.codigo,
            "prioridad": r.prioridad,
            "regla": r.regla,
            "recomendacion": r.mensaje,
            "impacto_puntos": r.impacto_puntos,
        }
        for d in diagnosticos
        for r in d.recomendaciones
    ]
    ruta_diag = destino / "diagnosticos_recomendaciones.csv"
    pd.DataFrame(filas).to_csv(ruta_diag, index=False, encoding="utf-8")

    rutas = [ruta_df, ruta_diag]
    if informe_riesgo is not None:
        from src.analisis.recomendador import perfiles_a_dataframe
        ruta_riesgo = destino / "perfiles_riesgo.csv"
        perfiles_a_dataframe(informe_riesgo.perfiles).to_csv(ruta_riesgo, index=False, encoding="utf-8")
        rutas.append(ruta_riesgo)

    contenido = [
        "REPORTE EJECUTIVO - SALUD & HABITOS",
        "=" * 70,
        "",
        "1. METRICAS (NUMPY)",
        formatear_metricas(metricas),
        "",
        "2. ACUMULADOS (PARADIGMA FUNCIONAL)",
        str(resumen_funcional),
        "",
        "3. CUMPLIMIENTO POR HABITO (PANDAS)",
        tabla_habitos.to_string(index=False),
        "",
        "4. RESUMEN POR OCUPACION (PANDAS)",
        resumen_ocupacion.to_string(index=False),
    ]
    if informe_riesgo is not None:
        contenido += ["", "5. ANALITICA INTELIGENTE", *informe_riesgo.conclusiones()]
    ruta_txt = destino / "resumen_ejecutivo.txt"
    ruta_txt.write_text("\n".join(contenido), encoding="utf-8")
    rutas.append(ruta_txt)
    return rutas
