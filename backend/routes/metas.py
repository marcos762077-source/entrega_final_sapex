"""
Rotas de metas de sustentabilidade.
POST /api/metas               -> cria uma meta de redução de consumo
GET  /api/metas                -> lista as metas da empresa autenticada
"""

from flask import Blueprint, jsonify, request

from database import get_connection
from routes.auth_utils import empresa_id_do_token

metas_bp = Blueprint("metas", __name__)


@metas_bp.route("/metas", methods=["POST"])
def criar_meta():
    empresa_id = empresa_id_do_token(request)
    if not empresa_id:
        return jsonify(erro="Não autenticado."), 401

    dados = request.get_json(silent=True) or {}
    recurso_chave = dados.get("recurso")
    percentual = dados.get("percentual_reducao")
    data_inicio = dados.get("data_inicio")
    data_fim = dados.get("data_fim")

    if recurso_chave not in ("agua", "energia", "materia_prima", "residuo"):
        return jsonify(erro="Recurso inválido."), 400
    try:
        percentual = float(percentual)
        if not (0 < percentual <= 100):
            raise ValueError
    except (TypeError, ValueError):
        return jsonify(erro="Percentual de redução inválido."), 400
    if not data_inicio or not data_fim:
        return jsonify(erro="Informe o período da meta."), 400

    conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.execute("SELECT id FROM recursos WHERE chave = %s", (recurso_chave,))
        recurso = cursor.fetchone()
        if not recurso:
            return jsonify(erro="Recurso não encontrado."), 404

        cursor.execute(
            """
            INSERT INTO metas (empresa_id, recurso_id, percentual_reducao, data_inicio, data_fim)
            VALUES (%s, %s, %s, %s, %s)
            """,
            (empresa_id, recurso[0], percentual, data_inicio, data_fim),
        )
        conn.commit()
        meta_id = cursor.lastrowid
    finally:
        conn.close()

    return jsonify(id=meta_id), 201


@metas_bp.route("/metas", methods=["GET"])
def listar_metas():
    empresa_id = empresa_id_do_token(request)
    if not empresa_id:
        return jsonify(erro="Não autenticado."), 401

    conn = get_connection()
    try:
        cursor = conn.cursor(dictionary=True)
        cursor.execute(
            """
            SELECT m.id, r.nome_exibicao AS recurso, m.percentual_reducao,
                   m.data_inicio, m.data_fim, m.status
            FROM metas m
            JOIN recursos r ON r.id = m.recurso_id
            WHERE m.empresa_id = %s
            ORDER BY m.data_inicio DESC
            """,
            (empresa_id,),
        )
        metas = cursor.fetchall()
    finally:
        conn.close()

    for m in metas:
        m["data_inicio"] = m["data_inicio"].isoformat()
        m["data_fim"] = m["data_fim"].isoformat()
        m["percentual_reducao"] = float(m["percentual_reducao"])

    return jsonify(metas), 200
