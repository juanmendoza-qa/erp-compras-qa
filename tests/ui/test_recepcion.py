from apoyo.documentos import PO_URL, RECURSO
from pages.pedido_page import PedidoCompraPage
from pages.recepcion_page import RecepcionCompraPage


def test_recepcion_parcial_desde_la_interfaz(pagina_autenticada, erp_url, api, docs):
    # Preparacion por API: un pedido presentado de 10 unidades
    pedido = docs.pedido(cantidad=10, precio=150)

    # Pasos por la pantalla: recibir 6 de las 10
    pedido_page = PedidoCompraPage(pagina_autenticada, erp_url)
    pedido_page.abrir(pedido["name"])
    pedido_page.crear_recepcion()

    recepcion = RecepcionCompraPage(pagina_autenticada)
    recepcion.poner_cantidad_recibida(6)
    nombre = recepcion.guardar()
    docs.creados.append(("Purchase Receipt", nombre))  # para que la limpieza la cancele
    recepcion.presentar()

    # Verificacion: la recepcion quedo presentada y el pedido se entero
    r = api.get(f"{RECURSO}/Purchase Receipt/{nombre}")
    r.raise_for_status()
    assert r.json()["data"]["docstatus"] == 1
    assert r.json()["data"]["status"] == "To Bill"

    r = api.get(f"{PO_URL}/{pedido['name']}")
    r.raise_for_status()
    assert r.json()["data"]["per_received"] == 60
    assert r.json()["data"]["status"] == "To Receive and Bill"
