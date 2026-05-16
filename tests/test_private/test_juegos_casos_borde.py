"""
Tests que debés implementar: casos borde de la lista de juegos.
Contrato: POST con juego_id (id del catálogo). Completar según openapi.yaml.
"""

import pytest
import requests_mock

from conftest import JUEGO_TEST_ID


@pytest.fixture
def usuario_id(client):
    r = client.post("/usuarios", json={"nombre": "UsuarioBorde"})
    assert r.status_code == 201
    return r.get_json()["id"]
def test_agregar_juego_falta_campo_obligatorio_400(client, usuario_id):
    # TODO: POST sin un campo obligatorio (ej. juego_id) debe devolver 400
    body = {
        "tengo": True,
        "quiero": False,
        "jugado": False,
        "me_gusta": False,
        # falta juego_id
    }
    resp = client.post(f"/usuarios/{usuario_id}/juegos", json=body)
    assert resp.status_code == 400
    assert "error" in resp.get_json()


def test_actualizar_juego_id_inexistente_404(client, usuario_id):
    # TODO: PUT /usuarios/<id>/juegos/Q99999 (no en lista) debe devolver 404
    resp = client.put(
        f"/usuarios/{usuario_id}/juegos/Q99999",
        json={"jugado": True}
    )
    assert resp.status_code == 404


def test_eliminar_juego_no_en_lista_404(client, usuario_id):
    # TODO: DELETE /usuarios/<id>/juegos/<juego_id> con juego no en la lista debe devolver 404
    resp = client.delete(f"/usuarios/{usuario_id}/juegos/Q99999")
    assert resp.status_code == 404


def test_agregar_juego_id_inexistente_404(client, usuario_id):
    # TODO: POST con juego_id que no existe en catálogo ni Wikidata debe devolver 404
    with requests_mock.Mocker() as m:
        m.get(
            "https://www.wikidata.org/w/api.php",
            status_code=500,
        )
        body = {
            "juego_id": "QNOEXISTE",
            "tengo": True,
            "quiero": False,
            "jugado": False,
            "me_gusta": False,
        }
        resp = client.post(f"/usuarios/{usuario_id}/juegos", json=body)
        assert resp.status_code == 404
def test_ordenar_por_fecha_lanzamiento(client, usuario_id, rawg_mock):
    # TODO: GET juegos con ordenar=fecha_lanzamiento debe devolver ordenado
    client.get("/juegos?q=zelda&fuente=wikidata")
    client.post(
        f"/usuarios/{usuario_id}/juegos",
        json={
            "juego_id": JUEGO_TEST_ID,
            "tengo": True,
            "quiero": False,
            "jugado": False,
            "me_gusta": False,
        },
    )
    resp = client.get(f"/usuarios/{usuario_id}/juegos?ordenar=lanzamiento&orden=asc")
    assert resp.status_code == 200
    data = resp.get_json()
    assert isinstance(data, list)