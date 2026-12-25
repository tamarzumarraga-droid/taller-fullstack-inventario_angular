# Taller Integrador Full Stack: Gestión de Inventario Tecnológico

Aplicación web Full Stack desarrollada con **Angular (Standalone)**, **FastAPI** y **PostgreSQL** para la gestión CRUD, búsqueda, filtrado y analítica de inventario de 50 productos tecnológicos.

---

## 1. Arquitectura del Proyecto

taller-fullstack/
├── backend/                  # API REST con FastAPI y conexión psycopg a PostgreSQL
│   ├── .env                  # Variables de entorno (credenciales fuera del código)
│   ├── init_db.sql           # Script SQL reproducible (tabla + 50 productos)
│   ├── main.py               # Endpoints REST, validaciones Pydantic y Swagger pastel
│   └── requirements.txt      # Dependencias de Python
├── inventario-angular/       # Frontend SPA con componentes standalone
│   └── src/app/
│       ├── components/       # DashboardComponent y ProductoFormularioComponent
│       ├── pages/            # ProductosComponent (vista principal y filtros)
│       └── services/         # ProductosService (HttpClient)
└── README.md                 # Documentación técnica y guía de ejecución

---

## 2. Variables de Entorno (`backend/.env`)

Crear un archivo `.env` dentro de `backend/` con los parámetros de conexión:

DB_HOST=localhost
DB_PORT=5432
DB_NAME=tienda_tecnologica
DB_USER=postgres
DB_PASSWORD=postgres

---

## 3. Instalación y Ejecución

### Paso 1: Base de Datos (PostgreSQL)
1. Crear la base de datos `tienda_tecnologica` en PostgreSQL / pgAdmin 4.
2. Ejecutar el script `backend/init_db.sql` para crear la tabla `productos` con restricciones `CHECK` e insertar los 50 registros (10 por categoría).

### Paso 2: Backend (FastAPI)
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m uvicorn main:app --reload

* Documentación interactiva Swagger UI: `http://127.0.0.1:8000/docs`

### Paso 3: Frontend (Angular)
cd inventario-angular
npm install
npx ng serve --open

* Aplicación web: `http://localhost:4200`

---

## 4. Registro de Resultados de las 6 Pruebas Obligatorias

| # | Prueba realizada | Resultado obtenido | Estado |
|---|---|---|---|
| 1 | Crear producto desde Angular y verificar en PostgreSQL | Registrado con ID #51; verificado mediante `SELECT` en pgAdmin 4. | Aprobada |
| 2 | Modificar precio/stock, recargar navegador (`F5`) | Los valores actualizados persisten tras recargar la página. | Aprobada |
| 3 | Eliminar producto desde Angular con confirmación | Eliminado de la tabla y de PostgreSQL tras confirmar diálogo. | Aprobada |
| 4 | Intentar guardar precio negativo (`-15`) | Rechazado en frontend y con HTTP 422 en el backend Pydantic. | Aprobada |
| 5 | Consultar ID inexistente (`GET /productos/9999`) | La API responde correctamente con HTTP 404 Not Found. | Aprobada |
| 6 | Conteo final tras pruebas | **50 productos** en total (10 por cada una de las 5 categorías). | Aprobada |

---

## 5. Comparación Técnica: PostgreSQL vs. MongoDB

Para este sistema de inventario se seleccionó **PostgreSQL** frente a **MongoDB** por los siguientes criterios técnicos:

1. **Esquema rígido e integridad de datos:** Los productos tienen atributos bien definidos (`nombre`, `categoria`, `precio`, `stock`). PostgreSQL permite aplicar restricciones nativas (`NOT NULL`, `CHECK (precio > 0)`, `CHECK (stock >= 0)`) directamente en el motor, impidiendo datos corruptos incluso fuera de la API.
2. **Precisión financiera exacta:** El tipo de dato `NUMERIC(12,2)` de PostgreSQL almacena valores decimales exactos sin errores de redondeo binario, ideal para cálculos de valoración de inventario (`SUM(precio * stock)`).
3. **Consultas analíticas nativas:** Las agregaciones del dashboard (`GROUP BY categoria`, `COUNT(*) FILTER (WHERE stock < 5)`) se resuelven de forma directa y eficiente en SQL estándar sin necesidad de pipelines complejos de agregación documental como en MongoDB.