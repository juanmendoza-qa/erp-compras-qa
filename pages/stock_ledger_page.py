import json
from datetime import date, timedelta
from urllib.parse import unquote, urlencode

from playwright.sync_api import Page, expect

# La tabla del informe no expone roles de tabla ni de celda. Sus celdas llevan data-row-index
# y data-col-index, y las cabeceras dan el nombre de cada columna: se arma un diccionario por
# fila con el nombre de la columna, para no depender de numeros de columna.
JS_FILAS = """() => {
  const cab = {};
  document.querySelectorAll('.dt-cell--header').forEach(h => {
    cab[h.dataset.colIndex] = h.innerText.trim();
  });
  const filas = {};
  document.querySelectorAll('.dt-scrollable .dt-cell[data-row-index]').forEach(c => {
    const f = c.dataset.rowIndex;
    (filas[f] = filas[f] || {})[cab[c.dataset.colIndex]] = c.innerText.trim();
  });
  return Object.keys(filas).sort((a, b) => a - b).map(k => filas[k]);
}"""


def numero(texto: str) -> float:
    """Convierte un numero con formato chileno: '1.500,00' -> 1500.0, '6,000' -> 6.0."""
    return float(texto.replace("$", "").replace(".", "").replace(",", ".").strip())


class StockLedgerPage:
    """Informe Stock Ledger (libro de movimientos de stock), interfaz en ingles."""

    def __init__(self, page: Page, base_url: str):
        self.page = page
        self.base_url = base_url
        self.celdas = page.locator(".dt-scrollable .dt-cell[data-row-index]")

    def abrir(self, articulo: str, bodega: str, empresa: str):
        """Abre el informe con los filtros en la URL y espera la respuesta del servidor."""
        hoy = date.today()
        filtros = {
            "company": empresa,
            "from_date": (hoy - timedelta(days=30)).isoformat(),
            "to_date": (hoy + timedelta(days=1)).isoformat(),  # evita depender de la zona horaria
            "warehouse": json.dumps([bodega]),
            "item_code": json.dumps([articulo]),
        }

        def es_la_consulta(resp):
            url = unquote(resp.url)
            return "query_report.run" in url and articulo in url and bodega in url

        # Cada cambio de filtro dispara una ejecucion; con los filtros en la URL hay una sola.
        # Esperamos la respuesta que lleva ambos filtros, no una fila cualquiera.
        with self.page.expect_response(es_la_consulta):
            self.page.goto(f"{self.base_url}/app/query-report/Stock Ledger?" + urlencode(filtros))
        expect(self.celdas.first).to_be_visible()

    def movimientos(self) -> list[dict]:
        """Filas del informe como diccionarios {nombre de columna: texto}. La primera es 'Opening'."""
        return self.page.evaluate(JS_FILAS)
