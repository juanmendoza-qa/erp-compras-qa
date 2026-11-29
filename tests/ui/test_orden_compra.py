from datetime import date, timedelta

from playwright.sync_api import expect

from pages.orden_compra_page import OrdenCompraPage


def test_crear_orden_de_compra_desde_la_interfaz(pagina_autenticada, erp_url, docs):
    orden = OrdenCompraPage(pagina_autenticada, erp_url)
    orden.abrir()
    orden.elegir_proveedor("Proveedor Demo Ltda")
    orden.poner_fecha_requerida(date.today() + timedelta(days=7))
    orden.agregar_producto("TORN-M8", cantidad=10, precio=150)

    nombre = orden.guardar()
    docs.creados.append(("Purchase Order", nombre))  # se borra al terminar

    assert nombre.startswith("PUR-ORD-")

    expect(orden.total).to_contain_text("1.500,00")
