# Exploración: factura de compra desde pedido y consulta de stock

- **Fecha:** 2026-11-29
- **Entorno:** ERPNext local (`http://localhost:8080`), sesión ya iniciada.
- **Herramienta:** servidor MCP de Playwright (`browser_*`).
- **Parte A:** un ciclo real sobre `PUR-ORD-2026-00103`: Create > Purchase Invoice, cantidad sin cambios, Save y Submit.
- **Parte B:** solo lectura.
- **Documento creado:** `ACC-PINV-2026-00021` (presentado, estado `Unpaid`). No se canceló ni eliminó nada.

> Equivalente en SAP: verificación de facturas con MIRO, con referencia al pedido. ERPNext permite facturar **antes** de recibir: aquí el pedido quedó 100 % facturado y 0 % recibido.

---

## Hallazgo previo: el ancho de la ventana cambia la barra superior

- El navegador de Playwright arrancó con **735 × 730 px**. Con ese ancho:
  - El pedido mostraba solo `Search`, `Menu` y `Cancel`.
  - `button "Create"` existía en el DOM pero **oculto**.
  - Las opciones aparecían dentro de **Menu** como `Create > Purchase Invoice`.
- Con **1440 × 900** vuelven a aparecer `Update Items`, `Status` y `Create`.
- **Consecuencia para las pruebas:** hay que fijar el `viewport` en la configuración de Playwright (por ejemplo 1440×900). Si no, el mismo localizador funciona en una máquina y falla en otra.

---

# Parte A: Purchase Invoice desde el pedido

## Estado inicial del pedido PUR-ORD-2026-00103

| Dato | Valor |
|---|---|
| Estado | `To Receive and Bill` (docstatus 1) |
| % recibido / % facturado | 0 / 0 |
| Línea | TORN-M8, qty 10, rate 150, bodega `Stores - CQS` |
| Facturas vinculadas | ninguna |

## 1. Navegación y URLs

**Camino:** pedido → clic en `button "Create"` (abre `menu` con 4 `menuitem`) → `menuitem "Purchase Invoice"`. El menú es el mismo que en la recepción: Purchase Receipt, Purchase Invoice, Payment, Payment Request.

| Momento | URL |
|---|---|
| Pedido (la ruta `/app/...` redirige) | `/desk/buying/purchase-order/PUR-ORD-2026-00103` |
| Factura antes de guardar | `/desk/buying/purchase-invoice/new-purchase-invoice-rqcvekmhmo` (sufijo aleatorio) |
| Después de Save | `/desk/buying/purchase-invoice/ACC-PINV-2026-00021` |
| Después de Submit | `/desk/buying/purchase-invoice/ACC-PINV-2026-00021` (no cambia) |

- Serie: `ACC-PINV-.YYYY.-`.
- Expresión regular sugerida: `/purchase-invoice\/ACC-PINV-\d{4}-\d{5}$/`.

## 2. Campos

### Obligatorios de cabecera (todos rellenados solos)

| Campo | data-fieldname | Valor | Visible |
|---|---|---|---|
| Series | `naming_series` | `ACC-PINV-.YYYY.-` | sí |
| Supplier | `supplier` | Proveedor Demo Ltda | sí |
| Posting Date | `posting_date` | 29-11-2026 (solo lectura) | sí |
| Items | `items` | 1 línea | sí |
| Credit To | `credit_to` | `Creditors - CQS` | **oculto** |

### Rellenados solos sin ser obligatorios
- `due_date` = 29-11-2026 (igual a la fecha de contabilización).
- `currency` = CLP.
- `company` = Compras QA SpA.
- `is_paid` = 0.
- `update_stock` = 0.
- 1 fila de plan de pagos (`payment_schedule`).

### Vacíos opcionales
- `bill_no` (Supplier Invoice No)
- `bill_date` (Supplier Invoice Date)
- `set_warehouse`

`bill_no` corresponde al número de factura del proveedor (en SAP, el campo "Referencia" de MIRO).

### Tabla `items`

Columnas visibles: Item, Accepted Qty \*, Rate (CLP) \*, Amount (CLP) \*. Al hacer clic en la celda, el modo edición muestra:

| Columna | data-fieldname | Rol + nombre (en edición) | ¿Editable? | Valor |
|---|---|---|---|---|
| Item | `item_code` | `combobox "Item"` | sí | TORN-M8 |
| Accepted Qty | `qty` | `textbox "Accepted Qty"` | sí | `10,000` |
| Rate (CLP) | `rate` | `textbox "Rate (CLP)"` | sí (aunque viene del pedido) | `150,00` |
| Amount (CLP) | `amount` | `textbox "Amount (CLP)"` | **no** (deshabilitado) | `1.500,00` |

- **Datos ocultos de la línea:**
  - `purchase_order` = PUR-ORD-2026-00103
  - `po_detail` (enlace a la línea del pedido)
  - `expense_account` = `Stock Received But Not Billed - CQS`
  - `warehouse` = Stores - CQS
  - sin `purchase_receipt`
- **Diferencias de nombres con la recepción:** aquí la columna se llama **"Accepted Qty"**, en la recepción **"Accepted Quantity"**. El artículo es **"Item"** aquí e **"Item Code"** allá.

## 3. Barra superior, diálogo y estado

| Momento | Estado (etiqueta) | Botones |
|---|---|---|
| Borrador | `Not Saved` | `Get Items From`, `Save` |
| Tras Save | `Draft` (docstatus 0) | `Preview`, `Get Items From`, 2 iconos **sin nombre**, `Menu`, `Submit` |
| Tras Submit | **`Unpaid`** (docstatus 1) | `Create`, `View`, 2 iconos sin nombre, `Menu`, `Cancel` |

- Tras Save la factura **no** muestra `Create`; la recepción sí lo mostraba.
- **Diálogo al pulsar Submit** (diálogo de la aplicación, no nativo del navegador):
  - `dialog`
    - `heading "Confirm"` (nivel 4)
    - `button "Close"`
    - texto: **"Permanently Submit ACC-PINV-2026-00021?"**
    - `button "No"`
    - `button "Yes"`
- Es el mismo patrón que en la recepción, así que puede ser un helper común en las pruebas.
- **Estado final:**
  - `Unpaid`, `outstanding_amount` = 1.500.
  - `update_stock` = 0.
  - No generó movimientos de stock: 0 registros de Stock Ledger con este documento.

## 4. Pedido después de facturar

| Dato | Antes | Después |
|---|---|---|
| % facturado (`per_billed`) | 0 | **100** |
| % recibido (`per_received`) | 0 | 0 |
| Estado | `To Receive and Bill` | **`To Receive`** |
| `billed_amt` de la línea | 0 | 1.500 |

- Ambos porcentajes están en la pestaña **More Info**, sección "Order Status": `per_billed` muestra "100%" y `per_received` "0%".
- El estado del pedido se ve en la etiqueta de la cabecera.

## 5. Ids de los paneles y formulario oculto

- **Panel Details de la factura:** `#purchase-invoice-__details`.
- **Otros paneles de la factura:**
  - `purchase-invoice-payments_tab`
  - `purchase-invoice-address_and_contact_tab`
  - `purchase-invoice-terms_tab`
  - `purchase-invoice-more_info_tab`
  - `purchase-invoice-connections_tab`
- **Sí, el formulario del pedido queda oculto en el DOM:**
  - Con la factura abierta existen dos contenedores: `[data-page-route="Purchase Order"]` (oculto) y `[data-page-route="Purchase Invoice"]` (visible).
  - Los paneles `#purchase-order-__details`, `purchase-order-more_info_tab`, etc. siguen presentes y ocultos.
  - **Consecuencia:** un selector CSS sin acotar (por ejemplo `.frappe-control[data-fieldname="supplier"]`) encuentra dos elementos. Hay que acotar por `[data-page-route="Purchase Invoice"]` o por `#purchase-invoice-__details`. `getByRole` ignora lo oculto, pero CSS no.

## 6. Controles para una prueba (Parte A)

| Control | Rol + nombre accesible | Alternativa | Nota |
|---|---|---|---|
| Abrir menú del pedido | `button "Create"` | — | **Repetido:** también existe en la factura presentada y en el formulario oculto del pedido; solo visible con viewport ancho |
| Opción del menú | `menuitem "Purchase Invoice"` | — | **Repetido como texto:** enlace lateral "Purchase Invoice", migas de pan, Connections, `.dropdown-item` oculto y `Create > Purchase Invoice` dentro de Menu |
| Guardar | `button "Save"` | `button[data-label="Save"]` | "Saving..." mientras procesa |
| Presentar | `button "Submit"` | `data-label="Submit"` | |
| Confirmar | `dialog` > `button "Yes"` | — | acotar al dialog |
| Estado del documento | texto sin rol | — | Not Saved / Draft / Unpaid |
| Proveedor | **sin nombre** (la etiqueta no está asociada) | `[data-fieldname="supplier"] input` | |
| Supplier Invoice No | sin nombre | `[data-fieldname="bill_no"] input` | |
| Due Date | sin nombre | `[data-fieldname="due_date"] input` | |
| Celda cantidad | texto sin rol → al hacer clic, `textbox "Accepted Qty"` | `.grid-row[data-idx="1"] .grid-static-col[data-fieldname="qty"]` | nombre tomado del placeholder |
| Rate | `textbox "Rate (CLP)"` (en edición) | `rate` | |
| Amount | `textbox "Amount (CLP)"` deshabilitado | `amount` | |
| Grand Total | texto | `[data-fieldname="grand_total"]` | |
| Outstanding | texto | `[data-fieldname="outstanding_amount"]` | |
| % facturado (pedido) | texto en `tab "More Info"` | `[data-fieldname="per_billed"]` | |

**Nombres repetidos dentro de la factura:**
- "Items": sección, tabla y menú lateral.
- "Add row": tabla Items y tabla de impuestos.
- `data-fieldname="qty"`: hasta 3 veces por celda.
- Dos botones de icono sin nombre en la barra.

---

# Parte B: stock de TORN-M8 en "Stores - CQS" (solo lectura)

## Valor de referencia (base de datos, solo lectura)

- **Tabla Bin de TORN-M8 / Stores - CQS:**
  - `actual_qty` = **0**
  - `ordered_qty` = 110
  - `projected_qty` = 110
  - `reserved_qty` = 0
- **Stock Ledger Entry:** **0 movimientos activos**. Todos los movimientos de TORN-M8 están cancelados (`is_cancelled = 1`), cada uno con su contrapartida.
  - Incluye `MAT-PRE-2026-00044`, que ahora está **Cancelled**.
  - También varias recepciones `MAT-PRE-2026-00037…00057` y entradas `MAT-STE-...`.
- Por eso la cantidad actual es 0 en todas las vías.

## 1 y 2. Vías evaluadas

### a) Informe Stock Balance: **no se pudo consultar sin crear un documento**

- **URL:** `/app/query-report/Stock Balance`, que redirige a `/desk/stock/query-report/Stock%20Balance?company=...&from_date=...&to_date=...&valuation_field_type=Currency&include_zero_stock_items=1`.
- **Filtros:**
  - `item_code` ("Items", MultiSelectList)
  - `warehouse` ("Warehouses", MultiSelectList)
  - `company`, `from_date` / `to_date` (obligatorios)
  - `include_zero_stock_items` (venía marcado)
- **Es un informe en segundo plano (Prepared Report).** La pantalla muestra:
  - "This is a background report"
  - "Set the filters and generate a new one."
  - el botón **`Generate New Report`**
- Generarlo **crea un documento `Prepared Report`** en el servidor y lo procesa una cola de tareas. No se pulsó, porque la parte B es de solo lectura. No existen informes preparados anteriores de Stock Balance.
- **Columna de cantidad:** no se vio, porque no hubo datos. En ERPNext suele ser "Balance Qty" (`bal_qty`), pero está **sin verificar**.
- **Cantidad mostrada:** ninguna (0 filas).

### b) Informe Stock Ledger: **funciona en solo lectura**

- **URL:** `/app/query-report/Stock Ledger`, que redirige a `/desk/stock/query-report/Stock%20Ledger?...`.
- **No** es un informe en segundo plano: ejecuta al momento (aprox. 0,01–0,04 s).
- **Filtrar desde la interfaz:**
  1. Clic en `.page-form [data-fieldname="item_code"] .form-control[data-toggle="dropdown"]`.
  2. Escribir en el input de búsqueda interno.
  3. Clic en `.selectable-item[data-value="TORN-M8"]`.
  4. Lo mismo con `warehouse`. **Ojo:** el `data-value` va codificado: `Stores%20-%20CQS`.
- **Filtrar por URL** (verificado): basta con navegar a

  ```
  /app/query-report/Stock Ledger?company=Compras+QA+SpA&from_date=2026-10-29&to_date=2026-11-29&warehouse=%5B%22Stores+-+CQS%22%5D&item_code=%5B%22TORN-M8%22%5D
  ```

  Los filtros quedan aplicados y el informe ejecuta una sola vez.
- **Columna de cantidad:** **"Balance Qty"** (`qty_after_transaction`). También están "In Qty" y "Out Qty".
- **Cantidad mostrada:** 1 fila **"Opening"** con Balance Qty **`0,000`**.
- **Cómo leer el saldo:** el saldo actual es el Balance Qty de la **última** fila, siempre que `to_date` sea hoy. La fila "Opening" es el saldo anterior a `from_date`, al estilo del saldo inicial de MB51/MB5B en SAP.

### c) Ficha del artículo TORN-M8

- **URL:** `/app/item/TORN-M8`, que redirige a `/desk/stock/item/TORN-M8#details`.
- **Dónde está el dato:** pestaña **`tab "Inventory"`** (URL `#inventory_section`), bloque `.stock-levels`. Hay una fila por bodega: "Stores - CQS | TORN-M8 (Tornillo M8) | 0 | 0 (110) | Add".
- **Columna de cantidad:** no tiene cabecera de texto. Los números se identifican por el atributo `title`:
  - `title="Reserved Stock"` → 0
  - `title="Reserved Qty"` → 0
  - `title="Actual Qty 0 / Waiting Qty 110"` → texto `0 (110)`: **0 en stock** y 110 en camino (pedidos abiertos).
  - El botón `Add` lleva `data-actual_qty="0"`.
- **No pulsar `Add`:** abre la creación de un movimiento de stock.
- **Filtros:** ninguno. La ficha ya corresponde al artículo; la bodega se distingue por la fila (`a[data-type="warehouse"][data-name="Stores - CQS"]`).
- **Cantidad mostrada:** **0** (Waiting 110).

### Comparación

| Vía | Cantidad | ¿Coincide con Bin (0)? |
|---|---|---|
| Stock Balance | no consultable sin generar | — |
| Stock Ledger | 0 (Balance Qty de "Opening") | sí |
| Ficha del artículo | 0 (Actual Qty) | sí |

## 3. Vía recomendada para automatizar: **Stock Ledger**

**Por qué:**
- Es de solo lectura y no crea documentos (Stock Balance sí).
- Acepta filtros por URL, lo que da una prueba rápida y estable.
- Tiene columnas con nombre.
- Muestra el **movimiento** (voucher), además del saldo, así que la prueba puede comprobar que *esa* recepción sumó *esas* unidades.

**Alternativa descartada:** la ficha del artículo es más sencilla de leer, pero el número está en un atributo `title` sin cabecera, mezclado con "Waiting Qty", y es frágil.

### Controles

| Control | Rol + nombre accesible | Alternativa |
|---|---|---|
| Filtro Items | **sin rol ni nombre** (div con `data-toggle="dropdown"`; su texto inicial es "Items") | `.page-form .frappe-control[data-fieldname="item_code"] .form-control` |
| Buscar dentro del filtro | input sin nombre | `[data-fieldname="item_code"] .dropdown-input-wrapper input` |
| Opción | sin rol | `.selectable-item[data-value="TORN-M8"]` |
| Filtro Warehouses | igual que Items | `[data-fieldname="warehouse"]` (`data-value="Stores%20-%20CQS"`) |
| From / To Date | `textbox "From Date"` / `textbox "To Date"` | `from_date` / `to_date` |
| Company | `combobox "Company"` | `company` |
| Cabecera de columna | `generic "Balance Qty"` (no hay roles de tabla) | `.dt-cell--header` con texto "Balance Qty" (hoy `data-col-index="7"`) |
| Celda de saldo | `generic` con el texto `0,000` | `.dt-scrollable .dt-cell--col-7.dt-cell--row-N` (N = última fila) |
| Filtro de columna | `textbox "Filter based on Balance Qty"` | — |

- **Nombres repetidos:** "Items" y "Warehouses" aparecen como filtros y en el menú lateral. "Warehouse" también es una columna de la tabla.
- **Recomendación:** obtener el índice de "Balance Qty" desde la cabecera en lugar de fijar `col-7`, porque cambia si se añaden o quitan columnas.

### Señal de "terminó de cargar"

- **Cada cambio de filtro lanza una petición** `GET /api/method/frappe.desk.query_report.run?report_name=Stock%20Ledger&filters=...`.
  - Al elegir artículo y luego bodega hubo **2 ejecuciones seguidas**.
  - Con la URL con filtros hubo **1** sola.
- **Señal fiable:** esperar la respuesta 200 de `query_report.run` cuyo parámetro `filters` contenga *ambos* filtros. Después, esperar que la tabla muestre la fila.
  - Si solo se espera "que aparezca una fila", se puede leer el resultado de la **primera** ejecución (solo artículo), que no es el correcto.
- **Señal visual secundaria:** el pie `.report-footer` se actualiza con "Execution Time: … sec".
- **Retraso observado:** muy bajo (≤ 0,04 s en el servidor). No se midió el tiempo de pintado en pantalla.

## 4. Lo que no se verificó

- **Stock Balance con datos:** no se generó el Prepared Report (crearía un documento). La columna de cantidad y el tiempo de la cola quedan sin verificar.
- **Cantidades distintas de 0:** todo el stock histórico de TORN-M8 está cancelado. No se vio cómo se muestran varias filas en Stock Ledger ni que el saldo de la última fila coincida con la ficha cuando hay stock.
- **Qué hacen los dos botones de icono sin nombre** de la barra superior.
- **Asientos contables de la factura** (GL Entry) y su efecto en cuentas por pagar.
- **Comportamiento con `update_stock = 1`** (factura que también recibe mercancía).
- **Errores de consola:**
  - Persiste `Error connecting to socket.io: Invalid origin` (400) en cada carga. No afectó al flujo.
  - Hubo también 2 errores provocados por una consulta de exploración propia (lectura de la configuración del informe "Report" desde la consola). No cambió nada.
- **Tamaño de ventana:** el viewport se cambió a 1440×900 para ver el botón Create. No se probó el flujo completo en vista estrecha (vía Menu > Create > Purchase Invoice).

## Limpieza pendiente (manual)

- `ACC-PINV-2026-00021` está presentada (`Unpaid`). Para devolver el pedido a 0 % facturado hay que **cancelarla** (Cancel). Lo hace el responsable del entorno.
