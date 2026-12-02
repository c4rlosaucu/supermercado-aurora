"""Crea la base de datos desde cero con datos de demostración ficticios.

Uso (desde la raíz del proyecto):  python db/seed.py

La semilla y el periodo de ventas son fijos: los tres integrantes obtienen los mismos números.
Los datos incluyen casos pensados para que los KPI y los agentes tengan algo que mostrar:
productos bajo el stock mínimo, productos agotados, productos de baja rotación, productos
sin ventas en los últimos 30 días, clientes recurrentes y pedidos pendientes.
"""
import random
import sys
from datetime import date, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from db.connection import (  # noqa: E402
    FECHA_FIN_DEMO,
    FECHA_INICIO_DEMO,
    get_connection,
    ruta_base_datos,
)

SEMILLA = 42
N_VENTAS = 300
N_CLIENTES = 40
CORTE_SIN_VENTAS = date(2026, 11, 1)  # los productos de SIN_VENTAS_RECIENTES no se venden desde esta fecha

SCHEMA = Path(__file__).with_name("schema.sql")

SUCURSALES = [
    ("Aurora Centro", "Bogotá"),
    ("Aurora Norte", "Bogotá"),
    ("Aurora Sur", "Bogotá"),
]
PESO_SUCURSAL = [0.45, 0.33, 0.22]  # Aurora Sur es la de menores ventas

PROVEEDORES = [
    ("Lácteos del Valle", "Marta Ríos", "3001110001"),
    ("Granos Andinos", "Jorge Peña", "3001110002"),
    ("Distribuidora Fresca", "Lucía Mora", "3001110003"),
    ("Aseo Hogar", "Andrés Cruz", "3001110004"),
    ("Bebidas Cordillera", "Paula Soto", "3001110005"),
]

# (nombre, categoría, precio, costo, stock mínimo, número de proveedor, peso de venta)
PRODUCTOS = [
    ("Leche entera 1 L", "Lácteos", 4200, 3100, 30, 1, 5),
    ("Yogurt natural 1 L", "Lácteos", 6800, 5000, 15, 1, 2),
    ("Queso campesino 500 g", "Lácteos", 11500, 8600, 12, 1, 2),
    ("Mantequilla 250 g", "Lácteos", 7900, 5900, 10, 1, 1.5),
    ("Kumis 1 L", "Lácteos", 5600, 4100, 10, 1, 0.03),
    ("Arroz 1 kg", "Granos", 4800, 3500, 25, 2, 5),
    ("Fríjol 500 g", "Granos", 5900, 4300, 15, 2, 2),
    ("Lenteja 500 g", "Granos", 4100, 3000, 15, 2, 2),
    ("Pasta espagueti 500 g", "Granos", 3600, 2500, 15, 2, 2),
    ("Harina de trigo 1 kg", "Granos", 4300, 3200, 12, 2, 1.5),
    ("Azúcar 1 kg", "Granos", 4900, 3700, 20, 2, 4),
    ("Sal 500 g", "Granos", 1800, 1200, 12, 2, 1.5),
    ("Banano 1 kg", "Frescos", 3800, 2500, 25, 3, 4),
    ("Tomate 1 kg", "Frescos", 5200, 3600, 20, 3, 3),
    ("Cebolla cabezona 1 kg", "Frescos", 4400, 3000, 20, 3, 3),
    ("Papa pastusa 1 kg", "Frescos", 3500, 2300, 25, 3, 3.5),
    ("Pollo entero 1 kg", "Frescos", 12900, 10200, 15, 3, 3),
    ("Huevos x30", "Frescos", 19800, 15800, 12, 3, 4),
    ("Manzana roja 1 kg", "Frescos", 8900, 6500, 12, 3, 1.5),
    ("Zanahoria 1 kg", "Frescos", 2900, 1900, 15, 3, 2),
    ("Detergente en polvo 1 kg", "Aseo", 12500, 9000, 10, 4, 2),
    ("Jabón de loza 500 g", "Aseo", 6200, 4300, 10, 4, 1.5),
    ("Papel higiénico x12", "Aseo", 18900, 14000, 8, 4, 3),
    ("Cloro 1 L", "Aseo", 4500, 3000, 10, 4, 1.5),
    ("Suavizante 1 L", "Aseo", 9800, 7000, 8, 4, 0.03),
    ("Agua sin gas 600 ml", "Bebidas", 2200, 1400, 30, 5, 3),
    ("Gaseosa cola 1.5 L", "Bebidas", 5900, 4200, 15, 5, 3),
    ("Jugo de naranja 1 L", "Bebidas", 6400, 4600, 12, 5, 1.5),
    ("Café molido 500 g", "Bebidas", 15800, 12000, 10, 5, 2.5),
    ("Té frío 500 ml", "Bebidas", 3100, 2100, 12, 5, 1.0),
]

BAJA_ROTACION = {"Kumis 1 L", "Suavizante 1 L"}  # casi no se venden y tienen exceso de inventario
SIN_VENTAS_RECIENTES = {"Mantequilla 250 g", "Cloro 1 L", "Té frío 500 ml"}

# Casos de inventario controlados: (sucursal, producto) -> stock.
# Los de stock 0 son agotados; los demás quedan por debajo del stock mínimo.
STOCK_CONTROLADO = {
    ("Aurora Norte", "Leche entera 1 L"): 0,
    ("Aurora Sur", "Huevos x30"): 0,
    ("Aurora Centro", "Arroz 1 kg"): 8,
    ("Aurora Centro", "Pollo entero 1 kg"): 6,
    ("Aurora Norte", "Azúcar 1 kg"): 10,
    ("Aurora Sur", "Banano 1 kg"): 9,
    ("Aurora Norte", "Papel higiénico x12"): 4,
    ("Aurora Sur", "Detergente en polvo 1 kg"): 5,
}

NOMBRES = [
    "Camila", "Santiago", "Valentina", "Mateo", "Sofía", "Daniel", "Isabella", "Samuel",
    "Mariana", "Sebastián", "Laura", "Andrés", "Natalia", "Felipe", "Juliana", "Nicolás",
    "Daniela", "Julián", "Paula", "Esteban",
]
APELLIDOS = [
    "Gómez", "Rodríguez", "Martínez", "López", "Hernández", "Torres", "Ramírez", "Castro",
    "Vargas", "Rojas", "Moreno", "Ortiz", "Díaz", "Pardo", "Suárez", "Mejía",
    "Cárdenas", "Quintero", "Salazar", "Navarro",
]

# (número de proveedor, número de sucursal, estado, creación, recepción, [(producto, cantidad)])
PEDIDOS = [
    (2, 1, "recibido", "2026-09-10", "2026-09-13", [("Arroz 1 kg", 80), ("Azúcar 1 kg", 60)]),
    (1, 2, "recibido", "2026-09-24", "2026-09-26", [("Leche entera 1 L", 100), ("Yogurt natural 1 L", 40)]),
    (3, 1, "recibido", "2026-10-08", "2026-10-09", [("Banano 1 kg", 80), ("Tomate 1 kg", 50)]),
    (4, 3, "recibido", "2026-10-20", "2026-10-24", [("Papel higiénico x12", 30)]),
    (5, 2, "recibido", "2026-11-05", "2026-11-08", [("Agua sin gas 600 ml", 120), ("Gaseosa cola 1.5 L", 60)]),
    (1, 2, "pendiente", "2026-11-27", None, [("Leche entera 1 L", 120)]),
    (3, 3, "pendiente", "2026-11-28", None, [("Huevos x30", 40), ("Banano 1 kg", 60)]),
    (2, 1, "pendiente", "2026-11-29", None, [("Arroz 1 kg", 100)]),
]


def _clientes(rng):
    filas = []
    inicio = date.fromisoformat(FECHA_INICIO_DEMO)
    for i in range(N_CLIENTES):
        nombre = f"{NOMBRES[i % 20]} {APELLIDOS[(i * 7 + i // 20) % 20]}"
        registro = inicio - timedelta(days=rng.randint(10, 300))
        filas.append((nombre, f"cliente{i + 1:02d}@ejemplo.com", registro.isoformat()))
    return filas


def _inventario(rng):
    filas = []
    for sucursal_id, (sucursal, _) in enumerate(SUCURSALES, start=1):
        for producto_id, (nombre, _, _, _, minimo, _, _) in enumerate(PRODUCTOS, start=1):
            if (sucursal, nombre) in STOCK_CONTROLADO:
                stock = STOCK_CONTROLADO[(sucursal, nombre)]
            elif nombre in BAJA_ROTACION:
                stock = minimo * rng.randint(6, 9)
            else:
                stock = rng.randint(int(minimo * 1.6), minimo * 5)
            filas.append((sucursal_id, producto_id, stock))
    return filas


def _ventas(rng):
    inicio = date.fromisoformat(FECHA_INICIO_DEMO)
    fin = date.fromisoformat(FECHA_FIN_DEMO)
    dias = [inicio + timedelta(days=i) for i in range((fin - inicio).days + 1)]
    peso_dia = [1.4 if d.weekday() >= 5 else 1.0 for d in dias]  # más ventas en fin de semana

    ids = list(range(1, len(PRODUCTOS) + 1))
    pesos = [p[6] for p in PRODUCTOS]
    pesos_recientes = [
        0 if PRODUCTOS[i - 1][0] in SIN_VENTAS_RECIENTES else pesos[i - 1] for i in ids
    ]
    clientes = list(range(1, N_CLIENTES + 1))
    pesos_cliente = [1 / ((r + 1) ** 0.8) for r in range(N_CLIENTES)]  # unos compran mucho, otros poco

    ventas = []
    for _ in range(N_VENTAS):
        dia = rng.choices(dias, peso_dia)[0]
        sucursal_id = rng.choices([1, 2, 3], PESO_SUCURSAL)[0]
        cliente_id = rng.choices(clientes, pesos_cliente)[0] if rng.random() < 0.7 else None
        cuantos = rng.choice([1, 2, 2, 3, 3, 4, 5, 6])
        pesos_dia = pesos_recientes if dia >= CORTE_SIN_VENTAS else pesos
        elegidos = sorted(set(rng.choices(ids, pesos_dia, k=cuantos)))
        lineas = [(pid, rng.choice([1, 1, 1, 2, 2, 3])) for pid in elegidos]
        ventas.append((dia.isoformat(), sucursal_id, cliente_id, lineas))
    ventas.sort(key=lambda v: v[0])
    return ventas


def main() -> None:
    ruta = ruta_base_datos()
    if ruta.exists():
        ruta.unlink()
    rng = random.Random(SEMILLA)

    conexion = get_connection()
    try:
        conexion.executescript(SCHEMA.read_text(encoding="utf-8"))
        conexion.execute("PRAGMA foreign_keys = ON")

        conexion.executemany("INSERT INTO sucursal (nombre, ciudad) VALUES (?, ?)", SUCURSALES)
        conexion.executemany(
            "INSERT INTO proveedor (nombre, contacto, telefono) VALUES (?, ?, ?)", PROVEEDORES
        )
        conexion.executemany(
            "INSERT INTO producto (nombre, categoria, precio, costo, stock_minimo, proveedor_id)"
            " VALUES (?, ?, ?, ?, ?, ?)",
            [(n, c, pr, co, mi, pv) for n, c, pr, co, mi, pv, _ in PRODUCTOS],
        )
        conexion.executemany(
            "INSERT INTO cliente (nombre, email, fecha_registro) VALUES (?, ?, ?)", _clientes(rng)
        )
        conexion.executemany(
            "INSERT INTO inventario (sucursal_id, producto_id, stock) VALUES (?, ?, ?)",
            _inventario(rng),
        )

        precios = {i: (p[2], p[3]) for i, p in enumerate(PRODUCTOS, start=1)}
        for fecha, sucursal_id, cliente_id, lineas in _ventas(rng):
            total = sum(cant * precios[pid][0] for pid, cant in lineas)
            cursor = conexion.execute(
                "INSERT INTO venta (fecha, sucursal_id, cliente_id, total) VALUES (?, ?, ?, ?)",
                (fecha, sucursal_id, cliente_id, total),
            )
            conexion.executemany(
                "INSERT INTO venta_detalle (venta_id, producto_id, cantidad, precio_unitario,"
                " costo_unitario) VALUES (?, ?, ?, ?, ?)",
                [(cursor.lastrowid, pid, cant, precios[pid][0], precios[pid][1]) for pid, cant in lineas],
            )

        id_producto = {p[0]: i for i, p in enumerate(PRODUCTOS, start=1)}
        for proveedor_id, sucursal_id, estado, creado, recibido, lineas in PEDIDOS:
            cursor = conexion.execute(
                "INSERT INTO pedido_compra (proveedor_id, sucursal_id, estado, fecha_creacion,"
                " fecha_recepcion) VALUES (?, ?, ?, ?, ?)",
                (proveedor_id, sucursal_id, estado, creado, recibido),
            )
            conexion.executemany(
                "INSERT INTO pedido_detalle (pedido_id, producto_id, cantidad) VALUES (?, ?, ?)",
                [(cursor.lastrowid, id_producto[nombre], cant) for nombre, cant in lineas],
            )

        conexion.commit()

        print(f"Base de datos creada en: {ruta}")
        for tabla in ("sucursal", "proveedor", "producto", "cliente", "inventario",
                      "venta", "venta_detalle", "pedido_compra", "pedido_detalle"):
            total = conexion.execute(f"SELECT COUNT(*) FROM {tabla}").fetchone()[0]
            print(f"  {tabla}: {total} filas")
        print(f"Periodo de ventas de demostración: {FECHA_INICIO_DEMO} a {FECHA_FIN_DEMO}")
    finally:
        conexion.close()


if __name__ == "__main__":
    main()
