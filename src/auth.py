"""Versión INSEGURA de autenticación para el kickstarter.

Esta implementación es funcional pero tiene dos problemas graves:

- Guarda las contraseñas en texto plano (password_hash == password).
- No maneja expiración real de tokens (token_expira_en queda en NULL).

El objetivo de la Parte 6 del enunciado es justamente corregir estos
problemas en la solución final.
"""

from __future__ import annotations

import os
from uuid import uuid4

from flask import jsonify

from . import auth_common

from .store import guardar_credenciales, actualizar_token

from werkzeug.security import generate_password_hash, check_password_hash

from datetime import datetime, timedelta, timezone


def _token_ttl_minutes() -> int:
    """TTL de tokens en minutos (default 60).

    En la versión insegura del kickstarter NO se usa para setear expiración;
    se deja como referencia para los estudiantes.
    """
    raw = os.environ.get("AUTH_TOKEN_TTL_MINUTES", "60")
    try:
        value = int(raw)
    except ValueError:
        return 60
    return max(1, value)


def registrar_usuario_auth():
    """Handler para POST /auth/registro 
    """
    parsed, error = auth_common.parse_register_body()
    if error is not None:
        return error
    assert parsed is not None
    username = parsed["username"]
    nombre = parsed["nombre"]
    password = parsed["password"]

    dup_error = auth_common.ensure_username_unique(username)
    if dup_error is not None:
        return dup_error

    usuario = auth_common.crear_usuario_basico(nombre)

    #Se guarda un hash de la contraseña pasada por el usuario
    password_hash = generate_password_hash(password)
    guardar_credenciales(usuario["id"], username, password_hash)

    return jsonify(usuario), 201


def login():
    """Handler para POST /auth/login
    """
    parsed, error = auth_common.parse_login_body()
    if error is not None:
        return error
    assert parsed is not None
    username = parsed["username"]
    password = parsed["password"]

    cred, error = auth_common.get_credenciales_or_401(username)
    if error is not None:
        return error
    assert cred is not None

    #Se verifica que la contraseña ingresada sea la del usuario ingresado
    if not check_password_hash(cred["password_hash"], password):
        return jsonify({"error": "Credenciales inválidas"}), 401

    token = uuid4().hex

    #Se caclula el momento en que el token expira
    expiracion = datetime.now(timezone.utc) + timedelta(minutes=_token_ttl_minutes())

    #Se setea el valor correcto de "expira_en"
    actualizar_token(cred["usuario_id"], token, expiracion.isoformat())

    return jsonify({"token": token})


def obtener_usuario_actual() -> int | None:
    """Devuelve usuario_id asociado al token o None 
    """
    token = auth_common.extraer_token_de_header()
    if not token:
        return None
    data = auth_common.obtener_datos_token(token)
    if data is None:
        return None

    expira_en_str = data.get("token_expira_en")
    if expira_en_str is None:
        return None
    
    #Se chequea que el token no haya expirado
    expira_en = datetime.fromisoformat(expira_en_str)
    if datetime.now(timezone.utc) > expira_en:
        return None

    usuario_id = data.get("usuario_id")
    return int(usuario_id) if usuario_id is not None else None

