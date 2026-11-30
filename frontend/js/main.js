/* ==========================================================================
   Resíduo — JS principal
   Validação de formulários e chamadas à API (backend Flask + MySQL)
   ========================================================================== */

const API_BASE_URL = 'http://localhost:5000/api';

/** Marca/desmarca erro visual em um campo do formulário. */
function setFieldError(fieldId, hasError) {
  const el = document.getElementById(fieldId);
  if (!el) return;
  el.classList.toggle('has-error', hasError);
}

function isValidEmail(value) {
  return /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(value);
}

/** Faz uma requisição JSON à API, retornando { ok, data }. Anexa o token de
 *  login (quando existir) para rotas que exigem empresa autenticada. */
async function apiRequest(path, method, payload) {
  const headers = { 'Content-Type': 'application/json' };
  const token = localStorage.getItem('residuo_token');
  if (token) headers['Authorization'] = `Bearer ${token}`;

  try {
    const res = await fetch(`${API_BASE_URL}${path}`, {
      method,
      headers,
      body: payload ? JSON.stringify(payload) : undefined
    });
    const data = await res.json().catch(() => ({}));
    return { ok: res.ok, data };
  } catch (err) {
    // Backend indisponível (ex.: rodando só o front-end de forma estática).
    return { ok: false, data: { erro: 'Não foi possível conectar ao servidor.' } };
  }
}

/* ---------- Cadastro de empresa ---------- */
const cadastroForm = document.getElementById('cadastroForm');
if (cadastroForm) {
  cadastroForm.addEventListener('submit', async (e) => {
    e.preventDefault();

    const nome = document.getElementById('nomeEmpresa').value.trim();
    const cnpj = document.getElementById('cnpj').value.trim();
    const porte = document.getElementById('porte').value;
    const setor = document.getElementById('setor').value;
    const email = document.getElementById('email').value.trim();
    const senha = document.getElementById('senha').value;
    const senha2 = document.getElementById('senha2').value;

    let valid = true;
    setFieldError('f-nome', !nome); if (!nome) valid = false;
    const cnpjDigits = cnpj.replace(/\D/g, '');
    setFieldError('f-cnpj', cnpjDigits.length !== 14); if (cnpjDigits.length !== 14) valid = false;
    setFieldError('f-porte', !porte); if (!porte) valid = false;
    setFieldError('f-setor', !setor); if (!setor) valid = false;
    setFieldError('f-email', !isValidEmail(email)); if (!isValidEmail(email)) valid = false;
    setFieldError('f-senha', senha.length < 8); if (senha.length < 8) valid = false;
    setFieldError('f-senha2', senha2 !== senha || !senha2); if (senha2 !== senha || !senha2) valid = false;

    const successEl = document.getElementById('formSuccess');
    const errorEl = document.getElementById('formError');
    successEl.classList.remove('show');
    errorEl.classList.remove('show');

    if (!valid) {
      errorEl.classList.add('show');
      return;
    }

    const { ok, data } = await apiRequest('/empresas', 'POST', {
      nome_fantasia: nome,
      cnpj: cnpjDigits,
      porte,
      setor,
      email,
      senha
    });

    if (ok) {
      if (data.token) localStorage.setItem('residuo_token', data.token);
      successEl.classList.add('show');
      setTimeout(() => { window.location.href = 'dashboard.html'; }, 900);
    } else {
      errorEl.textContent = data.erro || 'Não foi possível concluir o cadastro. Tente novamente.';
      errorEl.classList.add('show');
    }
  });
}

/* ---------- Login ---------- */
const loginForm = document.getElementById('loginForm');
if (loginForm) {
  loginForm.addEventListener('submit', async (e) => {
    e.preventDefault();

    const email = document.getElementById('email').value.trim();
    const senha = document.getElementById('senha').value;

    let valid = true;
    setFieldError('f-email', !isValidEmail(email)); if (!isValidEmail(email)) valid = false;
    setFieldError('f-senha', senha.length === 0); if (senha.length === 0) valid = false;

    const errorEl = document.getElementById('formError');
    errorEl.classList.remove('show');
    if (!valid) { errorEl.classList.add('show'); return; }

    const { ok, data } = await apiRequest('/auth/login', 'POST', { email, senha });

    if (ok) {
      if (data.token) localStorage.setItem('residuo_token', data.token);
      window.location.href = 'dashboard.html';
    } else {
      errorEl.textContent = data.erro || 'E-mail ou senha incorretos.';
      errorEl.classList.add('show');
    }
  });
}

/* ---------- Registro rápido de consumo (dashboard) ---------- */
const registroForm = document.getElementById('registroForm');
if (registroForm) {
  registroForm.addEventListener('submit', async (e) => {
    e.preventDefault();

    const recurso = document.getElementById('recurso').value;
    const quantidade = document.getElementById('quantidade').value;

    let valid = true;
    setFieldError('f-recurso', !recurso); if (!recurso) valid = false;
    setFieldError('f-quantidade', !quantidade || Number(quantidade) <= 0); if (!quantidade || Number(quantidade) <= 0) valid = false;
    if (!valid) return;

    await apiRequest('/consumos', 'POST', { recurso, quantidade: Number(quantidade) });
    registroForm.reset();
  });
}
