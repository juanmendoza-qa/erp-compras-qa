from apoyo.documentos import PO_URL, RECURSO
from pages.factura_page import FacturaCompraPage
from pages.pedido_page import PedidoCompraPage


def test_factura_desde_el_pedido_desde_la_interfaz(pagina_autenticada, erp_url, api, docs):
    # Preparacion por API: un pedido presentado de 10 unidades a 150
    pedido = docs.pedido(cantidad=10, precio=150)

    # Pasos por la pantalla: facturar el pedido completo, sin recibirlo antes
    pedido_page = PedidoCompraPage(pagina_autenticada, erp_url)
    pedido_page.abrir(pedido["name"])
    pedido_page.crear_factura()

    factura = FacturaCompraPage(pagina_autenticada)
    nombre = factura.guardar()
    docs.creados.append(("Purchase Invoice", nombre))  # para que la limpieza la cancele
    factura.presentar()

    # Verificacion: la factura quedo presentada y por pagar, y el pedido se entero
    r = api.get(f"{RECURSO}/Purchase Invoice/{nombre}")
    r.raise_for_status()
    datos = r.json()["data"]
    assert datos["docstatus"] == 1
    assert datos["status"] == "Unpaid"
    assert datos["grand_total"] == 1500

    r = api.get(f"{PO_URL}/{pedido['name']}")
    r.raise_for_status()
    assert r.json()["data"]["per_billed"] == 100
    assert r.json()["data"]["status"] == "To Receive"
