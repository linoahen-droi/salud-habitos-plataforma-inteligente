"""Punto de entrada de la plataforma Salud & Hábitos (modo consola)."""

from __future__ import annotations

import argparse
from pathlib import Path

from src.analisis.estadisticas_np import calcular_metricas_salud, proyectar_mejora
from src.analisis.procesador_pd import enriquecer_dataframe, filtrar_dataframe, resumen_por_ocupacion, tabla_cumplimiento_habitos
from src.analisis.recomendador import evaluar_cohorte, evaluar_persona
from src.datos.cargador import cargar_csv_salud, generar_dataset_ejemplo
from src.modelos.persona import CATEGORIAS_HABITO, NOMBRES_HABITO_ES, Persona, RegistroDiario
from src.paradigmas.funcional import calcular_resumen_reduce, extraer_top_habitos, filtrar_personas, ordenar_por_metrica
from src.paradigmas.funcional import habito_saludable, sueno_insuficiente, actividad_baja
from src.paradigmas.logico import MotorInferenciaSalud
from src.paradigmas.pedidos import Cliente, Pedido, Producto, aplicarDescuento, calcularTotalPagado, obtenerNombresCliente, resumen_pedidos
from src.utils.logging_config import configurar_logging
from src.visualizacion.graficos import generar_graficos
from src.visualizacion.tablas import exportar_reportes, formatear_diagnostico, formatear_metricas, formatear_reporte_carga, imprimir_titulo


RUTA_DATASET = Path("data/habitos_salud.csv")


def inicializar_datos(ruta: Path) -> tuple:
    """Asegura el CSV y construye DataFrame, portafolio y diagnósticos."""
    if not ruta.exists():
        print(f"Dataset no encontrado. Generando muestra en '{ruta}'...")
        generar_dataset_ejemplo(ruta, 120, 42)
    df_raw, portafolio, reporte = cargar_csv_salud(ruta)
    df = enriquecer_dataframe(df_raw)
    motor = MotorInferenciaSalud()
    diagnosticos = motor.diagnosticar_lote(portafolio.personas)
    informe = evaluar_cohorte(portafolio.personas, df)
    return df, portafolio, reporte, motor, diagnosticos, informe


def ejecutar_automatico(ruta: Path) -> None:
    """Ejecuta el flujo analítico completo."""
    df, portafolio, reporte, motor, diagnosticos, informe = inicializar_datos(ruta)
    personas = portafolio.personas

    imprimir_titulo("1. CARGA Y VALIDACIÓN")
    print(formatear_reporte_carga(reporte))

    imprimir_titulo("2. MÉTRICAS NUMPY + RESUMEN FUNCIONAL")
    metricas = calcular_metricas_salud(df)
    print(formatear_metricas(metricas))
    resumen = calcular_resumen_reduce(personas)
    print(f"\nPuntaje promedio (reduce): {resumen['puntaje_promedio']:.2f} | Casos riesgo: {resumen['casos_riesgo']}")

    imprimir_titulo("3. TABLAS PANDAS")
    tabla = tabla_cumplimiento_habitos(df)
    print(tabla.to_string(index=False))
    print("\nPor ocupación:")
    print(resumen_por_ocupacion(df).to_string(index=False))

    imprimir_titulo("4. FILTROS Y ORDENAMIENTO FUNCIONAL")
    print(f"Con sueño insuficiente: {len(filtrar_personas(personas, sueno_insuficiente))}")
    print(f"Con actividad baja   : {len(filtrar_personas(personas, actividad_baja))}")
    print(f"Con hábitos saludables: {len(filtrar_personas(personas, habito_saludable))}")
    print("\nTop 5 por puntaje:")
    for item in extraer_top_habitos(personas, 5):
        print(f"  #{item['id_persona']} {item['nombre']} | Puntaje {item['puntaje']:.2f}")

    imprimir_titulo("5. DIAGNÓSTICO LÓGICO Y ANALÍTICA INTELIGENTE")
    peores = ordenar_por_metrica(personas, lambda p: p.puntaje_habitos(), descendente=False)[:2]
    for persona in peores:
        print(formatear_diagnostico(persona, motor.diagnosticar(persona)))
        perfil = evaluar_persona(persona, df)
        print(f"  -> {perfil.resumen()}")
        for accion in perfil.plan_accion[:3]:
            print(f"     [{accion.orden}] {accion.titulo} (+{accion.impacto_puntos:.1f} pts)")
        print("-" * 78)

    print(f"Riesgo promedio del grupo: {informe.riesgo_promedio:.1f}/100")
    print(f"Distribución: {informe.distribucion}")
    for conclusion in informe.conclusiones():
        print(f"  - {conclusion}")

    imprimir_titulo("6. EJEMPLO DE ESTRUCTURAS DE DATOS (RÚBRICA PEDIDOS)")
    pedidos = [
        Pedido(Cliente("Ana"), (Producto("Pan", 2.0, 3), Producto("Leche", 3.0, 1))),
        Pedido(Cliente("Luis"), (Producto("Pan", 2.0, 2),)),
    ]
    print(f"Total pagado: ${calcularTotalPagado(pedidos):.2f}")
    print(f"Clientes: {obtenerNombresCliente(pedidos)}")
    print(f"Pedido con descuento: ${aplicarDescuento(pedidos[0], 0.1).total:.2f}")
    print(f"Resumen: {resumen_pedidos(pedidos)}")

    rutas_g = generar_graficos(df, tabla)
    rutas_r = exportar_reportes(df, resumen_por_ocupacion(df), tabla, diagnosticos, metricas, resumen, informe_riesgo=informe)
    imprimir_titulo("7. ARCHIVOS GENERADOS")
    for ruta in rutas_g + rutas_r:
        print(f"  -> {ruta}")


def _leer_float(mensaje: str, defecto: float) -> float:
    texto = input(mensaje).strip()
    if not texto:
        return defecto
    try:
        return max(0.0, float(texto))
    except ValueError:
        return defecto


def ejecutar_menu(ruta: Path) -> None:
    """Menú interactivo con bucles y condicionales."""
    df, portafolio, reporte, motor, diagnosticos, informe = inicializar_datos(ruta)
    while True:
        imprimir_titulo("MENÚ - SALUD & HÁBITOS")
        print(
            "1. Resumen y métricas\n2. Tablas y agregaciones\n3. Filtrar personas\n"
            "4. Diagnóstico lógico por ID\n5. Evaluar mi perfil\n6. Proyección de mejora\n"
            "7. Generar gráficos y reportes\n0. Salir"
        )
        opcion = input("\nOpción: ").strip()
        if opcion == "1":
            print(formatear_reporte_carga(reporte))
            print(formatear_metricas(calcular_metricas_salud(df)))
        elif opcion == "2":
            print(tabla_cumplimiento_habitos(df).to_string(index=False))
            print(resumen_por_ocupacion(df).to_string(index=False))
        elif opcion == "3":
            ocupacion = input("Ocupación (Enter para todas): ").strip() or None
            sub = filtrar_dataframe(df, ocupacion=ocupacion)
            print(f"Coincidencias: {len(sub)}")
            if not sub.empty:
                cols = ["nombre", "ocupacion", "horas_sueno", "minutos_actividad", "puntaje_habitos", "estado_habitos"]
                print(sub[cols].head(15).to_string(index=False))
        elif opcion == "4":
            texto = input(f"ID (1-{portafolio.total()}): ").strip()
            persona = portafolio.buscar_por_id(int(texto)) if texto.isdigit() else None
            print(formatear_diagnostico(persona, motor.diagnosticar(persona)) if persona else "ID inválido.")
        elif opcion == "5":
            nombre = input("Nombre: ").strip() or "Invitado"
            sueno = _leer_float("Horas de sueño: ", 7.0)
            actividad = _leer_float("Minutos de actividad: ", 30.0)
            agua = _leer_float("Litros de agua: ", 2.0)
            estres = _leer_float("Estrés (1-5): ", 3.0)
            persona = Persona(
                id_persona=999, nombre=nombre, edad=20, sexo="No especificado",
                ocupacion="Estudiante", altura=1.7, peso=70.0,
                registro=RegistroDiario(horas_sueno=sueno, minutos_actividad=actividad,
                                         litros_agua=agua, nivel_estres=estres),
            )
            print(formatear_diagnostico(persona, motor.diagnosticar(persona)))
            print(evaluar_persona(persona, df).resumen())
        elif opcion == "6":
            puntaje = _leer_float("Puntaje actual: ", 50.0)
            proy = proyectar_mejora(puntaje, 12, 2.5)
            for sem, val in zip(proy["semanas"], proy["proyectado"]):
                print(f"Semana {sem:2d}: {val:.1f} pts")
        elif opcion == "7":
            tabla = tabla_cumplimiento_habitos(df)
            rutas = generar_graficos(df, tabla) + exportar_reportes(
                df, resumen_por_ocupacion(df), tabla, diagnosticos,
                calcular_metricas_salud(df), calcular_resumen_reduce(personas), informe,
            )
            print("Archivos generados:")
            for r in rutas:
                print(f"  -> {r}")
        elif opcion == "0":
            print("¡Hasta pronto!")
            break
        else:
            print("Opción no reconocida.")


def main() -> None:
    """Parsea argumentos y elige el modo de ejecución."""
    configurar_logging()
    parser = argparse.ArgumentParser(description="Plataforma inteligente de salud y hábitos.")
    parser.add_argument("--archivo", type=Path, default=RUTA_DATASET)
    parser.add_argument("--auto", action="store_true")
    args = parser.parse_args()
    if args.auto:
        ejecutar_automatico(args.archivo)
    else:
        ejecutar_menu(args.archivo)


if __name__ == "__main__":
    main()
