from playwright.sync_api import Page


class LoginPage:
    """Pantalla de login de ERPNext (interfaz en español)."""

    def __init__(self, page: Page, base_url: str):
        self.page = page
        self.url = f"{base_url}/login"
        self.campo_correo = page.get_by_role("textbox", name="Correo electrónico")
        self.campo_clave = page.get_by_role("textbox", name="Contraseña")
        self.boton_continuar = page.get_by_role("button", name="Continuar")

    def abrir(self):
        self.page.goto(self.url)

    def iniciar_sesion(self, usuario: str, clave: str):
        self.campo_correo.fill(usuario)
        self.campo_clave.fill(clave)
        self.boton_continuar.click()
