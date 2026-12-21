# AGENTS.MD — Proyecto Web Papelería Don Alejito

## 1. Descripción y stack
Sitio web y panel administrativo de **Papelería Don Alejito**.
- **Backend:** Python + Flask + PostgreSQL (`psycopg2-binary`, `python-dotenv`, `Werkzeug`, `gunicorn`)
- **Frontend:** HTML5 (templates Jinja2), CSS3 modular en capas y JavaScript vanilla
- **Autenticación:** Sesiones de Flask + contraseñas cifradas (`werkzeug.security`)

## 2. Reparto de Historias de Usuario
- **Compañera (HU-01 a HU-05 · Vistas públicas):**
  - `HU-01`: Banner deslizable de temporada, novedades y promociones vigentes (con imagen institucional por defecto si no hay).
  - `HU-02`: Catálogo filtrable por categorías + buscador por nombre/descripción (solo productos activos; precio fijo o «desde $X»).
  - `HU-03`: Botón de WhatsApp visible en todas las páginas (con mensaje precargado desde ficha de producto).
  - `HU-04`: Galería de trabajos realizados (separada del catálogo, sin precio, fotos ampliables, enlace a WhatsApp).
  - `HU-05`: Calculadora de presupuestos estimados (última iteración; fórmula pendiente de validar con la propietaria).
- **Yo (HU-06 a HU-10 · Nosotros + Panel administrativo):**
  - `HU-06`: Sección «Nosotros» (reseña histórica, origen del nombre, misión, visión, foto de los inicios e Instagram).
  - `HU-07`: Login y cierre de sesión del panel administrativo (rutas protegidas, contraseña cifrada).
  - `HU-08`: CRUD de productos (activar/desactivar sin borrar, temporada/novedad, precio fijo/referencial, confirmación al eliminar).
  - `HU-09`: CRUD de categorías (impedir eliminar si tiene productos asignados).
  - `HU-10`: CRUD de promociones (validar `fecha_fin >= fecha_inicio` y vigencia automática por fechas).

## 3. Estructura de carpetas
```text
don-alejito-web/
├── AGENTS.MD
├── app.py
├── config.py
├── requirements.txt
├── .env.example
├── .gitignore
├── database/
│   ├── schema.sql
│   └── seed.sql
├── docs/
│   └── api-contract.md
├── routes/
│   ├── public.py        # HU-01 a HU-06 + endpoints /api/*
│   ├── auth.py          # HU-07 (login, logout, guard)
│   └── admin.py         # HU-08, HU-09, HU-10
├── templates/
│   ├── base.html
│   ├── index.html
│   ├── catalogo.html
│   ├── trabajos.html
│   ├── calculadora.html
│   ├── nosotros.html    # HU-06
│   └── admin/
│       ├── login.html
│       ├── dashboard.html
│       ├── productos.html
│       ├── categorias.html
│       └── promociones.html
└── static/
    ├── css/
    │   ├── variables.css   # Tokens globales (NO editar sin coordinar)
    │   ├── base.css        # Reset y tipografía base
    │   ├── layout.css      # Header, navbar, footer, grid
    │   └── components.css  # Botones, tarjetas, slider, tablas, formularios
    ├── js/
    │   └── main.js
    └── img/

## Bitácora de progreso (actualizar en cada cierre de tarea)

### Cierre 2026-12-21 — HU-06 + HU-07 (base)

- **Rama activa:** `feat/hu06-hu07-base` (sincronizada con `origin/main`).
- **Historias atendidas:** HU-06 (vista pública «Nosotros») y HU-07 (login/logout con PostgreSQL, rutas protegidas). HU-08, HU-09 y HU-10 quedan pendientes.
- **Endpoints implementados:**
  - `GET /` → redirección 302 a `/nosotros`.
  - `GET /nosotros` → `templates/nosotros.html`.
  - `GET /api/health` → `{"status": "ok"}`.
  - `GET|POST /admin/login` → autenticación contra `usuarios`.
  - `POST /admin/logout` → cierre de sesión (solo POST; GET responde 405).
  - `GET /admin` → dashboard protegido con `@login_required`.
  - `GET /admin/productos`, `GET /admin/categorias`, `GET /admin/promociones` → vistas provisionales protegidas para HU-08/09/10.
- **Estructura:** `app.py` usa `create_app()`, registra los blueprints `public`, `auth` y `admin`, y centraliza `SECRET_KEY`, `SESSION_COOKIE_HTTPONLY`, `SESSION_COOKIE_SAMESITE`, `INSTAGRAM_URL` y el año del footer.
- **Archivos creados:** `routes/__init__.py`, `routes/public.py`, `routes/auth.py`, `routes/admin.py`, `templates/base.html`, `templates/admin/dashboard.html`, `templates/admin/productos.html`, `templates/admin/categorias.html`, `templates/admin/promociones.html`.
- **Archivos modificados:** `app.py`, `templates/nosotros.html`, `templates/admin/login.html`, `static/css/base.css`, `static/css/layout.css`, `static/css/components.css`, `static/css/variables.css`, `.env.example`, `AGENTS.MD`.
- **Corrección en `variables.css`:** se retiraron los delimitadores Markdown (cercas de código y encabezado) que impedían aplicar los tokens. Los valores de la paleta, tipografía, espaciados, radios y sombras no cambiaron.
- **Base de datos:** sin cambios en `database/schema.sql`. El login consulta `usuarios (id, username, password_hash, rol, activo)` con `get_db_connection()` y valida únicamente con `check_password_hash`; la sesión guarda `admin_id`, `admin_user` y `admin_rol`.
- **Seguridad:** cookies `HttpOnly` y `SameSite=Lax`, `session.clear()` al iniciar sesión correctamente y al cerrar sesión, mensaje genérico «Usuario o contraseña incorrectos.» sin distinguir usuario de clave. No se almacenan contraseñas en texto plano ni se versiona `.env`.
- **Pruebas ejecutadas:** `python -m py_compile` sobre `app.py`, `db.py` y los tres blueprints; renderizado de las seis plantillas con Jinja2; verificación de llaves balanceadas y ausencia de delimitadores Markdown en los cuatro archivos CSS; smoke test real con `app.test_client()` y el `venv` de Windows: `/` 302, `/nosotros` 200, `/api/health` 200, `/admin` anónimo 302, login inválido 200 con mensaje genérico, login real contra PostgreSQL 302, dashboard y vistas provisionales 200, logout 302 y `/admin` posterior 302. `GET /admin/logout` responde 405 por diseño (solo POST).
- **Siguiente paso pendiente:** implementar HU-08 (CRUD de productos), HU-09 (CRUD de categorías con bloqueo de borrado) y HU-10 (CRUD de promociones con validación de fechas y vigencia automática).

### Cierre 2026-12-21 — HU-09 (CRUD de categorías)

- **Rama activa:** `feat/hu06-hu07-base`.
- **Historia atendida:** HU-09 (CRUD completo de categorías protegido por `@login_required`). Siguiente pendiente: HU-08 (CRUD de productos); HU-10 (promociones) continúa pendiente después.
- **Endpoints implementados:**
  - `GET /admin/categorias` → listado con conteo de productos asociados y formulario de alta.
  - `POST /admin/categorias/crear` → alta con validación y slug automático.
  - `GET|POST /admin/categorias/<int:categoria_id>/editar` → formulario precargado y actualización.
  - `POST /admin/categorias/<int:categoria_id>/eliminar` → baja con bloqueo por productos asociados.
- **Reglas de negocio aplicadas:**
  - Nombre obligatorio, recortado de espacios, máximo 80 caracteres y con al menos una letra o número.
  - Slug limpio generado con normalización NFKD a ASCII, minúsculas y guiones (`Útiles escolares` → `utiles-escolares`).
  - Unicidad de nombre (comparación sin distinguir mayúsculas/minúsculas) y slug antes de escribir, excluyendo la propia categoría al editar; se captura además `UniqueViolation` para condiciones de carrera. Mensajes claros: nombre duplicado o slug ya en uso por otra categoría.
  - Editar regenera nombre y slug; al eliminar se cuenta `productos` por `categoria_id` y se bloquea con mensaje indicando cuántos productos tiene. Se captura `ForeignKeyViolation` como respaldo del `ON DELETE RESTRICT` de la base.
  - Patrón PRG con `flash()` y avisos en la interfaz; formularios re-renderizan con el valor ingresado ante errores de validación.
- **Archivos modificados:** `routes/admin.py`, `templates/admin/categorias.html`, `templates/base.html` (bloque global de mensajes flash), `templates/admin/dashboard.html` (descripción de la tarjeta de Categorías), `static/css/base.css` (`code`), `static/css/layout.css` (`.admin-split` responsivo), `static/css/components.css` (`.btn--danger`, `.alert--success`, `.flash-stack`, `.form-actions`, `.table-actions`, `.inline-form`, `.text-right`), `AGENTS.MD`.
- **Archivos creados:** ninguno permanente (el script de smoke test temporal se eliminó al finalizar las pruebas).
- **Base de datos:** sin cambios en `database/schema.sql`. Se respetaron `categorias.nombre`/`slug` únicos y `productos.categoria_id REFERENCES categorias(id) ON DELETE RESTRICT`.
- **Pruebas ejecutadas:** `py_compile` sobre `app.py` y los tres blueprints; verificación de llaves CSS; `flask routes` confirma los cinco endpoints de categorías; smoke test real con `app.test_client()` y PostgreSQL usando el `venv` de Windows: POST sin sesión redirige a `/admin/login` y no crea datos; validaciones de nombre vacío/solo símbolos/mayor a 80; creación con slug limpio y mensaje de éxito; duplicado por nombre y duplicado por slug con otro nombre; edición con regeneración de slug; edición hacia nombre duplicado; bloqueo de borrado con 1 producto insertado temporalmente y conteo visible en la tabla; borrado de categoría vacía; borrado tras quitar el producto; edición de categoría inexistente. Limpieza final verificada: 0 categorías y 0 productos de prueba en la base.
- **Siguiente paso pendiente:** implementar HU-08 (CRUD de productos: activar/desactivar sin borrar, temporada/novedad, precio fijo/referencial y confirmación al eliminar); después HU-10 (CRUD de promociones).
