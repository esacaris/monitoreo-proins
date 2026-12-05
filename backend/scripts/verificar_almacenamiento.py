"""Comprueba que se puedan guardar documentos donde indica STORAGE_BACKEND."""
import sys

from app.services.storage import StorageError, get_storage

if __name__ == "__main__":
    try:
        print("Almacenamiento OK:", get_storage().check())
    except StorageError as e:
        print("ERROR de almacenamiento:", e)
        sys.exit(1)
