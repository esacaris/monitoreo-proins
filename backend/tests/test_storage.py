import httpx
import pytest

from app.services.storage import LocalStorage, NextcloudStorage, StorageError, nombre_seguro


class FakeDav:
    """Servidor WebDAV mínimo en memoria, con el comportamiento de Nextcloud."""

    def __init__(self):
        self.dirs = {""}
        self.files = {}

    def __call__(self, request: httpx.Request) -> httpx.Response:
        prefix = "/remote.php/dav/files/plataforma/"
        assert request.url.path.startswith(prefix)
        path = request.url.path[len(prefix):].strip("/")
        parent = path.rsplit("/", 1)[0] if "/" in path else ""
        if request.method == "MKCOL":
            if path in self.dirs:
                return httpx.Response(405)
            if parent not in self.dirs:
                return httpx.Response(409)
            self.dirs.add(path)
            return httpx.Response(201)
        if request.method == "PUT":
            if parent not in self.dirs:
                return httpx.Response(409)
            self.files[path] = request.read()
            return httpx.Response(201)
        if request.method == "GET":
            return httpx.Response(200, content=self.files[path]) if path in self.files else httpx.Response(404)
        if request.method == "DELETE":
            return httpx.Response(204) if self.files.pop(path, None) is not None else httpx.Response(404)
        return httpx.Response(400)


@pytest.fixture
def dav():
    return FakeDav()


def _nextcloud(dav):
    client = httpx.Client(transport=httpx.MockTransport(dav), auth=("plataforma", "x"))
    return NextcloudStorage("http://nas:9999", "plataforma", "x", "Plataforma_Proyectos", client=client)


def test_nextcloud_crea_carpetas_guarda_lee_y_borra(dav, tmp_path):
    origen = tmp_path / "oficio.pdf"
    origen.write_bytes(b"%PDF contenido")
    st = _nextcloud(dav)
    ref = st.save(str(origen), "DEMO-001/Oficios/20250101_abcd_oficio.pdf")
    assert ref == "nextcloud:Plataforma_Proyectos/DEMO-001/Oficios/20250101_abcd_oficio.pdf"
    assert {"Plataforma_Proyectos", "Plataforma_Proyectos/DEMO-001", "Plataforma_Proyectos/DEMO-001/Oficios"} <= dav.dirs
    assert b"".join(st.open(ref)) == b"%PDF contenido"
    st.delete(ref)
    assert not dav.files
    with pytest.raises(StorageError):
        list(st.open(ref))


def test_nextcloud_check(dav):
    assert "Plataforma_Proyectos" in _nextcloud(dav).check()
    assert not dav.files


def test_nextcloud_sin_conexion_da_error_claro(tmp_path):
    def caido(request):
        raise httpx.ConnectError("sin red")
    client = httpx.Client(transport=httpx.MockTransport(caido))
    st = NextcloudStorage("http://nas:9999", "plataforma", "x", "R", client=client)
    with pytest.raises(StorageError, match="No se pudo conectar"):
        st.check()


def test_local_no_sale_de_su_carpeta(tmp_path):
    st = LocalStorage(str(tmp_path / "base"))
    with pytest.raises(StorageError):
        list(st.open(str(tmp_path / "otro.txt")))


def test_nombre_seguro():
    assert nombre_seguro("../../Informe Técnico Nº1.pdf") == "Informe_Tecnico_No1.pdf"
    assert nombre_seguro("///") == "archivo"
