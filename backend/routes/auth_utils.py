"""Utilitário compartilhado para extrair a empresa autenticada do token JWT."""

import os
import jwt

JWT_SECRET = os.getenv("JWT_SECRET", "chave-de-desenvolvimento-trocar-em-producao")


def empresa_id_do_token(request):
    """Lê o header Authorization: Bearer <token> e retorna o empresa_id, ou None."""
    header = request.headers.get("Authorization", "")
    if not header.startswith("Bearer "):
        return None
    token = header.split(" ", 1)[1]
    try:
        payload = jwt.decode(token, JWT_SECRET, algorithms=["HS256"])
        return payload.get("empresa_id")
    except jwt.PyJWTError:
        return None
