"""Estructuras de datos y funciones de la rúbrica de pedidos (tercera imagen).

Implementa exactamente las cuatro funciones evaluadas en la rúbrica del
profesor, usando `dataclasses` y funciones puras con `filter`, `map` y
`reduce`. Se exponen los nombres camelCase de la rúbrica y alias snake_case
para integrarse con el estilo del resto del proyecto.
"""

from __future__ import annotations

from dataclasses import dataclass, replace
from functools import reduce
from typing import Iterable


@dataclass(frozen=True)
class Producto:
    """Producto con nombre, precio y cantidad solicitada."""

    nombre: str
    precio: float
    cantidad: int = 1

    def __post_init__(self) -> None:
        object.__setattr__(self, "precio", max(0.0, float(self.precio)))
        object.__setattr__(self, "cantidad", max(0, int(self.cantidad)))

    @property
    def subtotal(self) -> float:
        """Precio multiplicado por la cantidad."""
        return round(self.precio * self.cantidad, 2)


@dataclass(frozen=True)
class Cliente:
    """Cliente identificado por nombre y correo."""

    nombre: str
    correo: str = ""


@dataclass(frozen=True)
class Pedido:
    """Pedido formado por un cliente y una lista de productos."""

    cliente: Cliente
    productos: tuple[Producto, ...] = ()

    @property
    def total(self) -> float:
        """Total del pedido calculado con `calcularTotalPagado`."""
        return calcularTotalPagado([self])


def calcularTotalPagado(pedidos: Iterable[Pedido]) -> float:
    """Calcula el total pagado sumando precio × cantidad de cada producto.

    Criterio de la rúbrica: la función calcula la totalidad multiplicando
    la cantidad por el precio de cada pedido.
    """
    lista = list(pedidos)
    if not lista:
        return 0.0
    return round(
        reduce(
            lambda total, pedido: total + reduce(
                lambda subtotal, producto: subtotal + producto.subtotal,
                pedido.productos,
                0.0,
            ),
            lista,
            0.0,
        ),
        2,
    )


def firmarProducto(productos: Iterable[Producto], nombre: str) -> list[Producto]:
    """Devuelve la lista de productos cuyo nombre coincide (sin distinción de mayúsculas).

    Criterio de la rúbrica: la función devuelve una lista con todos los
    pedidos que concuerdan exactamente con el nombre del producto pedido.
    """
    objetivo = nombre.strip().lower()
    return list(filter(lambda producto: producto.nombre.strip().lower() == objetivo, productos))


def aplicarDescuento(pedido: Pedido, porcentaje: float = 0.10) -> Pedido:
    """Aplica un descuento cuando la cantidad de productos es mayor a 2.

    Criterio de la rúbrica: aplica el descuento a pedidos con cantidad
    mayor a 2 y devuelve un objeto `Pedido` con el total actualizado.
    """
    porcentaje = min(max(float(porcentaje), 0.0), 1.0)
    productos_ajustados = tuple(
        replace(producto, precio=round(producto.precio * (1.0 - porcentaje), 2))
        if producto.cantidad > 2
        else producto
        for producto in pedido.productos
    )
    return replace(pedido, productos=productos_ajustados)


def obtenerNombresCliente(pedidos: Iterable[Pedido]) -> list[str]:
    """Devuelve la lista de nombres de clientes de todos los pedidos.

    Criterio de la rúbrica: obtiene los nombres de los clientes que
    realizaron pedidos.
    """
    return list(map(lambda pedido: pedido.cliente.nombre, pedidos))


# Alias snake_case para el estilo del resto del proyecto
calcular_total_pagado = calcularTotalPagado
filtrar_producto_por_nombre = firmarProducto
aplicar_descuento = aplicarDescuento
obtener_nombres_cliente = obtenerNombresCliente


def resumen_pedidos(pedidos: Iterable[Pedido]) -> dict[str, object]:
    """Resumen funcional de pedidos usando `filter`, `map` y `reduce`."""
    lista = list(pedidos)
    return {
        "total_pagado": calcularTotalPagado(lista),
        "clientes": obtenerNombresCliente(lista),
        "pedidos_con_descuento": len(list(filter(lambda p: any(x.cantidad > 2 for x in p.productos), lista))),
        "productos_mas_caros": sorted(
            (p for pedido in lista for p in pedido.productos),
            key=lambda producto: producto.subtotal,
            reverse=True,
        )[:3],
    }
