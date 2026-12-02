"""Pruebas de carga, Pandas, NumPy, recomendador y exportación."""

from pathlib import Path

import pandas as pd
import pytest

from src.analisis.estadisticas_np import calcular_metricas_salud, proyectar_mejora
from src.analisis.procesador_pd import enriquecer_dataframe, filtrar_dataframe, resumen_por_ocupacion, tabla_cumplimiento_habitos
from src.analisis.recomendador import calcular_riesgo, evaluar_cohorte, evaluar_persona, perfiles_a_dataframe
from src.datos.cargador import cargar_csv_salud, generar_dataset_ejemplo
from src.modelos.persona import Persona, RegistroDiario
from src.visualizacion.graficos import generar_graficos
from src.visualizacion.tablas import exportar_reportes, formatear_metricas


def test_pipeline_completo(tmp_path: Path) -> None:
    ruta = tmp_path / "habitos.csv"
    generar_dataset_ejemplo(ruta, 30, 7)
    df_raw, portafolio, reporte = cargar_csv_salud(ruta)
    assert reporte.registros_validos == 30
    df = enriquecer_dataframe(df_raw)
    assert {"puntaje_habitos", "estado_habitos", "en_riesgo"}.issubset(df.columns)
    metricas = calcular_metricas_salud(df)
    assert metricas["n"] == 30
    assert -1 <= metricas["correlacion_sueno_puntaje"] <= 1
    tabla = tabla_cumplimiento_habitos(df)
    assert len(tabla) == 7
    assert not resumen_por_ocupacion(df).empty
    rutas = generar_graficos(df, tabla, tmp_path / "graficos")
    assert len(rutas) == 4
    assert all(p.exists() and p.stat().st_size > 0 for p in rutas)


def test_limpieza_y_casos_borde(tmp_path: Path) -> None:
    ruta = tmp_path / "sucio.csv"
    pd.DataFrame([{
        "nombre": "", "edad": None, "altura": -1, "peso": "x",
        "horas_sueno": -5, "litros_agua": None, "nivel_estres": "malo",
    }]).to_csv(ruta, index=False)
    df, portafolio, reporte = cargar_csv_salud(ruta)
    assert reporte.valores_negativos_corregidos >= 1
    assert len(reporte.columnas_faltantes_agregadas) > 0
    persona = portafolio.personas[0]
    assert persona.registro.horas_sueno == 0.0
    df_enriquecido = enriquecer_dataframe(df)
    assert "Puntaje" in formatear_metricas(calcular_metricas_salud(df_enriquecido))


def test_archivos_invalidos(tmp_path: Path) -> None:
    with pytest.raises(FileNotFoundError):
        cargar_csv_salud(tmp_path / "no.csv")
    vacio = tmp_path / "vacio.csv"
    vacio.write_text("", encoding="utf-8")
    with pytest.raises(ValueError):
        cargar_csv_salud(vacio)


def test_recomendador_y_exportacion(tmp_path: Path) -> None:
    ruta = tmp_path / "datos.csv"
    generar_dataset_ejemplo(ruta, 20, 3)
    df_raw, portafolio, _ = cargar_csv_salud(ruta)
    df = enriquecer_dataframe(df_raw)
    informe = evaluar_cohorte(portafolio.personas, df)
    assert informe.total_personas == 20
    assert sum(informe.distribucion.values()) == 20
    assert len(informe.conclusiones()) >= 3
    assert len(perfiles_a_dataframe(informe.perfiles)) == 20
    vacio = evaluar_cohorte([])
    assert vacio.total_personas == 0

    persona = portafolio.personas[0]
    puntaje, factores = calcular_riesgo(persona)
    assert 0 <= puntaje <= 100
    perfil = evaluar_persona(persona, df)
    assert perfil.plan_accion
    assert [a.orden for a in perfil.plan_accion] == list(range(1, len(perfil.plan_accion) + 1))

    from src.paradigmas.funcional import calcular_resumen_reduce
    from src.paradigmas.logico import MotorInferenciaSalud
    rutas = exportar_reportes(
        df, resumen_por_ocupacion(df), tabla_cumplimiento_habitos(df),
        MotorInferenciaSalud().diagnosticar_lote(portafolio.personas),
        calcular_metricas_salud(df), calcular_resumen_reduce(portafolio.personas),
        informe, tmp_path / "reportes",
    )
    assert len(rutas) == 4
    assert all(p.exists() for p in rutas)


def test_proyeccion_numpy() -> None:
    proy = proyectar_mejora(40, 8, 5)
    assert len(proy["semanas"]) == 8
    assert proy["proyectado"][-1] > proy["proyectado"][0]
    assert proyectar_mejora(50, 0)["semanas"] == []


def test_filtros_dataframe(tmp_path: Path) -> None:
    ruta = tmp_path / "f.csv"
    generar_dataset_ejemplo(ruta, 10, 1)
    df, _, _ = cargar_csv_salud(ruta)
    df = enriquecer_dataframe(df)
    sub = filtrar_dataframe(df, ocupacion="Estudiante")
    assert all(o == "Estudiante" for o in sub["ocupacion"])
