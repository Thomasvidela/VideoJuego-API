"""
Tests que debés implementar: sugerencia con filtro por género.
Completar los tests según el contrato de la API.
"""

import pytest
from src.store import CATALOGO_JUEGOS, LISTAS_JUEGOS


def test_sugerencia_con_genero_solo_devuelve_ese_genero(client):
    r = client.post("/usuarios", json={"nombre": "UsuarioGenero"})
    assert r.status_code == 201
    uid = r.get_json()["id"]

    orig_catalog = dict(CATALOGO_JUEGOS)
    orig_listas = {k: list(v) for k, v in LISTAS_JUEGOS.items()}

    try:
        CATALOGO_JUEGOS.clear()
        CATALOGO_JUEGOS["QAAA"] = {
            "id": "QAAA", "nombre": "JuegoAccion", "genero": "Accion",
            "lanzamiento": "2020-01-01", "plataforma": "PC", "descripcion": ""
        }
        CATALOGO_JUEGOS["QBBB"] = {
            "id": "QBBB", "nombre": "JuegoPuzzle", "genero": "Puzzle",
            "lanzamiento": "2021-01-01", "plataforma": "PC", "descripcion": ""
        }

        LISTAS_JUEGOS[uid] = [
            {"juego_id": "QAAA", "tengo": True, "quiero": False, "jugado": False, "me_gusta": False, "fecha_agregado": ""},
            {"juego_id": "QBBB", "tengo": True, "quiero": False, "jugado": False, "me_gusta": False, "fecha_agregado": ""},
        ]

        r = client.get(f"/usuarios/{uid}/sugerencia?genero=Accion")
        assert r.status_code == 200
        data = r.get_json()
        assert data["genero"] == "Accion"
        assert data["id"] == "QAAA"
    finally:
        CATALOGO_JUEGOS.clear()
        CATALOGO_JUEGOS.update(orig_catalog)
        LISTAS_JUEGOS.clear()
        LISTAS_JUEGOS.update(orig_listas)


def test_sugerencia_genero_sin_coincidencias_404(client):
    r = client.post("/usuarios", json={"nombre": "UsuarioSinCoincidencias"})
    assert r.status_code == 201
    uid = r.get_json()["id"]

    orig_catalog = dict(CATALOGO_JUEGOS)
    orig_listas = {k: list(v) for k, v in LISTAS_JUEGOS.items()}

    try:
        CATALOGO_JUEGOS.clear()
        CATALOGO_JUEGOS["QCCC"] = {
            "id": "QCCC", "nombre": "JuegoRacing", "genero": "Carreras",
            "lanzamiento": "2019-01-01", "plataforma": "PC", "descripcion": ""
        }
        LISTAS_JUEGOS[uid] = [
            {"juego_id": "QCCC", "tengo": True, "quiero": False, "jugado": False, "me_gusta": False, "fecha_agregado": ""},
        ]

        r = client.get(f"/usuarios/{uid}/sugerencia?genero=RPG")
        assert r.status_code == 404
        data = r.get_json()
        assert "error" in data
    finally:
        CATALOGO_JUEGOS.clear()
        CATALOGO_JUEGOS.update(orig_catalog)
        LISTAS_JUEGOS.clear()
        LISTAS_JUEGOS.update(orig_listas)
