import os
import re

import pytest
import requests
from dotenv import load_dotenv
from playwright.sync_api import expect

from apoyo.documentos import Documentos
from pages.login_page import LoginPage

load_dotenv()


@pytest.fixture(scope="session")
def erp_url():
    return os.environ["ERP_URL"]


@pytest.fixture
def pagina_autenticada(page, erp_url):
    """Abre una sesion en ERPNext iniciando sesion por la interfaz, y devuelve la pagina."""
    login = LoginPage(page, erp_url)
    login.abrir()
    login.iniciar_sesion(os.environ["ERP_UI_USER"], os.environ["ERP_UI_PASSWORD"])
    expect(page).not_to_have_url(re.compile(r"/login"))
    return page


@pytest.fixture(scope="session")
def browser_context_args(browser_context_args):
    """Idioma y tamano de ventana fijos: Frappe cambia su pantalla segun ambos.

    El login sale en el idioma del navegador, y con una ventana angosta el boton Create
    pasa a estar dentro de Menu. Fijarlos hace que la prueba no dependa de la maquina.
    """
    return {
        **browser_context_args,
        "locale": "es-CL",
        "viewport": {"width": 1440, "height": 900},
    }


@pytest.fixture
def api():
    """Sesion HTTP con las llaves de API: prepara y verifica datos fuera de la pantalla."""
    with requests.Session() as sesion:
        sesion.headers.update({
            "Authorization": f"token {os.environ['ERP_KEY']}:{os.environ['ERP_SECRET']}",
            "Accept": "application/json",
        })
        yield sesion


@pytest.fixture
def docs(api):
    """Crea documentos por API y los limpia al terminar, pase o falle la prueba."""
    d = Documentos(api)
    yield d
    d.limpiar()
