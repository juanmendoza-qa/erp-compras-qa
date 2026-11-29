"""El stock y los montos cuadran en la base de datos despues de cada etapa del flujo de compras."""
import pytest

from apoyo import cuadre
from apoyo.documentos import METODO

pytestmark = pytest.mark.skipif(
    not cuadre.contenedor(), reason="falta ERP_DB_CONTAINER (contenedor de MariaDB)"
)


def cuadrar(etapa):
    descuadres, cobertura = cuadre.ejecutar()
    assert len(descuadres) == 7, f"{etapa}: esperaba 7 verificaciones, hubo {len(descuadres)}"
    malos = {nombre: n for nombre, n in descuadres.items() if n != 0}
    assert not malos, f"{etapa}: no cuadra -> {malos}"
    return cobertura


def cancelar(api, doctype, nombre):
    r = api.post(f"{METODO}/frappe.client.cancel", json={"doctype": doctype, "name": nombre})
    assert r.ok, r.text


def test_cuadre_despues_de_cada_flujo(api, docs):
    # Pedido presentado
    pedido = docs.pedido(cantidad=10, precio=150)
    assert cuadrar("pedido")["pedidos_presentados"] >= 1

    # Recepcion parcial: 6 de las 10
    r = docs.recibir(pedido, 6)
    assert r.ok, r.text
    recepcion = r.json()["message"]
    cobertura = cuadrar("recepcion")
    assert cobertura["recepciones_presentadas"] >= 1
    assert cobertura["movimientos_vigentes"] >= 1
    assert cobertura["lineas_con_recepcion"] >= 1  # el check 3 compara recibido real, no 0 contra 0

    # Factura generada desde la recepcion
    r = docs.facturar_recepcion(recepcion)
    assert r.ok, r.text
    factura = r.json()["message"]
    cobertura = cuadrar("factura")
    assert cobertura["facturas_presentadas"] >= 1
    assert cobertura["lineas_facturadas"] >= 1  # el check 4 compara facturado real, no 0 contra 0
    assert cobertura["comprobantes_contables"] >= 1

    # Cancelacion: primero la factura y luego la recepcion
    cancelar(api, "Purchase Invoice", factura["name"])
    cancelar(api, "Purchase Receipt", recepcion["name"])
    assert cuadrar("cancelacion")["recepciones_canceladas"] >= 1
