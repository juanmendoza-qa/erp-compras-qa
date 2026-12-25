from types import SimpleNamespace

import pytest

from apoyo import cuadre


def test_filas_une_cabecera_y_valores():
    salida = "verificacion\tdescuadres\nstock\t0\nverificacion\tdescuadres\nmontos\t2\n"

    assert cuadre._filas(salida) == [
        {"verificacion": "stock", "descuadres": "0"},
        {"verificacion": "montos", "descuadres": "2"},
    ]


def test_filas_sin_cabecera_se_ignoran():
    assert cuadre._filas("ruido\t1\n") == []


def test_ejecutar_separa_descuadres_y_cobertura(monkeypatch):
    respuestas = iter([
        "base_demo\n",
        "verificacion\tdescuadres\nstock\t0\nverificacion\tpedidos\ncobertura\t3\n",
    ])
    monkeypatch.setattr(cuadre, "_mariadb", lambda *args: next(respuestas))

    assert cuadre.ejecutar() == ({"stock": 0}, {"pedidos": 3})


def test_ejecutar_falla_si_no_hay_base(monkeypatch):
    monkeypatch.setattr(cuadre, "_mariadb", lambda *args: "")

    with pytest.raises(RuntimeError, match="no encontre la base"):
        cuadre.ejecutar()


def test_mariadb_informa_el_error(monkeypatch):
    fallo = SimpleNamespace(returncode=1, stderr="acceso denegado", stdout="")
    monkeypatch.setattr(cuadre.subprocess, "run", lambda *args, **kwargs: fallo)

    with pytest.raises(RuntimeError, match="acceso denegado"):
        cuadre._mariadb("SELECT 1;")
