from pages.documento_page import DocumentoPage


class FacturaCompraPage(DocumentoPage):
    """Factura de compra (Purchase Invoice), interfaz en ingles."""

    ID_PANEL = "purchase-invoice-__details"
    URL_DEFINITIVA = r"/purchase-invoice/ACC-PINV-\d{4}-\d+"
