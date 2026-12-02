"""Servicios de productos: consulta, creación, actualización y desactivación."""
import sqlite3

from services._comun import conexion, entero, filas, normalizar

_COLUMNAS = "id, nombre, categoria, precio, costo, stock_minimo, proveedor_id, activo"
_CAMPOS_EDITABLES = ("nombre", "categoria", "precio", "costo", "stock_minimo", "proveedor_id", "activo")


def _leer(c, producto_id: int) -> dict:
    fila = c.execute(f"SELECT {_COLUMNAS} FROM producto WHERE id = ?", (producto_id,)).fetchone()
    if fila is None:
        raise ValueError(f"No existe un producto con id {producto_id}.")
    return dict(fila)


def _preparar(datos, existente: dict | None = None) -> dict:
    """Valida y normaliza los datos de un producto. `existente` aporta los campos no enviados."""
    if not isinstance(datos, dict):
        raise ValueError("Los datos del producto deben enviarse como un diccionario.")
    d = {**(existente or {}), **{k: v for k, v in datos.items() if k in _CAMPOS_EDITABLES}}

    nombre = str(d.get("nombre") or "").strip()
    categoria = str(d.get("categoria") or "").strip()
    if not nombre:
        raise ValueError("El nombre del producto no puede estar vacío.")
    if not categoria:
        raise ValueError("La categoría no puede estar vacía.")

    precio = entero(d.get("precio"), "El precio")
    costo = entero(d.get("costo"), "El costo")
    stock_minimo = entero(d.get("stock_minimo", 0), "El stock mínimo")
    proveedor_id = entero(d.get("proveedor_id"), "El proveedor")
    activo = entero(d.get("activo", 1), "El estado activo")

    if precio <= 0:
        raise ValueError("El precio debe ser mayor que 0.")
    if costo < 0:
        raise ValueError("El costo no puede ser negativo.")
    if costo >= precio:
        raise ValueError("El costo debe ser menor que el precio.")
    if stock_minimo < 0:
        raise ValueError("El stock mínimo no puede ser negativo.")
    if activo not in (0, 1):
        raise ValueError("El estado activo debe ser 0 o 1.")

    return {"nombre": nombre, "categoria": categoria, "precio": precio, "costo": costo,
            "stock_minimo": stock_minimo, "proveedor_id": proveedor_id, "activo": activo}


def _verificar_proveedor(c, proveedor_id: int) -> None:
    if c.execute("SELECT 1 FROM proveedor WHERE id = ?", (proveedor_id,)).fetchone() is None:
        raise ValueError("El proveedor indicado no existe.")


def listar_productos(texto: str | None = None) -> list[dict]:
    """Lista los productos ordenados por nombre, incluidos los inactivos (campo `activo`).

    Si se da `texto`, filtra por nombre sin distinguir mayúsculas ni tildes.
    """
    with conexion() as c:
        productos = filas(c.execute(f"SELECT {_COLUMNAS} FROM producto ORDER BY nombre"))
    if texto and str(texto).strip():
        buscado = normalizar(str(texto).strip())
        productos = [p for p in productos if buscado in normalizar(p["nombre"])]
    return productos


def crear_producto(datos: dict) -> dict:
    """Crea un producto activo, con stock 0 en todas las sucursales, y lo devuelve con su id.

    Campos: nombre, categoria, precio, costo, proveedor_id y (opcional) stock_minimo.
    Lanza ValueError con un mensaje claro si algún dato no es válido.
    """
    p = _preparar(datos)
    with conexion() as c:
        _verificar_proveedor(c, p["proveedor_id"])
        try:
            with c:
                cursor = c.execute(
                    "INSERT INTO producto (nombre, categoria, precio, costo, stock_minimo,"
                    " proveedor_id, activo) VALUES (?, ?, ?, ?, ?, ?, ?)",
                    (p["nombre"], p["categoria"], p["precio"], p["costo"], p["stock_minimo"],
                     p["proveedor_id"], p["activo"]),
                )
                producto_id = cursor.lastrowid
                c.execute(
                    "INSERT INTO inventario (sucursal_id, producto_id, stock)"
                    " SELECT id, ?, 0 FROM sucursal",
                    (producto_id,),
                )
        except sqlite3.IntegrityError as error:
            if "UNIQUE" in str(error):
                raise ValueError("Ya existe un producto con ese nombre.") from None
            raise
        return _leer(c, producto_id)


def actualizar_producto(id: int, datos: dict) -> dict:
    """Actualiza los campos enviados de un producto y lo devuelve.

    También permite reactivar un producto enviando {"activo": 1}.
    """
    producto_id = entero(id, "El id del producto")
    with conexion() as c:
        existente = _leer(c, producto_id)
        p = _preparar(datos, existente)
        _verificar_proveedor(c, p["proveedor_id"])
        try:
            with c:
                c.execute(
                    "UPDATE producto SET nombre = ?, categoria = ?, precio = ?, costo = ?,"
                    " stock_minimo = ?, proveedor_id = ?, activo = ? WHERE id = ?",
                    (p["nombre"], p["categoria"], p["precio"], p["costo"], p["stock_minimo"],
                     p["proveedor_id"], p["activo"], producto_id),
                )
        except sqlite3.IntegrityError as error:
            if "UNIQUE" in str(error):
                raise ValueError("Ya existe un producto con ese nombre.") from None
            raise
        return _leer(c, producto_id)


def desactivar_producto(id: int) -> dict:
    """'Elimina' un producto desactivándolo, para conservar el historial de ventas."""
    producto_id = entero(id, "El id del producto")
    with conexion() as c:
        _leer(c, producto_id)
        with c:
            c.execute("UPDATE producto SET activo = 0 WHERE id = ?", (producto_id,))
    return {"id": producto_id, "activo": 0}
