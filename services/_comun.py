"""Utilidades compartidas por los servicios (uso interno, no forman parte del contrato)."""
import unicodedata
from contextlib import closing, contextmanager
from datetime import date, datetime

from db.connection import get_connection


@contextmanager
def conexion():
    """Abre una conexión y la cierra al salir.

    Para escribir, usar `with c:` dentro del bloque: confirma los cambios si todo sale bien
    y los revierte si ocurre una excepción.
    """
    with closing(get_connection()) as c:
        yield c


def filas(cursor) -> list[dict]:
    """Convierte el resultado de una consulta en una lista de diccionarios."""
    return [dict(f) for f in cursor.fetchall()]


def entero(valor, campo: str) -> int:
    """Convierte a entero (acepta int, float entero y texto numérico). Rechaza el resto."""
    if isinstance(valor, bool):
        raise ValueError(f"{campo} debe ser un número entero.")
    if isinstance(valor, int):
        return valor
    if isinstance(valor, float) and valor.is_integer():
        return int(valor)
    if isinstance(valor, str) and valor.strip().lstrip("-").isdigit():
        return int(valor)
    raise ValueError(f"{campo} debe ser un número entero.")


def normalizar(texto: str) -> str:
    """Minúsculas y sin tildes, para buscar 'frijol' y encontrar 'Fríjol'."""
    sin_tildes = "".join(
        c for c in unicodedata.normalize("NFD", texto) if unicodedata.category(c) != "Mn"
    )
    return sin_tildes.casefold()


def fecha_iso(valor, campo: str = "La fecha") -> str:
    """Devuelve la fecha como texto AAAA-MM-DD. Acepta texto o un objeto date."""
    if isinstance(valor, datetime):
        valor = valor.date()
    if isinstance(valor, date):
        return valor.isoformat()
    try:
        return date.fromisoformat(str(valor)).isoformat()
    except ValueError:
        raise ValueError(f"{campo} debe tener el formato AAAA-MM-DD.") from None


def periodo(desde, hasta) -> tuple[str, str, int]:
    """Valida un periodo y devuelve (desde, hasta, número de días, ambos extremos incluidos)."""
    d = fecha_iso(desde, "La fecha inicial")
    h = fecha_iso(hasta, "La fecha final")
    if d > h:
        raise ValueError("La fecha inicial no puede ser posterior a la final.")
    dias = (date.fromisoformat(h) - date.fromisoformat(d)).days + 1
    return d, h, dias


def validar_sucursal(c, sucursal_id) -> str:
    """Verifica que la sucursal exista y devuelve su nombre."""
    sucursal_id = entero(sucursal_id, "La sucursal")
    fila = c.execute("SELECT nombre FROM sucursal WHERE id = ?", (sucursal_id,)).fetchone()
    if fila is None:
        raise ValueError(f"No existe la sucursal con id {sucursal_id}.")
    return fila["nombre"]


def validar_items(items, que: str) -> dict[int, int]:
    """Valida la lista de ítems y devuelve {producto_id: cantidad}, sumando los repetidos."""
    if not isinstance(items, (list, tuple)) or not items:
        raise ValueError(f"{que} debe tener al menos un producto.")
    cantidades: dict[int, int] = {}
    for item in items:
        if not isinstance(item, dict) or "producto_id" not in item or "cantidad" not in item:
            raise ValueError("Cada ítem debe tener producto_id y cantidad.")
        producto_id = entero(item["producto_id"], "El producto")
        cantidad = entero(item["cantidad"], "La cantidad")
        if cantidad <= 0:
            raise ValueError("La cantidad debe ser un número entero mayor que 0.")
        cantidades[producto_id] = cantidades.get(producto_id, 0) + cantidad
    return cantidades
