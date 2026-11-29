import os
import re

import pytest
from dotenv import load_dotenv
from playwright.sync_api import expect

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
    """El idioma del login depende del navegador; lo fijamos para que no dependa de la maquina."""
    return {**browser_context_args, "locale": "es-CL"}
