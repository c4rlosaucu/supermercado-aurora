# Contrato de `services/`

Funciones que usan la interfaz (`pages/`) y la IA (`ai/`). Los nombres, los parámetros y la forma de lo que devuelven no cambian entre la versión de ejemplo (stub) y la versión real.

## Reglas

- Se importan así: `from services import calcular_kpis, listar_productos, ...`
- Las filas se devuelven como diccionarios; las listas, como `list[dict]`.
- Las fechas son texto `AAAA-MM-DD`. Los montos son enteros en pesos colombianos.
- Los errores de negocio son `ValueError` con un mensaje en español, listo para mostrar al usuario (`st.error(str(e))`).
- `items` (ventas y pedidos) es una lista de `{"producto_id": int, "cantidad": int}`.
- `sucursal_id=None` significa "todas las sucursales".
- Nadie recalcula KPI por su cuenta: el dashboard, el chatbot y los agentes llaman a `calcular_kpis`.

## Datos de demostración

- Periodo con ventas: **2026-09-02 a 2026-11-30**. Úsenlo como valor inicial de los filtros de fecha.
- Sucursales: 1 = Aurora Centro, 2 = Aurora Norte, 3 = Aurora Sur (las tres están en Bogotá).
- Proveedores: 1 = Lácteos del Valle, 2 = Granos Andinos, 3 = Distribuidora Fresca, 4 = Aseo Hogar, 5 = Bebidas Cordillera.
- Valores de control después de `python db/seed.py` (si no coinciden, la base no se creó igual): 300 ventas, ventas totales de 11.488.100, ticket promedio de 38.293.

## Funciones

| Función | Parámetros | Devuelve |
| --- | --- | --- |
| `listar_productos` | `texto=None` | `[{id, nombre, categoria, precio, costo, stock_minimo, proveedor_id, activo}]` |
| `crear_producto` | `datos` (diccionario con nombre, categoria, precio, costo, stock_minimo, proveedor_id) | El producto creado, con su `id` |
| `actualizar_producto` | `id`, `datos` | El producto actualizado |
| `desactivar_producto` | `id` | `{id, activo: 0}` |
| `listar_proveedores` | | `[{id, nombre, contacto, telefono}]` |
| `listar_clientes` | | `[{id, nombre, email}]` |
| `listar_sucursales` | | `[{id, nombre, ciudad}]` |
| `stock_por_sucursal` | `sucursal_id=None` | `[{sucursal_id, sucursal, producto_id, producto, stock, stock_minimo}]` |
| `productos_bajo_minimo` | `sucursal_id=None` | Igual que `stock_por_sucursal`, solo los de stock menor o igual al mínimo, más `faltante` |
| `registrar_venta` | `sucursal_id`, `cliente_id` (puede ser `None`), `items` | `{venta_id, total}`. Descuenta el stock. `ValueError` si el stock no alcanza |
| `crear_pedido_compra` | `proveedor_id`, `sucursal_id`, `items` | El `id` del pedido, en estado `pendiente` |
| `recibir_pedido` | `pedido_id` | `{pedido_id, estado: "recibido"}`. Suma el stock |
| `listar_pedidos` | `estado=None` (`"pendiente"` o `"recibido"`) | `[{id, proveedor_id, proveedor, sucursal_id, sucursal, estado, fecha_creacion, fecha_recepcion}]` |
| `ventas_por_producto` | `desde`, `hasta`, `sucursal_id=None` | `[{producto_id, producto, unidades, ingresos}]`, de mayor a menor ingreso |
| `ventas_por_sucursal` | `desde`, `hasta` | `[{sucursal_id, sucursal, ventas, ingresos}]` |
| `tendencia_ventas` | `desde`, `hasta`, `sucursal_id=None` | `[{fecha, ventas, ingresos}]`, en orden de fecha |
| `calcular_kpis` | `desde`, `hasta`, `sucursal_id=None` | `{ventas_totales, ticket_promedio, nivel_agotamiento, margen_bruto, productos_baja_rotacion, clientes_recurrentes, pedidos_pendientes}` |

`nivel_agotamiento` y `margen_bruto` se devuelven como porcentaje (por ejemplo, `2.2` significa 2,2 %). Las fórmulas están en `docs/kpis.md`.

## Estado de las funciones

Hasta que A publique las versiones reales, todas son de ejemplo y devuelven datos fijos. A avisa en el grupo cuando cada módulo (`productos`, `inventario`, `ventas`, `compras`, `kpis`) pase a ser real.
