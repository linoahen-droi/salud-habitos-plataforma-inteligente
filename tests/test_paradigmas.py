"""Pruebas de los paradigmas funcional, lógico y de estructuras de datos."""

from src.modelos.persona import Persona, RegistroDiario
from src.paradigmas.funcional import (
    actividad_baja, calcular_resumen_reduce, componer, crear_filtro_ocupacion,
    extraer_top_habitos, filtrar_personas, ordenar_por_metrica, sueno_insuficiente,
    totales_por_habito_funcional,
)
from src.paradigmas.logico import MotorInferenciaSalud
from src.paradigmas.pedidos import (
    Cliente, Pedido, Producto, aplicarDescuento, calcularTotalPagado,
    firmarProducto, obtenerNombresCliente, resumen_pedidos,
)


def persona(id_p: int, sueno: float, actividad: float, ocupacion: str = "Estudiante") -> Persona:
    return Persona(
        id_persona=id_p, nombre=f"P{id_p}", edad=20, sexo="Otro", ocupacion=ocupacion,
        altura=1.7, peso=70,
        registro=RegistroDiario(horas_sueno=sueno, minutos_actividad=actividad,
                                litros_agua=2.5, nivel_estres=2, horas_pantalla=4),
    )


def test_predicados_y_filtros_lambda() -> None:
    personas = [persona(1, 5, 10), persona(2, 8, 60, "Docente"), persona(3, 6, 20)]
    assert [p.id_persona for p in filtrar_personas(personas, sueno_insuficiente)] == [1, 3]
    assert [p.id_persona for p in filtrar_personas(personas, actividad_baja)] == [1, 3]
    assert [p.id_persona for p in filtrar_personas(personas, crear_filtro_ocupacion("docente"))] == [2]
    ordenadas = ordenar_por_metrica(personas, lambda p: p.puntaje_habitos(), descendente=True)
    assert len(ordenadas) == 3


def test_reduce_composicion_y_coleccion_vacia() -> None:
    resumen = calcular_resumen_reduce([persona(1, 8, 60)])
    assert resumen["cantidad"] == 1
    assert resumen["puntaje_promedio"] > 0
    assert calcular_resumen_reduce([])["cantidad"] == 0
    assert componer(lambda x: x + 1, lambda x: x * 2)(3) == 8
    totales = totales_por_habito_funcional([persona(1, 8, 60)])
    assert len(totales) == 7
    assert extraer_top_habitos([], n=3) == []


def test_motor_logico_reglas() -> None:
    motor = MotorInferenciaSalud()
    critico = motor.diagnosticar(persona(1, 0, 0))
    codigos = {r.codigo for r in critico.recomendaciones}
    assert critico.estado_salud == "CRÍTICO"
    assert "R02" in codigos
    assert "R03" in codigos
    saludable = motor.diagnosticar(persona(2, 8.5, 60))
    assert saludable.estado_salud == "SALUDABLE"
    assert any(r.codigo == "R09" for r in saludable.recomendaciones)


def test_funciones_rubrica_pedidos() -> None:
    productos = (Producto("Pan", 2.0, 3), Producto("Leche", 3.0, 1))
    pedido = Pedido(Cliente("Ana"), productos)
    assert calcularTotalPagado([pedido]) == 9.0
    assert len(firmarProducto(productos, "PAN")) == 1
    assert firmarProducto(productos, "Aceite") == []
    descontado = aplicarDescuento(pedido, 0.10)
    assert descontado.total < pedido.total
    sin_descuento = aplicarDescuento(Pedido(Cliente("Luis"), (Producto("Pan", 2.0, 2),)), 0.1)
    assert sin_descuento.total == 4.0
    assert obtenerNombresCliente([pedido, sin_descuento]) == ["Ana", "Luis"]
    assert resumen_pedidos([pedido])["total_pagado"] == 9.0


def test_pedidos_vacios() -> None:
    assert calcularTotalPagado([]) == 0.0
    assert obtenerNombresCliente([]) == []
