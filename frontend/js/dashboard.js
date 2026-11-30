/* ==========================================================================
   Resíduo — Gráfico do painel
   Em produção, os dados viriam de GET /api/consumos?empresa_id=...
   Aqui usamos dados de exemplo para ilustrar a base visual do painel.
   ========================================================================== */

const seriesPorPeriodo = {
  '6m': {
    labels: ['Mar', 'Abr', 'Mai', 'Jun', 'Jul', 'Ago'],
    agua: [44, 41, 39, 43, 40, 38.2],
    energia: [1180, 1210, 1150, 1260, 1170, 1240],
    residuos: [120, 115, 108, 101, 99, 96]
  },
  '12m': {
    labels: ['Set', 'Out', 'Nov', 'Dez', 'Jan', 'Fev', 'Mar', 'Abr', 'Mai', 'Jun', 'Jul', 'Ago'],
    agua: [52, 50, 49, 47, 46, 45, 44, 41, 39, 43, 40, 38.2],
    energia: [1050, 1090, 1120, 1300, 1260, 1200, 1180, 1210, 1150, 1260, 1170, 1240],
    residuos: [140, 138, 132, 128, 125, 122, 120, 115, 108, 101, 99, 96]
  }
};

const ctx = document.getElementById('consumoChart');
let consumoChart;

function renderChart(range) {
  const s = seriesPorPeriodo[range];
  const ink = getComputedStyle(document.documentElement).getPropertyValue('--ink').trim();
  const mustard = getComputedStyle(document.documentElement).getPropertyValue('--mustard').trim();
  const muted = getComputedStyle(document.documentElement).getPropertyValue('--muted').trim();

  if (consumoChart) consumoChart.destroy();

  consumoChart = new Chart(ctx, {
    type: 'line',
    data: {
      labels: s.labels,
      datasets: [
        { label: 'Água (m³)', data: s.agua, borderColor: '#4d7a4f', backgroundColor: 'transparent', tension: 0.35, pointRadius: 3 },
        { label: 'Energia (kWh ÷10)', data: s.energia.map(v => v / 10), borderColor: mustard, backgroundColor: 'transparent', tension: 0.35, pointRadius: 3 },
        { label: 'Resíduos (kg)', data: s.residuos, borderColor: '#a8452f', backgroundColor: 'transparent', tension: 0.35, pointRadius: 3 }
      ]
    },
    options: {
      responsive: true,
      plugins: {
        legend: { position: 'bottom', labels: { color: ink, font: { family: 'IBM Plex Sans', size: 12 } } }
      },
      scales: {
        x: { ticks: { color: muted, font: { family: 'IBM Plex Mono', size: 11 } }, grid: { display: false } },
        y: { ticks: { color: muted, font: { family: 'IBM Plex Mono', size: 11 } }, grid: { color: 'rgba(20,38,28,0.08)' } }
      }
    }
  });
}

if (ctx) {
  renderChart('6m');

  document.querySelectorAll('.panel-head .tabs button').forEach(btn => {
    btn.addEventListener('click', () => {
      document.querySelectorAll('.panel-head .tabs button').forEach(b => b.classList.remove('active'));
      btn.classList.add('active');
      renderChart(btn.dataset.range);
    });
  });
}
