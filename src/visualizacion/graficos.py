"""Gráficos estadísticos profesionales con Matplotlib."""

from __future__ import annotations

from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

from src.analisis.estadisticas_np import proyectar_mejora


AZUL = "#1D4ED8"
CIAN = "#0891B2"
VERDE = "#16A34A"
AMARILLO = "#F59E0B"
ROJO = "#DC2626"
FONDO = "#F8FAFC"
GRIS = "#E2E8F0"

plt.rcParams.update({
    "figure.facecolor": "white", "axes.facecolor": "white", "savefig.facecolor": "white",
    "text.color": "#0F172A", "axes.labelcolor": "#0F172A", "xtick.color": "#475569",
    "ytick.color": "#475569", "axes.edgecolor": GRIS, "axes.titleweight": "bold",
    "axes.titlesize": 13, "font.family": "DejaVu Sans", "font.size": 9,
    "grid.color": GRIS, "grid.linestyle": "--", "grid.alpha": 0.7,
})

COLORES_ESTADO = {"SALUDABLE": VERDE, "ESTABLE": AZUL, "EN RIESGO": AMARILLO, "CRÍTICO": ROJO}


def _estilizar(ax: plt.Axes, horizontal: bool = False) -> None:
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["left"].set_color(GRIS)
    ax.spines["bottom"].set_color(GRIS)
    ax.grid(axis="x" if horizontal else "y", linestyle="--", alpha=0.5, color=GRIS)


def generar_graficos(df: pd.DataFrame, tabla_habitos: pd.DataFrame, carpeta: str | Path = "output/graficos") -> list[Path]:
    """Genera 4 gráficos profesionales y devuelve sus rutas."""
    if df.empty:
        return []
    destino = Path(carpeta)
    destino.mkdir(parents=True, exist_ok=True)
    rutas: list[Path] = []

    fig, ax = plt.subplots(figsize=(9, 5))
    datos = tabla_habitos.sort_values("cumplimiento_promedio_pct")
    barras = ax.barh(datos["habito"], datos["cumplimiento_promedio_pct"], color=AZUL, height=0.6)
    ax.set_title("Cumplimiento promedio de hábitos")
    ax.set_xlabel("Cumplimiento (%)")
    ax.set_facecolor(FONDO)
    for barra in barras:
        ax.text(barra.get_width() + 1, barra.get_y() + barra.get_height()/2, f"{barra.get_width():.0f}%", va="center", fontsize=8)
    _estilizar(ax, horizontal=True)
    fig.tight_layout()
    ruta = destino / "01_cumplimiento_habitos.png"
    fig.savefig(ruta, dpi=170, bbox_inches="tight")
    plt.close(fig)
    rutas.append(ruta)

    fig, ax = plt.subplots(figsize=(8, 6))
    for estado, color in COLORES_ESTADO.items():
        sub = df[df["estado_habitos"] == estado]
        if not sub.empty:
            ax.scatter(sub["horas_sueno"], sub["minutos_actividad"], s=60, alpha=0.85,
                       color=color, edgecolors="white", label=f"{estado} ({len(sub)})")
    ax.set_title("Sueño vs actividad por estado de salud")
    ax.set_xlabel("Horas de sueño")
    ax.set_ylabel("Minutos de actividad")
    ax.set_facecolor(FONDO)
    ax.legend(frameon=False)
    _estilizar(ax)
    fig.tight_layout()
    ruta = destino / "02_sueno_vs_actividad.png"
    fig.savefig(ruta, dpi=170, bbox_inches="tight")
    plt.close(fig)
    rutas.append(ruta)

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 5))
    conteo = df["estado_habitos"].value_counts()
    colores = [COLORES_ESTADO.get(e, "#64748B") for e in conteo.index]
    ax1.pie(conteo.values, labels=conteo.index, autopct="%1.1f%%", colors=colores,
            startangle=140, wedgeprops={"edgecolor": "white", "linewidth": 2})
    ax1.set_title("Distribución de salud")
    proy = proyectar_mejora(float(df["puntaje_habitos"].mean()), semanas=12, mejora_semanal=2.5)
    ax2.plot(proy["semanas"], proy["proyectado"], marker="o", color=VERDE, linewidth=2.5, label="Proyección")
    ax2.plot(proy["semanas"], proy["meta"], "--", color=AZUL, label="Meta 75 pts")
    ax2.fill_between(proy["semanas"], proy["meta"], proy["proyectado"], color=VERDE, alpha=0.1)
    ax2.set_title("Proyección del puntaje de hábitos")
    ax2.set_xlabel("Semanas")
    ax2.set_ylabel("Puntaje")
    ax2.set_facecolor(FONDO)
    ax2.legend(frameon=False)
    _estilizar(ax2)
    fig.tight_layout()
    ruta = destino / "03_distribucion_y_proyeccion.png"
    fig.savefig(ruta, dpi=170, bbox_inches="tight")
    plt.close(fig)
    rutas.append(ruta)

    fig, ax = plt.subplots(figsize=(9, 5))
    niveles = ["BAJO", "MODERADO", "ALTO", "CRÍTICO"]
    # El riesgo se estima como complemento del puntaje de hábitos
    riesgo = 100 - df["puntaje_habitos"]
    ax.hist(riesgo, bins=12, color=AZUL, edgecolor="white")
    ax.axvline(50, color=ROJO, linestyle="--", label="Umbral de riesgo alto")
    ax.set_title("Distribución del riesgo de hábitos")
    ax.set_xlabel("Riesgo (0–100)")
    ax.set_ylabel("Personas")
    ax.set_facecolor(FONDO)
    ax.legend(frameon=False)
    _estilizar(ax)
    fig.tight_layout()
    ruta = destino / "04_distribucion_riesgo.png"
    fig.savefig(ruta, dpi=170, bbox_inches="tight")
    plt.close(fig)
    rutas.append(ruta)

    return rutas
