import re

from playwright.sync_api import Page, expect


class PedidoCompraPage:
    """Pedido de compra ya presentado (interfaz en ingles)."""

    def __init__(self, page: Page, base_url: str):
        self.page = page
        self.base_url = base_url
        self.boton_crear = page.get_by_role("button", name="Create", exact=True)
        # el menu visible se inserta al final del body, con rol menuitem; el texto
        # "Purchase Receipt" tambien esta en la barra lateral y en Connections
        self.opcion_recepcion = page.get_by_role("menuitem", name="Purchase Receipt")
        self.opcion_factura = page.get_by_role("menuitem", name="Purchase Invoice")

    def abrir(self, nombre: str):
        self.page.goto(f"{self.base_url}/app/purchase-order/{nombre}")
        expect(self.boton_crear).to_be_visible()

    def crear_recepcion(self):
        self._crear(self.opcion_recepcion, r"/purchase-receipt/new-purchase-receipt-")

    def crear_factura(self):
        self._crear(self.opcion_factura, r"/purchase-invoice/new-purchase-invoice-")

    def _crear(self, opcion, patron_url: str):
        self.boton_crear.click()
        opcion.click()
        expect(self.page).to_have_url(re.compile(patron_url))
