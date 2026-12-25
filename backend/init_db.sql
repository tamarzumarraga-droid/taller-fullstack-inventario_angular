-- ============================================================================
-- SCRIPT DE INICIALIZACIÓN: TABLA PRODUCTOS Y CARGA DE 50 REGISTROS
-- ============================================================================

-- 1. Limpieza preventiva: si la tabla ya existe, la elimina para evitar duplicados
-- al volver a ejecutar este script.
DROP TABLE IF EXISTS productos;

-- 2. Creación de la tabla con tipos de datos y restricciones (CHECK / NOT NULL)
-- que protegen la integridad de los datos directamente desde el motor SQL.
CREATE TABLE productos (
    -- SERIAL crea un entero autoincremental y PRIMARY KEY lo hace único e indexado
    id SERIAL PRIMARY KEY,

    -- VARCHAR(120) limita la longitud; NOT NULL evita nulos;
    -- CHECK (LENGTH(TRIM(nombre)) > 0) impide guardar textos vacíos o solo espacios
    nombre VARCHAR(120) NOT NULL CHECK (LENGTH(TRIM(nombre)) > 0),

    -- Restringimos la categoría únicamente a las 5 permitidas por el taller
    categoria VARCHAR(60) NOT NULL CHECK (
        categoria IN (
            'Computadoras',
            'Periféricos',
            'Almacenamiento',
            'Redes',
            'Accesorios'
        )
    ),

    -- NUMERIC(12,2) garantiza precisión exacta para dinero (10 enteros, 2 decimales)
    -- CHECK (precio > 0) impide precios gratuitos o negativos
    precio NUMERIC(12, 2) NOT NULL CHECK (precio > 0),

    -- INTEGER para cantidades enteras; CHECK (stock >= 0) impide inventarios negativos
    stock INTEGER NOT NULL CHECK (stock >= 0)
);

-- 3. Inserción de los 50 productos (10 por cada categoría)
-- Nota: Incluimos algunos productos con stock < 5 para probar el endpoint /stock-bajo.
INSERT INTO productos (nombre, categoria, precio, stock) VALUES
-- CATEGORÍA 1: Computadoras (10 productos)
('Laptop Lenovo IdeaPad 3 15.6" Ryzen 5', 'Computadoras', 589.99, 12),
('Laptop HP Pavilion 14" Core i5 16GB RAM', 'Computadoras', 720.00, 8),
('MacBook Air M2 13" 256GB SSD', 'Computadoras', 1099.00, 4),
('Laptop ASUS VivoBook 15 Core i7', 'Computadoras', 845.50, 7),
('Laptop Dell Inspiron 3520 Full HD', 'Computadoras', 630.00, 10),
('PC de Escritorio Gamer Ryzen 7 RTX 4060', 'Computadoras', 1350.00, 3),
('Mini PC Intel NUC 12 Pro Core i5', 'Computadoras', 495.00, 9),
('All-in-One HP 24" Pantalla Táctil', 'Computadoras', 790.00, 6),
('Laptop Acer Nitro 5 Gaming 15.6"', 'Computadoras', 920.00, 5),
('Workstation Dell OptiPlex 7010 Torre', 'Computadoras', 880.00, 11),

-- CATEGORÍA 2: Periféricos (10 productos)
('Monitor LG UltraGear 24" 144Hz IPS', 'Periféricos', 189.99, 15),
('Teclado Mecánico Logitech G Pro TKL', 'Periféricos', 119.50, 20),
('Mouse Inalámbrico Logitech MX Master 3S', 'Periféricos', 99.99, 14),
('Monitor Samsung Curvo 27" Full HD', 'Periféricos', 215.00, 9),
('Audífonos Gamer HyperX Cloud II', 'Periféricos', 85.00, 18),
('Webcam Logitech C920s Pro HD 1080p', 'Periféricos', 74.90, 11),
('Micrófono Condensador Blue Yeti USB', 'Periféricos', 129.00, 6),
('Impresora Multifunción Epson EcoTank L3250', 'Periféricos', 235.00, 2),
('Teclado y Mouse Inalámbrico Dell KM3322W', 'Periféricos', 34.50, 25),
('Tableta Gráfica Wacom Intuos Small', 'Periféricos', 79.00, 7),

-- CATEGORÍA 3: Almacenamiento (10 productos)
('SSD NVMe Kingston NV2 1TB PCIe 4.0', 'Almacenamiento', 68.50, 30),
('SSD NVMe Samsung 980 PRO 1TB', 'Almacenamiento', 105.00, 16),
('Disco Duro Externo Seagate Expansion 2TB', 'Almacenamiento', 72.00, 22),
('SSD SATA Crucial MX500 500GB 2.5"', 'Almacenamiento', 48.99, 19),
('Memoria USB SanDisk Ultra Flair 128GB 3.0', 'Almacenamiento', 16.50, 45),
('Tarjeta MicroSD Kingston Canvas Select 256GB', 'Almacenamiento', 24.00, 35),
('Disco Duro Interno WD Blue 4TB 3.5"', 'Almacenamiento', 94.00, 10),
('SSD Portátil SanDisk Extreme 1TB USB-C', 'Almacenamiento', 115.00, 8),
('NAS Synology DiskStation DS223j 2 Bahías', 'Almacenamiento', 210.00, 3),
('Caja Externa UGREEN para SSD M.2 NVMe', 'Almacenamiento', 22.90, 28),

-- CATEGORÍA 4: Redes (10 productos)
('Router Wi-Fi 6 TP-Link Archer AX55 Dual Band', 'Redes', 89.99, 14),
('Switch Gigabit TP-Link TL-SG108 8 Puertos', 'Redes', 28.50, 24),
('Sistema Mesh TP-Link Deco X20 (Pack de 2)', 'Redes', 149.00, 9),
('Access Point Ubiquiti UniFi U6 Lite', 'Redes', 118.00, 6),
('Adaptador USB Wi-Fi TP-Link Archer T3U Plus', 'Redes', 23.00, 32),
('Cable de Red Patch Cord Cat6 UTP 5 Metros', 'Redes', 7.50, 50),
('Repetidor Wi-Fi Xiaomi Range Extender AC1200', 'Redes', 26.90, 19),
('Tarjeta de Red PCIe Gigabit TP-Link TG-3468', 'Redes', 15.99, 17),
('Router MikroTik hAP ac2 Dual Band', 'Redes', 79.50, 4),
('Bobina Cable UTP Cat6 Exterior 100 Metros', 'Redes', 64.00, 8),

-- CATEGORÍA 5: Accesorios (10 productos)
('Hub USB-C 7 en 1 UGREEN con HDMI 4K', 'Accesorios', 39.99, 21),
('Base Refrigerante para Laptop Cooler Master', 'Accesorios', 32.00, 15),
('Mochila Antirrobo para Laptop 15.6" Targus', 'Accesorios', 45.50, 12),
('Cable HDMI 2.1 Ultra Alta Velocidad 2m', 'Accesorios', 14.90, 40),
('Regleta Supresora de Picos APC 6 Tomas', 'Accesorios', 24.50, 27),
('Soporte Ergonómico de Aluminio para Laptop', 'Accesorios', 27.00, 18),
('Mouse Pad Gamer XL Extendido Antideslizante', 'Accesorios', 16.00, 33),
('Kit de Limpieza para Pantallas y Teclados', 'Accesorios', 11.50, 29),
('Adaptador USB-C a Ethernet Gigabit', 'Accesorios', 18.90, 22),
('UPS Interactiva Forza NT-751 750VA', 'Accesorios', 68.00, 5);