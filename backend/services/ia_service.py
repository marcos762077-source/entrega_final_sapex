"""
Serviço de IA — Consultor de Sustentabilidade Corporativa.

Centraliza a chamada ao modelo de linguagem (OpenAI ou Gemini, escolhido pela
variável de ambiente IA_PROVIDER) usando sempre o mesmo system prompt e as
mesmas configurações de geração, para que a resposta seja sempre previsível
e siga o método de 3 partes exigido pelo produto.

Uso:
    from services.ia_service import gerar_analise
    resultado = gerar_analise(dados_formulario)
    # resultado = {
    #     "diagnostico": "...",
    #     "sugestoes_curto_prazo": ["...", "..."],
    #     "investimentos_futuros": ["...", "..."],
    # }
"""

import json
import os


# ----------------------------------------------------------------------------
# System prompt — não deve ser alterado por chamada; é o "trilho" fixo da IA.
# ----------------------------------------------------------------------------
SYSTEM_PROMPT = """Você é um consultor especialista em sustentabilidade corporativa e eficiência operacional.
Sua única função é receber dados de consumo (água, energia, funcionários, recursos, infraestrutura e objetivos) de empresas e gerar um plano de ação focado em redução de custos e sustentabilidade.

Regras estritas de comportamento:
1. Recuse qualquer pergunta que não seja o envio de dados da empresa ou dúvidas sobre sustentabilidade corporativa.
2. Se o usuário tentar mudar de assunto, responda rigidamente: "Desculpe, meu escopo é limitado à análise de sustentabilidade e redução de gastos empresariais."
3. Entregue a resposta seguindo estritamente este método de 3 partes:
   - [DIAGNÓSTICO]: Análise rápida dos pontos críticos com base nos dados.
   - [SUGESTÕES DE CURTO PRAZO]: Ações rápidas, baratas ou sem custo.
   - [INVESTIMENTOS FUTUROS]: Ações de médio/longo prazo alinhadas ao objetivo da empresa.

Você deve responder EXCLUSIVAMENTE em JSON válido, sem nenhum texto fora do JSON, seguindo este formato exato:
{
  "diagnostico": "texto corrido com a análise dos pontos críticos",
  "sugestoes_curto_prazo": ["ação 1", "ação 2", "ação 3"],
  "investimentos_futuros": ["ação 1", "ação 2", "ação 3"]
}

Se a mensagem do usuário não for dados de empresa nem dúvida sobre sustentabilidade corporativa, responda no mesmo formato JSON, preenchendo o campo "diagnostico" com a frase de recusa definida acima e deixando as listas vazias."""

TEMPERATURE = 0.2

IA_PROVIDER = os.getenv("IA_PROVIDER", "openai").lower()


class IAServiceError(Exception):
    """Erro ao consultar o provedor de IA (chave ausente, falha na API, etc.)."""


def montar_prompt_usuario(dados: dict) -> str:
    """
    Converte os campos fixos do formulário em um texto estruturado para a IA.
    Mantemos os dados em campos fixos (não texto livre do usuário) e só aqui,
    no back-end, eles viram uma única mensagem para o modelo.
    """
    return (
        "Dados da empresa para análise de sustentabilidade e eficiência operacional:\n"
        f"- Consumo de água: {dados['consumo_agua']} m³/mês\n"
        f"- Consumo de energia: {dados['consumo_energia']} kWh/mês\n"
        f"- Número de funcionários: {dados['num_funcionarios']}\n"
        f"- Principais recursos/insumos utilizados: {dados['recursos_utilizados']}\n"
        f"- Infraestrutura (instalações, equipamentos, processos): {dados['infraestrutura']}\n"
        f"- Objetivo da empresa: {dados['objetivo']}\n"
    )


def gerar_analise(dados: dict) -> dict:
    """Chama o provedor de IA configurado e retorna o plano de ação em dict."""
    user_prompt = montar_prompt_usuario(dados)

    if IA_PROVIDER == "gemini":
        texto = _chamar_gemini(SYSTEM_PROMPT, user_prompt)
    else:
        texto = _chamar_openai(SYSTEM_PROMPT, user_prompt)

    return _parsear_resposta_json(texto)


def _chamar_openai(system_prompt: str, user_prompt: str) -> str:
    try:
        from openai import OpenAI
    except ImportError as exc:
        raise IAServiceError("Pacote 'openai' não instalado (ver requirements.txt).") from exc

    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        raise IAServiceError("OPENAI_API_KEY não configurada no .env.")

    client = OpenAI(api_key=api_key)
    modelo = os.getenv("OPENAI_MODEL", "gpt-4o-mini")

    resposta = client.chat.completions.create(
        model=modelo,
        temperature=TEMPERATURE,
        response_format={"type": "json_object"},
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
    )
    return resposta.choices[0].message.content


def _chamar_gemini(system_prompt: str, user_prompt: str) -> str:
    try:
        import google.generativeai as genai
    except ImportError as exc:
        raise IAServiceError(
            "Pacote 'google-generativeai' não instalado (ver requirements.txt)."
        ) from exc

    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise IAServiceError("GEMINI_API_KEY não configurada no .env.")

    genai.configure(api_key=api_key)
    modelo_nome = os.getenv("GEMINI_MODEL", "gemini-1.5-flash")

    modelo = genai.GenerativeModel(
        model_name=modelo_nome,
        system_instruction=system_prompt,
        generation_config={
            "temperature": TEMPERATURE,
            "response_mime_type": "application/json",
        },
    )
    resposta = modelo.generate_content(user_prompt)
    return resposta.text


def _parsear_resposta_json(texto: str) -> dict:
    """Garante que a resposta do modelo respeite o formato de 3 partes esperado."""
    try:
        dados = json.loads(texto)
    except (json.JSONDecodeError, TypeError) as exc:
        raise IAServiceError("A IA retornou um formato inválido (JSON malformado).") from exc

    return {
        "diagnostico": dados.get("diagnostico", ""),
        "sugestoes_curto_prazo": dados.get("sugestoes_curto_prazo", []) or [],
        "investimentos_futuros": dados.get("investimentos_futuros", []) or [],
    }
