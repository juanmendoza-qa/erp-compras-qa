# erp-compras-qa

Pruebas automatizadas del flujo de compras de ERPNext v16 (pedido, recepción, factura, stock): API con `requests` y UI con Playwright. El ERP corre en local con `frappe_docker` en `http://localhost:8080` y en CI con `docker/erp.yml`.

## Cómo trabajar aquí

- Responde en español. Los comandos son de PowerShell, con la ruta del repositorio o `git -C <ruta>`.
- Nunca pegues en el chat ni escribas en archivos versionados llaves, contraseñas o valores de `.env`. Las únicas contraseñas fijas del repo (`docker/erp.yml` y `scripts/seed_erp.py`) son de un ERP descartable que sólo existe en el pipeline o en local. Las credenciales salen de variables de entorno (`ERP_URL`, `ERP_KEY`, `ERP_SECRET`, `ERP_UI_USER`, `ERP_UI_PASSWORD`).
- `main` está protegido: todo cambio entra por rama y PR, con el check obligatorio `pruebas / api` en verde.
- Commits en español con prefijo (`feat`, `fix`, `test`, `ci`, `docs`, `chore`). Agrega rutas específicas con `git add`, nunca `git add .`.
- No menciones a empleadores en ningún archivo del repositorio: es público.
- Ejecuta los tests antes de subir: `pytest tests/api` (31 pruebas, incluye el cuadre con SQL) y `pytest tests/ui` (4 pruebas).

## Estructura

- `apoyo/documentos.py`: clase `Documentos` y constantes compartidas (empresa, bodega, artículo). La usan los tests de API y de UI.
- `pages/`: Page Objects. `DocumentoPage` es la base de recepción y factura; cada una apunta a su panel por id.
- `tests/api/` y `tests/ui/`: pruebas. Los datos de preparación y la verificación van por API; por la pantalla sólo va el paso que se prueba.
- `scripts/seed_erp.py`: prepara el ERP de CI (empresa, proveedor, ítems, llaves de API y el usuario de UI con contraseña aleatoria).
- `docs/exploracion/`: reportes de exploración hechos con Playwright MCP.
- `sondas/`, `.auth/`, `.playwright-mcp/` están ignorados por git: son desechables.

## Trampas de ERPNext y Playwright (ya nos costaron tiempo)

- **Idioma y tamaño de ventana:** el login sale en el idioma del navegador y con una ventana angosta el botón Create queda dentro de Menu. Los tests fijan `locale="es-CL"` y viewport 1440x900 en `browser_context_args`.
- **URLs:** el escritorio usa `/desk/...`; `/app/...` redirige. Los Page Objects navegan por `/app/...` y esperan la redirección; las aserciones de URL deben usar `/desk/`.
- **Selectores:** los campos de cabecera no tienen nombre accesible, se ubican con `data-fieldname`. En las tablas, el propio input lleva el `data-fieldname`.
- **Filas de tabla:** una fila es texto estático hasta que se hace clic en ella. La fila 1 de un documento nuevo ya existe en blanco: se llena, no se agrega otra.
- **Confirmar valores:** Frappe pasa un valor al formulario cuando el campo pierde el foco. Después de `fill` en cantidad o precio, termina con `Tab`; si no, al guardar puede quedar el valor automático.
- **Desplegables:** cada opción trae una segunda línea (por ejemplo el grupo del proveedor), y el nombre accesible incluye todo. Busca por prefijo con `re.compile(rf"^{re.escape(texto)}\b")`, no con `exact=True`.
- **Formularios ocultos:** la SPA deja el formulario anterior oculto en el DOM, con sus propios campos. Ancla los localizadores al panel del documento (`#purchase-receipt-__details`, `#purchase-invoice-__details`; para el pedido sería `#purchase-order-__details`) y espera que sea visible. Recepción y factura ya lo hacen; los Page Objects de orden y pedido buscan en toda la página.
- **Formato de números y fechas:** `1.500,00` y `dd-mm-aaaa`.
- **Stock Balance** es un reporte en segundo plano: no lo uses. Stock Ledger corre al instante y acepta filtros por URL.
- **Documentos presentados** no se borran, se cancelan; la recepción y la factura se cancelan antes que el pedido. `Documentos.limpiar()` ya lo hace en ese orden.
- **Permisos del usuario de UI:** necesita roles de compras, stock y contabilidad. Con sólo `System Manager` el ERP responde "Page purchase-order not found".
- **Resolución de localizadores:** Playwright resuelve el elemento una vez y reintenta sobre ese mismo; si ese elemento pasa a estar oculto, el reintento se atasca. Anclar al panel visible lo evita.
- **Errores inofensivos:** el error de consola de socket.io "Invalid origin" no afecta las pruebas.
- **`test-results/`:** pytest-playwright la vacía en cada corrida, no guardes ahí cosas que quieras conservar.

## CI

- `.github/workflows/pruebas.yml`: levanta el ERP, siembra datos, corre `tests/api` y luego `tests/ui` (con trazas y capturas si algo falla).
- Las pruebas de UI corren aunque las de API fallen, y un fallo de UI deja el check en rojo.
- Artefactos: `reporte` (JUnit) y `trazas-ui` (trazas y capturas de los tests fallidos).
- Para diagnosticar un fallo: `gh run view <id> --log-failed` y `gh run download <id> --name trazas-ui --dir sondas\ci-trazas`.
