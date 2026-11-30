# Documentação Técnica — Resíduo
### Plataforma Digital para Gestão Empresarial Sustentável (ODS 12)

**Versão:** 1.1 · **Data:** Setembro de 2026
**Base:** Pré-Projeto Semestral — ODS 12 (Consumo e Produção Responsáveis)

---

## Sumário

1. [Visão geral do projeto](#1-visão-geral-do-projeto)
2. [Funcionalidades](#2-funcionalidades)
3. [Arquitetura da solução](#3-arquitetura-da-solução)
4. [Tecnologias utilizadas](#4-tecnologias-utilizadas)
5. [Modelo de dados](#5-modelo-de-dados)
6. [API — endpoints do back-end](#6-api--endpoints-do-back-end)
7. [Consultor de IA — decisões de implementação](#7-consultor-de-ia--decisões-de-implementação)
8. [Design, layout e identidade visual](#8-design-layout-e-identidade-visual)
9. [Experiência do usuário (UX) e fluxos de navegação](#9-experiência-do-usuário-ux-e-fluxos-de-navegação)
10. [Segurança e privacidade](#10-segurança-e-privacidade)
11. [Estrutura de pastas e arquivos](#11-estrutura-de-pastas-e-arquivos)
12. [Decisões técnicas — resumo e justificativas](#12-decisões-técnicas--resumo-e-justificativas)
13. [Limitações conhecidas e próximos passos](#13-limitações-conhecidas-e-próximos-passos)

---

## 1. Visão geral do projeto

O **Resíduo** é a base funcional de um site desenvolvido a partir do
pré-projeto acadêmico *"Plataforma Digital para Gestão Empresarial
Sustentável"*, alinhado ao **ODS 12 — Consumo e Produção Responsáveis** da
Agenda 2030 da ONU.

O problema de pesquisa que orienta o projeto é simples de enunciar e difícil
de resolver na prática: **empresas de pequeno porte sabem que desperdiçam
recursos, mas raramente têm dados contínuos para saber onde, quanto e por
quê.** Sem visibilidade diária sobre consumo de água, energia, matéria-prima
e geração de resíduos, a gestão tende a ser reativa — o problema só aparece
quando a conta chega no fim do mês, quando o insumo falta, ou quando o
volume de resíduo gerado já virou um custo de descarte.

A plataforma parte de quatro objetivos específicos, herdados diretamente do
pré-projeto, e cada um deles tem uma funcionalidade correspondente no site:

| Objetivo específico (pré-projeto) | Onde isso aparece na plataforma |
|---|---|
| Registrar e acompanhar produção e consumo de recursos | Formulário de registro de consumo + tabela de últimos registros (painel) |
| Analisar dados para identificar desperdícios | Gráfico de consumo mensal, KPIs com variação percentual, recomendações automáticas |
| Estabelecer metas de sustentabilidade e acompanhar progresso | Módulo de metas com barra de progresso por recurso |
| Promover conscientização sobre consumo responsável | Consultor de IA, que traduz os dados em um plano de ação em linguagem simples |

O produto foi pensado para o dono ou gestor de um pequeno negócio — alguém
sem tempo nem equipe dedicada a sustentabilidade — e não para um
especialista em ESG. Essa escolha de público orientou praticamente todas as
decisões de linguagem, de UX e de escopo descritas neste documento.

---

## 2. Funcionalidades

### 2.1 Landing page institucional (`index.html`)
Página pública que apresenta o produto para quem ainda não é cliente.
Estrutura em seções, na ordem em que um visitante precisa das informações:

1. **Hero** — proposta de valor direta ("cada litro de água e cada kWh que
   sua empresa desperdiça tem um custo — nós mostramos onde ele está") e um
   mini-painel decorativo com três indicadores fictícios de consumo,
   antecipando visualmente o que o produto entrega.
2. **O problema** — três cartões que resumem o problema de pesquisa do
   pré-projeto (uso excessivo de recursos, gestão apenas corretiva,
   tecnologia pouco acessível a pequenos negócios).
3. **Objetivo geral e objetivos específicos** — retirados quase
   literalmente do pré-projeto, para manter rastreabilidade entre o
   documento acadêmico e o produto.
4. **Metodologia** — uma linha do tempo com as seis etapas descritas no
   pré-projeto (revisão bibliográfica → estudo conceitual → arquitetura →
   MVP → testes piloto → aprimoramento), mostrando em que ponto dessa
   trajetória a base atual se encontra (desenvolvimento do MVP).
5. **Tecnologias** — front-end, back-end, banco de dados, IA e segurança,
   cada um com uma frase de justificativa (ver Seção 4).
6. **Resultados esperados** — quatro cartões que descrevem o impacto
   pretendido (mudança de hábito, uso consciente de recursos, decisão mais
   informada, descarte correto).
7. **CTA final** — chamada única para cadastro, repetida no fim da página
   para capturar quem leu até o final sem converter no topo.

### 2.2 Cadastro de empresa (`cadastro.html`)
Formulário de criação de conta com os campos: nome fantasia, CNPJ, porte
(MEI/pequeno/médio/grande), setor de atuação, e-mail corporativo e senha
(com confirmação). Validação client-side em tempo real (CNPJ com 14 dígitos,
e-mail com formato válido, senha com no mínimo 8 caracteres, confirmação
igual à senha) antes de qualquer chamada à API, e validação equivalente
repetida no back-end — nenhuma validação de segurança depende só do
front-end.

### 2.3 Login (`login.html`)
Autenticação por e-mail e senha. Em caso de sucesso, a API devolve um token
JWT que o front-end guarda em `localStorage` e passa a enviar em todas as
chamadas autenticadas subsequentes.

### 2.4 Painel de consumo (`dashboard.html`)
A tela em que a empresa já cadastrada passa a maior parte do tempo. Reúne:

- **KPIs** de água (m³), energia (kWh), resíduos (kg) e um "índice de
  desperdício" qualitativo, cada um com a variação percentual em relação ao
  mês anterior.
- **Gráfico de linha** (Chart.js) comparando os três recursos ao longo de 6
  ou 12 meses, com seletor de período.
- **Metas de sustentabilidade**, cada uma com uma barra de progresso visual
  indicando o quanto já foi percorrido rumo à redução prometida.
- **Tabela dos últimos registros de consumo**, com um selo de status
  (dentro da meta / acima da média / acima do limite).
- **Formulário de registro rápido**, para lançar um novo dado de consumo
  sem sair do painel.
- **Recomendações automáticas**, geradas por uma regra estatística simples
  (desvio em relação à média histórica do recurso) — um alerta rápido,
  distinto e mais leve do que a análise completa do Consultor de IA.

### 2.5 Consultor de IA (`consultor-ia.html`)
Funcionalidade adicionada para atender ao pedido de uma segunda camada de
inteligência, mais rica que os alertas automáticos do painel: um formulário
de **campos fixos** (consumo de água, consumo de energia, número de
funcionários, recursos/insumos utilizados, infraestrutura, objetivo da
empresa) que, ao ser enviado, é traduzido pelo back-end em um prompt único e
enviado a um modelo de linguagem (OpenAI ou Gemini). A resposta volta
estruturada em três blocos fixos — **Diagnóstico**, **Sugestões de curto
prazo** e **Investimentos futuros** — e cada análise gerada fica salva no
histórico da empresa. O raciocínio completo por trás dessa funcionalidade
está detalhado na Seção 7.

---

## 3. Arquitetura da solução

A plataforma segue uma arquitetura em três camadas, clássica para este porte
de aplicação — escolhida por ser simples de entender, de documentar e de
apresentar academicamente, sem exigir infraestrutura além de um servidor
Python e um MySQL:

```
┌─────────────────────┐      HTTP/JSON       ┌──────────────────────┐      SQL       ┌──────────────┐
│   Front-end          │  ───────────────▶   │   Back-end             │  ──────────▶  │   MySQL        │
│   HTML + CSS + JS     │  ◀───────────────   │   Flask (Python)       │  ◀──────────  │   residuo_db   │
│   (estático, sem build)│                    │   API REST + JWT       │                │                │
└─────────────────────┘                      └───────────┬──────────┘                └──────────────┘
                                                            │
                                                            │ HTTPS
                                                            ▼
                                                ┌──────────────────────┐
                                                │  Provedor de IA        │
                                                │  OpenAI ou Gemini      │
                                                └──────────────────────┘
```

- O **front-end** é estático (HTML/CSS/JS puro) e não depende de build,
  bundler ou framework — pode ser aberto direto ou servido por qualquer
  servidor HTTP simples. Ele nunca fala diretamente com o banco de dados nem
  com o provedor de IA: tudo passa pela API Flask.
- O **back-end** concentra toda a regra de negócio, validação e autenticação,
  e é o único componente com acesso às credenciais do banco de dados e às
  chaves de API de IA — nenhuma chave de OpenAI/Gemini chega ao navegador.
- O **banco de dados** é relacional (MySQL), porque os dados do domínio
  (empresas, registros de consumo, metas) são naturalmente tabulares e têm
  relações claras entre si (uma empresa tem muitos registros de consumo, uma
  meta pertence a um recurso, etc.).

---

## 4. Tecnologias utilizadas

### 4.1 Front-end — HTML5, CSS3, JavaScript

| Escolha | Motivo |
|---|---|
| HTML/CSS/JS "puro", sem framework | O pré-projeto cita React como opção ("se necessário"). Como a base ainda é um MVP com 5 páginas e pouca interatividade compartilhada entre telas, um framework React traria custo de build/tooling sem ganho proporcional. JavaScript puro mantém o projeto abrível em qualquer navegador, sem `npm install`, o que facilita avaliação acadêmica e deploys simples. |
| Chart.js (via CDN) | Biblioteca leve e com curva de aprendizado baixa para o gráfico de consumo do painel, sem exigir empacotamento. |
| Fontes via Google Fonts (Fraunces + IBM Plex Sans/Mono) | Ver Seção 8.1. |

> **Nota de evolução:** a arquitetura em blueprints do back-end e o consumo
> da API via `fetch` já deixam o front-end pronto para uma futura migração
> incremental para React (por exemplo, primeiro o `dashboard.html`), caso o
> projeto cresça em interatividade.

### 4.2 Back-end — Python + Flask

| Escolha | Motivo |
|---|---|
| Flask em vez de Django | O escopo é uma API REST relativamente enxuta (autenticação, CRUD de consumo/metas, integração com IA). Flask evita a estrutura mais pesada do Django (ORM, admin, templates) que não seria usada aqui, e é mais rápido de documentar em um projeto acadêmico. |
| Organização em *Blueprints* (`routes/auth.py`, `consumos.py`, `metas.py`, `recomendacoes.py`, `ia.py`) | Cada domínio de negócio isolado em seu próprio arquivo, facilitando manutenção e leitura — e deixando claro, por exemplo, que a lógica de IA vive só em `ia.py` + `services/ia_service.py`, sem se misturar com o CRUD de consumo. |
| Autenticação via JWT (`PyJWT`) | Permite ao front-end estático (sem sessão de servidor) manter o usuário autenticado apenas guardando um token, sem precisar de cookies de sessão ou de um servidor com estado. |
| Hash de senha com `werkzeug.security` | Nunca armazenar senha em texto plano; abordagem padrão do próprio ecossistema Flask, sem dependência extra. |
| `Flask-Cors` | O front-end pode ser servido em uma porta/domínio diferente do back-end (ex.: `8080` vs `5000`); CORS habilitado evita bloqueio do navegador nessa separação. |

### 4.3 Banco de dados — MySQL

| Escolha | Motivo |
|---|---|
| MySQL (em vez de um banco NoSQL) | O pré-projeto já especifica MySQL. Além disso, os dados são fortemente relacionais (empresa → consumos → recursos → metas), o que se beneficia de chaves estrangeiras, `JOIN`s e integridade referencial — um banco relacional é a escolha natural. |
| `mysql-connector-python` com *connection pooling* | Evita abrir/fechar uma conexão nova a cada requisição; o pool (`database.py`) é criado uma única vez e reaproveitado. |
| Tabela `recursos` separada (em vez de um `ENUM` fixo de "água/energia/...") | Permite adicionar um novo tipo de recurso monitorado (ex.: gás, papel) sem alterar o schema — só uma linha nova na tabela. |
| Tipo `JSON` nativo do MySQL para `sugestoes_curto_prazo` e `investimentos_futuros` | A resposta da IA já vem estruturada em listas; guardar como `JSON` evita criar tabelas auxiliares só para uma lista de textos curtos, mantendo a leitura simples (`SELECT` único por análise). |

### 4.4 Inteligência Artificial — OpenAI / Gemini

Ver Seção 7 para a justificativa completa das decisões desta camada.

### 4.5 Segurança — LGPD

O tratamento de dados de empresas cadastradas (CNPJ, e-mail, dados de
consumo) segue princípios da Lei Geral de Proteção de Dados, detalhado na
Seção 10.

---

## 5. Modelo de dados

O schema (`database/schema.sql`) tem sete tabelas:

| Tabela | Finalidade |
|---|---|
| `empresas` | Conta principal da plataforma: nome, CNPJ, porte, setor, e-mail, senha (hash). |
| `usuarios` | Usuários vinculados a uma empresa (admin/gestor/colaborador) — previsto para quando mais de uma pessoa da mesma empresa precisar de acesso. |
| `recursos` | Catálogo de tipos de recurso monitorado (água, energia, matéria-prima, resíduo), cada um com sua unidade de medida. |
| `consumos` | Registros de consumo/produção lançados pela empresa, vinculados a um recurso e a uma data. |
| `metas` | Metas de redução percentual por recurso, com período e status. |
| `recomendacoes` | Alertas simples gerados pela regra estatística do painel. |
| `analises_ia` | Histórico das análises completas geradas pelo Consultor de IA — entrada (campos do formulário) e saída (diagnóstico + as duas listas) na mesma linha. |

**Decisão de design:** `recursos` como tabela à parte (em vez de `ENUM`) e
`analises_ia` guardando tanto a entrada quanto a saída da IA na mesma linha
(em vez de tabelas separadas) foram escolhas para favorecer simplicidade de
consulta em um projeto deste porte, mesmo sabendo que, em uma escala maior,
a entrada normalmente seria normalizada à parte.

---

## 6. API — endpoints do back-end

| Método | Rota | Autenticação | Descrição |
|---|---|:---:|---|
| `POST` | `/api/empresas` | — | Cadastra uma nova empresa e devolve um token JWT. |
| `POST` | `/api/auth/login` | — | Autentica por e-mail/senha e devolve um token JWT. |
| `POST` | `/api/consumos` | JWT | Registra uma leitura de consumo de um recurso. |
| `GET` | `/api/consumos` | JWT | Lista os últimos registros de consumo da empresa. |
| `GET` | `/api/dashboard` | JWT | Consumo agregado por recurso/mês, para alimentar o gráfico do painel. |
| `POST` | `/api/metas` | JWT | Cria uma meta de redução percentual para um recurso. |
| `GET` | `/api/metas` | JWT | Lista as metas da empresa. |
| `GET` | `/api/recomendacoes` | JWT | Gera alertas rápidos por desvio estatístico em relação à média. |
| `POST` | `/api/ia/analise` | JWT | Envia os campos fixos ao Consultor de IA e devolve o plano de ação em JSON. |
| `GET` | `/api/ia/analises` | JWT | Histórico de análises já geradas pela IA para a empresa. |
| `GET` | `/api/health` | — | Checagem simples de disponibilidade da API. |

Todas as rotas autenticadas leem o token do header
`Authorization: Bearer <token>`, decodificado em `routes/auth_utils.py`.

---

## 7. Consultor de IA — decisões de implementação

Esta funcionalidade foi a mais recente adição ao projeto e mereceu um
conjunto de decisões deliberadas, documentadas aqui em detalhe por serem as
mais específicas do pedido original:

### 7.1 System prompt fixo e não negociável
O prompt de sistema (`services/ia_service.py`, constante `SYSTEM_PROMPT`) é
**fixo no código do back-end** e nunca é composto a partir de texto vindo do
usuário. Isso existe por dois motivos:

1. **Consistência**: a IA deve sempre se comportar como o mesmo "consultor",
   independentemente de quem está usando a plataforma.
2. **Segurança de escopo**: como o prompt define regras estritas ("recuse
   qualquer pergunta que não seja sobre dados da empresa ou sustentabilidade
   corporativa"), mantê-lo fixo e isolado do input do usuário reduz o risco
   de o usuário conseguir manipulá-lo (prompt injection) para fugir do
   escopo definido.

### 7.2 Campos fixos no formulário, não texto livre
O formulário do Consultor de IA (`consultor-ia.html`) usa **seis campos
específicos** (consumo de água, consumo de energia, número de funcionários,
recursos/insumos, infraestrutura, objetivo) em vez de uma caixa de texto
livre. Motivos:

- **Previsibilidade da resposta**: dados estruturados chegam à IA sempre no
  mesmo formato, o que torna o diagnóstico mais consistente entre empresas
  diferentes.
- **Redução de superfície de abuso**: um campo de texto livre é o principal
  vetor para tentativas de fazer a IA sair do escopo definido no system
  prompt. Com campos fixos, o único texto "livre" que chega ao modelo são
  duas descrições curtas (recursos e infraestrutura), já inseridas dentro de
  um template de prompt fixo (`montar_prompt_usuario`), nunca como uma
  mensagem solta do usuário.
- **Validação objetiva**: números negativos, campos vazios ou fora de
  formato são barrados tanto no front-end (`consultor.js`) quanto no
  back-end (`routes/ia.py`, função `_validar_campos`) antes mesmo de chamar
  a IA — evitando gastar uma chamada de API com um input inválido.

### 7.3 Temperature 0.2 em todas as chamadas
Configurado como constante (`TEMPERATURE = 0.2`) e aplicado igualmente na
chamada à OpenAI e à Gemini. Um valor baixo de temperatura foi escolhido
porque o produto é uma **análise quase-diagnóstica**, não um exercício
criativo: duas empresas com números de consumo parecidos devem receber
recomendações parecidas, e a mesma empresa rodando a análise duas vezes não
deveria receber diagnósticos contraditórios.

### 7.4 Resposta forçada em JSON estruturado
Em vez de pedir à IA que devolva texto formatado em markdown ou com
marcadores `[DIAGNÓSTICO]`/`[SUGESTÕES]`/`[INVESTIMENTOS]` soltos no corpo da
mensagem, o back-end força a saída em **JSON**:

```json
{
  "diagnostico": "texto corrido com a análise dos pontos críticos",
  "sugestoes_curto_prazo": ["ação 1", "ação 2", "ação 3"],
  "investimentos_futuros": ["ação 1", "ação 2", "ação 3"]
}
```

- Na **OpenAI**, isso é feito com `response_format={"type": "json_object"}`
  no `chat.completions.create`.
- Na **Gemini**, o equivalente é `generation_config.response_mime_type:
  "application/json"`.

Essa escolha existe porque o JSON permite ao front-end (`consultor.js`)
**renderizar cada parte do plano de ação em um bloco visual diferente**
(diagnóstico em um parágrafo, as duas listas de ações em `<ul>` estilizadas)
em vez de precisar fazer parsing frágil de texto livre com regex — o que
quebraria facilmente se a IA mudasse a formatação de uma chamada para outra.

### 7.5 Abstração entre provedores (OpenAI *ou* Gemini)
`services/ia_service.py` expõe uma única função pública,
`gerar_analise(dados)`, que decide internamente se chama `_chamar_openai`
ou `_chamar_gemini` de acordo com a variável de ambiente `IA_PROVIDER`. O
restante da aplicação (rota `ia.py`, front-end) não sabe nem precisa saber
qual provedor está por trás — trocar de OpenAI para Gemini é uma mudança de
configuração (`.env`), não de código. Essa decisão reduz o acoplamento do
produto a um único fornecedor de IA, relevante para um projeto que pode
evoluir ou trocar de provedor por custo, limite de uso ou disponibilidade.

### 7.6 Persistência do histórico
Cada chamada bem-sucedida ao Consultor de IA é salva na tabela
`analises_ia`, guardando tanto os dados de entrada quanto o resultado. Isso
permite, no futuro, que a empresa reveja análises antigas e compare a
evolução do diagnóstico ao longo do tempo — hoje já exposto via `GET
/api/ia/analises`, ainda sem uma tela dedicada no front-end (ver Seção 13).

### 7.7 Tratamento de erro sem quebrar a experiência
Se a chave de API não estiver configurada, se a chamada ao provedor falhar,
ou se a IA devolver um JSON malformado, a exceção customizada
`IAServiceError` é capturada na rota e devolvida como um erro `502` com uma
mensagem legível — o formulário mostra essa mensagem no lugar do plano de
ação, sem quebrar a página nem expor detalhes internos (stack trace, chave
de API, etc.) ao usuário final.

---

## 8. Design, layout e identidade visual

### 8.1 Paleta e tipografia
A identidade visual parte da **cor oficial do ODS 12** (um mostarda/dourado
terroso) combinada com um verde-tinta escuro, evitando tanto o azul
corporativo genérico quanto o verde-claro "eco" clichê de produtos de
sustentabilidade:

| Token | Cor | Uso |
|---|---|---|
| `--ink` | `#14261c` (verde-tinta escuro) | Fundos escuros (hero, footer, seção de tecnologia), textos de destaque |
| `--mustard` / `--mustard-bright` | `#c89b3c` / `#e0b54d` | Cor de assinatura da marca — CTAs, destaques, ícones de progresso |
| `--paper` / `--paper-soft` | `#e8e4ce` / `#f1eee0` | Fundo principal, tom "papel", mais aconchegante que um branco puro |
| `--danger` / `--ok` | terracota / verde-musgo | Estados negativos/positivos (badges de consumo, deltas de KPI) |

Duas famílias tipográficas, escolhidas para transmitir "consultoria séria",
sem parecer nem um site de banco nem um site "verde" genérico:

- **Fraunces** (serifada, com peso editorial) para títulos — dá um tom mais
  autoral e menos corporativo-genérico ao produto.
- **IBM Plex Sans** para o corpo do texto, e **IBM Plex Mono** para dados,
  rótulos técnicos e números (KPIs, tags de tecnologia, timestamps) — o uso
  de uma fonte monoespaçada para números reforça a ideia de "dado medido",
  diferenciando visualmente conteúdo editorial de conteúdo quantitativo.

### 8.2 Elemento de marca: o numeral "12"
O logo é a palavra "Resíduo" com um selo `12` ao lado, e a página inicial e
as telas de autenticação usam um grande **"12" fantasma** (contorno fino,
quase invisível) como elemento gráfico de fundo. Essa escolha faz referência
direta e não-genérica ao **ODS 12** — em vez de recorrer a ícones
genéricos de "sustentabilidade" (folhas, globos, setas de reciclagem), o
número do próprio Objetivo de Desenvolvimento Sustentável vira o motivo
visual recorrente da marca.

### 8.3 Motivo visual de "medição"
Vários componentes repetem a metáfora de **medidor/mostrador circular**
(`dial-ring` no hero, KPIs com deltas, barras de progresso das metas): a
plataforma existe para *medir* consumo, e o layout tenta deixar isso visível
mesmo antes de o usuário ler qualquer texto.

### 8.4 Layout responsivo
O layout é construído em CSS Grid/Flexbox com breakpoints em `980px`: abaixo
disso, grids de 2 a 4 colunas colapsam para uma coluna, a navegação principal
e o menu lateral do painel se ocultam (priorizando o conteúdo em telas
pequenas), e o numeral decorativo "12" reduz de tamanho para não competir
com o conteúdo em telas estreitas.

### 8.5 Componentização do CSS
Todo o CSS vive em um único arquivo (`css/style.css`), organizado por seção
(tokens → header → hero → seções → cards → timeline → tech → CTA → footer →
formulários → dashboard → responsivo) e reaproveitado entre as cinco
páginas. Classes utilitárias como `.card`, `.panel`, `.btn-*`, `.field` e
`.badge` são compartilhadas entre a landing page, o painel e os formulários,
para manter consistência visual sem duplicar regras de estilo.

---

## 9. Experiência do usuário (UX) e fluxos de navegação

### 9.1 Fluxo principal (visitante → cliente ativo)

```
Landing (index.html)
   │  "Cadastrar empresa"
   ▼
Cadastro (cadastro.html) ──▶ validação client-side ──▶ POST /api/empresas
   │  sucesso → token salvo → redireciona
   ▼
Painel (dashboard.html) ──▶ registra consumo / acompanha metas
   │  "Gerar plano de ação completo com IA"
   ▼
Consultor de IA (consultor-ia.html) ──▶ formulário de campos fixos ──▶ plano de ação em 3 blocos
```

### 9.2 Decisões de UX específicas

- **Formulários com validação imediata e mensagens de erro por campo**
  (classe `.has-error` + `.error-msg`), em vez de um único alerta genérico
  no topo — o usuário sabe exatamente qual campo corrigir sem precisar
  reler o formulário inteiro.
- **Estado de carregamento no botão** do Consultor de IA (texto muda para
  "Analisando..." e o botão é desabilitado) — chamadas a um LLM levam
  alguns segundos, e o feedback evita que o usuário clique múltiplas vezes
  ou pense que a página travou.
- **Placeholder explicativo no painel de resultado da IA**, antes do
  primeiro envio, orientando o que vai aparecer ali — evita uma tela vazia
  e confusa na primeira visita.
- **CTA cruzado entre painel e Consultor de IA**: o painel tem um link
  direto ("Gerar plano de ação completo com IA →") a partir das
  recomendações rápidas, guiando o usuário do alerta simples e automático
  para a análise mais completa quando ele quiser se aprofundar.
- **Navegação consistente**: os mesmos três destinos (Painel, Consultor de
  IA, Sobre a plataforma) aparecem tanto na navbar superior quanto na
  barra lateral do painel, para que o usuário nunca perca a referência de
  onde pode ir a partir de qualquer tela autenticada.
- **Linguagem em português, direta e sem jargão técnico** em toda a
  interface voltada ao usuário final (diferente da documentação e dos
  comentários de código, em português técnico) — coerente com o público-alvo
  de pequenas empresas descrito na Seção 1.

### 9.3 Acessibilidade
- Uso de elementos semânticos (`<header>`, `<nav>`, `<main>`, `<footer>`,
  `<label for="">` associado a cada campo).
- Contraste entre texto e fundo verificado nas combinações principais
  (texto claro sobre `--ink`, texto escuro sobre `--paper`).
- Respeito à preferência do sistema por movimento reduzido
  (`prefers-reduced-motion`), desativando a rolagem suave e reduzindo
  transições para quem configurou essa preferência no navegador/SO.

---

## 10. Segurança e privacidade

| Prática adotada | Onde |
|---|---|
| Senhas nunca armazenadas em texto plano | `werkzeug.security.generate_password_hash` em `routes/auth.py` |
| Autenticação sem estado via JWT, com expiração de 7 dias | `routes/auth.py` (`_gerar_token`) |
| Validação de entrada duplicada (front-end + back-end) | Formulários de cadastro, consumo, metas e Consultor de IA |
| Chaves de API de IA e credenciais de banco nunca expostas ao navegador | Ficam apenas em variáveis de ambiente do back-end (`.env`), lidas por `database.py` e `ia_service.py` |
| CORS explícito, controlado pelo back-end | `Flask-Cors` em `app.py` |
| Prompt de sistema fixo, isolado do input do usuário | Ver Seção 7.1 |
| Referência a conformidade com a LGPD | Citada na landing page (seção Tecnologias) como princípio a seguir no tratamento de dados de empresas cadastradas |

---

## 11. Estrutura de pastas e arquivos

```
projeto-ods12/
├── frontend/
│   ├── index.html            Landing institucional
│   ├── cadastro.html         Cadastro de empresa
│   ├── login.html            Login
│   ├── dashboard.html        Painel de consumo, metas e recomendações
│   ├── consultor-ia.html     Consultor de sustentabilidade com IA
│   ├── css/style.css         Design system e todos os estilos do site
│   └── js/
│       ├── main.js           Validação de formulários + chamadas à API
│       ├── dashboard.js      Gráfico de consumo (Chart.js)
│       └── consultor.js      Envio do formulário de IA + renderização do plano
├── backend/
│   ├── app.py                 Ponto de entrada Flask, registra as rotas
│   ├── database.py            Pool de conexões MySQL
│   ├── routes/
│   │   ├── auth.py                Cadastro de empresa + login (JWT)
│   │   ├── consumos.py            Registro e consulta de consumo
│   │   ├── metas.py               Metas de redução
│   │   ├── recomendacoes.py       Alertas por desvio estatístico
│   │   ├── ia.py                  Consultor de IA (rota + persistência)
│   │   └── auth_utils.py          Leitura do token JWT
│   ├── services/
│   │   └── ia_service.py          Integração com OpenAI/Gemini
│   ├── requirements.txt
│   └── .env.example
├── database/
│   └── schema.sql              Schema MySQL completo
└── README.md                   Guia de instalação e execução
```

---

## 12. Decisões técnicas — resumo e justificativas

| Decisão | Alternativa considerada | Por que essa escolha venceu |
|---|---|---|
| JS puro no front-end, sem React | React (citado como opção no pré-projeto) | Menor custo de setup para um MVP de 5 páginas; sem build, mais fácil de rodar e avaliar |
| Flask em vez de Django | Django | API enxuta não precisa de ORM/admin/templates do Django |
| MySQL relacional | Banco NoSQL (ex.: MongoDB) | Dados fortemente relacionais (empresa → consumo → recurso → meta); já era requisito do pré-projeto |
| JWT (stateless) | Sessão de servidor com cookies | Front-end estático não mantém sessão; JWT é mais simples de integrar em uma API pura |
| Tabela `recursos` separada em vez de `ENUM` | `ENUM` fixo no schema | Permite adicionar tipos de recurso sem alterar o schema |
| IA com provedor plugável (OpenAI/Gemini) | Fixar um único provedor | Reduz acoplamento a um fornecedor; troca por `.env`, sem mudar código |
| Resposta da IA em JSON estruturado | Texto livre com marcadores `[DIAGNÓSTICO]` etc. | Parsing confiável no front-end, sem depender de regex sobre texto livre |
| Campos fixos no formulário de IA | Caixa de texto único e livre | Reduz risco de fuga de escopo (prompt injection) e torna a resposta mais previsível |
| Temperature 0.2 na IA | Valor padrão (geralmente ~0.7–1.0) | Análises mais consistentes e repetíveis para dados de consumo parecidos |
| CSS em arquivo único, sem pré-processador | Sass/Tailwind | Projeto pequeno o suficiente para não justificar build step extra |

---

## 13. Limitações conhecidas e próximos passos

Documentadas de forma transparente, como convém a uma base de MVP:

- O gráfico do painel (`dashboard.js`) ainda usa **dados de exemplo**
  embutidos no JavaScript; o endpoint real `GET /api/dashboard` já existe no
  back-end, mas a integração no front-end é o próximo passo natural.
- O histórico de análises de IA (`GET /api/ia/analises`) já é persistido no
  banco, mas ainda não tem uma tela dedicada no front-end para revisão.
- O módulo `recomendacoes.py` usa uma regra estatística simples (desvio em
  relação à média) como *placeholder* explícito para um futuro modelo de
  Machine Learning treinado com o histórico real de consumo das empresas —
  conforme previsto no item de IA do pré-projeto original.
- Não há ainda testes automatizados nem página formal de política de
  privacidade/termos de uso, apontados como pendências no `README.md`.
- A tabela `usuarios` (múltiplos usuários por empresa) existe no schema mas
  ainda não tem rotas de API nem telas associadas — hoje o login autentica
  diretamente a empresa, não um usuário individual dela.
