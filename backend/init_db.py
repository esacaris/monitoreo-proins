"""
Script de inicialización de base de datos
Crear usuario administrador y datos de ejemplo
"""
from app.db.session import SessionLocal
from app.models.user import User, UserRole
from app.core.security import get_password_hash


def init_db():
    """Inicializar base de datos con datos iniciales"""
    db = SessionLocal()

    try:
        # Verificar si ya existe un admin
        existing_admin = db.query(User).filter(User.is_superuser == True).first()

        if not existing_admin:
            # Crear usuario administrador
            admin = User(
                email="admin@unjbg.edu.pe",
                username="admin",
                hashed_password=get_password_hash("admin123"),
                full_name="Administrador del Sistema",
                role=UserRole.MONITOR,
                is_active=True,
                is_superuser=True
            )
            db.add(admin)
            print("✓ Usuario administrador creado")
            print("  Email: admin@unjbg.edu.pe")
            print("  Username: admin")
            print("  Password: admin123")
        else:
            print("✓ Usuario administrador ya existe")

        # Crear usuario de prueba (investigador)
        existing_user = db.query(User).filter(User.username == "investigador").first()
        if not existing_user:
            user = User(
                email="investigador@unjbg.edu.pe",
                username="investigador",
                hashed_password=get_password_hash("investigador123"),
                full_name="Dr. Juan Pérez",
                role=UserRole.USUARIO,
                is_active=True,
                is_superuser=False
            )
            db.add(user)
            print("✓ Usuario investigador creado")
            print("  Email: investigador@unjbg.edu.pe")
            print("  Username: investigador")
            print("  Password: investigador123")

        db.commit()
        print("\n✓ Base de datos inicializada correctamente")

    except Exception as e:
        print(f"✗ Error al inicializar base de datos: {str(e)}")
        db.rollback()
    finally:
        db.close()


if __name__ == "__main__":
    print("Inicializando base de datos...")
    init_db()
