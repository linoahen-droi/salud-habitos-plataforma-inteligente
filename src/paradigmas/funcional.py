"""Paradigma funcional: funciones puras, lambda, map, filter, reduce y sorted."""

from __future__ import annotations

from functools import reduce
from typing import Callable, Iterable, TypeVar

from src.modelos.persona import CATEGORIAS_HABITO, Persona


T = TypeVar("T")


# Predicados lambda reutilizables (sin efectos secundarios)
sueno_insuficiente = lambda p: p.registro.horas_sueno < 7.0
actividad_baja = lambda p: p.registro.minutos_actividad < 30.0
hidratacion_baja = lambda p: p.registro.litros_agua < 2.0
estres_alto = lambda p: p.registro.nivel_estres >= 4.0
pantallas_altas = lambda p: p.registro.horas_pantalla > 8.0
habito_saludable = lambda p: p.puntaje_habitos() >= 75.0
consume_tabaco = lambda p: p.registro.tabaco


def crear_filtro_ocupacion(ocupacion: str) -> Callable[[Persona], bool]:
    """Genera un predicado lambda para filtrar por ocupación."""
    objetivo = ocupacion.strip().lower()
    return lambda p: p.ocupacion.strip().lower() == objetivo


def crear_filtro_rango_edad(min_edad: int, max_edad: int) -> Callable[[Persona], bool]:
    """Genera un predicado lambda para un rango de edad inclusivo."""
    return lambda p: min_edad <= p.edad <= max_edad


def filtrar_personas(
    personas: Iterable[Persona],
    predicado: Callable[[Persona], bool],
) -> list[Persona]:
    """Filtra una colección usando `filter` sin mutar la entrada."""
    return list(filter(predicado, personas))


def transformar_personas(
    personas: Iterable[Persona],
    transformador: Callable[[Persona], T],
) -> list[T]:
    """Proyecta cada persona a otro valor usando `map`."""
    return list(map(transformador, personas))


def ordenar_por_metrica(
    personas: Iterable[Persona],
    clave: Callable[[Persona], float],
    descendente: bool = True,
) -> list[Persona]:
    """Devuelve una nueva lista ordenada por una clave lambda."""
    return sorted(personas, key=clave, reverse=descendente)


def componer(*funciones: Callable[[T], T]) -> Callable[[T], T]:
    """Compone funciones puras de izquierda a derecha con `reduce`."""
    return reduce(lambda f, g: (lambda x: g(f(x))), funciones, lambda x: x)


def calcular_resumen_reduce(personas: Iterable[Persona]) -> dict[str, float | int]:
    """Acumula métricas globales usando `map` + `functools.reduce`."""
    lista = list(personas)
    if not lista:
        return {
            "cantidad": 0,
            "puntaje_total": 0.0,
            "puntaje_promedio": 0.0,
            "horas_sueno_totales": 0.0,
            "minutos_actividad_totales": 0.0,
            "casos_riesgo": 0,
        }

    tuplas = list(
        map(
            lambda p: (
                p.puntaje_habitos(),
                p.registro.horas_sueno,
                p.registro.minutos_actividad,
                1 if p.puntaje_habitos() < 60.0 else 0,
            ),
            lista,
        )
    )
    acumulado = reduce(
        lambda acc, item: (acc[0] + item[0], acc[1] + item[1], acc[2] + item[2], acc[3] + item[3]),
        tuplas,
        (0.0, 0.0, 0.0, 0),
    )
    return {
        "cantidad": len(lista),
        "puntaje_total": round(acumulado[0], 2),
        "puntaje_promedio": round(acumulado[0] / len(lista), 2),
        "horas_sueno_totales": round(acumulado[1], 2),
        "minutos_actividad_totales": round(acumulado[2], 2),
        "casos_riesgo": int(acumulado[3]),
    }


def totales_por_habito_funcional(personas: Iterable[Persona]) -> dict[str, float]:
    """Suma el cumplimiento porcentual de cada hábito de forma funcional."""
    lista = list(personas)
    if not lista:
        return {clave: 0.0 for clave in CATEGORIAS_HABITO}
    return {
        clave: round(reduce(lambda acc, p: acc + p.porcentaje_meta(clave), lista, 0.0) / len(lista), 2)
        for clave in CATEGORIAS_HABITO
    }


def extraer_top_habitos(
    personas: Iterable[Persona], n: int = 5
) -> list[dict[str, object]]:
    """Combina `filter`, `sorted` y `map` para obtener las mejores personas."""
    if n <= 0:
        return []
    sanas = filtrar_personas(personas, lambda p: p.puntaje_habitos() >= 60.0)
    ordenadas = ordenar_por_metricas(sanas)
    return transformar_personas(
        ordenadas[:n],
        lambda p: {
            "id_persona": p.id_persona,
            "nombre": p.nombre,
            "puntaje": p.puntaje_habitos(),
            "sueno": p.registro.horas_sueno,
            "actividad": p.registro.minutos_actividad,
        },
    )


def ordenar_por_metricas(personas: Iterable[Persona]) -> list[Persona]:
    """Ordena por puntaje de hábitos (auxiliar puro)."""
    return ordenar_por_metrica(personas, lambda p: p.puntaje_habitos(), descendente=True)
