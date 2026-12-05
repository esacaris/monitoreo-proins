"""
Inicializa la base de datos y crea el usuario administrador (Monitor).

Uso:
    python init_db.py           # crea tablas y el administrador si no existe
    python init_db.py --demo    # además crea un investigador de prueba

Variables de entorno:
    ADMIN_USERNAME, ADMIN_EMAIL, ADMIN_PASSWORD
    Si ADMIN_PASSWORD no está definida se genera una contraseña aleatoria y se muestra una sola vez.
"""
import os
import secrets
import sys

from app.core.security import get_password_hash
from app.db.base import Base
from app.db.session import SessionLocal, engine
from app.models.user import User, UserRole


def init_db(demo: bool = False) -> None:
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        if not db.query(User).filter(User.is_superuser.is_(True)).first():
            username = os.getenv("ADMIN_USERNAME", "admin")
            password = os.getenv("ADMIN_PASSWORD") or secrets.token_urlsafe(12)
            db.add(User(
                email=os.getenv("ADMIN_EMAIL", "admin@unjbg.edu.pe"),
                username=username,
                hashed_password=get_password_hash(password),
                full_name="Administrador del Sistema",
                role=UserRole.MONITOR,
                is_active=True,
                is_superuser=True,
            ))
            print(f"Administrador creado: usuario '{username}'")
            if not os.getenv("ADMIN_PASSWORD"):
                print(f"Contraseña generada (guárdela, no se volverá a mostrar): {password}")
        else:
            print("El administrador ya existe")

        if demo and not db.query(User).filter(User.username == "investigador").first():
            db.add(User(
                email="investigador@unjbg.edu.pe",
                username="investigador",
                hashed_password=get_password_hash("investigador123"),
                full_name="Investigador de Prueba",
                role=UserRole.USUARIO,
            ))
            print("Usuario de prueba creado: investigador / investigador123")

        db.commit()
    finally:
        db.close()


if __name__ == "__main__":
    init_db(demo="--demo" in sys.argv)
