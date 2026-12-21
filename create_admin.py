import os
from dotenv import load_dotenv
from werkzeug.security import generate_password_hash
from db import get_db_connection, init_db

load_dotenv()


def main():
    init_db()
    username = os.getenv("ADMIN_USERNAME", "propietaria")
    password = os.getenv("ADMIN_INIT_PASSWORD", "CambiarClave123!")
    password_hash = generate_password_hash(password)

    with get_db_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                INSERT INTO usuarios (username, password_hash, rol)
                VALUES (%s, %s, 'propietaria')
                ON CONFLICT (username) DO UPDATE
                SET password_hash = EXCLUDED.password_hash,
                    activo = TRUE;
                """,
                (username, password_hash),
            )
        conn.commit()
    print(f"Usuario administrador listo: {username}")


if __name__ == "__main__":
    main()
