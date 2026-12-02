"""Cargador y generador del dataset de salud y hábitos.

Sanea nulos, negativos y columnas faltantes, y construye simultáneamente
un DataFrame y un `PortafolioPersonas` con el mismo esquema que el CSV.
"""

from __future__ import annotations

from dataclasses import dataclass
import logging
from pathlib import Path

import numpy as np
import pandas as pd

from src.modelos.persona import Persona, PortafolioPersonas, RegistroDiario


logger = logging.getLogger(__name__)

COLUMNAS_TEXTO = ("nombre", "sexo", "ocupacion")
COLUMNAS_NUMERICAS = (
    "edad",
    "altura",
    "peso",
    "horas_sueno",
    "comidas_saludables",
    "minutos_actividad",
    "litros_agua",
    "horas_descanso",
    "nivel_estres",
    "horas_pantalla",
    "dias_registrados",
)
COLUMNAS_BOOL = ("tabaco", "alcohol")


@dataclass
class ReporteCarga:
    """Resumen de la carga y el saneamiento aplicado al CSV."""

    ruta_archivo: str
    registros_totales: int
    registros_validos: int
    valores_nulos_corregidos: int
    valores_negativos_corregidos: int
    columnas_faltantes_agregadas: list[str]


def _limpiar_texto(valor: object, defecto: str = "No especificado") -> str:
    """Normaliza cadenas de texto provenientes del CSV."""
    if pd.isna(valor):
        return defecto
    texto = str(valor).strip()
    return texto if texto else defecto


def cargar_csv_salud(ruta_csv: str | Path) -> tuple[pd.DataFrame, PortafolioPersonas, ReporteCarga]:
    """Carga un CSV de hábitos, sanea casos de borde y construye el portafolio."""
    ruta = Path(ruta_csv)
    logger.info("Iniciando carga del dataset '%s'", ruta)
    if not ruta.exists():
        logger.error("Archivo no encontrado: %s", ruta)
        raise FileNotFoundError(f"No se encontró el archivo de datos: {ruta}")

    try:
        df_raw = pd.read_csv(ruta)
    except pd.errors.EmptyDataError as exc:
        logger.error("CSV vacío: %s", ruta)
        raise ValueError(f"El archivo CSV está vacío: {ruta}") from exc
    if df_raw.empty:
        raise ValueError(f"El archivo CSV no contiene filas: {ruta}")

    df = df_raw.drop(columns=["Unnamed: 0"], errors="ignore").copy()
    faltantes: list[str] = []
    nulos = 0
    negativos = 0

    for columna in COLUMNAS_TEXTO:
        if columna not in df.columns:
            faltantes.append(columna)
            df[columna] = "No especificado"
    for columna in COLUMNAS_NUMERICAS:
        if columna not in df.columns:
            faltantes.append(columna)
            df[columna] = 0.0
    for columna in COLUMNAS_BOOL:
        if columna not in df.columns:
            faltantes.append(columna)
            df[columna] = False

    for columna in COLUMNAS_NUMERICAS:
        serie = pd.to_numeric(df[columna], errors="coerce")
        nulos += int(serie.isna().sum())
        relleno = 30.0 if columna == "dias_registrados" else (1.0 if columna == "nivel_estres" else 0.0)
        serie = serie.fillna(relleno)
        negativos += int((serie < 0).sum())
        serie = serie.clip(lower=0.0)
        df[columna] = serie.astype(int) if columna in ("edad", "dias_registrados") else serie.astype(float).round(2)

    for columna in COLUMNAS_TEXTO:
        nulos += int(df[columna].isna().sum())
        df[columna] = df[columna].apply(_limpiar_texto)

    for columna in COLUMNAS_BOOL:
        df[columna] = df[columna].astype(str).str.lower().isin(["true", "1", "si", "sí", "yes"])

    if "id_persona" not in df.columns:
        df.insert(0, "id_persona", range(1, len(df) + 1))

    portafolio = PortafolioPersonas()
    for _, fila in df.iterrows():
        registro = RegistroDiario(
            fecha=str(fila.get("fecha", "2026-01-01")),
            horas_sueno=float(fila["horas_sueno"]),
            comidas_saludables=float(fila["comidas_saludables"]),
            minutos_actividad=float(fila["minutos_actividad"]),
            litros_agua=float(fila["litros_agua"]),
            horas_descanso=float(fila["horas_descanso"]),
            nivel_estres=float(fila["nivel_estres"]),
            horas_pantalla=float(fila["horas_pantalla"]),
            tabaco=bool(fila["tabaco"]),
            alcohol=bool(fila["alcohol"]),
        )
        persona = Persona(
            id_persona=int(fila["id_persona"]),
            nombre=str(fila["nombre"]),
            edad=int(fila["edad"]),
            sexo=str(fila["sexo"]),
            ocupacion=str(fila["ocupacion"]),
            altura=float(fila["altura"]),
            peso=float(fila["peso"]),
            registro=registro,
            dias_registrados=int(fila["dias_registrados"]),
        )
        portafolio.agregar(persona)

    reporte = ReporteCarga(
        ruta_archivo=str(ruta),
        registros_totales=len(df_raw),
        registros_validos=portafolio.total(),
        valores_nulos_corregidos=nulos,
        valores_negativos_corregidos=negativos,
        columnas_faltantes_agregadas=faltantes,
    )
    if nulos or negativos or faltantes:
        logger.warning("Saneamiento: %d nulos, %d negativos, %d columnas faltantes", nulos, negativos, len(faltantes))
    logger.info("Carga finalizada con %d registros", reporte.registros_validos)
    return df, portafolio, reporte


def generar_dataset_ejemplo(
    ruta_salida: str | Path,
    cantidad: int = 120,
    semilla: int = 42,
) -> Path:
    """Genera un dataset sintético realista de hábitos de salud."""
    rng = np.random.default_rng(semilla)
    ruta = Path(ruta_salida)
    ruta.parent.mkdir(parents=True, exist_ok=True)

    nombres = ["Ana", "Luis", "María", "Carlos", "Sofía", "Diego", "Valeria", "Andrés", "Camila", "Javier"]
    sexos = ["Femenino", "Masculino", "Otro"]
    ocupaciones = ["Estudiante", "Trabajador", "Docente", "Independiente"]

    registros: list[dict[str, object]] = []
    for indice in range(cantidad):
        ocupacion = str(rng.choice(ocupaciones))
        perfil_saludable = indice % 9 == 0
        if perfil_saludable:
            sueno = float(np.round(rng.uniform(7.5, 9.0), 1))
            comidas = int(rng.integers(3, 5))
            actividad = float(np.round(rng.uniform(45, 90), 1))
            agua = float(np.round(rng.uniform(2.3, 3.5), 2))
            descanso = float(np.round(rng.uniform(1.0, 2.0), 1))
            estres = int(rng.integers(1, 3))
            pantallas = float(np.round(rng.uniform(2.0, 4.5), 1))
            tabaco, alcohol = False, False
        else:
            sueno = float(np.round(rng.uniform(4.5, 8.0), 1))
            comidas = int(rng.integers(1, 4))
            actividad = float(np.round(rng.uniform(0, 60), 1))
            agua = float(np.round(rng.uniform(0.8, 3.0), 2))
            descanso = float(np.round(rng.uniform(0.2, 1.5), 1))
            estres = int(rng.integers(2, 6))
            pantallas = float(np.round(rng.uniform(4.0, 11.0), 1))
            tabaco = bool(rng.random() < 0.18)
            alcohol = bool(rng.random() < 0.28)

        if indice == 7:
            sueno, agua = 0.0, 0.0  # caso de borde
        if indice == 15:
            sueno, actividad = -3.0, -10.0  # negativos que el cargador debe sanear

        registros.append(
            {
                "nombre": f"{nombres[indice % len(nombres)]} {indice + 1}",
                "edad": int(rng.integers(18, 65)),
                "sexo": str(rng.choice(sexos)),
                "ocupacion": ocupacion,
                "altura": float(np.round(rng.uniform(1.50, 1.90), 2)),
                "peso": float(np.round(rng.uniform(52, 105), 1)),
                "horas_sueno": sueno,
                "comidas_saludables": comidas,
                "minutos_actividad": actividad,
                "litros_agua": agua,
                "horas_descanso": descanso,
                "nivel_estres": estres,
                "horas_pantalla": pantallas,
                "tabaco": tabaco,
                "alcohol": alcohol,
                "dias_registrados": 30,
                "fecha": "2026-01-01",
            }
        )

    df = pd.DataFrame(registros)
    df.to_csv(ruta, index=False, encoding="utf-8")
    logger.info("Dataset sintético generado: %s (%d registros)", ruta, cantidad)
    return ruta
