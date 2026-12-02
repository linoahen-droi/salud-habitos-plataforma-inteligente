"""Configuración centralizada e idempotente de logging."""

from __future__ import annotations

import logging
from pathlib import Path

FORMATO = "%(asctime)s | %(levelname)-8s | %(name)s | %(message)s"


def configurar_logging(nivel: int = logging.INFO, archivo: str | Path | None = None) -> None:
    """Configura el logger raíz para consola y, opcionalmente, archivo."""
    raiz = logging.getLogger()
    for handler in list(raiz.handlers):
        raiz.removeHandler(handler)
    raiz.setLevel(nivel)
    formato = logging.Formatter(FORMATO, datefmt="%Y-%m-%d %H:%M:%S")

    consola = logging.StreamHandler()
    consola.setFormatter(formato)
    consola.setLevel(nivel)
    raiz.addHandler(consola)

    if archivo is not None:
        ruta = Path(archivo)
        ruta.parent.mkdir(parents=True, exist_ok=True)
        manejador = logging.FileHandler(ruta, encoding="utf-8")
        manejador.setFormatter(formato)
        manejador.setLevel(nivel)
        raiz.addHandler(manejador)
