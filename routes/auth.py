"""HU-07: autenticación administrativa contra PostgreSQL."""

from functools import wraps

import psycopg2
from flask import (
    Blueprint,
    current_app,
    redirect,
    render_template,
    request,
    session,
    url_for,
)
from werkzeug.security import check_password_hash

from db import get_db_connection

auth_bp = Blueprint("auth", __name__, url_prefix="/admin")

GENERIC_ERROR = "Usuario o contraseña incorrectos."


def login_required(view):
    """Protege vistas administrativas redirigiendo a /admin/login."""

    @wraps(view)
    def wrapped_view(*args, **kwargs):
        if not session.get("admin_logged_in"):
            return redirect(url_for("auth.login"))
        return view(*args, **kwargs)

    return wrapped_view


def _authenticate(username, password):
    """Devuelve la fila del usuario activo o None.

    Se usa una consulta parametrizada y check_password_hash; nunca se
    compara la contraseña en texto plano.
    """
    try:
        conn = get_db_connection()
    except (psycopg2.Error, RuntimeError):
        current_app.logger.exception("No se pudo conectar con PostgreSQL")
        return None

    try:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT id, username, password_hash, rol, activo
                FROM usuarios
                WHERE username = %s;
                """,
                (username,),
            )
            row = cur.fetchone()
    except psycopg2.Error:
        current_app.logger.exception("Error al consultar la tabla usuarios")
        return None
    finally:
        conn.close()

    if not row or not row["activo"]:
        return None
    if not check_password_hash(row["password_hash"], password):
        return None
    return row


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if session.get("admin_logged_in"):
        return redirect(url_for("admin.dashboard"))

    error = None
    username = ""

    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")

        if username and password:
            user = _authenticate(username, password)
            if user:
                session.clear()
                session["admin_logged_in"] = True
                session["admin_id"] = user["id"]
                session["admin_user"] = user["username"]
                session["admin_rol"] = user["rol"]
                return redirect(url_for("admin.dashboard"))
            error = GENERIC_ERROR
        else:
            error = GENERIC_ERROR

        session.clear()

    return render_template("admin/login.html", error=error, username=username)


@auth_bp.post("/logout")
@login_required
def logout():
    session.clear()
    return redirect(url_for("auth.login"))
