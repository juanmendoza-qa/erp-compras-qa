import re

from playwright.sync_api import Page, expect


class DocumentoPage:
    """Base de los documentos de compra que se guardan y se presentan (Save, Submit, Yes).

    Cada documento declara el id de su panel Details y el patron de su URL ya guardada.
    """

    ID_PANEL = ""        # p. ej. "purchase-receipt-__details"
    URL_DEFINITIVA = ""  # expresion regular de la URL con el nombre definitivo

    def __init__(self, page: Page):
        self.page = page
        # Frappe es una app de una sola pagina: al pasar de un documento a otro, el anterior
        # queda oculto en el DOM, con sus mismas filas y campos. Todo se busca dentro del panel
        # propio de este documento (su id lo da el doctype), nunca en la pagina entera.
        self.detalles = page.locator(f"#{self.ID_PANEL}")
        self.boton_guardar = page.get_by_role("button", name="Save", exact=True)
        self.boton_presentar = page.get_by_role("button", name="Submit", exact=True)
        self.boton_cancelar = page.get_by_role("button", name="Cancel", exact=True)
        # "Yes" y "No" son nombres genericos: se acotan al dialogo de confirmacion
        self.boton_si = page.get_by_role("dialog").get_by_role("button", name="Yes")

    def guardar(self) -> str:
        """Guarda el documento y devuelve su nombre definitivo."""
        # sin esto, el clic puede caer sobre el documento anterior, que todavia se ve
        expect(self.detalles).to_be_visible()
        self.boton_guardar.click()
        expect(self.page).to_have_url(re.compile(self.URL_DEFINITIVA))
        return self.page.url.rsplit("/", 1)[-1]

    def presentar(self):
        """Submit + confirmacion. Al terminar, Submit desaparece y aparece Cancel."""
        self.boton_presentar.click()
        self.boton_si.click()
        expect(self.boton_cancelar).to_be_visible()
