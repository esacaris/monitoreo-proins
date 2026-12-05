"""
Configuración de la aplicación
"""
import secrets
from typing import List

from pydantic import model_validator
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Configuración de la aplicación"""

    # Información del proyecto
    PROJECT_NAME: str = "Sistema de Gestión de Proyectos de Investigación - UNJBG"
    VERSION: str = "1.1.0"
    API_V1_STR: str = "/api/v1"

    # Base de datos
    DATABASE_URL: str = "postgresql://postgres:postgres@localhost:5432/monitoreo_proins"

    # Seguridad
    SECRET_KEY: str = ""
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 480

    # Orígenes permitidos, separados por comas
    CORS_ORIGINS: str = "http://localhost:3000"

    # Archivos
    MAX_FILE_SIZE: int = 52428800  # 50MB
    UPLOAD_DIR: str = "uploads"

    # Almacenamiento de documentos: "local" (UPLOAD_DIR) o "nextcloud" (WebDAV)
    STORAGE_BACKEND: str = "local"
    NEXTCLOUD_URL: str = ""
    NEXTCLOUD_USER: str = ""
    NEXTCLOUD_PASSWORD: str = ""
    NEXTCLOUD_ROOT: str = "Plataforma_Proyectos"

    # Respaldos de la base de datos
    BACKUP_DIR: str = "respaldos"
    BACKUP_KEEP: int = 14
    BACKUP_HOUR: int = 2

    # Ambiente: development | production | test
    ENVIRONMENT: str = "development"

    @model_validator(mode="after")
    def _check_secret_key(self):
        if not self.SECRET_KEY:
            if self.ENVIRONMENT == "production":
                raise ValueError("SECRET_KEY es obligatoria en producción")
            # Clave aleatoria en desarrollo: las sesiones se invalidan al reiniciar.
            self.SECRET_KEY = secrets.token_urlsafe(48)
        return self

    @property
    def cors_origins_list(self) -> List[str]:
        return [o.strip() for o in self.CORS_ORIGINS.split(",") if o.strip()]

    class Config:
        env_file = ".env"
        case_sensitive = True
        extra = "ignore"


settings = Settings()
