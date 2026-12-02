"""Asistente inteligente con respuestas habladas sobre el panel de salud."""

from __future__ import annotations

from typing import Any


def construir_contexto(df, informe, metricas: dict[str, float]) -> dict[str, Any]:
    """Extrae del panel la información que el asistente puede comentar."""
    contexto: dict[str, Any] = {
        "personas": int(metricas.get("n", len(df))),
        "sueno": float(metricas.get("sueno_media", 0.0)),
        "actividad": float(metricas.get("actividad_media", 0.0)),
        "agua": float(metricas.get("agua_media", 0.0)),
        "estres": float(metricas.get("estres_media", 0.0)),
        "puntaje": float(metricas.get("puntaje_media", 0.0)),
        "riesgo": float(informe.riesgo_promedio),
        "distribucion": informe.distribucion,
        "impacto": float(informe.impacto_total_puntos),
        "anomalias": int(informe.anomalias_detectadas),
    }
    if not df.empty and "ocupacion" in df.columns:
        contexto["ocupacion_top"] = str(df["ocupacion"].mode().iloc[0])
    return contexto


def resumen_plataforma(ctx: dict[str, Any]) -> str:
    """Explicación hablada completa del panel."""
    return (
        "Estás viendo Salud & Hábitos, una plataforma inteligente en Python para analizar "
        f"{ctx['personas']} personas. El sueño promedio es de {ctx['sueno']:.1f} horas, la actividad "
        f"diaria de {ctx['actividad']:.0f} minutos y el consumo de agua de {ctx['agua']:.1f} litros. "
        f"El puntaje de hábitos promedio es {ctx['puntaje']:.1f} sobre 100 y el riesgo del grupo "
        f"es {ctx['riesgo']:.1f} sobre 100. El sistema detectó {ctx['anomalias']} hábitos atípicos "
        "y propuso mejoras con planes de acción personalizados."
    )


def sugerencias() -> list[str]:
    """Preguntas rápidas sugeridas."""
    return [
        "¿Qué muestra esta plataforma?",
        "¿Cuál es el riesgo del grupo?",
        "¿Cuánto duermen en promedio?",
        "¿Qué hábito falla más?",
        "¿Hay anomalías?",
        "¿Cómo explico el código?",
        "¿Cómo la arranco con mis amigos?",
    ]


def responder(pregunta: str, ctx: dict[str, Any]) -> str:
    """Responde en lenguaje natural usando los datos del panel."""
    texto = pregunta.strip().lower()
    if not texto:
        return "Escribe una pregunta para que pueda ayudarte."

    if any(p in texto for p in ("hola", "ayuda", "qué puedes", "que puedes")):
        return "Hola, soy el asistente de Salud & Hábitos. Puedo explicarte el riesgo, el sueño, la actividad, las anomalías o el código del proyecto."

    if any(p in texto for p in ("riesgo", "peligro", "crítico", "critico")):
        d = ctx["distribucion"]
        return f"El riesgo promedio es {ctx['riesgo']:.1f}/100. Hay {d.get('CRÍTICO', 0)} críticos, {d.get('ALTO', 0)} altos, {d.get('MODERADO', 0)} moderados y {d.get('BAJO', 0)} bajos."

    if any(p in texto for p in ("sueño", "sueno", "dormir", "duermen")):
        return f"El sueño promedio es de {ctx['sueno']:.1f} horas diarias. La meta recomendada es de 7 a 9 horas."

    if any(p in texto for p in ("actividad", "ejercicio", "mover", "minutos")):
        return f"La actividad física promedio es de {ctx['actividad']:.0f} minutos al día. La meta es de 30 a 60 minutos."

    if any(p in texto for p in ("agua", "hidrat", "litros")):
        return f"El consumo promedio es de {ctx['agua']:.1f} litros de agua al día. La meta es de 2 a 2.5 litros."

    if any(p in texto for p in ("estrés", "estres", "ansiedad")):
        return f"El nivel de estrés promedio es de {ctx['estres']:.1f} sobre 5. Conviene mantenerlo por debajo de 3."

    if any(p in texto for p in ("anomal", "atípico", "atipico", "raro")):
        return f"Se detectaron {ctx['anomalias']} hábitos atípicos frente a la mediana del grupo, usando rango intercuartílico."

    if any(p in texto for p in ("código", "codigo", "explica", "paradigma", "clase")):
        return (
            "El código usa POO en src/modelos, funciones puras con lambda/map/filter/reduce en "
            "src/paradigmas/funcional.py, reglas lógicas R01–R09 en logico.py, y estructuras de "
            "datos con dataclasses en pedidos.py. La guía completa está en docs/GUIA_CODIGO.md."
        )

    if any(p in texto for p in ("arranc", "comando", "amigo", "compartir", "link")):
        return (
            "Ejecuta .\\start.bat o .\\.venv\\Scripts\\python.exe -m streamlit run app_streamlit.py. "
            "El link local es http://localhost:8501 y en la misma Wi-Fi http://192.168.1.3:8501."
        )

    if any(p in texto for p in ("puntaje", "habito", "hábito", "mejor")):
        return f"El puntaje de hábitos promedio es {ctx['puntaje']:.1f}/100 y el plan de acción propone mejoras por {ctx['impacto']:.1f} puntos."

    return "Puedo hablarte de riesgo, sueño, actividad, hidratación, estrés, anomalías o del código. " + resumen_plataforma(ctx)
