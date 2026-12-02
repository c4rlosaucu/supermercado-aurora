"""Conexión a la base de datos SQLite."""
import os
import sqlite3
from pathlib import Path

from dotenv import load_dotenv

RAIZ = Path(__file__).resolve().parents[1]
load_dotenv(RAIZ / ".env")

# Periodo de las ventas de demostración. Es fijo para que todos obtengan los mismos números.
# El dashboard debe usar este periodo como valor inicial de sus filtros de fecha.
FECHA_INICIO_DEMO = "2026-09-02"
FECHA_FIN_DEMO = "2026-11-30"


def ruta_base_datos() -> Path:
    """Ruta del archivo de la base de datos (variable DB_PATH, por defecto aurora.db)."""
    ruta = Path(os.getenv("DB_PATH", "aurora.db"))
    return ruta if ruta.is_absolute() else RAIZ / ruta


def get_connection() -> sqlite3.Connection:
    """Abre una conexión con filas accesibles por nombre y llaves foráneas activas."""
    conexion = sqlite3.connect(ruta_base_datos())
    conexion.row_factory = sqlite3.Row
    conexion.execute("PRAGMA foreign_keys = ON")
    return conexion
