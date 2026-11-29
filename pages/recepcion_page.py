from playwright.sync_api import Page, expect

from pages.documento_page import DocumentoPage


class RecepcionCompraPage(DocumentoPage):
    """Recepcion de compra (Purchase Receipt), interfaz en ingles."""

    ID_PANEL = "purchase-receipt-__details"
    URL_DEFINITIVA = r"/purchase-receipt/MAT-PRE-\d{4}-\d+"

    def __init__(self, page: Page):
        super().__init__(page)
        self.tabla_productos = self.detalles.locator('[data-fieldname="items"]')
        self.total_cantidad = self.detalles.locator('.frappe-control[data-fieldname="total_qty"]')

    def poner_cantidad_recibida(self, cantidad: int, fila: int = 1):
        """La celda es texto hasta que se hace clic; recien ahi aparece el input."""
        expect(self.detalles).to_be_visible()
        celda = self.tabla_productos.locator(f'.grid-row[data-idx="{fila}"] [data-fieldname="qty"]')
        celda.click()
        campo = self.tabla_productos.locator('input[data-fieldname="qty"]')
        campo.fill(str(cantidad))
        campo.press("Tab")
        # ERPNext recalcula al salir del campo: esperamos ese recalculo, no un sleep
        expect(self.total_cantidad).to_contain_text(str(cantidad))
