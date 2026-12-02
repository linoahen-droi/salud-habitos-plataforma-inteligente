"""Modelos de dominio (POO) de la plataforma Salud & Hábitos.

Contiene las entidades `Persona`, `RegistroDiario`, `Habito`, `PortafolioPersonas`,
`DiagnosticoSalud` y `Recomendacion`, con invariantes e invariables que garantizan
datos limpios antes de cualquier análisis.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


CATEGORIAS_HABITO: tuple[str, ...] = (
    "sueno",
    "alimentacion",
    "actividad",
    "hidratacion",
    "descanso",
    "estres",
    "pantallas",
)

NOMBRES_HABITO_ES: dict[str, str] = {
    "sueno": "Sueño",
    "alimentacion": "Alimentación",
    "actividad": "Actividad física",
    "hidratacion": "Hidratación",
    "descanso": "Descanso",
    "estres": "Estrés",
    "pantallas": "Tiempo de pantalla",
}


@dataclass(frozen=True)
class Habito:
    """Un hábito observable con su meta diaria recomendada."""

    clave: str
    nombre: str
    meta: float
    unidad: str
    peso: float = 1.0


METAS_HABITO: dict[str, Habito] = {
    "sueno": Habito("sueno", "Horas de sueño", 8.0, "h", 1.3),
    "alimentacion": Habito("alimentacion", "Comidas saludables", 3.0, "comidas", 1.0),
    "actividad": Habito("actividad", "Actividad física", 45.0, "min", 1.2),
    "hidratacion": Habito("hidratacion", "Agua", 2.5, "L", 1.0),
    "descanso": Habito("descanso", "Descanso diario", 1.0, "h", 0.8),
    "estres": Habito("estres", "Nivel de estrés", 2.0, "1-5", 1.2),
    "pantallas": Habito("pantallas", "Tiempo de pantalla", 4.0, "h", 1.0),
}


@dataclass(frozen=True)
class Recomendacion:
    """Recomendación generada por el motor lógico o el analizador."""

    codigo: str
    prioridad: str
    regla: str
    mensaje: str
    impacto_puntos: float = 0.0


@dataclass
class DiagnosticoSalud:
    """Resultado integral del diagnóstico de una persona."""

    id_persona: int
    estado_salud: str
    puntaje_habitos: float
    factores: dict[str, float] = field(default_factory=dict)
    recomendaciones: list[Recomendacion] = field(default_factory=list)


@dataclass
class RegistroDiario:
    """Mediciones diarias de hábitos de una persona."""

    fecha: str = "2026-01-01"
    horas_sueno: float = 0.0
    comidas_saludables: float = 0.0
    minutos_actividad: float = 0.0
    litros_agua: float = 0.0
    horas_descanso: float = 0.0
    nivel_estres: float = 0.0
    horas_pantalla: float = 0.0
    tabaco: bool = False
    alcohol: bool = False

    def __post_init__(self) -> None:
        """Acota todos los valores numéricos a rangos válidos."""
        self.horas_sueno = _limitar(self.horas_sueno, 0.0, 24.0)
        self.comidas_saludables = _limitar(self.comidas_saludables, 0.0, 10.0)
        self.minutos_actividad = _limitar(self.minutos_actividad, 0.0, 600.0)
        self.litros_agua = _limitar(self.litros_agua, 0.0, 10.0)
        self.horas_descanso = _limitar(self.horas_descanso, 0.0, 12.0)
        self.nivel_estres = _limitar(self.nivel_estres, 1.0, 5.0) if self.nivel_estres > 0 else 1.0
        self.horas_pantalla = _limitar(self.horas_pantalla, 0.0, 24.0)


def _limitar(valor: float, minimo: float, maximo: float) -> float:
    """Convierte a float y acota al rango solicitado."""
    try:
        numero = float(valor)
    except (TypeError, ValueError):
        numero = minimo
    return round(min(max(numero, minimo), maximo), 2)


@dataclass
class Persona:
    """Perfil de salud y hábitos de una persona."""

    id_persona: int
    nombre: str
    edad: int
    sexo: str
    ocupacion: str
    altura: float
    peso: float
    registro: RegistroDiario
    dias_registrados: int = 30

    def __post_init__(self) -> None:
        """Normaliza campos críticos al construir el objeto."""
        self.edad = int(_limitar(self.edad, 1, 100))
        self.altura = _limitar(self.altura, 0.5, 2.5)
        self.peso = _limitar(self.peso, 20.0, 300.0)
        self.dias_registrados = int(_limitar(self.dias_registrados, 1, 365))
        self.nombre = str(self.nombre).strip() or "Sin nombre"
        self.sexo = str(self.sexo).strip() or "No especificado"
        self.ocupacion = str(self.ocupacion).strip() or "No especificada"

    @property
    def imc(self) -> float:
        """Índice de masa corporal calculado con altura en metros."""
        return round(self.peso / (self.altura ** 2), 2)

    @property
    def categoria_imc(self) -> str:
        """Clasificación del IMC según la OMS."""
        if self.imc < 18.5:
            return "Bajo peso"
        if self.imc < 25:
            return "Normal"
        if self.imc < 30:
            return "Sobrepeso"
        return "Obesidad"

    def porcentaje_meta(self, clave: str) -> float:
        """Cumplimiento porcentual de un hábito frente a su meta."""
        habito = METAS_HABITO[clave]
        valor = getattr(self.registro, _CAMPO_REGISTRO[clave])
        if clave in ("estres", "pantallas"):
            # En estos hábitos, menos es mejor: 100% si está en la meta.
            if valor <= habito.meta:
                return 100.0
            return round(max(0.0, (habito.meta / valor) * 100.0), 2)
        return round(min(100.0, (valor / habito.meta) * 100.0), 2)

    def puntaje_habitos(self) -> float:
        """Puntaje 0-100 ponderado por la importancia de cada hábito."""
        pesos = sum(h.peso for h in METAS_HABITO.values())
        total = sum(
            self.porcentaje_meta(clave) * METAS_HABITO[clave].peso
            for clave in CATEGORIAS_HABITO
        )
        return round(total / pesos, 2) if pesos else 0.0

    def a_diccionario(self) -> dict[str, Any]:
        """Serializa el perfil a un diccionario plano para Pandas/CSV."""
        base: dict[str, Any] = {
            "id_persona": self.id_persona,
            "nombre": self.nombre,
            "edad": self.edad,
            "sexo": self.sexo,
            "ocupacion": self.ocupacion,
            "altura": self.altura,
            "peso": self.peso,
            "imc": self.imc,
            "categoria_imc": self.categoria_imc,
            "dias_registrados": self.dias_registrados,
            "tabaco": self.registro.tabaco,
            "alcohol": self.registro.alcohol,
            "puntaje_habitos": self.puntaje_habitos(),
        }
        for clave in CATEGORIAS_HABITO:
            base[clave] = getattr(self.registro, _CAMPO_REGISTRO[clave])
            base[f"cumplimiento_{clave}"] = self.porcentaje_meta(clave)
        return base


_CAMPO_REGISTRO: dict[str, str] = {
    "sueno": "horas_sueno",
    "alimentacion": "comidas_saludables",
    "actividad": "minutos_actividad",
    "hidratacion": "litros_agua",
    "descanso": "horas_descanso",
    "estres": "nivel_estres",
    "pantallas": "horas_pantalla",
}


class PortafolioPersonas:
    """Contenedor POO para gestionar colecciones de personas."""

    def __init__(self, personas: list[Persona] | None = None) -> None:
        self._personas: list[Persona] = list(personas or [])

    def agregar(self, persona: Persona) -> None:
        """Agrega una persona al portafolio."""
        self._personas.append(persona)

    @property
    def personas(self) -> list[Persona]:
        """Devuelve una copia de la lista de personas."""
        return list(self._personas)

    def total(self) -> int:
        """Cantidad total de personas registradas."""
        return len(self._personas)

    def buscar_por_id(self, id_persona: int) -> Persona | None:
        """Búsqueda segura por identificador."""
        for persona in self._personas:
            if persona.id_persona == id_persona:
                return persona
        return None
