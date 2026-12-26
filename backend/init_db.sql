-- ============================================================================
-- TALLER INTEGRADOR BD1: E-COMMERCE tienda_universitaria (PostgreSQL)
-- 6 tablas normalizadas (3FN)
-- ============================================================================

DROP TABLE IF EXISTS detalle_pedido;
DROP TABLE IF EXISTS pedidos;
DROP TABLE IF EXISTS productos;
DROP TABLE IF EXISTS categorias;
DROP TABLE IF EXISTS usuarios;
DROP TABLE IF EXISTS roles;

-- 1. ROLES (1:N con usuarios)
CREATE TABLE roles (
    id_rol BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    nombre VARCHAR(40) NOT NULL UNIQUE
);

-- 2. USUARIOS (email único y contraseña siempre en hash)
CREATE TABLE usuarios (
    id_usuario BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    nombre VARCHAR(80) NOT NULL,
    apellido VARCHAR(80) NOT NULL,
    email VARCHAR(150) NOT NULL UNIQUE,
    password_hash TEXT NOT NULL,
    id_rol BIGINT NOT NULL REFERENCES roles (id_rol) ON DELETE RESTRICT
);

-- 3. CATEGORIAS (1:N con productos)
CREATE TABLE categorias (
    id_categoria BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    nombre VARCHAR(100) NOT NULL UNIQUE
);

-- 4. PRODUCTOS (incluye activo para borrado lógico)
CREATE TABLE productos (
    id_producto BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    nombre VARCHAR(120) NOT NULL,
    precio NUMERIC(12,2) NOT NULL CHECK (precio >= 0),
    stock INTEGER NOT NULL CHECK (stock >= 0),
    activo BOOLEAN NOT NULL DEFAULT TRUE,
    id_categoria BIGINT NOT NULL REFERENCES categorias (id_categoria) ON DELETE RESTRICT
);

-- 5. PEDIDOS (cabecera del pedido)
CREATE TABLE pedidos (
    id_pedido BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    id_usuario BIGINT NOT NULL REFERENCES usuarios (id_usuario) ON DELETE RESTRICT,
    fecha TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    estado VARCHAR(30) NOT NULL DEFAULT 'pendiente'
        CHECK (estado IN ('pendiente', 'pagado', 'enviado', 'entregado', 'cancelado'))
);

-- 6. DETALLE_PEDIDO (relación N:M entre pedidos y productos)
CREATE TABLE detalle_pedido (
    id_detalle BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    id_pedido BIGINT NOT NULL REFERENCES pedidos (id_pedido) ON DELETE CASCADE,
    id_producto BIGINT NOT NULL REFERENCES productos (id_producto) ON DELETE RESTRICT,
    cantidad INTEGER NOT NULL CHECK (cantidad > 0),
    precio_unitario NUMERIC(12,2) NOT NULL CHECK (precio_unitario >= 0)
);

-- Índices
CREATE INDEX idx_usuarios_rol ON usuarios (id_rol);
CREATE INDEX idx_productos_categoria ON productos (id_categoria);
CREATE INDEX idx_productos_nombre ON productos (nombre);
CREATE INDEX idx_pedidos_usuario ON pedidos (id_usuario);
CREATE INDEX idx_detalle_pedido_pedido ON detalle_pedido (id_pedido);
CREATE INDEX idx_detalle_pedido_producto ON detalle_pedido (id_producto);

-- DATOS DE PRUEBA (2 roles, 6 usuarios, 5 categorías, 12 productos, 8 pedidos)
INSERT INTO roles (nombre) VALUES
    ('administrador'),
    ('cliente');

INSERT INTO usuarios (nombre, apellido, email, password_hash, id_rol) VALUES
    ('Admin', 'Principal', 'admin@tienda.edu.ec', 'pbkdf2$demo$8d969eef6ecad3c29a3a629280e686cf0c3f5d5a86aff3ca12020c923adc6c92', 1),
    ('Ana', 'Morales', 'ana.morales@uce.edu.ec', 'pbkdf2$demo$8d969eef6ecad3c29a3a629280e686cf0c3f5d5a86aff3ca12020c923adc6c92', 2),
    ('Carlos', 'Pérez', 'carlos.perez@uce.edu.ec', 'pbkdf2$demo$8d969eef6ecad3c29a3a629280e686cf0c3f5d5a86aff3ca12020c923adc6c92', 2),
    ('Sofía', 'Lozano', 'sofia.lozano@uce.edu.ec', 'pbkdf2$demo$8d969eef6ecad3c29a3a629280e686cf0c3f5d5a86aff3ca12020c923adc6c92', 2),
    ('Diego', 'Vargas', 'diego.vargas@uce.edu.ec', 'pbkdf2$demo$8d969eef6ecad3c29a3a629280e686cf0c3f5d5a86aff3ca12020c923adc6c92', 2),
    ('Valeria', 'Cruz', 'valeria.cruz@uce.edu.ec', 'pbkdf2$demo$8d969eef6ecad3c29a3a629280e686cf0c3f5d5a86aff3ca12020c923adc6c92', 2);

INSERT INTO categorias (nombre) VALUES
    ('Computadoras'),
    ('Periféricos'),
    ('Almacenamiento'),
    ('Redes'),
    ('Accesorios');

INSERT INTO productos (nombre, precio, stock, activo, id_categoria) VALUES
    ('Laptop ThinkPad 14', 899.99, 8, TRUE, 1),
    ('Laptop IdeaPad Slim', 649.50, 4, TRUE, 1),
    ('Mini PC Ryzen 5', 420.00, 10, TRUE, 1),
    ('Mouse Inalámbrico Ergonomico', 25.00, 25, TRUE, 2),
    ('Teclado Mecánico RGB', 65.00, 3, TRUE, 2),
    ('Monitor 24 Full HD', 180.00, 7, TRUE, 2),
    ('SSD NVMe 1TB', 85.00, 15, TRUE, 3),
    ('Disco Duro Externo 2TB', 72.00, 2, TRUE, 3),
    ('Router Wi-Fi 6 Dual Band', 95.00, 12, TRUE, 4),
    ('Switch Gigabit 8 Puertos', 48.00, 14, TRUE, 4),
    ('Hub USB-C 7 en 1', 35.00, 18, TRUE, 5),
    ('Mochila Antirrobo 15.6', 42.50, 4, TRUE, 5);

INSERT INTO pedidos (id_usuario, estado) VALUES
    (2, 'entregado'),
    (2, 'pagado'),
    (3, 'enviado'),
    (3, 'pendiente'),
    (4, 'entregado'),
    (5, 'pagado'),
    (6, 'pendiente'),
    (4, 'cancelado');

INSERT INTO detalle_pedido (id_pedido, id_producto, cantidad, precio_unitario) VALUES
    (1, 1, 1, 899.99),
    (1, 4, 2, 25.00),
    (2, 7, 1, 85.00),
    (2, 11, 1, 35.00),
    (3, 6, 2, 180.00),
    (4, 5, 1, 65.00),
    (5, 2, 1, 649.50),
    (5, 12, 1, 42.50),
    (6, 9, 1, 95.00),
    (6, 4, 1, 25.00),
    (7, 8, 1, 72.00),
    (8, 10, 1, 48.00);