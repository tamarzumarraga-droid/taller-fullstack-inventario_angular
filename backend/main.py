import os
from decimal import Decimal
from typing import Literal

import psycopg
from psycopg.rows import dict_row
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse
from pydantic import BaseModel, Field, field_validator

# 1. Cargar las variables de entorno desde el archivo .env
# Esto evita escribir contraseñas directamente en el código fuente.
load_dotenv()

DB_HOST = os.getenv("DB_HOST", "localhost")
DB_PORT = os.getenv("DB_PORT", "5432")
DB_NAME = os.getenv("DB_NAME", "tienda_tecnologica")
DB_USER = os.getenv("DB_USER", "postgres")
DB_PASSWORD = os.getenv("DB_PASSWORD", "postgres")


# 2. Función auxiliar para conectarnos a PostgreSQL
# row_factory=dict_row hace que PostgreSQL devuelva cada fila como un diccionario
# (por ejemplo: {"id": 1, "nombre": "Laptop..."}) en lugar de una tupla sin nombres.
def get_connection():
    return psycopg.connect(
        host=DB_HOST,
        port=DB_PORT,
        dbname=DB_NAME,
        user=DB_USER,
        password=DB_PASSWORD,
        row_factory=dict_row,
    )


# 3. Inicializar la aplicación FastAPI
# Desactivamos el docs por defecto (docs_url=None) para crear nuestra versión pastel en /docs.
app = FastAPI(
    title="API Inventario Tecnológico",
    description="API REST con FastAPI y PostgreSQL para gestión de productos",
    version="1.0.0",
    docs_url=None,
    redoc_url=None,
)

# 4. Configurar CORS (Cross-Origin Resource Sharing)
# Permite que el frontend en Angular (puerto 4200) pueda hacer peticiones HTTP a esta API (puerto 8000).
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:4200", "http://127.0.0.1:4200", "*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# 5. Esquemas de validación con Pydantic
# Garantizan que los datos entrantes cumplan exactamente con las reglas del taller.
CategoriaPermitida = Literal[
    "Computadoras",
    "Periféricos",
    "Almacenamiento",
    "Redes",
    "Accesorios",
]


class ProductoEntrada(BaseModel):
    nombre: str = Field(..., min_length=1, max_length=120, description="Nombre del producto")
    categoria: CategoriaPermitida = Field(..., description="Una de las 5 categorías permitidas")
    precio: Decimal = Field(..., gt=0, description="Precio positivo mayor a 0")
    stock: int = Field(..., ge=0, description="Cantidad en inventario mayor o igual a 0")

    # Validador extra para evitar nombres compuestos solo por espacios en blanco
    @field_validator("nombre")
    @classmethod
    def nombre_no_vacio(cls, valor: str) -> str:
        limpio = valor.strip()
        if not limpio:
            raise ValueError("El nombre del producto no puede estar vacío.")
        return limpio


class ProductoSalida(ProductoEntrada):
    id: int


# ============================================================================
# ENDPOINT PERSONALIZADO PARA SWAGGER UI (/docs) EN PALETA PASTEL
# ============================================================================
@app.get("/docs", include_in_schema=False)
def swagger_ui_pastel():
    html = """
    <!DOCTYPE html>
    <html lang="es">
    <head>
        <meta charset="UTF-8">
        <title>API Inventario - Swagger Pastel</title>
        <link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/swagger-ui-dist@5/swagger-ui.css">
        <link href="https://fonts.googleapis.com/css2?family=Montserrat:wght@400;600;700&display=swap" rel="stylesheet">
        <style>
            :root {
                --rosa-pastel: #ffd6e0;
                --lila-suave: #e2d4f0;
                --malva-medio: #b392ac;
                --verde-menta: #c9f2df;
                --coral-suave: #ffcabd;
                --fondo-crema: #fff9fb;
                --texto-oscuro: #3d3447;
            }
            body {
                background-color: var(--fondo-crema);
                font-family: 'Montserrat', sans-serif !important;
                margin: 0;
            }
            /* Barra superior pastel */
            .swagger-ui .topbar {
                background: linear-gradient(90deg, var(--rosa-pastel), var(--lila-suave));
                border-bottom: 2px solid var(--malva-medio);
            }
            .swagger-ui .topbar .download-url-wrapper { display: none; }
            .swagger-ui .info .title {
                color: var(--texto-oscuro);
                font-family: 'Montserrat', sans-serif;
            }
            /* Tarjetas de endpoints */
            .swagger-ui .opblock {
                border-radius: 12px;
                box-shadow: 0 3px 10px rgba(179, 146, 172, 0.15);
                border-width: 1.5px;
            }
            /* GET -> Lila suave */
            .swagger-ui .opblock.opblock-get {
                background: rgba(226, 212, 240, 0.35);
                border-color: #c3aed6;
            }
            .swagger-ui .opblock.opblock-get .opblock-summary-method {
                background: #a589c1;
                border-radius: 8px;
            }
            /* POST -> Verde menta */
            .swagger-ui .opblock.opblock-post {
                background: rgba(201, 242, 223, 0.4);
                border-color: #8fd9b6;
            }
            .swagger-ui .opblock.opblock-post .opblock-summary-method {
                background: #57b88a;
                border-radius: 8px;
            }
            /* PUT -> Rosa pastel */
            .swagger-ui .opblock.opblock-put {
                background: rgba(255, 214, 224, 0.45);
                border-color: #f4a6b8;
            }
            .swagger-ui .opblock.opblock-put .opblock-summary-method {
                background: #e07a96;
                border-radius: 8px;
            }
            /* DELETE -> Coral suave */
            .swagger-ui .opblock.opblock-delete {
                background: rgba(255, 202, 189, 0.45);
                border-color: #f4978e;
            }
            .swagger-ui .opblock.opblock-delete .opblock-summary-method {
                background: #e56b6f;
                border-radius: 8px;
            }
            /* Botones Try it out y Execute */
            .swagger-ui .btn.try-out__btn {
                border-color: var(--malva-medio);
                color: var(--texto-oscuro);
                background-color: #ffffff;
                border-radius: 8px;
                font-weight: 600;
            }
            .swagger-ui .btn.execute {
                background-color: #a589c1;
                border-color: #8e6fb0;
                border-radius: 8px;
                font-weight: 600;
            }
            .swagger-ui section.models {
                border-radius: 12px;
                background: #ffffff;
                border: 1.5px solid var(--lila-suave);
            }
        </style>
    </head>
    <body>
        <div id="swagger-ui"></div>
        <script src="https://cdn.jsdelivr.net/npm/swagger-ui-dist@5/swagger-ui-bundle.js"></script>
        <script>
            window.onload = function() {
                SwaggerUIBundle({
                    url: '/openapi.json',
                    dom_id: '#swagger-ui',
                    presets: [SwaggerUIBundle.presets.apis],
                    layout: "BaseLayout"
                });
            };
        </script>
    </body>
    </html>
    """
    return HTMLResponse(content=html)


# ============================================================================
# ENDPOINTS REST OBLIGATORIOS DEL TALLER
# ============================================================================
# IMPORTANTE: Las rutas fijas (/buscar, /stock-bajo) deben ir ANTES de /productos/{id}
# para que FastAPI no confunda la palabra "buscar" con un número de ID.


# 1. Buscar productos por nombre (GET /productos/buscar?nombre=...)
@app.get("/productos/buscar", response_model=list[ProductoSalida], tags=["Consultas Especiales"])
def buscar_productos(nombre: str = Query(..., min_length=1, description="Texto a buscar en el nombre")):
    with get_connection() as conn:
        with conn.cursor() as cur:
            # ILIKE realiza búsqueda sin importar mayúsculas o minúsculas en PostgreSQL
            cur.execute(
                """
                SELECT id, nombre, categoria, precio, stock
                FROM productos
                WHERE nombre ILIKE %s
                ORDER BY id ASC;
                """,
                (f"%{nombre.strip()}%",),
            )
            return cur.fetchall()


# 2. Consultar productos con stock inferior a 5 (GET /productos/stock-bajo)
@app.get("/productos/stock-bajo", response_model=list[ProductoSalida], tags=["Consultas Especiales"])
def productos_stock_bajo():
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT id, nombre, categoria, precio, stock
                FROM productos
                WHERE stock < 5
                ORDER BY stock ASC, id ASC;
                """
            )
            return cur.fetchall()


# 3. Listar todos los productos (GET /productos)
@app.get("/productos", response_model=list[ProductoSalida], tags=["CRUD Productos"])
def listar_productos():
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT id, nombre, categoria, precio, stock
                FROM productos
                ORDER BY id ASC;
                """
            )
            return cur.fetchall()


# 4. Consultar un producto por su ID (GET /productos/{id})
@app.get("/productos/{producto_id}", response_model=ProductoSalida, tags=["CRUD Productos"])
def obtener_producto(producto_id: int):
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT id, nombre, categoria, precio, stock
                FROM productos
                WHERE id = %s;
                """,
                (producto_id,),
            )
            producto = cur.fetchone()
            if not producto:
                raise HTTPException(
                    status_code=404,
                    detail=f"No existe ningún producto con el ID {producto_id}.",
                )
            return producto


# 5. Crear un nuevo producto (POST /productos)
@app.post("/productos", response_model=ProductoSalida, status_code=201, tags=["CRUD Productos"])
def crear_producto(producto: ProductoEntrada):
    with get_connection() as conn:
        with conn.cursor() as cur:
            # RETURNING devuelve el registro recién creado incluyendo su ID autoincremental
            cur.execute(
                """
                INSERT INTO productos (nombre, categoria, precio, stock)
                VALUES (%s, %s, %s, %s)
                RETURNING id, nombre, categoria, precio, stock;
                """,
                (producto.nombre, producto.categoria, producto.precio, producto.stock),
            )
            nuevo = cur.fetchone()
            conn.commit()
            return nuevo


# 6. Actualizar un producto existente (PUT /productos/{id})
@app.put("/productos/{producto_id}", response_model=ProductoSalida, tags=["CRUD Productos"])
def actualizar_producto(producto_id: int, producto: ProductoEntrada):
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                UPDATE productos
                SET nombre = %s, categoria = %s, precio = %s, stock = %s
                WHERE id = %s
                RETURNING id, nombre, categoria, precio, stock;
                """,
                (producto.nombre, producto.categoria, producto.precio, producto.stock, producto_id),
            )
            actualizado = cur.fetchone()
            if not actualizado:
                raise HTTPException(
                    status_code=404,
                    detail=f"No se puede actualizar: el producto con ID {producto_id} no existe.",
                )
            conn.commit()
            return actualizado


# 7. Eliminar un producto (DELETE /productos/{id})
@app.delete("/productos/{producto_id}", tags=["CRUD Productos"])
def eliminar_producto(producto_id: int):
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                DELETE FROM productos
                WHERE id = %s
                RETURNING id, nombre;
                """,
                (producto_id,),
            )
            eliminado = cur.fetchone()
            if not eliminado:
                raise HTTPException(
                    status_code=404,
                    detail=f"No se puede eliminar: el producto con ID {producto_id} no existe.",
                )
            conn.commit()
            return {
                "mensaje": f"Producto '{eliminado['nombre']}' (ID {producto_id}) eliminado correctamente."
            }


# 8. Resumen estadístico del inventario (GET /inventario/resumen)
@app.get("/inventario/resumen", tags=["Dashboard"])
def resumen_inventario():
    with get_connection() as conn:
        with conn.cursor() as cur:
            # Totales generales: cantidad de productos, valor monetario total y productos con stock < 5
            cur.execute(
                """
                SELECT
                    COUNT(*) AS total_productos,
                    COALESCE(SUM(precio * stock), 0) AS valor_inventario,
                    COUNT(*) FILTER (WHERE stock < 5) AS productos_stock_bajo
                FROM productos;
                """
            )
            generales = cur.fetchone()

            # Conteo y valor agrupado por cada categoría
            cur.execute(
                """
                SELECT
                    categoria,
                    COUNT(*) AS total_productos,
                    COALESCE(SUM(stock), 0) AS unidades_totales,
                    COALESCE(SUM(precio * stock), 0) AS valor_categoria
                FROM productos
                GROUP BY categoria
                ORDER BY categoria ASC;
                """
            )
            por_categoria = cur.fetchall()

            return {
                "total_productos": generales["total_productos"],
                "valor_inventario": float(generales["valor_inventario"]),
                "productos_stock_bajo": generales["productos_stock_bajo"],
                "por_categoria": [
                    {
                        "categoria": fila["categoria"],
                        "total_productos": fila["total_productos"],
                        "unidades_totales": fila["unidades_totales"],
                        "valor_categoria": float(fila["valor_categoria"]),
                    }
                    for fila in por_categoria
                ],
            }