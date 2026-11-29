# Exploración: recepción del pedido PUR-ORD-2026-00072

- **Fecha:** 2026-11-29
- **Entorno:** ERPNext local (`http://localhost:8080`), sesión ya iniciada.
- **Herramienta:** servidor MCP de Playwright (`browser_*`).
- **Alcance:** un ciclo real de prueba: Create > Purchase Receipt, Accepted Quantity = 6, Save y Submit. No se canceló ni eliminó nada.
- **Documento creado:** `MAT-PRE-2026-00044` (presentado, estado `To Bill`).

> Equivalente en SAP: entrada de mercancías con MIGO, movimiento 101, con referencia al pedido. El Submit equivale a contabilizar el documento.

## Estado inicial del pedido

| Dato | Valor |
|---|---|
| Estado | `To Receive and Bill` |
| % recibido (`per_received`) | 0 |
| Línea | TORN-M8, qty 10, received_qty 0 |
| Recepciones vinculadas | ninguna |

## 1. Menú Create del pedido

- **Cómo se abre:** basta un **clic** en `button "Create"`. No hace falta hover.
  - Al hacer clic, el botón pasa de `aria-expanded="false"` a `"true"`. También tiene `aria-haspopup="menu"`.
- **Qué queda visible:** un `menu` con 4 `menuitem`:
  - `Purchase Receipt`
  - `Purchase Invoice`
  - `Payment`
  - `Payment Request`
- **En el DOM:** el menú visible es un `div.es-menu[role=menu]` insertado **al final del `<body>`**, fuera del formulario. Sus opciones son `<button class="es-menu__item" role="menuitem">`.
- **Por qué falló el intento anterior:** en la página existen **tres** elementos con el texto "Purchase Receipt", y ninguno de los tres es la opción del menú:

  | Elemento | Dónde está | ¿Visible? |
  |---|---|---|
  | `a.item-anchor` | barra lateral (Buying > Purchase Receipt) | sí, pero navega a la **lista** |
  | `a.dropdown-item` (`data-label="Purchase%20Receipt"`) | `.dropdown-menu` antiguo | **no**, sigue con tamaño 0 incluso con el menú abierto |
  | `a.badge-link` | panel Connections | no |

  El menú real se genera al hacer clic, en un cuarto elemento: el `menuitem`.
- **Localizador recomendado:**

  ```
  getByRole('button', { name: 'Create' })
  getByRole('menuitem', { name: 'Purchase Receipt' })
  ```

## 2. URLs

| Momento | URL |
|---|---|
| Pedido (la ruta `/app/...` redirige) | `/desk/buying/purchase-order/PUR-ORD-2026-00072` |
| Recepción antes de guardar | `/desk/buying/purchase-receipt/new-purchase-receipt-pisyenkwyv` (sufijo aleatorio en cada intento) |
| Después de Save | `/desk/buying/purchase-receipt/MAT-PRE-2026-00044` |
| Después de Submit | `/desk/buying/purchase-receipt/MAT-PRE-2026-00044` (no cambia) |

- El título de la pestaña pasa de `New Purchase Receipt - new-purchase-receipt-...` a `Proveedor Demo Ltda - MAT-PRE-2026-00044`.
- Para una prueba: esperar la URL con una expresión regular, por ejemplo `/purchase-receipt\/MAT-PRE-\d{4}-\d{5}$/`.

## Borrador (antes de guardar)

- **Etiqueta de estado:** `Not Saved`. Internamente `status = Draft` y `docstatus = 0`.
- **Botones:** `Get Items From` y `Save`.
- **Valores copiados del pedido:**
  - Proveedor
  - Artículo TORN-M8, qty 10, rate 150
  - Bodega `Stores - CQS` (en la línea)
  - `purchase_order` = PUR-ORD-2026-00072
- **Edición de la cantidad:**
  - Se hace clic en la celda (muestra "10") y aparece `textbox "Accepted Quantity"` con el valor `10,000`.
  - Se escribe `6` y se sale del campo con Tab.
  - Se recalculan: received_qty 6, Amount 900, Total Quantity 6, Grand Total 900.
  - No aparece ningún aviso por recibir menos de lo pedido.

## 3. Después de Save

- **Aviso:** aparece "Saved".
- **Nombre definitivo:** `MAT-PRE-2026-00044`.
- **Estado:** etiqueta `Draft` (`docstatus = 0`).
- **Texto nuevo bajo la cabecera:** "Submit this document to confirm".
- **Botones:**
  - `Get Items From`
  - `Create`
  - `Preview`
  - dos botones de icono **sin nombre** (posiblemente anterior/siguiente; no verificado)
  - `Menu`
  - `Submit`
- Aparece la pestaña `Connections`.

## 4. Submit

- Al pulsar `Submit`:
  - El botón cambia a `Submitting...`.
  - Se abre un **diálogo de confirmación de la aplicación**, no un diálogo nativo del navegador.
- **Estructura del diálogo:**
  - `dialog`
    - `heading "Confirm"` (nivel 4)
    - `button "Close"`
    - texto: **"Permanently Submit MAT-PRE-2026-00044?"**
    - `button "No"`
    - `button "Yes"`
- **Después de "Yes":**
  - Estado `To Bill` (`docstatus = 1`), `per_billed = 0`.
  - Línea: qty 6, received_qty 6, stock_qty 6.
  - Botones: `View`, `Status`, `Create`, dos iconos sin nombre, `Menu`, `Cancel`. **Desaparece `Submit`.**

## 5. Pedido después de recibir 6 de 10

| Dato | Antes | Después |
|---|---|---|
| % recibido (`per_received`) | 0 | **60** |
| Estado | `To Receive and Bill` | `To Receive and Bill` (no cambia: falta recibir 4) |
| received_qty de la línea | 0 | 6 |
| % facturado | 0 | 0 |

- **Dónde se ve el porcentaje:** en la pestaña **More Info**, sección "Order Status", campo `per_received` (muestra "60%"). La cabecera del pedido **no** muestra el porcentaje.

## 6. Controles para una prueba

### Nombres accesibles y selectores

| Control | Rol + nombre accesible | Alternativa (`data-fieldname`/atributo) | Nota |
|---|---|---|---|
| Create (pedido y recepción) | `button "Create"` | — | **Repetido:** existe en el pedido y en la recepción presentada; el pedido queda oculto en el DOM al navegar dentro de la aplicación |
| Opción del menú | `menuitem "Purchase Receipt"` | — | **Repetido como texto** en la barra lateral y en Connections (ver punto 1) |
| Guardar | `button "Save"` | `button[data-label="Save"]` | mientras guarda se llama "Saving..." |
| Presentar | `button "Submit"` | `data-label="Submit"` | mientras procesa se llama "Submitting..." |
| Confirmar Submit | `dialog` > `button "Yes"` | — | acotar al `dialog`: "Yes"/"No" son genéricos |
| Estado del documento | sin rol (texto genérico) | — | textos observados: Not Saved / Draft / To Bill |
| Proveedor (cabecera) | **sin nombre**: combobox que toma como nombre su valor | `[data-fieldname="supplier"] input` | la etiqueta no está asociada al input (no hay `for`/`id`/`aria-label`) |
| Series | sin nombre | `[data-fieldname="naming_series"] select` | |
| Supplier Delivery Note | `textbox` sin nombre | `[data-fieldname="supplier_delivery_note"] input` | |
| Accepted Warehouse (cabecera) | sin nombre | `[data-fieldname="set_warehouse"] input` | **Repetido:** el mismo rótulo aparece en la columna de la tabla (`warehouse`) |
| Rejected Warehouse (cabecera) | sin nombre | `[data-fieldname="rejected_warehouse"] input` | **Repetido** en el detalle de la línea |
| Celda Accepted Quantity (antes de editar) | sin rol (texto "10") | `.grid-row[data-idx="1"] [data-fieldname="qty"]` | hay que hacer clic para que aparezca el input |
| Input Accepted Quantity (al editar) | `textbox "Accepted Quantity"` | `input[data-fieldname="qty"]` | el nombre viene del `placeholder`; formato `10,000` |
| Rejected Quantity (al editar) | `textbox "Rejected Quantity"` | `rejected_qty` | |
| Rate (al editar) | `textbox "Rate (CLP)"` | `rate` | se puede editar aunque viene del pedido |
| Amount | `textbox "Amount (CLP)"` (deshabilitado) | `amount` | calculado |
| Total Quantity | texto | `[data-fieldname="total_qty"]` | |
| % recibido (pedido) | texto, en la pestaña More Info | `[data-fieldname="per_received"]` | hay que abrir `tab "More Info"` |

### Nombres repetidos que obligan a acotar

- **"Purchase Receipt":** enlace lateral, `.dropdown-item` oculto, insignia de Connections, `menuitem` y enlace de las migas de pan.
- **"Create":** tras navegar dentro de la aplicación, el formulario anterior sigue en el DOM oculto. `getByRole` ignora lo oculto, pero un CSS como `button:has-text("Create")` puede encontrar dos.
- **"Accepted Warehouse" / "Rejected Warehouse":** aparecen en la cabecera y en la tabla.
- **"Items":** título de sección, etiqueta de la tabla y enlace del menú lateral.
- **"Add row":** está en la tabla Items y en la tabla de impuestos.
- **`data-fieldname="qty"` en la tabla:** aparece en la columna, en el área de solo lectura y en el input. Hay que acotar por fila (`data-idx`) y por tipo de elemento.
- **Iconos sin nombre:** la barra superior tiene dos botones de icono sin nombre accesible.

## 7. Lo que no se verificó

- Qué hacen los dos botones de icono sin nombre de la barra superior.
- El stock resultante en `Stores - CQS` y los asientos contables (Stock Ledger / GL).
- Validaciones del servidor:
  - recibir más de lo pedido
  - cantidad 0 o negativa
  - rechazar sin Rejected Warehouse
  - cambiar Rate respecto al pedido
- Una segunda recepción de las 4 unidades restantes y el cambio del pedido a `To Bill` al 100 %. Solo se autorizó un ciclo.
- La llamada exacta al servidor de Create > Purchase Receipt. No se revisó el tráfico de red.
- La consola muestra un error de socket.io (`Invalid origin`, 400). No afectó al flujo, pero las actualizaciones en tiempo real podrían no llegar. Conviene recargar o esperar estados en lugar de confiar en notificaciones.

## Limpieza pendiente (manual)

- `MAT-PRE-2026-00044` está presentada. Para dejar el pedido como estaba hay que **cancelarla** (Cancel), y quizás eliminarla. Lo hace el responsable del entorno.
