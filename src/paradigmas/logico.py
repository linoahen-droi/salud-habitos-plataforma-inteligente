"""Paradigma lógico: hechos, reglas declarativas y motor de inferencia."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Callable

from src.modelos.persona import DiagnosticoSalud, Persona, Recomendacion


@dataclass(frozen=True)
class HechosSalud:
    """Base de hechos observados de una persona."""

    id_persona: int
    horas_sueno: float
    comidas_saludables: float
    minutos_actividad: float
    litros_agua: float
    horas_descanso: float
    nivel_estres: float
    horas_pantalla: float
    tabaco: bool
    alcohol: bool
    imc: float
    puntaje_habitos: float


@dataclass(frozen=True)
class ReglaLogica:
    """Cláusula lógica: condición -> conclusión/recomendación."""

    codigo: str
    nombre: str
    prioridad: str
    condicion: Callable[[HechosSalud], bool]
    generar_mensaje: Callable[[HechosSalud], str]
    impacto_puntos: Callable[[HechosSalud], float]


def extraer_hechos(persona: Persona) -> HechosSalud:
    """Construye la base de hechos a partir del perfil de la persona."""
    registro = persona.registro
    return HechosSalud(
        id_persona=persona.id_persona,
        horas_sueno=registro.horas_sueno,
        comidas_saludables=registro.comidas_saludables,
        minutos_actividad=registro.minutos_actividad,
        litros_agua=registro.litros_agua,
        horas_descanso=registro.horas_descanso,
        nivel_estres=registro.nivel_estres,
        horas_pantalla=registro.horas_pantalla,
        tabaco=registro.tabaco,
        alcohol=registro.alcohol,
        imc=persona.imc,
        puntaje_habitos=persona.puntaje_habitos(),
    )


def construir_reglas_por_defecto() -> list[ReglaLogica]:
    """Base de conocimiento sobre hábitos saludables (R01–R09)."""
    return [
        ReglaLogica(
            "R01", "Sueño insuficiente", "ALTA",
            lambda h: h.horas_sueno > 0 and h.horas_sueno < 7.0,
            lambda h: f"Solo duermes {h.horas_sueno:.1f} h. Apunta a 7–9 h con horarios fijos.",
            lambda h: round((7.0 - h.horas_sueno) * 4.0, 2),
        ),
        ReglaLogica(
            "R02", "Ausencia de datos de sueño", "ALTA",
            lambda h: h.horas_sueno <= 0.0,
            lambda h: "No hay registro de sueño. Empieza anotando tus horas diarias.",
            lambda h: 8.0,
        ),
        ReglaLogica(
            "R03", "Actividad física baja", "ALTA",
            lambda h: h.minutos_actividad < 30.0,
            lambda h: f"Tu actividad diaria es de {h.minutos_actividad:.0f} min. Metas: 30–60 min.",
            lambda h: round((30.0 - h.minutos_actividad) * 0.3, 2),
        ),
        ReglaLogica(
            "R04", "Hidratación insuficiente", "MEDIA",
            lambda h: h.litros_agua < 2.0,
            lambda h: f"Tomas {h.litros_agua:.1f} L de agua. Sube a 2–2.5 L diarios.",
            lambda h: round((2.0 - h.litros_agua) * 5.0, 2),
        ),
        ReglaLogica(
            "R05", "Estrés elevado", "ALTA",
            lambda h: h.nivel_estres >= 4.0,
            lambda h: f"Tu nivel de estrés es {h.nivel_estres:.0f}/5. Practica respiración y pausas activas.",
            lambda h: round((h.nivel_estres - 2.0) * 4.0, 2),
        ),
        ReglaLogica(
            "R06", "Exceso de pantalla", "MEDIA",
            lambda h: h.horas_pantalla > 8.0,
            lambda h: f"Usas {h.horas_pantalla:.1f} h de pantalla al día. Limita a 4–6 h.",
            lambda h: round((h.horas_pantalla - 6.0) * 2.5, 2),
        ),
        ReglaLogica(
            "R07", "Consumo de tabaco o alcohol", "ALTA",
            lambda h: h.tabaco or h.alcohol,
            lambda h: "Hay consumo de tabaco/alcohol. Reduce frecuencia y busca apoyo profesional.",
            lambda h: 10.0,
        ),
        ReglaLogica(
            "R08", "IMC fuera de rango", "MEDIA",
            lambda h: h.imc < 18.5 or h.imc >= 25.0,
            lambda h: f"Tu IMC es {h.imc:.1f}. Trabaja en alimentación y actividad física.",
            lambda h: 6.0,
        ),
        ReglaLogica(
            "R09", "Equilibrio de hábitos saludables", "BAJA",
            lambda h: h.puntaje_habitos >= 75.0,
            lambda h: f"Excelente: tu puntaje es {h.puntaje_habitos:.1f}/100. Mantén la rutina.",
            lambda h: 0.0,
        ),
    ]


class MotorInferenciaSalud:
    """Motor de encadenamiento hacia adelante sobre hechos de salud."""

    def __init__(self, reglas: list[ReglaLogica] | None = None) -> None:
        self.reglas = reglas if reglas is not None else construir_reglas_por_defecto()

    @staticmethod
    def _inferir_estado(hechos: HechosSalud) -> str:
        """Determina el estado general de salud a partir de los hechos."""
        if hechos.puntaje_habitos < 40.0 or hechos.horas_sueno <= 0:
            return "CRÍTICO"
        if hechos.puntaje_habitos < 60.0 or hechos.nivel_estres >= 4:
            return "EN RIESGO"
        if hechos.puntaje_habitos < 75.0:
            return "ESTABLE"
        return "SALUDABLE"

    def diagnosticar(self, persona: Persona) -> DiagnosticoSalud:
        """Ejecuta todas las reglas cuya condición se cumple."""
        hechos = extraer_hechos(persona)
        recomendaciones = [
            Recomendacion(
                codigo=regla.codigo,
                prioridad=regla.prioridad,
                regla=regla.nombre,
                mensaje=regla.generar_mensaje(hechos),
                impacto_puntos=regla.impacto_puntos(hechos),
            )
            for regla in self.reglas
            if regla.condicion(hechos)
        ]
        if not recomendaciones:
            recomendaciones.append(
                Recomendacion(
                    "R00", "BAJA", "Equilibrio general",
                    "Tus hábitos están equilibrados. Continúa registrando tu salud diariamente.",
                    0.0,
                )
            )
        return DiagnosticoSalud(
            id_persona=persona.id_persona,
            estado_salud=self._inferir_estado(hechos),
            puntaje_habitos=hechos.puntaje_habitos,
            factores={
                "sueno": hechos.horas_sueno,
                "actividad": hechos.minutos_actividad,
                "estres": hechos.nivel_estres,
                "imc": hechos.imc,
            },
            recomendaciones=recomendaciones,
        )

    def diagnosticar_lote(self, personas: list[Persona]) -> list[DiagnosticoSalud]:
        """Diagnostica una colección completa."""
        return [self.diagnosticar(persona) for persona in personas]
