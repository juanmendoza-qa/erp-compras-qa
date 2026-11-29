import re

from playwright.sync_api import Page, expect


class OrdenCompraPage:
    """Formulario de orden de compra de ERPNext (interfaz en inglés)."""

    def __init__(self, page: Page, base_url: str):
        self.page = page
        self.url = f"{base_url}/app/purchase-order/new"
        self.campo_proveedor = page.locator('[data-fieldname="supplier"]').get_by_role("combobox")
        self.campo_requerido_para = page.locator('[data-fieldname="schedule_date"]').get_by_role("textbox")
        self.tabla_productos = page.locator('[data-fieldname="items"]')
        self.agregar_fila = self.tabla_productos.get_by_role("button", name="Add row")
        self.boton_guardar = page.get_by_role("button", name="Save")
        self.total = page.locator('.frappe-control[data-fieldname="total"]')

    def abrir(self):
        self.page.goto(self.url)
        expect(self.boton_guardar).to_be_visible()

    def elegir_proveedor(self, nombre: str):
        self.campo_proveedor.click()
        self.campo_proveedor.fill(nombre)
        opcion = self.page.locator('[data-fieldname="supplier"]').get_by_role("option", name=re.compile(rf"^{re.escape(nombre)}\b"))
        opcion.click()
        expect(self.campo_proveedor).to_have_value(nombre)

    def poner_fecha_requerida(self, fecha):
        """Recibe un datetime.date y lo escribe en el formato de ERPNext (dd-mm-yyyy)."""
        texto = fecha.strftime("%d-%m-%Y")
        self.campo_requerido_para.fill(texto)
        self.campo_requerido_para.press("Escape")
        expect(self.campo_requerido_para).to_have_value(texto)

    def agregar_producto(self, codigo: str, cantidad: int, precio: int, fila: int = 1):
        """Llena una fila de la tabla de productos. La fila 1 ya viene en blanco en el formulario."""
        tabla = self.tabla_productos
        # hacer clic en la celda activa la fila completa (los campos pasan a ser editables)
        tabla.locator(f'.grid-row[data-idx="{fila}"] [data-fieldname="item_code"]').first.click()
        producto = tabla.locator('input[data-fieldname="item_code"]')
        producto.click()
        producto.fill(codigo)
        tabla.get_by_role("option", name=re.compile(rf"^{re.escape(codigo)}\b")).click()
        # el servidor rellena la unidad de medida al elegir el producto
        expect(tabla.locator('input[data-fieldname="uom"]')).not_to_have_value("")
        # Tab confirma cada valor: Frappe lo pasa al formulario cuando el campo pierde el foco
        tabla.locator('input[data-fieldname="qty"]').fill(str(cantidad))
        tabla.locator('input[data-fieldname="qty"]').press("Tab")
        tabla.locator('input[data-fieldname="rate"]').fill(str(precio))
        tabla.locator('input[data-fieldname="rate"]').press("Tab")

    def guardar(self) -> str:
        """Guarda la orden y devuelve su nombre definitivo (p. ej. PUR-ORD-2026-00001)."""
        self.boton_guardar.click()
        expect(self.page).to_have_url(re.compile(r"/purchase-order/PUR-ORD-\d{4}-\d+"))
        return self.page.url.rsplit("/", 1)[-1]
