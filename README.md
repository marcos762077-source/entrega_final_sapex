# Resíduo — Plataforma Digital para Gestão Empresarial Sustentável

Base de site funcional construída a partir do pré-projeto **"Plataforma Digital
para Gestão Empresarial Sustentável"** (ACEX, alinhado ao **ODS 12 — Consumo e
Produção Responsáveis**), do Centro Universitário Fundação Santo André.

Cobre os itens 6.1 a 6.4 do documento: front-end em HTML/CSS/JS, back-end em
Python, banco de dados MySQL, e um ponto de extensão para o módulo de
Inteligência Artificial.

## Estrutura

```
projeto-ods12/
├── frontend/              HTML + CSS + JS (estático, sem build necessário)
│   ├── index.html         Landing institucional (problema, objetivos, metodologia, stack)
│   ├── cadastro.html      Cadastro de empresa
│   ├── login.html         Login
│   ├── dashboard.html     Painel de consumo, metas e recomendações
│   ├── consultor-ia.html  Consultor de sustentabilidade com IA (formulário de campos fixos)
│   ├── css/style.css      Design system (tokens de cor, tipografia, componentes)
│   └── js/
│       ├── main.js        Validação de formulários + chamadas à API (com token JWT)
│       ├── dashboard.js   Gráfico de consumo (Chart.js)
│       └── consultor.js   Envia o formulário do Consultor de IA e renderiza o plano de ação
├── backend/                API REST (Flask)
│   ├── app.py              Ponto de entrada, registra as rotas
│   ├── database.py         Pool de conexões MySQL
│   ├── routes/
│   │   ├── auth.py             Cadastro de empresa + login (JWT)
│   │   ├── consumos.py         Registro e consulta de consumo por recurso
│   │   ├── metas.py            Metas de redução de consumo
│   │   ├── recomendacoes.py    Regra simples de anomalia (alertas rápidos do painel)
│   │   ├── ia.py                Consultor de IA: recebe os campos fixos, chama o LLM e salva o histórico
│   │   └── auth_utils.py       Leitura do token JWT
│   ├── services/
│   │   └── ia_service.py       Integração com OpenAI/Gemini: system prompt fixo, temperature 0.2, JSON
│   ├── requirements.txt
│   └── .env.example
└── database/
    └── schema.sql          Schema MySQL: empresas, usuários, recursos, consumos, metas, recomendações, analises_ia
```

## Como rodar

### 1. Banco de dados (MySQL)
```bash
mysql -u root -p < database/schema.sql
```

### 2. Back-end (Python + Flask)
```bash
cd backend
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env            # ajuste usuário/senha do MySQL e a chave de IA
python app.py
```
A API sobe em `http://localhost:5000`. Rota de teste: `GET /api/health`.

No `.env`, defina `IA_PROVIDER=openai` (padrão) ou `IA_PROVIDER=gemini`, e
preencha a chave correspondente (`OPENAI_API_KEY` ou `GEMINI_API_KEY`). Sem
uma chave configurada, as demais rotas continuam funcionando normalmente —
apenas o Consultor de IA (`/api/ia/analise`) retorna erro.

### 3. Front-end
Não precisa de build. Basta abrir `frontend/index.html` no navegador, ou
servir a pasta com um servidor estático simples:
```bash
cd frontend
python -m http.server 8080
```
Acesse `http://localhost:8080`.

> O front-end chama a API em `http://localhost:5000/api` (definido em
> `frontend/js/main.js`, constante `API_BASE_URL`). Sem o back-end rodando,
> as páginas de cadastro/login exibem a mensagem de erro de conexão, mas o
> restante do site (landing e painel com dados de exemplo) funciona normalmente.

## O que já está pronto (base)

- **Landing page** com todas as seções do pré-projeto: problema de pesquisa,
  objetivos, metodologia (linha do tempo dos 6 passos) e tecnologias.
- **Cadastro e login de empresa**, com validação no front-end e endpoints
  reais no back-end (`/api/empresas`, `/api/auth/login`), senha com hash e
  autenticação por JWT.
- **Painel (dashboard)** com KPIs, gráfico de consumo (Chart.js), metas de
  redução com barra de progresso, tabela de últimos registros e um formulário
  para lançar novos registros de consumo (`POST /api/consumos`).
- **Banco de dados relacional** cobrindo empresas, usuários, tipos de recurso,
  consumos, metas, recomendações e histórico de análises de IA.
- **Consultor de IA** (`consultor-ia.html` + `POST /api/ia/analise`): formulário
  com campos fixos (água, energia, funcionários, recursos, infraestrutura,
  objetivo) — nunca texto livre — que o back-end junta em um único prompt e
  envia à OpenAI ou ao Gemini (escolhido por `IA_PROVIDER`). Detalhes da
  implementação abaixo.
- **Ponto de extensão adicional** (`routes/recomendacoes.py`): regra simples
  de desvio em relação à média, usada nos alertas rápidos do painel.

### Como o Consultor de IA está implementado

- **System prompt fixo** em `services/ia_service.py` (constante `SYSTEM_PROMPT`):
  define o escopo do consultor, a recusa padrão para perguntas fora do tema e
  o método de 3 partes (`diagnóstico`, `sugestões de curto prazo`,
  `investimentos futuros`).
- **Temperature 0.2** em todas as chamadas, para respostas mais consistentes
  e menos "criativas".
- **Campos fixos no formulário** (`consultor-ia.html`): consumo de água (m³),
  consumo de energia (kWh), número de funcionários, recursos/insumos,
  infraestrutura e objetivo. O texto livre dos dois campos descritivos é
  montado pelo back-end (`montar_prompt_usuario`) dentro de um template fixo
  antes de ir para a IA — o usuário nunca manda uma mensagem livre direto ao
  modelo.
- **Response format em JSON**: tanto na chamada à OpenAI
  (`response_format={"type": "json_object"}`) quanto na Gemini
  (`response_mime_type: "application/json"`), forçando o retorno em
  `{"diagnostico", "sugestoes_curto_prazo", "investimentos_futuros"}`, que o
  `consultor.js` consome e renderiza em três blocos distintos no site.
- **Histórico**: cada análise gerada é salva na tabela `analises_ia`,
  disponível em `GET /api/ia/analises`.

## Próximos passos sugeridos

- Conectar o `dashboard.html` ao endpoint real `GET /api/dashboard` (hoje usa
  dados de exemplo em `dashboard.js` para ilustrar a interface).
- Treinar e integrar um modelo de ML em `recomendacoes.py` usando o histórico
  real de consumo das empresas piloto.
- Exibir o histórico de `GET /api/ia/analises` em uma aba do Consultor de IA.
- Página de configuração de metas completa (o painel já tem o `POST /api/metas`
  pronto no back-end).
- Testes automatizados e política de privacidade/termos alinhados à LGPD.
