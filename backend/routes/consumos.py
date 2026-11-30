"""
Rotas de registro e consulta de consumo de recursos.
POST /api/consumos                 -> registra uma leitura de consumo
GET  /api/consumos?empresa_id=1    -> lista os registros de uma empresa
GET  /api/dashboard?empresa_id=1   -> indicadores agregados para o painel
"""

from datetime import date

from flask import Blueprint, jsonify, request

from database import get_connection
from routes.auth_utils import empresa_id_do_token

consumos_bp = Blueprint("consumos", __name__)


@consumos_bp.route("/consumos", methods=["POST"])
def registrar_consumo():
    empresa_id = empresa_id_do_token(request)
    if not empresa_id:
        return jsonify(erro="Não autenticado."), 401

    dados = request.get_json(silent=True) or {}
    recurso_chave = dados.get("recurso")
    quantidade = dados.get("quantidade")
    data_registro = dados.get("data") or date.today().isoformat()

    if recurso_chave not in ("agua", "energia", "materia_prima", "residuo"):
        return jsonify(erro="Recurso inválido."), 400
    try:
        quantidade = float(quantidade)
        if quantidade <= 0:
            raise ValueError
    except (TypeError, ValueError):
        return jsonify(erro="Quantidade inválida."), 400

    conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.execute("SELECT id FROM recursos WHERE chave = %s", (recurso_chave,))
        recurso = cursor.fetchone()
        if not recurso:
            return jsonify(erro="Recurso não encontrado."), 404

        cursor.execute(
            """
            INSERT INTO consumos (empresa_id, recurso_id, quantidade, data_registro)
            VALUES (%s, %s, %s, %s)
            """,
            (empresa_id, recurso[0], quantidade, data_registro),
        )
        conn.commit()
        novo_id = cursor.lastrowid
    finally:
        conn.close()

    return jsonify(id=novo_id), 201


@consumos_bp.route("/consumos", methods=["GET"])
def listar_consumos():
    empresa_id = empresa_id_do_token(request)
    if not empresa_id:
        return jsonify(erro="Não autenticado."), 401

    conn = get_connection()
    try:
        cursor = conn.cursor(dictionary=True)
        cursor.execute(
            """
            SELECT c.id, r.chave AS recurso, r.nome_exibicao, r.unidade_medida,
                   c.quantidade, c.data_registro
            FROM consumos c
            JOIN recursos r ON r.id = c.recurso_id
            WHERE c.empresa_id = %s
            ORDER BY c.data_registro DESC
            LIMIT 200
            """,
            (empresa_id,),
        )
        registros = cursor.fetchall()
    finally:
        conn.close()

    for r in registros:
        r["data_registro"] = r["data_registro"].isoformat()
        r["quantidade"] = float(r["quantidade"])

    return jsonify(registros), 200


@consumos_bp.route("/dashboard", methods=["GET"])
def resumo_dashboard():
    """Agrega o consumo por recurso nos últimos 6 meses, mês a mês."""
    empresa_id = empresa_id_do_token(request)
    if not empresa_id:
        return jsonify(erro="Não autenticado."), 401

    conn = get_connection()
    try:
        cursor = conn.cursor(dictionary=True)
        cursor.execute(
            """
            SELECT r.chave AS recurso,
                   DATE_FORMAT(c.data_registro, '%%Y-%%m') AS mes,
                   SUM(c.quantidade) AS total
            FROM consumos c
            JOIN recursos r ON r.id = c.recurso_id
            WHERE c.empresa_id = %s
              AND c.data_registro >= DATE_SUB(CURDATE(), INTERVAL 6 MONTH)
            GROUP BY r.chave, mes
            ORDER BY mes ASC
            """,
            (empresa_id,),
        )
        linhas = cursor.fetchall()
    finally:
        conn.close()

    for l in linhas:
        l["total"] = float(l["total"])

    return jsonify(linhas), 200
