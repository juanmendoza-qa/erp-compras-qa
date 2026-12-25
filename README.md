# erp-compras-qa

Pruebas automatizadas del flujo de compras de ERPNext v16: pedido, recepción, factura y stock. Combina pruebas de API, pruebas de UI con Playwright y un cuadre con SQL contra la base de datos, y todo corre en un pipeline de GitHub Actions.

## Qué prueba y por qué esos casos

El flujo de compras mueve dinero y stock, así que los casos se eligieron por lo que costaría que fallaran, no por cubrir pantallas:

| Riesgo | Qué se verifica | Dónde |
|---|---|---|
| Recibir más de lo pedido o dejar el pedido mal abierto | Recepción parcial, segunda recepción que completa el pedido, rechazo de una recepción mayor a lo pedido, pedido en borrador no recibible | `tests/api/test_recepcion.py`, `test_precio_y_estados.py` |
| Pagar más de lo debido | Factura desde recepción o desde pedido no supera lo recibido ni lo pedido; la factura respeta el precio del pedido | `tests/api/test_factura.py`, `test_precio_y_estados.py` |
| Stock que no refleja la realidad | La salida descuenta, no deja stock negativo, cancelar la recepción devuelve el stock y reabre el pedido | `tests/api/test_stock.py`, `test_precio_y_estados.py` |
| Un pedido que no guarda lo que se ingresó | Cantidad y precio de la orden; un pedido confirmado no admite cambiar cantidades | `tests/api/test_cantidad_precio.py`, `test_precio_y_estados.py` |
| Cambios silenciosos en la API | Contratos (JSON Schema) de las respuestas clave | `tests/api/test_contrato.py` |
| Que la pantalla haga lo que dice | Crear orden, recibir, facturar y consultar el Stock Ledger desde la interfaz | `tests/ui/` |
| Que los números cuadren en la base de datos | Después de cada etapa del flujo: stock, montos, recepciones, facturas y contabilidad | `sql/cuadre.sql`, `tests/api/test_cuadre_sql.py` |

Un hallazgo documentado: con la configuración actual del ERP (`Purchase Receipt Required` en "No"), se puede facturar el pedido completo aunque sólo se haya recibido una parte. El test `test_factura_directa_puede_superar_lo_recibido_con_la_configuracion_actual` lo deja registrado como decisión de configuración pendiente, no como defecto (ver el [issue #4](https://github.com/juanmendoza-qa/erp-compras-qa/issues/4)).

## Cómo está diseñado

Las pruebas de UI son híbridas: la preparación de datos, la verificación y la limpieza van por API (`apoyo/documentos.py`), y por la pantalla va sólo el paso que se prueba. Así cada prueba de UI es corta y no depende de otras. Al terminar, pase o falle, los borradores se borran y los documentos presentados se cancelan (en ERPNext no se pueden borrar, así que quedan como cancelados).

- `apoyo/`: helpers compartidos entre API y UI (`Documentos`) y el cuadre con SQL.
- `pages/`: Page Objects (login, orden, pedido, recepción, factura, Stock Ledger).
- `tests/api/`, `tests/ui/`: pruebas.
- `sql/cuadre.sql`: verificaciones de cuadre.
- `docker/erp.yml`: el ERP descartable que levanta el pipeline.
- `scripts/seed_erp.py`: prepara ese ERP (empresa, proveedor, ítems, llaves de API y usuario de UI). Las contraseñas fijas de `docker/` y del seed son de un ERP local descartable.
- `scripts/`: además, `pedido_de_prueba.py` y `explorar_reglas.py` para explorar a mano.
- `docs/exploracion/`: reportes de exploración de pantallas hechos con Playwright MCP antes de automatizarlas.

## Cómo se corre

Requisitos: Python 3.13, Docker, y un ERPNext local en `http://localhost:8080` con la empresa y los datos del `seed_erp.py`. Las variables van en un `.env` que no se sube (los nombres están en `.env.example`): `ERP_URL`, `ERP_KEY`, `ERP_SECRET`, `ERP_UI_USER`, `ERP_UI_PASSWORD` y `ERP_DB_CONTAINER` (nombre del contenedor de MariaDB).

    pip install -r requirements.txt
    playwright install chromium
    pytest tests/api -v      # API y cuadre con SQL
    pytest tests/ui -v       # interfaz

El cuadre con SQL se salta solo si falta `ERP_DB_CONTAINER`. Corre `sql/cuadre.sql` dentro del contenedor de MariaDB, y la contraseña de la base la lee el propio contenedor de su entorno: nunca pasa por el código ni por la línea de comandos.

## Pipeline

`.github/workflows/pruebas.yml` levanta el ERP en Docker, siembra los datos, corre las pruebas de API (con el cuadre) y luego las de UI. Si algo falla en la UI, deja trazas y capturas de pantalla. Publica dos artefactos: `reporte` (JUnit) y `trazas-ui`. La rama `main` está protegida: se entra por PR con los checks `api` y `sonar` en verde.

## Límites conocidos

- Las pruebas de UI corren sólo en Chromium y con una ventana de 1440x900, porque Frappe cambia su pantalla según el tamaño.
- El cuadre con SQL no ha detectado descuadres en las corridas hechas hasta ahora, y todavía no se ha provocado uno a propósito para comprobar que se detecta. Hoy muestra que el ERP es consistente en esos flujos, no que cada consulta atrape cualquier error.
- Se prueba un solo proveedor, un solo almacén y dos ítems.

## Calidad de código con SonarQube

El job `sonar` corre las pruebas unitarias con cobertura y envía el análisis a SonarQube Cloud. Con `sonar.qualitygate.wait=true`, el job falla si no se cumple el quality gate por defecto (Sonar way), y es un check obligatorio para entrar a `main`. Primero lo probé en local con SonarQube Community en Docker.

- **Hallazgos:** el primer análisis en Cloud marcó 3 de seguridad (dependencias sin bloquear, instalación sin `--only-binary` y llaves de prueba en `/tmp`). Los tres se corrigieron ([issue #10](https://github.com/juanmendoza-qa/erp-compras-qa/issues/10)): la calificación de seguridad pasó de D a A.
- **Prueba del gate:** un PR con 30 líneas sin pruebas falló con 0 % de cobertura en código nuevo, cuando se exige 80 % ([PR #13](https://github.com/juanmendoza-qa/erp-compras-qa/pull/13), cerrado sin merge).
- **Cobertura:** 27,2 % al momento de escribir esto. Mide solo las pruebas unitarias sobre `apoyo/`; las de API y UI no se cuentan, y `scripts/` está excluido del cálculo.
- **Alcance:** se analizan `apoyo/`, `scripts/`, `.github/` y `tests/unit/`. No se analizan `pages/`, `tests/api/` ni `tests/ui/`.

![Primer análisis en SonarQube local](docs/sonarqube/01-cobertura.png)

## Uso de IA

El registro de qué se generó con IA, qué se descartó y por qué está en [`docs/uso-de-ia.md`](docs/uso-de-ia.md). Las convenciones y trampas del ERP para trabajar con un asistente están en [`CLAUDE.md`](CLAUDE.md).
