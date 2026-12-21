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