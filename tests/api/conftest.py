import os

import pytest
import requests
from dotenv import load_dotenv

# Los tests importan estos nombres desde conftest; viven en apoyo/documentos.py
from apoyo.documentos import (  # noqa: F401
    ARTICULO, BASE_URL, BODEGA, EMPRESA, METODO, PO_URL, RECURSO,
    Documentos, orden_base,
)

load_dotenv()


@pytest.fixture
def api():
    with requests.Session() as sesion:
        sesion.headers.update({
            "Authorization": f"token {os.environ['ERP_KEY']}:{os.environ['ERP_SECRET']}",
            "Accept": "application/json",
        })
        yield sesion


@pytest.fixture
def orden(api):
    # Preparación: crea una orden válida
    r = api.post(PO_URL, json=orden_base())
    r.raise_for_status()
    datos = r.json()["data"]
    yield datos
    # Limpieza: corre aunque la prueba falle
    api.delete(f"{PO_URL}/{datos['name']}")


@pytest.fixture
def docs(api):
    d = Documentos(api)
    yield d
    d.limpiar()
