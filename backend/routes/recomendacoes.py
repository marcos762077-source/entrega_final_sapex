"""
Rota de recomendações geradas a partir do histórico de consumo da empresa.

Esta é a base de integração com o módulo de Inteligência Artificial descrito
no pré-projeto (item 6.3): hoje aplica regras simples sobre os dados
registrados; o objetivo é substituir `gerar_recomendacoes()` por um modelo de
Machine Learning treinado com o histórico de consumo das empresas da
plataforma, mantendo a mesma rota e o mesmo formato de resposta.
"""

from flask import Blueprint, jsonify, request

from database import get_connection
from routes.auth_utils import empresa_id_do_token

recomendacoes_bp = Blueprint("recomendacoes", __name__)

LIMIAR_ALTA_VARIACAO = 0.15  # 15% acima da média do recurso aciona uma recomendação


@recomendacoes_bp.route("/recomendacoes", methods=["GET"])
def listar_recomendacoes():
    empresa_id = empresa_id_do_token(request)
    if not empresa_id:
        return jsonify(erro="Não autenticado."), 401

    conn = get_connection()
    try:
        cursor = conn.cursor(dictionary=True)
        cursor.execute(
            """
            SELECT r.chave AS recurso, r.nome_exibicao, c.quantidade
            FROM consumos c
            JOIN recursos r ON r.id = c.recurso_id
            WHERE c.empresa_id = %s
            ORDER BY c.data_registro DESC
            LIMIT 100
            """,
            (empresa_id,),
        )
        registros = cursor.fetchall()
    finally:
        conn.close()

    recomendacoes = gerar_recomendacoes(registros)
    return jsonify(recomendacoes), 200


def gerar_recomendacoes(registros):
    """
    Regra simples de exemplo (placeholder do modelo de ML):
    compara cada leitura de um recurso com a média das leituras anteriores
    do mesmo recurso e sinaliza quando o desvio é alto.

    Substituir por um modelo treinado (ex.: scikit-learn) que receba o
    histórico completo de consumo e devolva sugestões priorizadas.
    """
    por_recurso = {}
    for registro in registros:
        por_recurso.setdefault(registro["recurso"], []).append(registro)

    recomendacoes = []
    for chave, itens in por_recurso.items():
        valores = [float(i["quantidade"]) for i in itens]
        if len(valores) < 2:
            continue
        media = sum(valores) / len(valores)
        ultimo = valores[0]
        if media > 0 and (ultimo - media) / media >= LIMIAR_ALTA_VARIACAO:
            nome = itens[0]["nome_exibicao"]
            recomendacoes.append({
                "recurso": chave,
                "titulo": f"Consumo de {nome.lower()} acima do padrão",
                "descricao": (
                    f"O último registro de {nome.lower()} ficou "
                    f"{round((ultimo - media) / media * 100)}% acima da média "
                    "histórica. Vale revisar o processo do período."
                ),
            })

    return recomendacoes
