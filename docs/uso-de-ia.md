# Uso de IA en este proyecto

Este registro cubre la automatización de UI con Playwright, el pipeline, el cuadre con SQL y el cierre del proyecto. Las herramientas fueron Claude (conversación y Claude Code) y el servidor MCP de Playwright.

## Qué se generó con IA

- Borradores de Page Objects, pruebas de UI y los helpers compartidos entre API y UI (`apoyo/documentos.py`).
- Los cambios del pipeline: instalación de Chromium, paso de UI, trazas y capturas como artefacto.
- El usuario de UI del seed con contraseña aleatoria y las consultas de `sql/cuadre.sql`, junto con su ejecutor.
- Reportes de exploración de las pantallas de recepción, factura y Stock Ledger, hechos con Playwright MCP antes de automatizar (`docs/exploracion/`).
- `CLAUDE.md`, con las trampas del ERP que ya nos costaron tiempo.

## Qué se descartó y por qué

- **Diagnósticos de la IA que resultaron falsos.** En la prueba de recepción, tres explicaciones sucesivas ("`.first`", "el rol ignora lo oculto", "re-render") no eran la causa. Se descartaron al comprobar el DOM: el formulario del pedido seguía oculto en la página y Playwright se quedaba pegado a un elemento viejo. La causa real se arregló anclando los localizadores al panel del documento.
- **Un "0 descuadres" sin cobertura.** La primera corrida del cuadre dio 0 en las 7 verificaciones, pero el bloque de cobertura mostró que la base estaba casi vacía: ese 0 no probaba nada. Se reemplazó por una prueba que crea el flujo y exige cobertura real en cada etapa.
- **Una exploración con la herramienta equivocada.** Una de las exploraciones se hizo con el navegador de Chrome en vez de Playwright MCP. Se repitió con la herramienta correcta y, desde entonces, la instrucción pide expresamente usar sólo Playwright MCP.
- **Sondas desechables.** Los scripts de prueba se guardaron en una carpeta ignorada por git y no se versionaron.

## Cómo se verificó

Nada se dio por bueno sólo porque la IA lo dijera: cada cambio se ejecutó en local y en el pipeline, y cuando un test fallaba en CI se leyó el log y la captura de pantalla antes de proponer una causa. Las hipótesis se anotaron como hipótesis hasta que una corrida las confirmó (por ejemplo, los roles del usuario de UI y la confirmación con Tab del precio).

## Reglas de trabajo

- La IA no ve llaves ni contraseñas: se leen de variables de entorno, y la contraseña de la base de datos nunca sale del contenedor.
- Los commits, los pushes y los PR los ejecuta una persona.
- Las convenciones y trampas del ERP quedan escritas en `CLAUDE.md`, para que la próxima sesión no pague dos veces lo mismo.
