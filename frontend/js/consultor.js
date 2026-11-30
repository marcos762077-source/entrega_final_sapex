/* ==========================================================================
   Resíduo — Consultor de IA
   Envia os campos fixos do formulário para POST /api/ia/analise e renderiza
   a resposta estruturada (diagnóstico / curto prazo / investimentos futuros).
   Depende de setFieldError() e apiRequest(), definidos em main.js.
   ========================================================================== */

const iaForm = document.getElementById('iaForm');

if (iaForm) {
  const submitBtn = document.getElementById('iaSubmitBtn');
  const errorEl = document.getElementById('iaError');
  const placeholderEl = document.getElementById('iaPlaceholder');
  const resultEl = document.getElementById('iaResult');

  iaForm.addEventListener('submit', async (e) => {
    e.preventDefault();
    errorEl.classList.remove('show');

    const dados = {
      consumo_agua: document.getElementById('consumo_agua').value,
      consumo_energia: document.getElementById('consumo_energia').value,
      num_funcionarios: document.getElementById('num_funcionarios').value,
      recursos_utilizados: document.getElementById('recursos_utilizados').value.trim(),
      infraestrutura: document.getElementById('infraestrutura').value.trim(),
      objetivo: document.getElementById('objetivo').value
    };

    if (!validarFormularioIA(dados)) return;

    submitBtn.classList.add('loading');
    submitBtn.disabled = true;
    submitBtn.textContent = 'Analisando...';

    const { ok, data } = await apiRequest('/ia/analise', 'POST', dados);

    submitBtn.classList.remove('loading');
    submitBtn.disabled = false;
    submitBtn.textContent = 'Gerar plano de ação';

    if (ok) {
      renderizarResultadoIA(data);
    } else {
      errorEl.textContent = data.erro || 'Não foi possível gerar a análise. Tente novamente.';
      errorEl.classList.add('show');
    }
  });
}

function validarFormularioIA(dados) {
  let valid = true;

  const agua = Number(dados.consumo_agua);
  setFieldError('f-consumo_agua', dados.consumo_agua === '' || isNaN(agua) || agua < 0);
  if (dados.consumo_agua === '' || isNaN(agua) || agua < 0) valid = false;

  const energia = Number(dados.consumo_energia);
  setFieldError('f-consumo_energia', dados.consumo_energia === '' || isNaN(energia) || energia < 0);
  if (dados.consumo_energia === '' || isNaN(energia) || energia < 0) valid = false;

  const funcionarios = Number(dados.num_funcionarios);
  setFieldError('f-num_funcionarios', dados.num_funcionarios === '' || isNaN(funcionarios) || funcionarios < 0);
  if (dados.num_funcionarios === '' || isNaN(funcionarios) || funcionarios < 0) valid = false;

  setFieldError('f-recursos_utilizados', !dados.recursos_utilizados);
  if (!dados.recursos_utilizados) valid = false;

  setFieldError('f-infraestrutura', !dados.infraestrutura);
  if (!dados.infraestrutura) valid = false;

  setFieldError('f-objetivo', !dados.objetivo);
  if (!dados.objetivo) valid = false;

  return valid;
}

function renderizarResultadoIA(resultado) {
  document.getElementById('iaPlaceholder').style.display = 'none';
  document.getElementById('iaResult').style.display = 'block';

  document.getElementById('iaDiagnostico').textContent = resultado.diagnostico || '';

  const curtoPrazoEl = document.getElementById('iaCurtoPrazo');
  curtoPrazoEl.innerHTML = '';
  (resultado.sugestoes_curto_prazo || []).forEach(item => {
    const li = document.createElement('li');
    li.textContent = item;
    curtoPrazoEl.appendChild(li);
  });

  const investimentosEl = document.getElementById('iaInvestimentos');
  investimentosEl.innerHTML = '';
  (resultado.investimentos_futuros || []).forEach(item => {
    const li = document.createElement('li');
    li.textContent = item;
    investimentosEl.appendChild(li);
  });
}
