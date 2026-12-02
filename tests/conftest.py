"""Configuración compartida de las pruebas: cada prueba usa su propia base de datos de demostración."""
import sqlite3
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from db import seed  # noqa: E402


@pytest.fixture
def base(tmp_path, monkeypatch):
    """Crea una base de datos temporal con los datos del seed y devuelve su ruta."""
    ruta = tmp_path / "prueba.db"
    monkeypatch.setenv("DB_PATH", str(ruta))
    seed.main()
    return ruta


@pytest.fixture
def sql(base):
    """Ejecuta SQL directo sobre la base de prueba (para verificar los servicios de forma independiente)."""
    def ejecutar(consulta, parametros=()):
        with sqlite3.connect(base) as c:
            return c.execute(consulta, parametros).fetchall()

    def uno(consulta, parametros=()):
        return ejecutar(consulta, parametros)[0][0]

    ejecutar.uno = uno
    return ejecutar
