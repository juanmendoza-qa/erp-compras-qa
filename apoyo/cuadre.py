"""Cuadre con SQL: corre sql/cuadre.sql contra la base del ERP y devuelve los resultados.

Necesita el nombre del contenedor de MariaDB en la variable ERP_DB_CONTAINER. La contrasena de
root la lee el propio contenedor de su entorno: nunca pasa por este codigo ni por la linea de comandos.
"""
import os
import subprocess
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

ARCHIVO = Path(__file__).resolve().parent.parent / "sql" / "cuadre.sql"
COMANDO = "MYSQL_PWD=$MARIADB_ROOT_PASSWORD mariadb -uroot --batch"


def contenedor():
    return os.environ.get("ERP_DB_CONTAINER")


def _mariadb(sql, opciones=""):
    r = subprocess.run(
        ["docker", "exec", "-i", contenedor(), "sh", "-c", f"{COMANDO} {opciones}"],
        input=sql, capture_output=True, text=True, encoding="utf-8", timeout=60,
    )
    if r.returncode != 0:
        raise RuntimeError(f"mariadb fallo: {r.stderr.strip()[:300]}")
    return r.stdout


def _filas(salida):
    """Convierte la salida de varias consultas SELECT (--batch) en una lista de diccionarios."""
    filas, cabecera = [], None
    for linea in salida.splitlines():
        partes = linea.split("\t")
        if partes[0] == "verificacion":
            cabecera = partes
        elif cabecera:
            filas.append(dict(zip(cabecera, partes)))
            cabecera = None
    return filas


def ejecutar():
    """Devuelve (descuadres, cobertura): dos diccionarios de enteros."""
    base = _mariadb(
        "SELECT table_schema FROM information_schema.tables "
        "WHERE table_name = 'tabPurchase Order' LIMIT 1;", "-N"
    ).strip()
    if not base:
        raise RuntimeError("no encontre la base de datos del sitio")
    filas = _filas(_mariadb(f"USE `{base}`;\n" + ARCHIVO.read_text(encoding="utf-8")))
    descuadres = {f["verificacion"]: int(f["descuadres"]) for f in filas if "descuadres" in f}
    cobertura = {k: int(v) for f in filas if f["verificacion"] == "cobertura"
                 for k, v in f.items() if k != "verificacion"}
    return descuadres, cobertura
