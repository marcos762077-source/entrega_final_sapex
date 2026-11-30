"""
Rota do Consultor de Sustentabilidade (IA).

POST /api/ia/analise   -> recebe os campos fixos do formulário, chama a IA
                          (OpenAI ou Gemini) e devolve/persiste o plano de ação
GET  /api/ia/analises  -> histórico de análises já geradas para a empresa
"""

from flask import Blueprint, jsonify, request

from database import get_connection
from routes.auth_utils import empresa_id_do_token
from services.ia_service import gerar_analise, IAServiceError

ia_bp = Blueprint("ia", __name__)

# Campos fixos exigidos do formulário — nada de texto livre chega direto à IA.
CAMPOS_OBRIGATORIOS = [
    "consumo_agua",
    "consumo_energia",
    "num_funcionarios",
    "recursos_utilizados",
    "infraestrutura",
    "objetivo",
]


@ia_bp.route("/ia/analise", methods=["POST"])
def analisar():
    empresa_id = empresa_id_do_token(request)
    if not empresa_id:
        return jsonify(erro="Não autenticado."), 401

    dados = request.get_json(silent=True) or {}
    erro_validacao = _validar_campos(dados)
    if erro_validacao:
        return jsonify(erro=erro_validacao), 400

    dados_normalizados = {
        "consumo_agua": dados["consumo_agua"],
        "consumo_energia": dados["consumo_energia"],
        "num_funcionarios": dados["num_funcionarios"],
        "recursos_utilizados": str(dados["recursos_utilizados"]).strip(),
        "infraestrutura": str(dados["infraestrutura"]).strip(),
        "objetivo": str(dados["objetivo"]).strip(),
    }

    try:
        resultado = gerar_analise(dados_normalizados)
    except IAServiceError as exc:
        return jsonify(erro=str(exc)), 502

    _salvar_analise(empresa_id, dados_normalizados, resultado)
    return jsonify(resultado), 200


@ia_bp.route("/ia/analises", methods=["GET"])
def listar_analises():
    empresa_id = empresa_id_do_token(request)
    if not empresa_id:
        return jsonify(erro="Não autenticado."), 401

    conn = get_connection()
    try:
        cursor = conn.cursor(dictionary=True)
        cursor.execute(
            """
            SELECT id, consumo_agua, consumo_energia, num_funcionarios,
                   recursos_utilizados, infraestrutura, objetivo,
                   diagnostico, sugestoes_curto_prazo, investimentos_futuros,
                   criado_em
            FROM analises_ia
            WHERE empresa_id = %s
            ORDER BY criado_em DESC
            LIMIT 50
            """,
            (empresa_id,),
        )
        linhas = cursor.fetchall()
    finally:
        conn.close()

    for l in linhas:
        l["criado_em"] = l["criado_em"].isoformat()
        l["sugestoes_curto_prazo"] = _json_para_lista(l["sugestoes_curto_prazo"])
        l["investimentos_futuros"] = _json_para_lista(l["investimentos_futuros"])

    return jsonify(linhas), 200


def _validar_campos(dados: dict):
    for campo in CAMPOS_OBRIGATORIOS:
        if campo not in dados or dados[campo] in (None, ""):
            return f"Campo obrigatório ausente: {campo}."

    try:
        agua = float(dados["consumo_agua"])
        energia = float(dados["consumo_energia"])
        funcionarios = int(dados["num_funcionarios"])
        if agua < 0 or energia < 0 or funcionarios < 0:
            raise ValueError
    except (TypeError, ValueError):
        return "Consumo de água/energia e número de funcionários devem ser números válidos e não negativos."

    return None


def _salvar_analise(empresa_id: int, entrada: dict, resultado: dict):
    import json

    conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.execute(
            """
            INSERT INTO analises_ia (
                empresa_id, consumo_agua, consumo_energia, num_funcionarios,
                recursos_utilizados, infraestrutura, objetivo,
                diagnostico, sugestoes_curto_prazo, investimentos_futuros
            ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            """,
            (
                empresa_id,
                entrada["consumo_agua"],
                entrada["consumo_energia"],
                entrada["num_funcionarios"],
                entrada["recursos_utilizados"],
                entrada["infraestrutura"],
                entrada["objetivo"],
                resultado["diagnostico"],
                json.dumps(resultado["sugestoes_curto_prazo"], ensure_ascii=False),
                json.dumps(resultado["investimentos_futuros"], ensure_ascii=False),
            ),
        )
        conn.commit()
    finally:
        conn.close()


def _json_para_lista(valor):
    import json

    if isinstance(valor, list):
        return valor
    try:
        return json.loads(valor) if valor else []
    except (TypeError, ValueError):
        return []
