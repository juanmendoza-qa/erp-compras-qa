"""Prepara un ERPNext recién creado: empresa, proveedor, ítems, llaves de API y usuario de UI.

El pipeline copia este archivo dentro del contenedor y lo ejecuta con:
    bench --site frontend execute frappe.seed_qa.run
Es idempotente: si algo ya existe, no lo vuelve a crear.
"""
import os
import secrets
from datetime import date

import frappe
from frappe.desk.page.setup_wizard.setup_wizard import setup_complete

EMPRESA = "Compras QA SpA"
ABREVIATURA = "CQS"
PROVEEDOR = "Proveedor Demo Ltda"
ITEMS = ["TORN-M8", "TUER-M8"]
SALIDA = os.path.expanduser("~/seed_qa.env")
USUARIO_UI = "qa-ui@example.com"
ROLES_UI = [
    "System Manager",
    "Purchase Manager",
    "Purchase User",
    "Stock Manager",
    "Stock User",
    "Accounts Manager",
    "Accounts User",
]


def crear_empresa():
    if frappe.get_all("Company"):
        print("La empresa ya existe")
        return
    hoy = date.today()
    setup_complete({
        "language": "english",
        "country": "Chile",
        "currency": "CLP",
        "timezone": "America/Santiago",
        "full_name": "Admin QA",
        "email": "admin-qa@example.com",
        "password": "QA-Admin-2026!",  # solo para este ERP descartable; el pipeline no la usa
        "company_name": EMPRESA,
        "company_abbr": ABREVIATURA,
        "company_tagline": "QA",
        "fy_start_date": f"{hoy.year}-01-01",
        "fy_end_date": f"{hoy.year}-12-31",
        "chart_of_accounts": "Standard",
        "domains": ["Distribution"],
    })
    frappe.db.commit()
    print("Asistente de configuración completado")


def primer_grupo(doctype):
    return frappe.db.get_value(doctype, {"is_group": 0}, "name")


def crear(doctype, filtros, datos):
    if frappe.db.exists(doctype, filtros):
        print(f"{doctype} ya existe")
        return
    frappe.get_doc({"doctype": doctype, **datos}).insert(ignore_permissions=True)
    print(f"{doctype} creado")


def crear_llaves():
    from frappe.core.doctype.user.user import generate_keys

    secreto = generate_keys("Administrator")["api_secret"]
    frappe.db.commit()
    clave = frappe.db.get_value("User", "Administrator", "api_key")
    from frappe.utils.password import get_decrypted_password

    guardado = get_decrypted_password("User", "Administrator", "api_secret", raise_exception=False)
    if guardado != secreto:
        raise RuntimeError("El secreto de la llave de API no se puede descifrar")
    with open(SALIDA, "w", opener=lambda ruta, flags: os.open(ruta, flags, 0o600)) as archivo:
        archivo.write(f"ERP_KEY={clave}\nERP_SECRET={secreto}\n")
    print("Llaves de API generadas")


def crear_usuario_ui():
    """Usuario con contraseña para las pruebas de UI; la contraseña es nueva en cada ejecución."""
    from frappe.utils.password import update_password

    if not frappe.db.exists("User", USUARIO_UI):
        frappe.get_doc({
            "doctype": "User",
            "email": USUARIO_UI,
            "first_name": "QA UI",
            "send_welcome_email": 0,
            "enabled": 1,
        }).insert(ignore_permissions=True)
        print("Usuario de UI creado")
    frappe.get_doc("User", USUARIO_UI).add_roles(*ROLES_UI)
    clave = secrets.token_urlsafe(18)
    update_password(USUARIO_UI, clave)
    frappe.db.commit()
    with open(SALIDA, "a") as archivo:
        archivo.write(f"ERP_UI_USER={USUARIO_UI}\nERP_UI_PASSWORD={clave}\n")
    print("Contraseña del usuario de UI generada")


def run():
    frappe.set_user("Administrator")
    crear_empresa()
    crear("Supplier", {"supplier_name": PROVEEDOR}, {
        "supplier_name": PROVEEDOR,
        "supplier_group": primer_grupo("Supplier Group"),
    })
    for codigo in ITEMS:
        crear("Item", {"item_code": codigo}, {
            "item_code": codigo,
            "item_name": codigo,
            "item_group": primer_grupo("Item Group"),
            "stock_uom": "Nos",
            "is_stock_item": 1,
        })
    frappe.db.commit()
    crear_llaves()
    crear_usuario_ui()
