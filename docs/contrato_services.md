# Contrato de `services/`

Funciones que usan la interfaz (`pages/`) y la IA (`ai/`). Las funciones ya son reales (leen y escriben en la base de datos). Los nombres, los parámetros y la forma de lo que devuelven son los mismos que tenía la versión de ejemplo; solo se añadieron los campos extra que se indican abajo.

## Reglas

- Se importan así: `from services import calcular_kpis, listar_productos, ...`
- Las filas se devuelven como diccionarios; las listas, como `list[dict]`.
- Las fechas son texto `AAAA-MM-DD` (también se acepta un objeto `date`). Los montos son enteros en pesos colombianos.
- Los errores de negocio son `ValueError` con un mensaje en español, listo para mostrar al usuario (`st.error(str(e))`).
- `items` (ventas y pedidos) es una lista de `{"producto_id": int, "cantidad": int}`.
- `sucursal_id=None` significa "todas las sucursales".
- Nadie recalcula KPI por su cuenta: el dashboard, el chatbot y los agentes llaman a `calcular_kpis`.

## Datos de demostración

- Periodo con ventas: **2026-09-02 a 2026-11-30**. Úsenlo como valor inicial de los filtros de fecha.
- Sucursales: 1 = Aurora Centro, 2 = Aurora Norte, 3 = Aurora Sur (las tres están en Bogotá).
- Proveedores: 1 = Lácteos del Valle, 2 = Granos Andinos, 3 = Distribuidora Fresca, 4 = Aseo Hogar, 5 = Bebidas Cordillera.
- Valores de control después de `python db/seed.py` (si no coinciden, la base no se creó igual): 300 ventas, ventas totales de 11.488.100, ticket promedio de 38.294.

## Funciones

| Función | Parámetros | Devuelve |
| --- | --- | --- |
| `listar_productos` | `texto=None` (busca por nombre sin importar mayúsculas ni tildes) | `[{id, nombre, categoria, precio, costo, stock_minimo, proveedor_id, activo}]`, ordenados por nombre. **Incluye los inactivos** (`activo = 0`); filtren si no los quieren |
| `crear_producto` | `datos` (diccionario con nombre, categoria, precio, costo, stock_minimo, proveedor_id) | El producto creado, con su `id`. Queda activo y con stock 0 en todas las sucursales |
| `actualizar_producto` | `id`, `datos` | El producto actualizado |
| `desactivar_producto` | `id` | `{id, activo: 0}`. El historial de ventas se conserva. Para reactivarlo: `actualizar_producto(id, {"activo": 1})` |
| `listar_proveedores` | | `[{id, nombre, contacto, telefono}]` |
| `listar_clientes` | | `[{id, nombre, email}]` |
| `listar_sucursales` | | `[{id, nombre, ciudad}]` |
| `stock_por_sucursal` | `sucursal_id=None` | `[{sucursal_id, sucursal, producto_id, producto, stock, stock_minimo}]`. Solo productos activos |
| `productos_bajo_minimo` | `sucursal_id=None` | Igual que `stock_por_sucursal`, solo los de stock menor o igual al mínimo, más `faltante` |
| `registrar_venta` | `sucursal_id`, `cliente_id` (puede ser `None`), `items` | `{venta_id, total, alertas}`. Descuenta el stock. `ValueError` si el stock no alcanza (en ese caso no se guarda nada). Parámetro opcional `fecha` (por defecto, hoy). `alertas` es la lista `[{producto_id, producto, stock, stock_minimo}]` de productos que quedaron en o bajo el mínimo (puede estar vacía) |
| `crear_pedido_compra` | `proveedor_id`, `sucursal_id`, `items` | El `id` del pedido, en estado `pendiente` |
| `recibir_pedido` | `pedido_id` | `{pedido_id, estado: "recibido"}`. Suma el stock. `ValueError` si el pedido ya fue recibido |
| `listar_pedidos` | `estado=None` (`"pendiente"` o `"recibido"`) | `[{id, proveedor_id, proveedor, sucursal_id, sucursal, estado, fecha_creacion, fecha_recepcion, items}]`, del más reciente al más antiguo. `items` es `[{producto_id, producto, cantidad}]` |
| `ventas_por_producto` | `desde`, `hasta`, `sucursal_id=None` | `[{producto_id, producto, unidades, ingresos}]`, de mayor a menor ingreso |
| `ventas_por_sucursal` | `desde`, `hasta` | `[{sucursal_id, sucursal, ventas, ingresos}]`, de mayor a menor ingreso. Aparecen todas las sucursales |
| `tendencia_ventas` | `desde`, `hasta`, `sucursal_id=None` | `[{fecha, ventas, ingresos}]`, en orden de fecha. Solo aparecen los días con ventas |
| `calcular_kpis` | `desde`, `hasta`, `sucursal_id=None` | `{ventas_totales, ticket_promedio, nivel_agotamiento, margen_bruto, productos_baja_rotacion, clientes_recurrentes, pedidos_pendientes}` |
| `registrar_ia_log` | `origen` (`"chatbot"`, `"agente_inventario"` o `"agente_comercial"`), `entrada` (texto o `None`), `funciones_usadas` (lista de nombres, texto o `None`), `respuesta` | El `id` del registro. La fecha y hora se asignan solas. `ValueError` si el origen no es válido o la respuesta está vacía |
| `ultimo_ia_log` | `origen` | `{id, fecha, origen, entrada, funciones_usadas, respuesta}` del registro más reciente de ese origen, o `None` si no hay ninguno |
| `listar_ia_log` | `origen=None`, `limite=50` | Lista de registros (mismos campos), del más reciente al más antiguo |

`nivel_agotamiento` y `margen_bruto` se devuelven como porcentaje (por ejemplo, `2.2` significa 2,2 %). Las fórmulas están en `docs/kpis.md`.

## Registro de la IA (`ia_log`)

Todo lo que responden el chatbot y los agentes debe guardarse con `registrar_ia_log`, y el agente comercial lee lo último que dijo el de inventario con `ultimo_ia_log("agente_inventario")`. `funciones_usadas` se guarda como texto separado por comas (por ejemplo, `"calcular_kpis, ventas_por_producto"`).

## Para tener en cuenta al conectar

- **Fecha final del dashboard.** Las ventas nuevas se registran con la fecha de hoy. Si el filtro `hasta` queda fijo en 2026-11-30, no las verán. Usen `FECHA_INICIO_DEMO` como valor inicial de `desde` y **la fecha de hoy** (o la mayor entre hoy y `FECHA_FIN_DEMO`) como valor inicial de `hasta`.
- **Productos nuevos** empiezan con stock 0 en todas las sucursales; para darles existencias se crea y se recibe un pedido de compra.
- **Pedidos de compra:** todos los productos del pedido deben ser del proveedor elegido.
- **Errores:** cualquier dato inválido (precio menor o igual a 0, costo mayor o igual al precio, cantidad menor o igual a 0, ids inexistentes, fechas mal escritas) lanza `ValueError` con un mensaje claro.

## Estado de las funciones

Todas las funciones son reales y tienen pruebas en `tests/` (`python -m pytest`).
