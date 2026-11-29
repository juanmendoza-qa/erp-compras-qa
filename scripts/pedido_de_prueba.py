"""Crea (y presenta) un pedido de compra de prueba, o lo cancela.

    python scripts/pedido_de_prueba.py crear
    python scripts/pedido_de_prueba.py cancelar PUR-ORD-2026-00072
    python scripts/pedido_de_prueba.py cancelar MAT-PRE-2026-00001 "Purchase Receipt"

Sirve para explorar a mano las pantallas de recepcion y factura, que
necesitan un pedido presentado. Lee ERP_URL, ERP_KEY y ERP_SECRET del .env.
"""
import os
import sys
from datetime import date, timedelta

import requests
from dotenv import load_dotenv

load_dotenv()
BASE = os.environ["ERP_URL"]
METODO = f"{BASE}/api/method"

sesion = requests.Session()
sesion.headers.update({
    "Authorization": f"token {os.environ['ERP_KEY']}:{os.environ['ERP_SECRET']}",
    "Accept": "application/json",
})


def crear():
    entrega = (date.today() + timedelta(days=7)).isoformat()
    doc = {
        "doctype": "Purchase Order",
        "supplier": "Proveedor Demo Ltda",
        "company": "Compras QA SpA",
        "schedule_date": entrega,
        "items": [{
            "item_code": "TORN-M8",
            "qty": 10,
            "rate": 150,
            "warehouse": "Stores - CQS",
            "schedule_date": entrega,
        }],
    }
    r = sesion.post(f"{METODO}/frappe.client.insert", json={"doc": doc})
    r.raise_for_status()
    r = sesion.post(f"{METODO}/frappe.client.submit", json={"doc": r.json()["message"]})
    r.raise_for_status()
    print("pedido presentado:", r.json()["message"]["name"])


def cancelar(nombre, doctype="Purchase Order"):
    r = sesion.post(f"{METODO}/frappe.client.cancel",
                    json={"doctype": doctype, "name": nombre})
    r.raise_for_status()
    print("cancelado:", doctype, nombre)


if __name__ == "__main__":
    if sys.argv[1:2] == ["crear"]:
        crear()
    elif sys.argv[1:2] == ["cancelar"] and len(sys.argv) in (3, 4):
        cancelar(*sys.argv[2:])
    else:
        sys.exit(__doc__)
