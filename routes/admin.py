"""Panel administrativo: HU-07 (dashboard), HU-09 (categorías) y
vistas provisionales de HU-08 (productos) y HU-10 (promociones).
"""

import re
import unicodedata

import psycopg2
from flask import (
    Blueprint,
    current_app,
    flash,
    redirect,
    render_template,
    request,
    session,
    url_for,
)

from db import get_db_connection
from routes.auth import login_required

admin_bp = Blueprint("admin", __name__, url_prefix="/admin")

MAX_NOMBRE_CATEGORIA = 80

_LISTAR_CATEGORIAS_SQL = """
SELECT c.id,
       c.nombre,
       c.slug,
       c.creado_en,
       COUNT(p.id)::int AS productos_count
FROM categorias c
LEFT JOIN productos p ON p.categoria_id = c.id
GROUP BY c.id, c.nombre, c.slug, c.creado_en
ORDER BY c.nombre ASC;
"""


@admin_bp.get("")
@login_required
def dashboard():
    return render_template(
        "admin/dashboard.html",
        user=session.get("admin_user"),
        rol=session.get("admin_rol"),
    )


@admin_bp.get("/productos")
@login_required
def productos():
    """HU-08: pendiente de implementación."""
    return render_template("admin/productos.html", user=session.get("admin_user"))


# ---------------------------------------------------------------------------
# HU-09 · Categorías
# ---------------------------------------------------------------------------


def _slugify(texto):
    """Genera un slug ASCII limpio: minúsculas, sin acentos, con guiones."""
    normalizado = unicodedata.normalize("NFKD", texto)
    ascii_texto = normalizado.encode("ascii", "ignore").decode("ascii").lower()
    return re.sub(r"[^a-z0-9]+", "-", ascii_texto).strip("-")


def _validar_categoria(nombre):
    """Devuelve (error, slug)."""
    if not nombre:
        return "El nombre de la categoría es obligatorio.", ""
    if len(nombre) > MAX_NOMBRE_CATEGORIA:
        return (
            f"El nombre no puede superar los {MAX_NOMBRE_CATEGORIA} caracteres.",
            "",
        )
    slug = _slugify(nombre)
    if not slug:
        return "El nombre debe contener al menos una letra o un número.", ""
    return None, slug


def _mensaje_duplicado(duplicado, nombre, slug):
    if duplicado["nombre"].lower() == nombre.lower():
        return f"Ya existe una categoría con el nombre «{duplicado['nombre']}»."
    return (
        f"El slug «{slug}» ya está en uso por la categoría "
        f"«{duplicado['nombre']}»."
    )


def _listar_categorias():
    conn = get_db_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(_LISTAR_CATEGORIAS_SQL)
            return cur.fetchall()
    finally:
        conn.close()


def _obtener_categoria(categoria_id):
    conn = get_db_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT id, nombre, slug, creado_en FROM categorias WHERE id = %s;",
                (categoria_id,),
            )
            return cur.fetchone()
    finally:
        conn.close()


def _guardar_categoria(nombre, slug, categoria_id=None):
    """Crea (categoria_id=None) o actualiza una categoría.

    Devuelve (ok, mensaje_error). Valida duplicados antes de escribir y
    también captura UniqueViolation para cubrir condiciones de carrera.
    """
    conn = None
    try:
        conn = get_db_connection()
        with conn.cursor() as cur:
            if categoria_id is None:
                cur.execute(
                    """
                    SELECT nombre, slug
                    FROM categorias
                    WHERE LOWER(nombre) = LOWER(%s) OR slug = %s
                    LIMIT 1;
                    """,
                    (nombre, slug),
                )
            else:
                cur.execute(
                    """
                    SELECT nombre, slug
                    FROM categorias
                    WHERE id <> %s AND (LOWER(nombre) = LOWER(%s) OR slug = %s)
                    LIMIT 1;
                    """,
                    (categoria_id, nombre, slug),
                )

            duplicado = cur.fetchone()
            if duplicado is not None:
                return False, _mensaje_duplicado(duplicado, nombre, slug)

            if categoria_id is None:
                cur.execute(
                    "INSERT INTO categorias (nombre, slug) VALUES (%s, %s);",
                    (nombre, slug),
                )
            else:
                cur.execute(
                    """
                    UPDATE categorias
                    SET nombre = %s, slug = %s
                    WHERE id = %s;
                    """,
                    (nombre, slug, categoria_id),
                )
                if cur.rowcount == 0:
                    return False, "La categoría ya no existe."

        conn.commit()
        return True, None
    except psycopg2.errors.UniqueViolation:
        if conn is not None:
            conn.rollback()
        return False, "Ya existe una categoría con ese nombre o slug."
    except (psycopg2.Error, RuntimeError):
        if conn is not None:
            conn.rollback()
        current_app.logger.exception("Error al guardar una categoría")
        return False, "No se pudo guardar la categoría por un error de base de datos."
    finally:
        if conn is not None:
            conn.close()


def _render_categorias(error=None, form=None, editando=None):
    categorias = []
    error_carga = None
    try:
        categorias = _listar_categorias()
    except (psycopg2.Error, RuntimeError):
        current_app.logger.exception("No se pudieron listar las categorías")
        error_carga = "No se pudieron cargar las categorías desde la base de datos."

    return render_template(
        "admin/categorias.html",
        categorias=categorias,
        error=error if error is not None else error_carga,
        form=form or {"nombre": ""},
        editando=editando,
        user=session.get("admin_user"),
    )


@admin_bp.get("/categorias")
@login_required
def categorias():
    """Listado de categorías con conteo de productos y formulario de alta."""
    return _render_categorias()


@admin_bp.post("/categorias/crear")
@login_required
def crear_categoria():
    nombre = request.form.get("nombre", "").strip()
    form = {"nombre": nombre}

    error, slug = _validar_categoria(nombre)
    if error:
        return _render_categorias(error=error, form=form)

    ok, error = _guardar_categoria(nombre, slug)
    if not ok:
        return _render_categorias(error=error, form=form)

    flash(f"Categoría «{nombre}» creada correctamente.", "success")
    return redirect(url_for("admin.categorias"))


@admin_bp.route("/categorias/<int:categoria_id>/editar", methods=["GET", "POST"])
@login_required
def editar_categoria(categoria_id):
    try:
        categoria = _obtener_categoria(categoria_id)
    except (psycopg2.Error, RuntimeError):
        current_app.logger.exception(
            "No se pudo cargar la categoría %s", categoria_id
        )
        flash("No se pudo cargar la categoría solicitada.", "error")
        return redirect(url_for("admin.categorias"))

    if categoria is None:
        flash("La categoría solicitada no existe.", "error")
        return redirect(url_for("admin.categorias"))

    if request.method == "GET":
        return _render_categorias(
            form={"nombre": categoria["nombre"]}, editando=categoria
        )

    nombre = request.form.get("nombre", "").strip()
    form = {"nombre": nombre}
    editando = {**dict(categoria), "nombre": nombre}

    error, slug = _validar_categoria(nombre)
    if error:
        return _render_categorias(error=error, form=form, editando=editando)

    ok, error = _guardar_categoria(nombre, slug, categoria_id=categoria_id)
    if not ok:
        return _render_categorias(error=error, form=form, editando=editando)

    flash(f"Categoría «{nombre}» actualizada correctamente.", "success")
    return redirect(url_for("admin.categorias"))


@admin_bp.post("/categorias/<int:categoria_id>/eliminar")
@login_required
def eliminar_categoria(categoria_id):
    conn = None
    try:
        conn = get_db_connection()
        with conn.cursor() as cur:
            cur.execute(
                "SELECT id, nombre FROM categorias WHERE id = %s;",
                (categoria_id,),
            )
            categoria = cur.fetchone()
            if categoria is None:
                flash("La categoría solicitada no existe.", "error")
                return redirect(url_for("admin.categorias"))

            cur.execute(
                "SELECT COUNT(*)::int AS total FROM productos WHERE categoria_id = %s;",
                (categoria_id,),
            )
            total = cur.fetchone()["total"]
            if total > 0:
                flash(
                    f"No se puede eliminar la categoría «{categoria['nombre']}» "
                    f"porque tiene {total} producto(s) asociado(s). Reasígnalos "
                    "a otra categoría o elimínalos primero.",
                    "error",
                )
                return redirect(url_for("admin.categorias"))

            cur.execute("DELETE FROM categorias WHERE id = %s;", (categoria_id,))

        conn.commit()
        flash(
            f"Categoría «{categoria['nombre']}» eliminada correctamente.",
            "success",
        )
    except psycopg2.errors.ForeignKeyViolation:
        if conn is not None:
            conn.rollback()
        flash(
            "No se puede eliminar la categoría porque tiene productos asociados.",
            "error",
        )
    except (psycopg2.Error, RuntimeError):
        if conn is not None:
            conn.rollback()
        current_app.logger.exception(
            "Error al eliminar la categoría %s", categoria_id
        )
        flash(
            "No se pudo eliminar la categoría por un error de base de datos.",
            "error",
        )
    finally:
        if conn is not None:
            conn.close()

    return redirect(url_for("admin.categorias"))


@admin_bp.get("/promociones")
@login_required
def promociones():
    """HU-10: pendiente de implementación."""
    return render_template("admin/promociones.html", user=session.get("admin_user"))
