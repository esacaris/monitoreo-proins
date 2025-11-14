"""
Configuración de la aplicación
"""
from pydantic_settings import BaseSettings
from typing import List


class Settings(BaseSettings):
    """Configuración de la aplicación"""

    # Información del proyecto
    PROJECT_NAME: str = "Sistema de Gestión de Proyectos de Investigación - UNJBG"
    VERSION: str = "1.0.0"
    API_V1_STR: str = "/api/v1"

    # Base de datos
    DATABASE_URL: str = "postgresql://postgres:postgres123@db:5432/monitoreo_proins"

    # Seguridad
    SECRET_KEY: str = "tu-secret-key-super-segura-cambiar-en-produccion"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30

    # CORS
    CORS_ORIGINS: List[str] = ["http://localhost:3000", "http://localhost:8000"]

    # Archivos
    MAX_FILE_SIZE: int = 52428800  # 50MB
    UPLOAD_DIR: str = "uploads"
    MEDIA_DIR: str = "media"

    # Ambiente
    ENVIRONMENT: str = "development"

    class Config:
        env_file = ".env"
        case_sensitive = True


settings = Settings()
