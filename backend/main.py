import hashlib
import os
import secrets
from decimal import Decimal
from typing import List, Optional

import psycopg
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.openapi.docs import get_swagger_ui_html
from fastapi.responses import HTMLResponse
from psycopg.rows import dict_row
from pydantic import BaseModel, EmailStr, Field

load_dotenv()

app = FastAPI(
    title="API E-Commerce - Tienda Universitaria",
    description="Backend FastAPI + PostgreSQL (6 tablas en 3FN) con transacciones y analítica.",
    version="2.0.0",
    docs_url=None,
)

# Permitir conexión desde Angular
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:4200", "http://127.0.0.1:4200"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def get_connection():
    return psycopg.connect(
        host=os.getenv("DB_HOST", "localhost"),
        port=os.getenv("DB_PORT", "5432"),
        dbname=os.getenv("DB_NAME", "tienda_universitaria"),
        user=os.getenv("DB_USER", "postgres"),
        password=os.getenv("DB_PASSWORD", "postgres"),
        row_factory=dict_row,
    )


def hash_password(password: str) -> str:
    salt = secrets.token_hex(8)
    digest = hashlib.pbkdf2_hmac(
        "sha256", password.encode("utf-8"), salt.encode("utf-8"), 100_000
    ).hex()
    return f"pbkdf2${salt}${digest}"


# ============================================================================
# SWAGGER UI PERSONALIZADO (TEMA PASTEL)
# ============================================================================
@app.get("/docs", include_in_schema=False)
def custom_swagger_ui() -> HTMLResponse:
    html = get_swagger_ui_html(
        openapi_url=app.openapi_url,
        title=f"{app.title} - Docs",
    ).body.decode("utf-8")

    pastel_css = """
    <style>
      @import url('https://fonts.googleapis.com/css2?family=Montserrat:wght@400;600;700&display=swap');
      body { background-color: #fdf6f9; font-family: 'Montserrat', sans-serif; }
      .swagger-ui .topbar { background: linear-gradient(90deg, #d8b4e2, #f4c2c2); }
      .swagger-ui .info .title { color: #7a5473; font-family: 'Montserrat', sans-serif; }
      .swagger-ui .opblock.opblock-get { border-color: #b5e2d3; background: rgba(181, 226, 211, 0.16); }
      .swagger-ui .opblock.opblock-post { border-color: #d8b4e2; background: rgba(216, 180, 226, 0.16); }
      .swagger-ui .opblock.opblock-put { border-color: #f7c59f; background: rgba(247, 197, 159, 0.16); }
      .swagger-ui .opblock.opblock-delete { border-color: #f4a6b8; background: rgba(244, 166, 184, 0.16); }
    </style>
    """
    return HTMLResponse(html.replace("</head>", f"{pastel_css}</head>"))


# ============================================================================
# ESQUEMAS (PYDANTIC)
# ============================================================================
class CategoriaCreate(BaseModel):
    nombre: str = Field(..., min_length=2, max_length=100)


class ProductoCreate(BaseModel):
    nombre: str = Field(..., min_length=2, max_length=120)
    precio: Decimal = Field(..., ge=0)
    stock: int = Field(..., ge=0)
    id_categoria: int = Field(..., gt=0)


class ProductoUpdate(BaseModel):
    nombre: Optional[str] = Field(None, min_length=2, max_length=120)
    precio: Optional[Decimal] = Field(None, ge=0)
    stock: Optional[int] = Field(None, ge=0)
    activo: Optional[bool] = None
    id_categoria: Optional[int] = Field(None, gt=0)


class UsuarioCreate(BaseModel):
    nombre: str = Field(..., min_length=2, max_length=80)
    apellido: str = Field(..., min_length=2, max_length=80)
    email: EmailStr
    password: str = Field(..., min_length=4)
    id_rol: int = Field(default=2, gt=0)  # 2 = cliente


class ItemPedido(BaseModel):
    id_producto: int = Field(..., gt=0)
    cantidad: int = Field(..., gt=0)


class PedidoCreate(BaseModel):
    id_usuario: int = Field(..., gt=0)
    items: List[ItemPedido] = Field(..., min_length=1)


# ============================================================================
# INICIO
# ============================================================================
@app.get("/", tags=["Sistema"])
def inicio():
    return {"mensaje": "API tienda_universitaria funcionando correctamente", "docs": "/docs"}


# ============================================================================
# ROLES Y USUARIOS
# ============================================================================
@app.get("/roles", tags=["Usuarios"])
def listar_roles():
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT id_rol, nombre FROM roles ORDER BY id_rol;")
            return cur.fetchall()


@app.get("/usuarios", tags=["Usuarios"])
def listar_usuarios():
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                SELECT u.id_usuario, u.nombre, u.apellido, u.email, r.nombre AS rol
                FROM usuarios u
                INNER JOIN roles r ON u.id_rol = r.id_rol
                ORDER BY u.id_usuario;
            """)
            return cur.fetchall()


@app.post("/usuarios", status_code=201, tags=["Usuarios"])
def crear_usuario(usuario: UsuarioCreate):
    with get_connection() as conn:
        with conn.cursor() as cur:
            try:
                cur.execute(
                    """
                    INSERT INTO usuarios (nombre, apellido, email, password_hash, id_rol)
                    VALUES (%s, %s, %s, %s, %s)
                    RETURNING id_usuario, nombre, apellido, email, id_rol;
                    """,
                    (
                        usuario.nombre,
                        usuario.apellido,
                        usuario.email,
                        hash_password(usuario.password),
                        usuario.id_rol,
                    ),
                )
                return cur.fetchone()
            except psycopg.errors.UniqueViolation:
                conn.rollback()
                raise HTTPException(status_code=400, detail="Ese correo electrónico ya está registrado.")
            except psycopg.errors.ForeignKeyViolation:
                conn.rollback()
                raise HTTPException(status_code=400, detail="El rol indicado no existe.")


# ============================================================================
# CATEGORÍAS
# ============================================================================
@app.get("/categorias", tags=["Categorías"])
def listar_categorias():
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT id_categoria, nombre FROM categorias ORDER BY nombre;")
            return cur.fetchall()


@app.post("/categorias", status_code=201, tags=["Categorías"])
def crear_categoria(categoria: CategoriaCreate):
    with get_connection() as conn:
        with conn.cursor() as cur:
            try:
                cur.execute(
                    "INSERT INTO categorias (nombre) VALUES (%s) RETURNING id_categoria, nombre;",
                    (categoria.nombre,),
                )
                return cur.fetchone()
            except psycopg.errors.UniqueViolation:
                conn.rollback()
                raise HTTPException(status_code=400, detail="Esa categoría ya existe.")


# ============================================================================
# PRODUCTOS (CRUD + BORRADO LÓGICO)
# ============================================================================
@app.get("/productos", tags=["Productos"])
def listar_productos(
    solo_activos: bool = Query(True, description="Si es True, oculta productos dados de baja."),
    id_categoria: Optional[int] = None,
    buscar: Optional[str] = None,
):
    filtros = []
    valores = []

    if solo_activos:
        filtros.append("p.activo = TRUE")
    if id_categoria is not None:
        filtros.append("p.id_categoria = %s")
        valores.append(id_categoria)
    if buscar:
        filtros.append("p.nombre ILIKE %s")
        valores.append(f"%{buscar}%")

    where_sql = f"WHERE {' AND '.join(filtros)}" if filtros else ""

    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                f"""
                SELECT p.id_producto, p.nombre, p.precio, p.stock, p.activo,
                       p.id_categoria, c.nombre AS categoria
                FROM productos p
                INNER JOIN categorias c ON p.id_categoria = c.id_categoria
                {where_sql}
                ORDER BY p.id_producto;
                """,
                valores,
            )
            return cur.fetchall()


@app.get("/productos/{id_producto}", tags=["Productos"])
def obtener_producto(id_producto: int):
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT p.id_producto, p.nombre, p.precio, p.stock, p.activo,
                       p.id_categoria, c.nombre AS categoria
                FROM productos p
                INNER JOIN categorias c ON p.id_categoria = c.id_categoria
                WHERE p.id_producto = %s;
                """,
                (id_producto,),
            )
            producto = cur.fetchone()
            if not producto:
                raise HTTPException(status_code=404, detail="Producto no encontrado.")
            return producto


@app.post("/productos", status_code=201, tags=["Productos"])
def crear_producto(producto: ProductoCreate):
    with get_connection() as conn:
        with conn.cursor() as cur:
            try:
                cur.execute(
                    """
                    INSERT INTO productos (nombre, precio, stock, id_categoria)
                    VALUES (%s, %s, %s, %s)
                    RETURNING id_producto, nombre, precio, stock, activo, id_categoria;
                    """,
                    (producto.nombre, producto.precio, producto.stock, producto.id_categoria),
                )
                return cur.fetchone()
            except psycopg.errors.ForeignKeyViolation:
                conn.rollback()
                raise HTTPException(status_code=400, detail="La categoría indicada no existe.")


@app.put("/productos/{id_producto}", tags=["Productos"])
def actualizar_producto(id_producto: int, cambios: ProductoUpdate):
    datos = cambios.model_dump(exclude_unset=True)
    if not datos:
        raise HTTPException(status_code=400, detail="No se enviaron campos para actualizar.")

    columnas = [f"{col} = %s" for col in datos.keys()]
    valores = list(datos.values()) + [id_producto]

    with get_connection() as conn:
        with conn.cursor() as cur:
            try:
                cur.execute(
                    f"""
                    UPDATE productos
                    SET {', '.join(columnas)}
                    WHERE id_producto = %s
                    RETURNING id_producto, nombre, precio, stock, activo, id_categoria;
                    """,
                    valores,
                )
                actualizado = cur.fetchone()
                if not actualizado:
                    raise HTTPException(status_code=404, detail="Producto no encontrado.")
                return actualizado
            except psycopg.errors.ForeignKeyViolation:
                conn.rollback()
                raise HTTPException(status_code=400, detail="La categoría indicada no existe.")


@app.delete("/productos/{id_producto}", tags=["Productos"])
def eliminar_producto(id_producto: int):
    """Borrado lógico: desactiva el producto sin romper los pedidos históricos."""
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                UPDATE productos
                SET activo = FALSE
                WHERE id_producto = %s
                RETURNING id_producto, nombre, activo;
                """,
                (id_producto,),
            )
            producto = cur.fetchone()
            if not producto:
                raise HTTPException(status_code=404, detail="Producto no encontrado.")
            return {"mensaje": "Producto desactivado (borrado lógico).", "producto": producto}


# ============================================================================
# PEDIDOS (CON TRANSACCIÓN ATÓMICA)
# ============================================================================
@app.get("/pedidos", tags=["Pedidos"])
def listar_pedidos():
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                SELECT pe.id_pedido,
                       u.nombre || ' ' || u.apellido AS cliente,
                       pe.fecha,
                       pe.estado,
                       COALESCE(SUM(dp.cantidad * dp.precio_unitario), 0) AS total
                FROM pedidos pe
                INNER JOIN usuarios u ON pe.id_usuario = u.id_usuario
                LEFT JOIN detalle_pedido dp ON pe.id_pedido = dp.id_pedido
                GROUP BY pe.id_pedido, u.nombre, u.apellido, pe.fecha, pe.estado
                ORDER BY pe.id_pedido DESC;
            """)
            return cur.fetchall()


@app.post("/pedidos", status_code=201, tags=["Pedidos"])
def crear_pedido(pedido: PedidoCreate):
    """
    Crea un pedido completo en UNA SOLA TRANSACCIÓN:
    - Bloquea cada producto (FOR UPDATE) para evitar vender de más.
    - Verifica que esté activo y tenga stock suficiente.
    - Inserta el pedido y su detalle, y descuenta el stock.
    - Si algo falla, deshace todo automáticamente (rollback).
    """
    with get_connection() as conn:
        try:
            with conn.cursor() as cur:
                # 1. Verificar que el usuario existe
                cur.execute(
                    "SELECT id_usuario FROM usuarios WHERE id_usuario = %s;",
                    (pedido.id_usuario,),
                )
                if not cur.fetchone():
                    raise HTTPException(status_code=404, detail="El usuario indicado no existe.")

                # 2. Crear cabecera del pedido
                cur.execute(
                    "INSERT INTO pedidos (id_usuario, estado) VALUES (%s, 'pendiente') RETURNING id_pedido, fecha, estado;",
                    (pedido.id_usuario,),
                )
                nuevo_pedido = cur.fetchone()
                id_pedido = nuevo_pedido["id_pedido"]
                total = Decimal("0.00")
                detalles_guardados = []

                # 3. Validar cada producto, descontar stock e insertar detalle
                for item in pedido.items:
                    cur.execute(
                        """
                        SELECT id_producto, nombre, precio, stock, activo
                        FROM productos
                        WHERE id_producto = %s
                        FOR UPDATE;
                        """,
                        (item.id_producto,),
                    )
                    prod = cur.fetchone()

                    if not prod or not prod["activo"]:
                        raise HTTPException(
                            status_code=400,
                            detail=f"El producto ID {item.id_producto} no existe o está inactivo.",
                        )
                    if prod["stock"] < item.cantidad:
                        raise HTTPException(
                            status_code=400,
                            detail=f"Stock insuficiente para '{prod['nombre']}'. Disponible: {prod['stock']}.",
                        )

                    cur.execute(
                        "UPDATE productos SET stock = stock - %s WHERE id_producto = %s;",
                        (item.cantidad, item.id_producto),
                    )
                    cur.execute(
                        """
                        INSERT INTO detalle_pedido (id_pedido, id_producto, cantidad, precio_unitario)
                        VALUES (%s, %s, %s, %s);
                        """,
                        (id_pedido, item.id_producto, item.cantidad, prod["precio"]),
                    )
                    subtotal = prod["precio"] * item.cantidad
                    total += subtotal
                    detalles_guardados.append(
                        {
                            "producto": prod["nombre"],
                            "cantidad": item.cantidad,
                            "precio_unitario": prod["precio"],
                            "subtotal": subtotal,
                        }
                    )

            conn.commit()
            return {
                "mensaje": "Pedido creado y stock descontado correctamente.",
                "id_pedido": id_pedido,
                "fecha": nuevo_pedido["fecha"],
                "estado": nuevo_pedido["estado"],
                "total": total,
                "detalle": detalles_guardados,
            }
        except HTTPException:
            conn.rollback()
            raise
        except Exception as exc:
            conn.rollback()
            raise HTTPException(status_code=500, detail=f"Error al crear pedido: {exc}")


# ============================================================================
# CONSULTAS ANALÍTICAS
# ============================================================================
@app.get("/analitica/resumen", tags=["Analítica"])
def resumen_general():
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                SELECT
                    (SELECT COUNT(*) FROM productos WHERE activo = TRUE) AS productos_activos,
                    (SELECT COUNT(*) FROM usuarios) AS total_usuarios,
                    (SELECT COUNT(*) FROM pedidos WHERE estado <> 'cancelado') AS pedidos_validos,
                    (SELECT COUNT(*) FROM productos WHERE activo = TRUE AND stock < 5) AS productos_stock_bajo,
                    COALESCE((
                        SELECT SUM(dp.cantidad * dp.precio_unitario)
                        FROM detalle_pedido dp
                        INNER JOIN pedidos pe ON dp.id_pedido = pe.id_pedido
                        WHERE pe.estado <> 'cancelado'
                    ), 0) AS ventas_totales;
            """)
            return cur.fetchone()


@app.get("/analitica/ventas-por-categoria", tags=["Analítica"])
def ventas_por_categoria():
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                SELECT c.nombre AS categoria,
                       COALESCE(SUM(dp.cantidad), 0) AS unidades_vendidas,
                       COALESCE(SUM(dp.cantidad * dp.precio_unitario), 0) AS total_vendido
                FROM categorias c
                LEFT JOIN productos p ON c.id_categoria = p.id_categoria
                LEFT JOIN detalle_pedido dp ON p.id_producto = dp.id_producto
                LEFT JOIN pedidos pe ON dp.id_pedido = pe.id_pedido AND pe.estado <> 'cancelado'
                GROUP BY c.id_categoria, c.nombre
                ORDER BY total_vendido DESC;
            """)
            return cur.fetchall()


@app.get("/analitica/mas-vendidos", tags=["Analítica"])
def productos_mas_vendidos():
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                SELECT p.nombre AS producto,
                       SUM(dp.cantidad) AS total_unidades,
                       SUM(dp.cantidad * dp.precio_unitario) AS ingresos
                FROM detalle_pedido dp
                INNER JOIN pedidos pe ON dp.id_pedido = pe.id_pedido
                INNER JOIN productos p ON dp.id_producto = p.id_producto
                WHERE pe.estado <> 'cancelado'
                GROUP BY p.id_producto, p.nombre
                ORDER BY total_unidades DESC, ingresos DESC
                LIMIT 5;
            """)
            return cur.fetchall()


@app.get("/analitica/stock-bajo", tags=["Analítica"])
def productos_stock_bajo(limite: int = Query(5, ge=1)):
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT p.id_producto, p.nombre, c.nombre AS categoria, p.stock, p.precio
                FROM productos p
                INNER JOIN categorias c ON p.id_categoria = c.id_categoria
                WHERE p.activo = TRUE AND p.stock < %s
                ORDER BY p.stock ASC;
                """,
                (limite,),
            )
            return cur.fetchall()