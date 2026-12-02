from services import registrar_ia_log, ultimo_ia_log, listar_ia_log


def registrar_log(origen: str, entrada: str, funciones_usadas: list[str], respuesta: str) -> None:
    """Guarda una interacción de IA en ia_log mediante services/."""
    registrar_ia_log(origen, entrada, funciones_usadas, respuesta)


def ultima_recomendacion_inventario() -> dict | None:
    """Devuelve el último registro del agente de inventario o None si aún no ha corrido."""
    return ultimo_ia_log("agente_inventario")


def listar_logs(origen: str | None = None, limite: int = 50) -> list[dict]:
    """Devuelve el historial reciente de ia_log para la tabla de trazabilidad."""
    return listar_ia_log(origen=origen, limite=limite)