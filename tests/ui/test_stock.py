from apoyo.documentos import ARTICULO, BODEGA, EMPRESA
from pages.stock_ledger_page import StockLedgerPage, numero


def test_stock_ledger_muestra_la_recepcion(pagina_autenticada, erp_url, docs):
    # Preparacion por API: stock antes, y una recepcion de 6 de un pedido de 10
    antes = docs.stock_disponible()
    pedido = docs.pedido(cantidad=10, precio=150)
    r = docs.recibir(pedido, 6)
    assert r.status_code == 200, r.text
    recepcion = r.json()["message"]["name"]

    # Consulta por la pantalla
    ledger = StockLedgerPage(pagina_autenticada, erp_url)
    ledger.abrir(ARTICULO, BODEGA, EMPRESA)
    movimientos = ledger.movimientos()

    # El movimiento de ESTA recepcion esta en el libro, con 6 unidades de entrada
    fila = next((m for m in movimientos if m.get("Voucher #") == recepcion), None)
    assert fila is not None, f"{recepcion} no aparece en el Stock Ledger: {movimientos}"
    assert fila["Voucher Type"] == "Purchase Receipt"
    assert numero(fila["In Qty"]) == 6
    assert numero(fila["Out Qty"]) == 0

    # El saldo de la ultima fila es el de antes mas las 6 unidades (la diferencia, no un numero fijo)
    assert numero(movimientos[-1]["Balance Qty"]) == antes + 6
