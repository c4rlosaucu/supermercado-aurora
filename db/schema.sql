-- Esquema de la base de datos de SuperMercado Aurora (SQLite).
-- Las fechas se guardan como texto AAAA-MM-DD; los montos, como enteros en pesos colombianos.

PRAGMA foreign_keys = ON;

CREATE TABLE sucursal (
    id     INTEGER PRIMARY KEY,
    nombre TEXT NOT NULL UNIQUE,
    ciudad TEXT NOT NULL
);

CREATE TABLE proveedor (
    id       INTEGER PRIMARY KEY,
    nombre   TEXT NOT NULL UNIQUE,
    contacto TEXT NOT NULL,
    telefono TEXT
);

CREATE TABLE producto (
    id           INTEGER PRIMARY KEY,
    nombre       TEXT NOT NULL UNIQUE CHECK (length(trim(nombre)) > 0),
    categoria    TEXT NOT NULL,
    precio       INTEGER NOT NULL CHECK (precio > 0),
    costo        INTEGER NOT NULL CHECK (costo >= 0),
    stock_minimo INTEGER NOT NULL DEFAULT 0 CHECK (stock_minimo >= 0),
    proveedor_id INTEGER NOT NULL REFERENCES proveedor(id),
    activo       INTEGER NOT NULL DEFAULT 1 CHECK (activo IN (0, 1)),
    CHECK (costo < precio)
);

CREATE TABLE cliente (
    id             INTEGER PRIMARY KEY,
    nombre         TEXT NOT NULL CHECK (length(trim(nombre)) > 0),
    email          TEXT UNIQUE,
    fecha_registro TEXT NOT NULL
);

-- Existencias de cada producto en cada sucursal.
CREATE TABLE inventario (
    sucursal_id INTEGER NOT NULL REFERENCES sucursal(id),
    producto_id INTEGER NOT NULL REFERENCES producto(id),
    stock       INTEGER NOT NULL DEFAULT 0 CHECK (stock >= 0),
    PRIMARY KEY (sucursal_id, producto_id)
);

-- cliente_id es opcional: hay ventas a clientes no registrados.
CREATE TABLE venta (
    id          INTEGER PRIMARY KEY,
    fecha       TEXT NOT NULL,
    sucursal_id INTEGER NOT NULL REFERENCES sucursal(id),
    cliente_id  INTEGER REFERENCES cliente(id),
    total       INTEGER NOT NULL CHECK (total >= 0)
);

-- Se guardan el precio y el costo del momento de la venta para calcular el margen bruto.
CREATE TABLE venta_detalle (
    id              INTEGER PRIMARY KEY,
    venta_id        INTEGER NOT NULL REFERENCES venta(id) ON DELETE CASCADE,
    producto_id     INTEGER NOT NULL REFERENCES producto(id),
    cantidad        INTEGER NOT NULL CHECK (cantidad > 0),
    precio_unitario INTEGER NOT NULL CHECK (precio_unitario > 0),
    costo_unitario  INTEGER NOT NULL CHECK (costo_unitario >= 0)
);

CREATE TABLE pedido_compra (
    id              INTEGER PRIMARY KEY,
    proveedor_id    INTEGER NOT NULL REFERENCES proveedor(id),
    sucursal_id     INTEGER NOT NULL REFERENCES sucursal(id),
    estado          TEXT NOT NULL DEFAULT 'pendiente' CHECK (estado IN ('pendiente', 'recibido')),
    fecha_creacion  TEXT NOT NULL,
    fecha_recepcion TEXT
);

CREATE TABLE pedido_detalle (
    id          INTEGER PRIMARY KEY,
    pedido_id   INTEGER NOT NULL REFERENCES pedido_compra(id) ON DELETE CASCADE,
    producto_id INTEGER NOT NULL REFERENCES producto(id),
    cantidad    INTEGER NOT NULL CHECK (cantidad > 0)
);

-- Registro de lo que responden el chatbot y los agentes (trazabilidad).
-- La fecha tiene formato AAAA-MM-DD HH:MM:SS.
CREATE TABLE ia_log (
    id               INTEGER PRIMARY KEY,
    fecha            TEXT NOT NULL,
    origen           TEXT NOT NULL CHECK (origen IN ('chatbot', 'agente_inventario', 'agente_comercial')),
    entrada          TEXT,
    funciones_usadas TEXT,
    respuesta        TEXT NOT NULL
);

CREATE INDEX idx_venta_fecha ON venta(fecha);
CREATE INDEX idx_venta_sucursal ON venta(sucursal_id);
CREATE INDEX idx_venta_cliente ON venta(cliente_id);
CREATE INDEX idx_venta_detalle_venta ON venta_detalle(venta_id);
CREATE INDEX idx_venta_detalle_producto ON venta_detalle(producto_id);
CREATE INDEX idx_pedido_estado ON pedido_compra(estado);
CREATE INDEX idx_ia_log_origen ON ia_log(origen, id);
