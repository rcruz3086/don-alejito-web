import os
from datetime import datetime

from dotenv import load_dotenv
from flask import Flask

from routes.admin import admin_bp
from routes.auth import auth_bp
from routes.public import public_bp

load_dotenv()


def create_app():
    app = Flask(__name__)

    app.config.update(
        SECRET_KEY=os.getenv("SECRET_KEY", "dev-secret-key"),
        SESSION_COOKIE_HTTPONLY=True,
        SESSION_COOKIE_SAMESITE="Lax",
        INSTAGRAM_URL=os.getenv("INSTAGRAM_URL", "https://www.instagram.com/"),
    )

    if not os.getenv("SECRET_KEY"):
        app.logger.warning(
            "SECRET_KEY no definida en .env; se usa una clave de desarrollo."
        )

    app.register_blueprint(public_bp)
    app.register_blueprint(auth_bp)
    app.register_blueprint(admin_bp)

    @app.context_processor
    def inject_globals():
        return {
            "current_year": datetime.now().year,
            "instagram_url": app.config["INSTAGRAM_URL"],
        }

    return app


app = create_app()


if __name__ == "__main__":
    app.run(debug=True)
