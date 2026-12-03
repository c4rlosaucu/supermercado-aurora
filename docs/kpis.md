# Definición de los KPI

Cada KPI se calcula con una función de `services/kpis.py` a partir de los datos almacenados. El periodo y la sucursal son los filtros del dashboard.

| KPI | Definición | Fórmula | Periodo de análisis | Fuente de datos |
| --- | --- | --- | --- | --- |
| Ventas totales | Valor total vendido en el periodo | Suma de `venta.total` | Filtro de fechas | `venta` |
| Ticket promedio | Valor promedio de cada venta | Ventas totales / número de ventas, redondeado al peso | Filtro de fechas | `venta` |
| Nivel de agotamiento | Porcentaje de productos sin existencias | Pares producto-sucursal con stock 0 / pares producto-sucursal activos × 100 | Estado actual del inventario (no depende del filtro de fechas) | `inventario`, `producto` |
| Margen bruto | Rentabilidad de lo vendido | (Ventas − costo de lo vendido) / ventas × 100 | Filtro de fechas | `venta_detalle`, `producto` |
| Productos de baja rotación | Productos activos que no alcanzan el umbral de ventas | Productos activos con unidades vendidas menores al umbral. Umbral: 5 unidades por cada 30 días del periodo (en el periodo de demostración de 90 días, 15 unidades). Constante `UMBRAL_UNIDADES_POR_30_DIAS` en `services/kpis.py` | Filtro de fechas | `venta_detalle`, `producto` |
| Clientes recurrentes | Clientes con más de una compra | Clientes registrados con más de una compra en el periodo (las ventas sin cliente no cuentan) | Filtro de fechas | `venta` |
| Pedidos de compra pendientes | Pedidos a proveedores aún sin recibir | Pedidos en estado `pendiente` | Estado actual (no depende del filtro de fechas) | `pedido_compra` |
