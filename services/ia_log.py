"""Registro de lo que responden el chatbot y los agentes (trazabilidad)."""
from datetime import datetime

from services._comun import conexion, entero, filas

ORIGENES = ("chatbot", "agente_inventario", "agente_comercial")
_COLUMNAS = "id, fecha, origen, entrada, funciones_usadas, respuesta"


def _validar_origen(origen) -> str:
    if origen not in ORIGENES:
        raise ValueError("El origen debe ser 'chatbot', 'agente_inventario' o 'agente_comercial'.")
    return origen


def registrar_ia_log(
    origen: str,
    entrada: str | None,
    funciones_usadas: list[str] | str | None,
    respuesta: str,
) -> int:
    """Guarda una respuesta de la IA y devuelve el id del registro.

    `origen`: 'chatbot', 'agente_inventario' o 'agente_comercial'.
    `entrada`: lo que preguntó el usuario (None para los agentes).
    `funciones_usadas`: nombres de las funciones de services/ que se consultaron
    (lista o texto; se guardan separados por coma).
    `respuesta`: el texto que se mostró al usuario. No puede estar vacío.
    La fecha y la hora se asignan automáticamente.
    """
    _validar_origen(origen)
    if not isinstance(respuesta, str) or not respuesta.strip():
        raise ValueError("La respuesta no puede estar vacía.")
    if isinstance(funciones_usadas, (list, tuple)):
        funciones_usadas = ", ".join(str(f) for f in funciones_usadas)
    funciones_usadas = (str(funciones_usadas).strip() or None) if funciones_usadas else None
    entrada = (str(entrada).strip() or None) if entrada else None

    with conexion() as c:
        with c:
            cursor = c.execute(
                "INSERT INTO ia_log (fecha, origen, entrada, funciones_usadas, respuesta)"
                " VALUES (?, ?, ?, ?, ?)",
                (datetime.now().strftime("%Y-%m-%d %H:%M:%S"), origen, entrada,
                 funciones_usadas, respuesta),
            )
        return cursor.lastrowid


def ultimo_ia_log(origen: str) -> dict | None:
    """El registro más reciente de ese origen, o None si todavía no hay ninguno."""
    _validar_origen(origen)
    with conexion() as c:
        fila = c.execute(
            f"SELECT {_COLUMNAS} FROM ia_log WHERE origen = ? ORDER BY id DESC LIMIT 1",
            (origen,),
        ).fetchone()
    return dict(fila) if fila else None


def listar_ia_log(origen: str | None = None, limite: int = 50) -> list[dict]:
    """Registros del más reciente al más antiguo (todos los orígenes, o solo el indicado)."""
    if origen is not None:
        _validar_origen(origen)
    limite = entero(limite, "El límite")
    if limite <= 0:
        raise ValueError("El límite debe ser mayor que 0.")
    with conexion() as c:
        return filas(c.execute(
            f"SELECT {_COLUMNAS} FROM ia_log WHERE (? IS NULL OR origen = ?)"
            " ORDER BY id DESC LIMIT ?",
            (origen, origen, limite),
        ))
