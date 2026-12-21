"""Rutas públicas: HU-01 a HU-06 y endpoints /api/*."""

from flask import Blueprint, jsonify, redirect, render_template, url_for

public_bp = Blueprint("public", __name__)


@public_bp.get("/")
def index():
    """Redirección temporal a Nosotros mientras se integra HU-01."""
    return redirect(url_for("public.nosotros"), code=302)


@public_bp.get("/nosotros")
def nosotros():
    """HU-06: página pública «Nosotros»."""
    return render_template("nosotros.html")


@public_bp.get("/api/health")
def health():
    return jsonify({"status": "ok"})
