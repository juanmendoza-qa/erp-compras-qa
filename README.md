\# erp-compras-qa



Pruebas automatizadas del flujo de compras de un ERP: orden de compra, recepción, factura y stock.



\## Sistema bajo prueba



ERPNext v16, levantado en local con Docker.



\## Estado actual



Etapa de estrategia de pruebas. El repositorio todavía no contiene pruebas automatizadas; la estrategia se documentará en `docs/estrategia-de-pruebas.md`.

## Pruebas de UI (Playwright)

Requisitos: ERP levantado en local y un usuario de prueba en `.env`
(`ERP_UI_USER` y `ERP_UI_PASSWORD`; los nombres están en `.env.example`).

    pip install -r requirements.txt
    playwright install chromium
    pytest tests/ui -v

Los Page Objects están en `pages/`. Cada corrida crea una orden de compra
en borrador en el ERP. La sesión guardada de Playwright (`.auth/`) no se sube.
