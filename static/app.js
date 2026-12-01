const state = {
  activeTab: 'autodiagnostico',
  activeAxis: 'Competencias Técnicas',
  cvLeftPane: 'editor',
  editingMetaIndices: new Set(),
  activePlanYearIndex: 0,
  autodiagnostico: [],
  foda: {},
  propuestaValor: {},
  cvPerfil: { checklist: [] },
  pitchStar: { preguntas_star: [] },
  activeStarIndex: 0,
  metasSmart: [],
  planCarrera: [],
  recomendacionesData: {
    categorias_en_brecha: [],
    recomendaciones: [],
    catalogo_completo: [],
    resumen_ejes: []
  },
  resourceViewMode: 'brechas',
  radarChart: null,
  timerSeconds: 0,
  timerInterval: null,
  timerRunning: false
};

const TAB_META = {
  autodiagnostico: {
    title: 'Autodiagnóstico Radar y Matriz FODA',
    subtitle: 'Evalúa 16 competencias clave (escala 1–5) y analiza tu posicionamiento estratégico.'
  },
  propuesta: {
    title: 'Propósito y Propuesta de Valor',
    subtitle: 'Define tu horizonte a 3 años y tus ventajas diferenciales en Ingeniería de Software con IA.'
  },
  cv: {
    title: 'CV Formato ATS y Marca Digital',
    subtitle: 'Edita tu currículum optimizado para filtros ATS, audita LinkedIn/GitHub y exporta a PDF.'
  },
  pitch: {
    title: 'Elevator Pitch (60 s) y Simulador STAR',
    subtitle: 'Entrena tu presentación cronometrada y estructura respuestas conductuales con métricas.'
  },
  metas: {
    title: 'Metas SMART y Plan de Carrera a 3 Años',
    subtitle: 'Monitorea objetivos medibles y tu hoja de ruta de Upskilling y Reskilling.'
  },
  recursos: {
    title: 'Recursos Recomendados por Brecha',
    subtitle: 'Rutas formativas priorizadas automáticamente según tus ejes menores a 3.0.'
  }
};

const ICONS = {
  check: '<svg class="w-3.5 h-3.5 shrink-0" fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="2.4"><path stroke-linecap="round" stroke-linejoin="round" d="M5 13l4 4L19 7" /></svg>',
  x: '<svg class="w-3.5 h-3.5 shrink-0" fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="2.2"><path stroke-linecap="round" stroke-linejoin="round" d="M6 18L18 6M6 6l12 12" /></svg>',
  bolt: '<svg class="w-3.5 h-3.5 shrink-0" fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="2.2"><path stroke-linecap="round" stroke-linejoin="round" d="M13 10V3L4 14h7v7l9-11h-7z" /></svg>',
  arrowUpRight: '<svg class="w-3.5 h-3.5 shrink-0" fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="2.2"><path stroke-linecap="round" stroke-linejoin="round" d="M7 17L17 7M7 7h10v10" /></svg>',
  arrowLeft: '<svg class="w-3.5 h-3.5 shrink-0" fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="2.2"><path stroke-linecap="round" stroke-linejoin="round" d="M15 19l-7-7 7-7" /></svg>',
  arrowUp: '<svg class="w-3.5 h-3.5 shrink-0" fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="2.2"><path stroke-linecap="round" stroke-linejoin="round" d="M5 10l7-7m0 0l7 7m-7-7v18" /></svg>',
  switchHorizontal: '<svg class="w-3.5 h-3.5 shrink-0" fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="2.2"><path stroke-linecap="round" stroke-linejoin="round" d="M8 7h12m0 0l-4-4m4 4l-4 4m0 6H4m0 0l4 4m-4-4l4-4" /></svg>'
};

// Utilidad de notificaciones Toast
function showToast(message, type = 'success') {
  const container = document.getElementById('toast-container');
  const el = document.createElement('div');
  const colors = type === 'error'
    ? 'bg-rose-950/95 border-rose-500/50 text-rose-100'
    : 'bg-slate-900/95 border-teal-500/40 text-slate-100';
  el.className = `px-4 py-3 rounded-xl border shadow-2xl backdrop-blur-md text-sm font-medium flex items-center gap-2.5 transition-all ${colors}`;
  el.innerHTML = `
    <span class="w-2 h-2 rounded-full ${type === 'error' ? 'bg-rose-400' : 'bg-emerald-400'} shrink-0"></span>
    <span>${escapeHtml(message)}</span>
  `;
  container.appendChild(el);
  setTimeout(() => {
    el.style.opacity = '0';
    setTimeout(() => el.remove(), 250);
  }, 3200);
}

function escapeHtml(str) {
  return String(str ?? '')
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;')
    .replace(/'/g, '&#039;');
}

function slugifyAxis(cat) {
  return String(cat || '')
    .toLowerCase()
    .normalize('NFD')
    .replace(/[\u0300-\u036f]/g, '')
    .replace(/[^a-z0-9]+/g, '-')
    .replace(/^-|-$/g, '');
}

function getCandidateName() {
  const input = document.getElementById('cv-nombre');
  return (input && input.value.trim()) || (state.cvPerfil && state.cvPerfil.nombre_completo) || 'Jared Peter Valerio Lopez';
}

function getCandidateInitials(name) {
  const parts = String(name || '').trim().split(/\s+/).filter(Boolean);
  if (parts.length === 0) return 'IT';
  if (parts.length === 1) return parts[0].slice(0, 2).toUpperCase();
  return (parts[0][0] + parts[parts.length - 1][0]).toUpperCase();
}

function syncCandidateIdentityUI() {
  const name = getCandidateName();
  const nameEl = document.getElementById('sidebar-candidate-name');
  const initEl = document.getElementById('sidebar-candidate-initials');
  if (nameEl) nameEl.textContent = name;
  if (initEl) initEl.textContent = getCandidateInitials(name);
  if (state.radarChart && state.radarChart.data.datasets[0]) {
    state.radarChart.data.datasets[0].label = `Perfil ${name}`;
    state.radarChart.update('none');
  }
}

async function apiFetch(url, options = {}) {
  const res = await fetch(url, {
    headers: { 'Content-Type': 'application/json', ...(options.headers || {}) },
    ...options
  });
  if (!res.ok) {
    const errText = await res.text();
    throw new Error(errText || `HTTP ${res.status}`);
  }
  return res.json();
}

// Navegación entre las 6 pestañas
function switchTab(tabId) {
  state.activeTab = tabId;
  document.querySelectorAll('.tab-section').forEach((sec) => {
    sec.classList.toggle('hidden', sec.id !== `tab-${tabId}`);
  });

  document.querySelectorAll('.nav-btn').forEach((btn) => {
    btn.classList.toggle('is-active', btn.dataset.tab === tabId);
  });

  const meta = TAB_META[tabId];
  if (meta) {
    document.getElementById('header-module-title').textContent = meta.title;
    document.getElementById('header-module-subtitle').textContent = meta.subtitle;
  }

  if (tabId === 'autodiagnostico' && state.radarChart) {
    state.radarChart.resize();
  }
}

// ===============================================================
// MÓDULO 1: AUTODIAGNÓSTICO RADAR Y FODA
// ===============================================================
const EJE_ORDEN = [
  'Competencias Técnicas',
  'Habilidades Blandas',
  'Inglés Técnico',
  'Valores'
];

function computeLocalAxisAverages() {
  const map = {};
  EJE_ORDEN.forEach((c) => { map[c] = []; });
  state.autodiagnostico.forEach((q) => {
    if (!map[q.categoria]) map[q.categoria] = [];
    map[q.categoria].push(Number(q.puntaje));
  });
  const axes = EJE_ORDEN.map((cat) => {
    const vals = map[cat] || [];
    const avg = vals.length ? +(vals.reduce((a, b) => a + b, 0) / vals.length).toFixed(2) : 0;
    return { categoria: cat, promedio: avg, brecha: avg < 3.0 };
  });
  const globalAvg = axes.length
    ? +(axes.reduce((a, b) => a + b.promedio, 0) / axes.length).toFixed(2)
    : 0;
  return { axes, globalAvg };
}

const EJE_SHORT = {
  'Competencias Técnicas': 'Técnicas',
  'Habilidades Blandas': 'Blandas',
  'Inglés Técnico': 'Inglés',
  'Valores': 'Valores'
};

function selectAxis(cat) {
  state.activeAxis = cat;
  renderAutodiagnosticoQuestions();
  updateRadarAndKpis();
}

function renderAutodiagnosticoQuestions() {
  const tabsContainer = document.getElementById('axis-selector-tabs');
  const container = document.getElementById('preguntas-container');
  const grouped = {};
  EJE_ORDEN.forEach((c) => { grouped[c] = []; });
  state.autodiagnostico.forEach((q) => {
    if (!grouped[q.categoria]) grouped[q.categoria] = [];
    grouped[q.categoria].push(q);
  });

  if (tabsContainer) {
    tabsContainer.innerHTML = EJE_ORDEN.map((cat) => {
      const qs = grouped[cat] || [];
      const avg = qs.length
        ? (qs.reduce((acc, item) => acc + Number(item.puntaje), 0) / qs.length).toFixed(2)
        : '0.00';
      const isGap = Number(avg) < 3.0;
      const active = state.activeAxis === cat;
      return `
        <button
          type="button"
          onclick="selectAxis('${cat}')"
          class="p-3 rounded-xl border text-left transition ${
            active
              ? 'bg-teal-500/15 border-teal-400/50 text-white'
              : 'surface-inset text-slate-300 hover:border-slate-600'
          }"
        >
          <div class="flex items-center justify-between gap-1.5">
            <span class="text-xs font-semibold truncate">${escapeHtml(EJE_SHORT[cat] || cat)}</span>
            <span class="w-2 h-2 rounded-full shrink-0 ${isGap ? 'bg-amber-400' : 'bg-teal-400'}"></span>
          </div>
          <div class="mt-1 font-mono tabular-nums text-sm font-bold ${isGap ? 'text-amber-300' : 'text-teal-300'}">${avg}</div>
        </button>
      `;
    }).join('');
  }

  const cat = state.activeAxis;
  const questions = grouped[cat] || [];
  const avg = questions.length
    ? (questions.reduce((acc, item) => acc + Number(item.puntaje), 0) / questions.length).toFixed(2)
    : '0.00';
  const isGap = Number(avg) < 3.0;
  const slug = slugifyAxis(cat);

  container.innerHTML = `
    <div id="cat-card-${slug}" class="surface-card rounded-2xl p-5 sm:p-6 space-y-4 transition-colors ${isGap ? '!border-amber-500/40' : ''}">
      <div class="flex items-center justify-between gap-2 border-b border-slate-800/80 pb-3.5">
        <div class="flex items-center gap-2.5">
          <span id="cat-dot-${slug}" class="w-2.5 h-2.5 rounded-full ${isGap ? 'bg-amber-400' : 'bg-teal-400'}"></span>
          <div>
            <h4 class="font-display text-base sm:text-lg font-bold text-white">${escapeHtml(cat)}</h4>
            <p class="text-xs text-slate-400">Selecciona de 1 (inicial) a 5 (dominio avanzado)</p>
          </div>
        </div>
        <span id="cat-header-avg-${slug}" class="text-xs font-mono tabular-nums font-semibold px-2.5 py-1 rounded-lg ${isGap ? 'bg-amber-500/15 text-amber-300 border border-amber-500/35' : 'bg-teal-500/15 text-teal-300 border border-teal-500/30'}">
          ${avg} / 5.0
        </span>
      </div>

      <div class="space-y-3.5">
        ${questions.map((q) => `
          <div class="surface-inset p-4 rounded-xl flex flex-col sm:flex-row sm:items-center justify-between gap-4">
            <p class="text-sm text-slate-200 leading-relaxed flex-1">
              <span class="text-teal-400 font-mono text-xs font-semibold mr-1.5">P${q.id}</span>${escapeHtml(q.enunciado)}
            </p>
            <div class="flex items-center gap-1.5 shrink-0" role="group" aria-label="Puntaje pregunta ${q.id}">
              ${[1, 2, 3, 4, 5].map((val) => `
                <button
                  type="button"
                  onclick="onQuestionScoreChange(${q.id}, ${val})"
                  class="score-pill ${Number(q.puntaje) === val ? 'is-selected' : ''}"
                >${val}</button>
              `).join('')}
            </div>
          </div>
        `).join('')}
      </div>
    </div>
  `;
}

function onQuestionScoreChange(questionId, newValue) {
  const score = Number(newValue);
  const target = state.autodiagnostico.find((q) => q.id === questionId);
  if (!target) return;
  target.puntaje = score;
  renderAutodiagnosticoQuestions();
  updateRadarAndKpis();
}

function updateRadarAndKpis() {
  const { axes, globalAvg } = computeLocalAxisAverages();

  // Actualizar KPIs superiores (clickeables para enfocar ese eje)
  const kpiContainer = document.getElementById('radar-kpi-cards');
  kpiContainer.innerHTML = axes.map((ax) => {
    const active = state.activeAxis === ax.categoria;
    const borderAccent = active
      ? '!border-teal-400/60 ring-1 ring-teal-500/30'
      : (ax.brecha ? '!border-amber-500/40' : (ax.promedio >= 4 ? '!border-emerald-500/35' : ''));
    return `
      <button type="button" onclick="selectAxis('${ax.categoria}')" class="surface-card rounded-2xl p-4 sm:p-5 text-left transition hover:!border-teal-500/45 ${borderAccent}">
        <div class="flex items-center justify-between gap-2">
          <span class="text-xs font-semibold uppercase tracking-wider text-slate-400">${escapeHtml(ax.categoria)}</span>
          <span class="text-xs font-semibold px-2 py-0.5 rounded-full ${ax.brecha ? 'bg-amber-500/15 text-amber-300 border border-amber-500/30' : 'bg-emerald-500/15 text-emerald-300 border border-emerald-500/25'}">
            ${ax.brecha ? 'Brecha' : 'Óptimo'}
          </span>
        </div>
        <div class="mt-3 flex items-baseline gap-1.5">
          <span class="font-display text-3xl font-bold tabular-nums text-white">${ax.promedio.toFixed(2)}</span>
          <span class="text-xs font-mono text-slate-500">/ 5.00</span>
        </div>
      </button>
    `;
  }).join('');

  // Actualizar cabeceras y bordes de cada bloque de preguntas
  axes.forEach((ax) => {
    const slug = slugifyAxis(ax.categoria);
    const cardEl = document.getElementById(`cat-card-${slug}`);
    if (cardEl) {
      cardEl.className = `surface-card rounded-2xl p-5 space-y-4 transition-colors ${ax.brecha ? '!border-amber-500/40' : ''}`;
    }
    const dotEl = document.getElementById(`cat-dot-${slug}`);
    if (dotEl) {
      dotEl.className = `w-2.5 h-2.5 rounded-full ${ax.brecha ? 'bg-amber-400' : 'bg-teal-400'}`;
    }
    const headerBadge = document.getElementById(`cat-header-avg-${slug}`);
    if (headerBadge) {
      headerBadge.textContent = `${ax.promedio.toFixed(2)} / 5.0`;
      headerBadge.className = `text-xs font-mono tabular-nums font-semibold px-2.5 py-1 rounded-lg ${
        ax.brecha
          ? 'bg-amber-500/15 text-amber-300 border border-amber-500/35'
          : 'bg-teal-500/15 text-teal-300 border border-teal-500/30'
      }`;
    }
  });

  document.getElementById('radar-global-score').textContent = globalAvg.toFixed(2);
  document.getElementById('badge-avg-radar').textContent = globalAvg.toFixed(1);

  const gaps = axes.filter((a) => a.brecha);
  const callout = document.getElementById('radar-brecha-callout');
  const calloutText = document.getElementById('radar-brecha-text');
  if (gaps.length > 0) {
    callout.className = 'mt-5 p-4 rounded-xl bg-amber-500/10 border border-amber-500/30 text-xs sm:text-sm text-amber-100 flex items-start justify-between gap-3';
    calloutText.textContent = `Ejes por reforzar (< 3.0): ${gaps.map((g) => `${g.categoria} (${g.promedio.toFixed(2)})`).join(', ')}.`;
  } else {
    callout.className = 'mt-5 p-4 rounded-xl bg-emerald-500/10 border border-emerald-500/30 text-xs sm:text-sm text-emerald-100 flex items-start justify-between gap-3';
    calloutText.textContent = 'Todos los ejes superan el umbral mínimo de 3.0 requerido.';
  }

  // Inicializar o actualizar Chart.js Radar
  const ctx = document.getElementById('competenciasRadarChart').getContext('2d');
  const dataValues = axes.map((a) => a.promedio);
  const labels = axes.map((a) => a.categoria);

  if (!state.radarChart) {
    state.radarChart = new Chart(ctx, {
      type: 'radar',
      data: {
        labels,
        datasets: [
          {
            label: `Perfil ${getCandidateName()}`,
            data: dataValues,
            backgroundColor: 'rgba(20, 184, 166, 0.2)',
            borderColor: '#14B8A6',
            pointBackgroundColor: '#0F766E',
            pointBorderColor: '#FFFFFF',
            pointHoverBackgroundColor: '#FFFFFF',
            pointHoverBorderColor: '#14B8A6',
            borderWidth: 2.5,
            pointRadius: 4.5,
            pointHoverRadius: 6
          },
          {
            label: 'Umbral Mínimo (3.0)',
            data: [3, 3, 3, 3],
            backgroundColor: 'rgba(245, 158, 11, 0.04)',
            borderColor: 'rgba(245, 158, 11, 0.7)',
            borderDash: [6, 4],
            pointRadius: 0,
            borderWidth: 1.5
          }
        ]
      },
      options: {
        responsive: true,
        maintainAspectRatio: true,
        scales: {
          r: {
            min: 0,
            max: 5,
            ticks: {
              stepSize: 1,
              color: '#64748B',
              backdropColor: 'transparent',
              font: { size: 11, family: '"JetBrains Mono"' }
            },
            grid: { color: 'rgba(148, 163, 184, 0.14)' },
            angleLines: { color: 'rgba(148, 163, 184, 0.16)' },
            pointLabels: {
              color: '#E2E8F0',
              font: { size: 12, weight: '600', family: '"Plus Jakarta Sans"' }
            }
          }
        },
        plugins: {
          legend: {
            position: 'bottom',
            labels: {
              color: '#CBD5E1',
              boxWidth: 12,
              padding: 16,
              font: { size: 12, family: '"Plus Jakarta Sans"' }
            }
          },
          tooltip: {
            backgroundColor: '#0B1322',
            borderColor: 'rgba(148, 163, 184, 0.25)',
            borderWidth: 1,
            titleFont: { family: '"Space Grotesk"', size: 13 },
            bodyFont: { family: '"JetBrains Mono"', size: 12 },
            padding: 10
          }
        }
      }
    });
  } else {
    state.radarChart.data.datasets[0].data = dataValues;
    state.radarChart.update();
  }
}

function populateFodaForm() {
  document.getElementById('foda-fortalezas').value = state.foda.fortalezas || '';
  document.getElementById('foda-oportunidades').value = state.foda.oportunidades || '';
  document.getElementById('foda-debilidades').value = state.foda.debilidades || '';
  document.getElementById('foda-amenazas').value = state.foda.amenazas || '';
}

async function saveAutodiagnosticoYFoda() {
  try {
    await apiFetch('/api/autodiagnostico', {
      method: 'PUT',
      body: JSON.stringify({ preguntas: state.autodiagnostico })
    });
    await saveFodaOnly(true);
    await loadRecomendaciones();
    showToast('Autodiagnóstico, FODA y Recomendaciones actualizados.');
  } catch (err) {
    showToast('Error al guardar autodiagnóstico: ' + err.message, 'error');
  }
}

async function saveFodaOnly(silent = false) {
  const payload = {
    fortalezas: document.getElementById('foda-fortalezas').value,
    oportunidades: document.getElementById('foda-oportunidades').value,
    debilidades: document.getElementById('foda-debilidades').value,
    amenazas: document.getElementById('foda-amenazas').value
  };
  try {
    state.foda = await apiFetch('/api/foda', {
      method: 'PUT',
      body: JSON.stringify(payload)
    });
    if (!silent) showToast('Matriz FODA guardada correctamente.');
  } catch (err) {
    showToast('Error al guardar FODA: ' + err.message, 'error');
  }
}

// ===============================================================
// MÓDULO 2: PROPÓSITO Y PROPUESTA DE VALOR
// ===============================================================
function populatePropuestaForm() {
  const pv = state.propuestaValor;
  document.getElementById('pv-proposito').value = pv.proposito_3_anios || '';
  document.getElementById('pv-ventaja-1').value = pv.ventaja_1 || '';
  document.getElementById('pv-ventaja-2').value = pv.ventaja_2 || '';
  document.getElementById('pv-ventaja-3').value = pv.ventaja_3 || '';
  document.getElementById('pv-publico').value = pv.publico_objetivo || '';
  document.getElementById('pv-resumen').value = pv.resumen_profesional || '';
  renderPropuestaPreview();
}

function renderPropuestaPreview() {
  document.getElementById('preview-pv-proposito').textContent = document.getElementById('pv-proposito').value;
  document.getElementById('preview-pv-resumen').textContent = document.getElementById('pv-resumen').value;
  document.getElementById('preview-pv-publico').textContent = document.getElementById('pv-publico').value;

  const ventajas = [
    document.getElementById('pv-ventaja-1').value,
    document.getElementById('pv-ventaja-2').value,
    document.getElementById('pv-ventaja-3').value
  ].filter(Boolean);

  document.getElementById('preview-pv-ventajas').innerHTML = ventajas.map((v) => `
    <li class="surface-inset flex items-start gap-2.5 p-3 rounded-xl text-sm text-slate-200 leading-relaxed">
      <span class="text-teal-400 mt-0.5">${ICONS.check}</span>
      <span>${escapeHtml(v)}</span>
    </li>
  `).join('');
}

async function savePropuestaValor(e) {
  e.preventDefault();
  const payload = {
    proposito_3_anios: document.getElementById('pv-proposito').value,
    ventaja_1: document.getElementById('pv-ventaja-1').value,
    ventaja_2: document.getElementById('pv-ventaja-2').value,
    ventaja_3: document.getElementById('pv-ventaja-3').value,
    publico_objetivo: document.getElementById('pv-publico').value,
    resumen_profesional: document.getElementById('pv-resumen').value
  };
  try {
    state.propuestaValor = await apiFetch('/api/propuesta-valor', {
      method: 'PUT',
      body: JSON.stringify(payload)
    });
    showToast('Propuesta de valor guardada.');
  } catch (err) {
    showToast('Error al guardar propuesta: ' + err.message, 'error');
  }
}

// ===============================================================
// MÓDULO 3: CV ATS Y CHECKLIST LINKEDIN / GITHUB
// ===============================================================
function populateCvForm() {
  const cv = state.cvPerfil;
  document.getElementById('cv-nombre').value = cv.nombre_completo || '';
  document.getElementById('cv-titulo').value = cv.titulo_profesional || '';
  document.getElementById('cv-email').value = cv.email || '';
  document.getElementById('cv-telefono').value = cv.telefono || '';
  document.getElementById('cv-ubicacion').value = cv.ubicacion || '';
  document.getElementById('cv-linkedin').value = cv.linkedin_url || '';
  document.getElementById('cv-github').value = cv.github_url || '';
  document.getElementById('cv-portafolio').value = cv.portafolio_url || '';
  document.getElementById('cv-perfil-ats').value = cv.perfil_ats || '';
  document.getElementById('cv-experiencia').value = cv.experiencia || '';
  document.getElementById('cv-proyectos').value = cv.proyectos_destacados || '';
  document.getElementById('cv-educacion').value = cv.educacion || '';
  document.getElementById('cv-habilidades').value = cv.habilidades_tecnicas || '';
  document.getElementById('cv-certificaciones').value = cv.certificaciones || '';
  document.getElementById('cv-idiomas').value = cv.idiomas || '';

  renderCvPreview();
  renderChecklist();
}

function renderCvPreview() {
  const nombre = document.getElementById('cv-nombre').value;
  const titulo = document.getElementById('cv-titulo').value;
  const email = document.getElementById('cv-email').value;
  const telefono = document.getElementById('cv-telefono').value;
  const ubicacion = document.getElementById('cv-ubicacion').value;
  const linkedin = document.getElementById('cv-linkedin').value;
  const github = document.getElementById('cv-github').value;
  const portafolio = document.getElementById('cv-portafolio').value;

  document.getElementById('ats-nombre').textContent = nombre;
  document.getElementById('ats-titulo').textContent = titulo;
  document.getElementById('ats-contacto').textContent = [ubicacion, telefono, email].filter(Boolean).join('  |  ');
  document.getElementById('ats-links').textContent = [linkedin, github, portafolio].filter(Boolean).join('  ·  ');
  document.getElementById('ats-perfil').textContent = document.getElementById('cv-perfil-ats').value;
  document.getElementById('ats-habilidades').textContent = document.getElementById('cv-habilidades').value;
  document.getElementById('ats-experiencia').textContent = document.getElementById('cv-experiencia').value;
  document.getElementById('ats-proyectos').textContent = document.getElementById('cv-proyectos').value;
  document.getElementById('ats-educacion').textContent = document.getElementById('cv-educacion').value;
  document.getElementById('ats-certificaciones').textContent = document.getElementById('cv-certificaciones').value;
  document.getElementById('ats-idiomas').textContent = document.getElementById('cv-idiomas').value;

  if (nombre.trim()) {
    syncCandidateIdentityUI();
  }
}

function switchCvLeftPane(pane) {
  state.cvLeftPane = pane;
  const formEl = document.getElementById('form-cv');
  const checkEl = document.getElementById('cv-pane-checklist');
  const btnEditor = document.getElementById('cv-pane-btn-editor');
  const btnCheck = document.getElementById('cv-pane-btn-checklist');
  if (formEl) formEl.classList.toggle('hidden', pane !== 'editor');
  if (checkEl) checkEl.classList.toggle('hidden', pane !== 'checklist');
  if (btnEditor) btnEditor.classList.toggle('is-active', pane === 'editor');
  if (btnCheck) btnCheck.classList.toggle('is-active', pane === 'checklist');
}

function renderChecklist() {
  const list = state.cvPerfil.checklist || [];
  const done = list.filter((i) => i.completado).length;
  const pct = list.length ? Math.round((done / list.length) * 100) : 0;

  document.getElementById('checklist-score-label').textContent = `${pct}%`;
  document.getElementById('checklist-progress-bar').style.width = `${pct}%`;
  document.getElementById('badge-checklist-pct').textContent = `${pct}%`;
  const tabPct = document.getElementById('checklist-tab-pct');
  if (tabPct) tabPct.textContent = `${pct}%`;

  const container = document.getElementById('checklist-items-container');
  container.innerHTML = list.map((item, idx) => `
    <label class="surface-inset flex items-start gap-3 p-3.5 rounded-xl cursor-pointer transition hover:border-slate-600 ${item.completado ? '!border-emerald-600/35' : ''}">
      <input
        type="checkbox"
        ${item.completado ? 'checked' : ''}
        onchange="toggleChecklistItem(${idx}, this.checked)"
        class="mt-1 w-4 h-4 rounded accent-teal-500 shrink-0"
      />
      <div class="text-sm leading-relaxed">
        <span class="inline-block font-semibold px-2 py-0.5 rounded-md mr-1.5 text-xs ${item.plataforma === 'LinkedIn' ? 'bg-sky-500/15 text-sky-300' : 'bg-violet-500/15 text-violet-300'}">
          ${escapeHtml(item.plataforma)}
        </span>
        <span class="${item.completado ? 'text-slate-400 line-through decoration-emerald-500/60' : 'text-slate-200'}">${escapeHtml(item.criterio)}</span>
      </div>
    </label>
  `).join('');
}

async function toggleChecklistItem(idx, checked) {
  if (!state.cvPerfil.checklist[idx]) return;
  state.cvPerfil.checklist[idx].completado = checked;
  renderChecklist();
  await saveCvPerfil(null, true);
}

function collectCvPayload() {
  return {
    nombre_completo: document.getElementById('cv-nombre').value,
    titulo_profesional: document.getElementById('cv-titulo').value,
    email: document.getElementById('cv-email').value,
    telefono: document.getElementById('cv-telefono').value,
    ubicacion: document.getElementById('cv-ubicacion').value,
    linkedin_url: document.getElementById('cv-linkedin').value,
    github_url: document.getElementById('cv-github').value,
    portafolio_url: document.getElementById('cv-portafolio').value,
    perfil_ats: document.getElementById('cv-perfil-ats').value,
    experiencia: document.getElementById('cv-experiencia').value,
    proyectos_destacados: document.getElementById('cv-proyectos').value,
    educacion: document.getElementById('cv-educacion').value,
    habilidades_tecnicas: document.getElementById('cv-habilidades').value,
    certificaciones: document.getElementById('cv-certificaciones').value,
    idiomas: document.getElementById('cv-idiomas').value,
    checklist: state.cvPerfil.checklist || []
  };
}

async function saveCvPerfil(e, silent = false) {
  if (e) e.preventDefault();
  try {
    state.cvPerfil = await apiFetch('/api/cv-perfil', {
      method: 'PUT',
      body: JSON.stringify(collectCvPayload())
    });
    if (!silent) showToast('CV ATS y Checklist guardados.');
  } catch (err) {
    showToast('Error al guardar CV: ' + err.message, 'error');
  }
}

function exportCvPdf() {
  switchTab('cv');
  window.print();
}

// ===============================================================
// MÓDULO 4: ELEVATOR PITCH (60s) Y SIMULADOR STAR
// ===============================================================
function populatePitchStar() {
  const ps = state.pitchStar;
  document.getElementById('pitch-empresa').value = ps.empresa_objetivo || 'TECNO SUR S.A.';
  document.getElementById('pitch-rol').value = ps.rol_postulado || 'Ingeniero de Software con IA';
  document.getElementById('pitch-guion').value = ps.guion_pitch || '';
  updatePitchMetrics();
  renderStarSimulator();
}

function updatePitchMetrics() {
  const text = document.getElementById('pitch-guion').value.trim();
  const words = text ? text.split(/\s+/).length : 0;
  const estSeconds = Math.round((words / 135) * 60);
  document.getElementById('pitch-metrics').textContent = `${words} palabras · ~${estSeconds} s estimados`;
}

function formatTimer(sec) {
  const m = String(Math.floor(sec / 60)).padStart(2, '0');
  const s = String(sec % 60).padStart(2, '0');
  return `${m}:${s}`;
}

function updateTimerVisuals() {
  const s = state.timerSeconds;
  const display = document.getElementById('timer-display');
  const card = document.getElementById('pitch-timer-card');
  const badge = document.getElementById('timer-status-badge');
  const bar = document.getElementById('timer-progress-bar');

  display.textContent = formatTimer(s);
  const pct = Math.min(100, (s / 60) * 100);
  bar.style.width = `${pct}%`;

  if (s < 45) {
    display.className = 'text-6xl sm:text-7xl font-bold font-mono tabular-nums tracking-tight text-emerald-400 transition-colors';
    card.className = 'lg:col-span-5 surface-card rounded-2xl !border-emerald-500/40 p-6 transition-colors duration-300';
    bar.className = 'h-full bg-emerald-500 transition-all duration-200';
    badge.className = 'px-2.5 py-1 rounded-full text-xs font-semibold bg-emerald-500/15 text-emerald-300 border border-emerald-500/35';
    badge.textContent = state.timerRunning ? 'Ritmo óptimo' : 'Listo · Meta 60 s';
  } else if (s <= 60) {
    display.className = 'text-6xl sm:text-7xl font-bold font-mono tabular-nums tracking-tight text-amber-400 transition-colors';
    card.className = 'lg:col-span-5 surface-card rounded-2xl !border-amber-500/60 p-6 transition-colors duration-300';
    bar.className = 'h-full bg-amber-500 transition-all duration-200';
    badge.className = 'px-2.5 py-1 rounded-full text-xs font-semibold bg-amber-500/15 text-amber-300 border border-amber-500/35';
    badge.textContent = 'Cierra con CTA';
  } else {
    display.className = 'text-6xl sm:text-7xl font-bold font-mono tabular-nums tracking-tight text-rose-400 animate-pulse transition-colors';
    card.className = 'lg:col-span-5 surface-card rounded-2xl !border-rose-500/70 p-6 transition-colors duration-300';
    bar.className = 'h-full bg-rose-500 transition-all duration-200';
    badge.className = 'px-2.5 py-1 rounded-full text-xs font-semibold bg-rose-500/20 text-rose-200 border border-rose-500/45';
    badge.textContent = 'Tiempo excedido (> 60 s)';
  }
}

function startPitchTimer() {
  if (state.timerRunning) return;
  state.timerRunning = true;
  updateTimerVisuals();
  state.timerInterval = setInterval(() => {
    state.timerSeconds += 1;
    updateTimerVisuals();
  }, 1000);
}

function pausePitchTimer() {
  state.timerRunning = false;
  if (state.timerInterval) {
    clearInterval(state.timerInterval);
    state.timerInterval = null;
  }
  updateTimerVisuals();
}

function resetPitchTimer() {
  pausePitchTimer();
  state.timerSeconds = 0;
  updateTimerVisuals();
}

function renderStarSimulator() {
  const list = state.pitchStar.preguntas_star || [];
  const tabsEl = document.getElementById('star-selector-tabs');
  tabsEl.innerHTML = list.map((q, idx) => {
    const active = idx === state.activeStarIndex;
    const complete = Boolean(q.situacion && q.tarea && q.accion && q.resultado);
    return `
      <button
        type="button"
        onclick="selectStarQuestion(${idx})"
        class="p-3.5 rounded-xl border text-left transition ${
          active
            ? 'bg-teal-500/15 border-teal-400/50 text-white'
            : 'surface-inset text-slate-300 hover:border-slate-600'
        }"
      >
        <div class="flex items-center justify-between text-xs font-mono mb-1">
          <span class="text-teal-400 font-semibold">Caso ${idx + 1}</span>
          <span id="star-tab-status-${idx}" class="inline-flex items-center gap-1.5 ${complete ? 'text-emerald-400' : 'text-amber-400'}">
            <span class="w-1.5 h-1.5 rounded-full ${complete ? 'bg-emerald-400' : 'bg-amber-400'}"></span>
            ${complete ? 'Completa' : 'Pendiente'}
          </span>
        </div>
        <p class="text-sm font-semibold truncate">${escapeHtml(q.competencia)}</p>
      </button>
    `;
  }).join('');

  const activeQ = list[state.activeStarIndex];
  const editorEl = document.getElementById('star-active-editor');
  if (!activeQ) {
    editorEl.innerHTML = '';
    return;
  }

  editorEl.innerHTML = `
    <div class="surface-inset p-4 rounded-xl space-y-2">
      <label class="field-label !text-teal-400">Pregunta de Entrevista #${state.activeStarIndex + 1}</label>
      <input
        type="text"
        value="${escapeHtml(activeQ.pregunta)}"
        oninput="updateStarField(${state.activeStarIndex}, 'pregunta', this.value)"
        class="field-input font-semibold"
      />
    </div>

    <div class="grid grid-cols-1 md:grid-cols-2 gap-4">
      <div class="surface-inset p-4 rounded-xl">
        <label class="flex items-center gap-2 text-xs font-semibold uppercase tracking-wider text-sky-300 mb-2.5">
          <span class="w-6 h-6 rounded-md bg-sky-500/15 border border-sky-500/30 text-sky-300 flex items-center justify-center font-mono">S</span>
          Situación
        </label>
        <textarea rows="4" oninput="updateStarField(${state.activeStarIndex}, 'situacion', this.value)" class="field-input">${escapeHtml(activeQ.situacion)}</textarea>
      </div>

      <div class="surface-inset p-4 rounded-xl">
        <label class="flex items-center gap-2 text-xs font-semibold uppercase tracking-wider text-amber-300 mb-2.5">
          <span class="w-6 h-6 rounded-md bg-amber-500/15 border border-amber-500/30 text-amber-300 flex items-center justify-center font-mono">T</span>
          Tarea
        </label>
        <textarea rows="4" oninput="updateStarField(${state.activeStarIndex}, 'tarea', this.value)" class="field-input">${escapeHtml(activeQ.tarea)}</textarea>
      </div>

      <div class="surface-inset p-4 rounded-xl">
        <label class="flex items-center gap-2 text-xs font-semibold uppercase tracking-wider text-teal-300 mb-2.5">
          <span class="w-6 h-6 rounded-md bg-teal-500/15 border border-teal-500/30 text-teal-300 flex items-center justify-center font-mono">A</span>
          Acción
        </label>
        <textarea rows="4" oninput="updateStarField(${state.activeStarIndex}, 'accion', this.value)" class="field-input">${escapeHtml(activeQ.accion)}</textarea>
      </div>

      <div class="surface-inset p-4 rounded-xl">
        <label class="flex items-center gap-2 text-xs font-semibold uppercase tracking-wider text-emerald-300 mb-2.5">
          <span class="w-6 h-6 rounded-md bg-emerald-500/15 border border-emerald-500/30 text-emerald-300 flex items-center justify-center font-mono">R</span>
          Resultado
        </label>
        <textarea rows="4" oninput="updateStarField(${state.activeStarIndex}, 'resultado', this.value)" class="field-input">${escapeHtml(activeQ.resultado)}</textarea>
      </div>
    </div>
  `;
}

function selectStarQuestion(idx) {
  state.activeStarIndex = idx;
  renderStarSimulator();
}

function updateStarField(idx, field, val) {
  const q = state.pitchStar.preguntas_star[idx];
  if (!q) return;
  q[field] = val;
  const complete = Boolean(q.situacion && q.tarea && q.accion && q.resultado);
  const statusEl = document.getElementById(`star-tab-status-${idx}`);
  if (statusEl) {
    statusEl.className = `inline-flex items-center gap-1.5 ${complete ? 'text-emerald-400' : 'text-amber-400'}`;
    statusEl.innerHTML = `<span class="w-1.5 h-1.5 rounded-full ${complete ? 'bg-emerald-400' : 'bg-amber-400'}"></span>${complete ? 'Completa' : 'Pendiente'}`;
  }
}

async function savePitchStar() {
  const payload = {
    empresa_objetivo: document.getElementById('pitch-empresa').value,
    rol_postulado: document.getElementById('pitch-rol').value,
    guion_pitch: document.getElementById('pitch-guion').value,
    preguntas_star: state.pitchStar.preguntas_star
  };
  try {
    state.pitchStar = await apiFetch('/api/pitch-star', {
      method: 'PUT',
      body: JSON.stringify(payload)
    });
    renderStarSimulator();
    showToast('Elevator Pitch y Simulador STAR guardados.');
  } catch (err) {
    showToast('Error al guardar Pitch/STAR: ' + err.message, 'error');
  }
}

// ===============================================================
// MÓDULO 5: METAS SMART Y PLAN DE CARRERA A 3 AÑOS
// ===============================================================
function toggleMetaSmartEdit(idx) {
  if (state.editingMetaIndices.has(idx)) {
    state.editingMetaIndices.delete(idx);
  } else {
    state.editingMetaIndices.add(idx);
  }
  renderMetasSmart();
}

function renderMetasSmart() {
  const metas = state.metasSmart || [];
  const avg = metas.length
    ? Math.round(metas.reduce((acc, m) => acc + Number(m.progreso || 0), 0) / metas.length)
    : 0;
  document.getElementById('smart-global-pct').textContent = `${avg}%`;
  document.getElementById('smart-global-bar').style.width = `${avg}%`;

  const container = document.getElementById('metas-smart-container');
  container.innerHTML = metas.map((m, idx) => {
    const isEditing = state.editingMetaIndices.has(idx);
    const prioClass = m.prioridad === 'Alta'
      ? 'bg-amber-500/15 text-amber-300 border-amber-500/30'
      : 'bg-teal-500/15 text-teal-300 border-teal-500/30';

    return `
      <div class="surface-inset p-5 rounded-2xl flex flex-col justify-between gap-4">
        <div class="space-y-3">
          <div class="flex items-start justify-between gap-3">
            <div class="min-w-0 flex-1">
              ${isEditing ? `
                <input
                  type="text"
                  value="${escapeHtml(m.titulo)}"
                  oninput="updateMetaSmartLocal(${idx}, 'titulo', this.value)"
                  class="field-input font-display font-bold"
                />
              ` : `
                <h4 class="font-display text-base font-bold text-white leading-snug">${escapeHtml(m.titulo)}</h4>
                <div class="mt-1.5 flex flex-wrap items-center gap-2 text-xs">
                  <span class="font-semibold px-2 py-0.5 rounded-md border ${prioClass}">${escapeHtml(m.prioridad || 'Alta')}</span>
                  <span class="text-slate-400 font-mono">${escapeHtml(m.tiempo)}</span>
                </div>
              `}
            </div>
            <div class="flex items-center gap-1.5 shrink-0">
              <button type="button" onclick="toggleMetaSmartEdit(${idx})" class="btn-secondary !py-1.5 !px-2.5 text-xs">
                ${isEditing ? 'Listo' : 'Editar'}
              </button>
              ${m.id ? `
                <button type="button" onclick="deleteMetaSmart(${m.id})" title="Eliminar meta" class="p-1.5 rounded-lg hover:bg-rose-500/15 text-slate-400 hover:text-rose-400 transition">
                  ${ICONS.x}
                </button>
              ` : ''}
            </div>
          </div>

          ${isEditing ? `
            <div class="space-y-2.5 text-sm">
              <div>
                <span class="text-xs font-semibold text-teal-400">S · Específico</span>
                <input type="text" value="${escapeHtml(m.especifico)}" oninput="updateMetaSmartLocal(${idx}, 'especifico', this.value)" class="field-input mt-1 !py-2" />
              </div>
              <div>
                <span class="text-xs font-semibold text-teal-400">M · Medible</span>
                <input type="text" value="${escapeHtml(m.medible)}" oninput="updateMetaSmartLocal(${idx}, 'medible', this.value)" class="field-input mt-1 !py-2" />
              </div>
              <div>
                <span class="text-xs font-semibold text-teal-400">A · Alcanzable</span>
                <input type="text" value="${escapeHtml(m.alcanzable)}" oninput="updateMetaSmartLocal(${idx}, 'alcanzable', this.value)" class="field-input mt-1 !py-2" />
              </div>
              <div class="grid grid-cols-1 sm:grid-cols-2 gap-2.5">
                <div>
                  <span class="text-xs font-semibold text-teal-400">R · Relevante</span>
                  <input type="text" value="${escapeHtml(m.relevante)}" oninput="updateMetaSmartLocal(${idx}, 'relevante', this.value)" class="field-input mt-1 !py-2" />
                </div>
                <div>
                  <span class="text-xs font-semibold text-teal-400">T · Tiempo</span>
                  <input type="text" value="${escapeHtml(m.tiempo)}" oninput="updateMetaSmartLocal(${idx}, 'tiempo', this.value)" class="field-input mt-1 !py-2" />
                </div>
              </div>
            </div>
          ` : `
            <div class="space-y-2 text-sm text-slate-300 leading-relaxed">
              <p><span class="text-teal-400 font-semibold">Objetivo:</span> ${escapeHtml(m.especifico)}</p>
              <p><span class="text-teal-400 font-semibold">Métrica:</span> ${escapeHtml(m.medible)}</p>
            </div>
          `}
        </div>

        <div class="pt-3 border-t border-slate-800/80">
          <div class="flex items-center justify-between text-xs mb-2">
            <span class="text-slate-400 font-medium">Progreso</span>
            <span id="meta-pct-label-${idx}" class="font-mono tabular-nums font-bold text-emerald-400">${m.progreso}%</span>
          </div>
          <input
            type="range"
            min="0"
            max="100"
            step="5"
            value="${m.progreso}"
            oninput="updateMetaSmartProgress(${idx}, this.value)"
            class="w-full cursor-pointer"
          />
        </div>
      </div>
    `;
  }).join('');
}

function updateMetaSmartLocal(idx, field, val) {
  if (!state.metasSmart[idx]) return;
  state.metasSmart[idx][field] = val;
}

function updateMetaSmartProgress(idx, val) {
  if (!state.metasSmart[idx]) return;
  state.metasSmart[idx].progreso = Number(val);
  const lbl = document.getElementById(`meta-pct-label-${idx}`);
  if (lbl) lbl.textContent = `${val}%`;
  const avg = Math.round(state.metasSmart.reduce((a, m) => a + Number(m.progreso || 0), 0) / state.metasSmart.length);
  document.getElementById('smart-global-pct').textContent = `${avg}%`;
  document.getElementById('smart-global-bar').style.width = `${avg}%`;
}

function toggleNuevaMetaModal() {
  document.getElementById('new-meta-form').classList.toggle('hidden');
}

async function createNewMetaSmart(e) {
  e.preventDefault();
  const payload = {
    titulo: document.getElementById('nm-titulo').value,
    prioridad: document.getElementById('nm-prioridad').value,
    especifico: document.getElementById('nm-especifico').value,
    medible: document.getElementById('nm-medible').value,
    alcanzable: document.getElementById('nm-alcanzable').value,
    relevante: document.getElementById('nm-relevante').value,
    tiempo: document.getElementById('nm-tiempo').value,
    progreso: 15
  };
  try {
    const res = await apiFetch('/api/metas-smart', {
      method: 'POST',
      body: JSON.stringify(payload)
    });
    if (res.meta) {
      state.metasSmart.push(res.meta);
    } else {
      state.metasSmart = res.metas;
    }
    e.target.reset();
    toggleNuevaMetaModal();
    renderMetasSmart();
    showToast('Nueva meta SMART añadida.');
  } catch (err) {
    showToast('Error al crear meta: ' + err.message, 'error');
  }
}

async function saveMetasSmartBulk() {
  try {
    const res = await apiFetch('/api/metas-smart', {
      method: 'PUT',
      body: JSON.stringify({ metas: state.metasSmart })
    });
    state.metasSmart = res.metas;
    renderMetasSmart();
    showToast('Metas SMART actualizadas.');
  } catch (err) {
    showToast('Error al guardar metas SMART: ' + err.message, 'error');
  }
}

async function deleteMetaSmart(metaId) {
  try {
    const res = await apiFetch(`/api/metas-smart/${metaId}`, { method: 'DELETE' });
    state.metasSmart = res.metas;
    renderMetasSmart();
    showToast('Meta SMART eliminada.');
  } catch (err) {
    showToast('Error al eliminar meta: ' + err.message, 'error');
  }
}

function selectPlanYear(idx) {
  state.activePlanYearIndex = idx;
  renderTimeline3Anios();
}

// Plan de Carrera a 3 Años (Selector por año para enfoque sin saturación)
function renderTimeline3Anios() {
  const etapas = state.planCarrera || [];
  const tabsContainer = document.getElementById('plan-year-tabs');
  const container = document.getElementById('timeline-3-anios-container');

  if (tabsContainer) {
    tabsContainer.innerHTML = etapas.map((et, idx) => {
      const active = idx === state.activePlanYearIndex;
      return `
        <button
          type="button"
          onclick="selectPlanYear(${idx})"
          class="p-4 rounded-xl border text-left transition ${
            active
              ? 'bg-teal-500/15 border-teal-400/50 text-white'
              : 'surface-inset text-slate-300 hover:border-slate-600'
          }"
        >
          <div class="flex items-center justify-between text-xs font-mono mb-1.5">
            <span class="text-teal-400 font-bold">AÑO ${et.anio}</span>
            <span id="plan-tab-pct-${idx}" class="tabular-nums font-semibold text-emerald-400">${et.progreso}%</span>
          </div>
          <p class="font-display text-sm font-bold text-white truncate">${escapeHtml(et.rol_objetivo)}</p>
          <div class="mt-2.5 w-full h-1.5 rounded-full bg-slate-800 overflow-hidden">
            <div id="plan-tab-bar-${idx}" class="h-full bg-gradient-to-r from-teal-500 to-emerald-400 transition-all" style="width: ${et.progreso}%"></div>
          </div>
        </button>
      `;
    }).join('');
  }

  const idx = state.activePlanYearIndex;
  const et = etapas[idx];
  if (!et) {
    container.innerHTML = '';
    return;
  }

  container.innerHTML = `
    <div class="surface-inset rounded-2xl p-5 sm:p-6 space-y-5 relative overflow-hidden">
      <div class="absolute top-0 left-0 right-0 h-1 bg-gradient-to-r from-teal-600 to-emerald-400"></div>

      <div class="grid grid-cols-1 md:grid-cols-2 gap-4">
        <div>
          <label class="field-label">Etapa (Año ${et.anio})</label>
          <input type="text" value="${escapeHtml(et.etapa)}" oninput="updatePlanLocal(${idx}, 'etapa', this.value)" class="field-input font-semibold" />
        </div>
        <div>
          <label class="field-label !text-teal-400">Rol Objetivo</label>
          <input type="text" value="${escapeHtml(et.rol_objetivo)}" oninput="updatePlanLocal(${idx}, 'rol_objetivo', this.value)" class="field-input" />
        </div>
      </div>

      <div class="grid grid-cols-1 md:grid-cols-2 gap-4">
        <div>
          <label class="field-label">Hito Principal</label>
          <textarea rows="2" oninput="updatePlanLocal(${idx}, 'hito_principal', this.value)" class="field-input">${escapeHtml(et.hito_principal)}</textarea>
        </div>
        <div>
          <label class="field-label">Indicador de Éxito (KPI)</label>
          <textarea rows="2" oninput="updatePlanLocal(${idx}, 'indicador_exito', this.value)" class="field-input">${escapeHtml(et.indicador_exito)}</textarea>
        </div>
      </div>

      <div class="grid grid-cols-1 md:grid-cols-2 gap-4">
        <div class="p-4 rounded-xl bg-emerald-950/20 border border-emerald-700/30">
          <label class="flex items-center gap-1.5 text-xs font-semibold uppercase tracking-wider text-emerald-300 mb-2">
            ${ICONS.arrowUp} Acciones de Upskilling
          </label>
          <textarea rows="3" oninput="updatePlanLocal(${idx}, 'acciones_upskilling', this.value)" class="field-input">${escapeHtml(et.acciones_upskilling)}</textarea>
        </div>

        <div class="p-4 rounded-xl bg-sky-950/20 border border-sky-700/30">
          <label class="flex items-center gap-1.5 text-xs font-semibold uppercase tracking-wider text-sky-300 mb-2">
            ${ICONS.switchHorizontal} Acciones de Reskilling
          </label>
          <textarea rows="3" oninput="updatePlanLocal(${idx}, 'acciones_reskilling', this.value)" class="field-input">${escapeHtml(et.acciones_reskilling)}</textarea>
        </div>
      </div>

      <div class="pt-3 border-t border-slate-800/80 flex flex-col sm:flex-row sm:items-center gap-3">
        <div class="flex items-center justify-between sm:w-44 shrink-0 text-xs">
          <span class="text-slate-400 font-medium">Avance Año ${et.anio}</span>
          <span id="plan-pct-${idx}" class="font-mono tabular-nums font-bold text-emerald-400">${et.progreso}%</span>
        </div>
        <input
          type="range"
          min="0"
          max="100"
          step="5"
          value="${et.progreso}"
          oninput="updatePlanProgress(${idx}, this.value)"
          class="w-full cursor-pointer"
        />
      </div>
    </div>
  `;
}

function updatePlanLocal(idx, field, val) {
  if (!state.planCarrera[idx]) return;
  state.planCarrera[idx][field] = val;
}

function updatePlanProgress(idx, val) {
  if (!state.planCarrera[idx]) return;
  state.planCarrera[idx].progreso = Number(val);
  const lbl = document.getElementById(`plan-pct-${idx}`);
  if (lbl) lbl.textContent = `${val}%`;
  const tabLbl = document.getElementById(`plan-tab-pct-${idx}`);
  if (tabLbl) tabLbl.textContent = `${val}%`;
  const tabBar = document.getElementById(`plan-tab-bar-${idx}`);
  if (tabBar) tabBar.style.width = `${val}%`;
}

async function savePlanCarrera() {
  try {
    const res = await apiFetch('/api/plan-carrera', {
      method: 'PUT',
      body: JSON.stringify({ etapas: state.planCarrera })
    });
    state.planCarrera = res.etapas;
    renderTimeline3Anios();
    showToast('Plan de Carrera a 3 años guardado.');
  } catch (err) {
    showToast('Error al guardar plan de carrera: ' + err.message, 'error');
  }
}

// ===============================================================
// MÓDULO 6: RECURSOS POR BRECHA (< 3.0)
// ===============================================================
async function loadRecomendaciones() {
  state.recomendacionesData = await apiFetch('/api/recomendaciones');
  const gapsCount = state.recomendacionesData.total_brechas_detectadas || 0;
  const badge = document.getElementById('badge-brechas-count');
  badge.textContent = String(gapsCount);
  badge.className = gapsCount > 0
    ? 'text-xs px-2 py-0.5 rounded-md bg-amber-500/15 text-amber-300 border border-amber-500/35 font-mono tabular-nums'
    : 'text-xs px-2 py-0.5 rounded-md bg-emerald-500/15 text-emerald-300 border border-emerald-500/30 font-mono tabular-nums';

  if (gapsCount === 0 && state.resourceViewMode === 'brechas') {
    state.resourceViewMode = 'todos';
  }
  renderBrechasBanner();
  renderRecursosCards();
}

function setResourceViewMode(mode) {
  state.resourceViewMode = mode;
  renderRecursosCards();
}

function renderBrechasBanner() {
  const data = state.recomendacionesData;
  const gaps = data.categorias_en_brecha || [];
  const banner = document.getElementById('brechas-summary-banner');

  if (gaps.length > 0) {
    banner.innerHTML = `
      <div class="flex flex-col md:flex-row md:items-center justify-between gap-4">
        <div class="space-y-2">
          <span class="inline-flex items-center gap-1.5 text-xs font-semibold uppercase tracking-wider px-2.5 py-1 rounded-full bg-amber-500/15 text-amber-300 border border-amber-500/35">
            ${ICONS.bolt} ${gaps.length} Brecha(s) activa(s) bajo 3.0
          </span>
          <h3 class="font-display text-lg sm:text-xl font-bold text-white">
            Plan de Cierre de Brechas · ${escapeHtml(getCandidateName())}
          </h3>
          <p class="text-sm text-slate-300">
            Ejes priorizados para refuerzo inmediato:
            <strong class="text-amber-300">${gaps.map((g) => `${g.categoria} (${g.promedio.toFixed(2)}/5.0)`).join(', ')}</strong>.
          </p>
        </div>
        <button type="button" onclick="switchTab('autodiagnostico')" class="btn-secondary shrink-0 text-xs sm:text-sm">
          ${ICONS.arrowLeft} Ajustar Autodiagnóstico
        </button>
      </div>
    `;
  } else {
    banner.innerHTML = `
      <div class="flex flex-col md:flex-row md:items-center justify-between gap-4">
        <div class="space-y-1.5">
          <span class="inline-flex items-center gap-1.5 text-xs font-semibold uppercase tracking-wider px-2.5 py-1 rounded-full bg-emerald-500/15 text-emerald-300 border border-emerald-500/30">
            ${ICONS.check} Sin brechas críticas (&ge; 3.0 en los 4 ejes)
          </span>
          <h3 class="font-display text-lg sm:text-xl font-bold text-white">Perfil Consolidado · Ruta de Especialización</h3>
          <p class="text-sm text-slate-300">
            Todos tus ejes superan 3.0. Explora el catálogo completo de Upskilling y Reskilling para acelerar tu crecimiento.
          </p>
        </div>
      </div>
    `;
  }
}

function renderRecursosCards() {
  const btnBrechas = document.getElementById('filter-mode-brechas');
  const btnTodos = document.getElementById('filter-mode-todos');

  btnBrechas.className = state.resourceViewMode === 'brechas'
    ? 'btn-primary !py-2 !px-3.5 text-xs'
    : 'btn-secondary !py-2 !px-3.5 text-xs';

  btnTodos.className = state.resourceViewMode === 'todos'
    ? 'btn-primary !py-2 !px-3.5 text-xs'
    : 'btn-secondary !py-2 !px-3.5 text-xs';

  const baseList = state.resourceViewMode === 'brechas'
    ? (state.recomendacionesData.recomendaciones || [])
    : (state.recomendacionesData.catalogo_completo || []);

  const catFilter = document.getElementById('filter-categoria').value;
  const tipoFilter = document.getElementById('filter-tipo').value;
  const query = document.getElementById('filter-search').value.trim().toLowerCase();

  const filtered = baseList.filter((item) => {
    if (catFilter !== 'TODAS' && item.categoria !== catFilter) return false;
    if (tipoFilter !== 'TODOS' && item.tipo !== tipoFilter) return false;
    if (query) {
      const hay = `${item.titulo} ${item.descripcion} ${item.proveedor} ${item.categoria}`.toLowerCase();
      if (!hay.includes(query)) return false;
    }
    return true;
  });

  const grid = document.getElementById('recursos-cards-grid');
  if (filtered.length === 0) {
    grid.innerHTML = `
      <div class="md:col-span-2 xl:col-span-3 surface-card p-8 rounded-2xl text-center space-y-3">
        <p class="text-sm font-medium text-slate-300">No se encontraron recursos con los filtros seleccionados.</p>
        <button type="button" onclick="setResourceViewMode('todos'); document.getElementById('filter-categoria').value='TODAS'; document.getElementById('filter-tipo').value='TODOS'; document.getElementById('filter-search').value=''; renderRecursosCards();" class="btn-primary text-xs">
          Mostrar catálogo completo
        </button>
      </div>
    `;
    return;
  }

  grid.innerHTML = filtered.map((rec) => `
    <article class="surface-card rounded-2xl p-5 flex flex-col justify-between gap-4 transition hover:!border-teal-500/40 ${rec.es_brecha ? '!border-amber-500/40' : ''}">
      <div class="space-y-3">
        <div class="flex items-center justify-between gap-2 flex-wrap">
          <span class="text-xs font-semibold px-2.5 py-0.5 rounded-full ${
            rec.tipo === 'Upskilling'
              ? 'bg-emerald-500/15 text-emerald-300 border border-emerald-500/25'
              : 'bg-sky-500/15 text-sky-300 border border-sky-500/25'
          }">
            ${escapeHtml(rec.tipo)}
          </span>
          <span class="text-xs font-mono tabular-nums font-semibold px-2 py-0.5 rounded-md ${
            rec.es_brecha
              ? 'bg-amber-500/15 text-amber-300'
              : 'bg-slate-800 text-slate-300'
          }">
            ${escapeHtml(rec.categoria)} · ${Number(rec.puntaje_actual).toFixed(2)}
          </span>
        </div>

        <div>
          <h4 class="font-display text-base font-bold text-white leading-snug">${escapeHtml(rec.titulo)}</h4>
          <p class="text-xs text-teal-400 font-medium mt-1">${escapeHtml(rec.proveedor)} · ${escapeHtml(rec.duracion)} · ${escapeHtml(rec.nivel)}</p>
        </div>

        <p class="text-sm text-slate-300 leading-relaxed">${escapeHtml(rec.descripcion)}</p>

        <div class="surface-inset p-3 rounded-xl text-xs leading-relaxed">
          <span class="font-semibold text-teal-300 block mb-0.5">Acción práctica recomendada</span>
          <span class="text-slate-300">${escapeHtml(rec.accion_practica)}</span>
        </div>
      </div>

      <div class="pt-3 border-t border-slate-800/80 flex items-center justify-between gap-2">
        <span class="text-xs font-semibold ${rec.es_brecha ? 'text-amber-300' : 'text-slate-400'}">
          ${escapeHtml(rec.prioridad)}
        </span>
        <a href="${escapeHtml(rec.url)}" target="_blank" rel="noopener noreferrer" class="text-xs font-semibold text-teal-400 hover:text-teal-300 inline-flex items-center gap-1 transition">
          Abrir recurso ${ICONS.arrowUpRight}
        </a>
      </div>
    </article>
  `).join('');
}

// ===============================================================
// CARGA INICIAL Y RESTAURACIÓN DEMO
// ===============================================================
async function loadAllData() {
  try {
    const [autoRes, fodaRes, pvRes, cvRes, pitchRes, metasRes, planRes] = await Promise.all([
      apiFetch('/api/autodiagnostico'),
      apiFetch('/api/foda'),
      apiFetch('/api/propuesta-valor'),
      apiFetch('/api/cv-perfil'),
      apiFetch('/api/pitch-star'),
      apiFetch('/api/metas-smart'),
      apiFetch('/api/plan-carrera')
    ]);

    state.autodiagnostico = autoRes.preguntas || [];
    state.foda = fodaRes || {};
    state.propuestaValor = pvRes || {};
    state.cvPerfil = cvRes || { checklist: [] };
    state.pitchStar = pitchRes || { preguntas_star: [] };
    state.metasSmart = metasRes.metas || [];
    state.planCarrera = planRes.etapas || [];

    renderAutodiagnosticoQuestions();
    updateRadarAndKpis();
    populateFodaForm();
    populatePropuestaForm();
    populateCvForm();
    populatePitchStar();
    renderMetasSmart();
    renderTimeline3Anios();
    await loadRecomendaciones();
  } catch (err) {
    showToast('Error conectando con el servidor FastAPI: ' + err.message, 'error');
  }
}

async function resetDemoData() {
  const confirmed = window.confirm(
    '¿Restaurar todos los datos de demostración? Se reemplazarán los cambios guardados en la base de datos local.'
  );
  if (!confirmed) return;
  try {
    await apiFetch('/api/reset-demo', { method: 'POST' });
    resetPitchTimer();
    state.resourceViewMode = 'brechas';
    await loadAllData();
    showToast('Perfil de demostración restaurado correctamente.');
  } catch (err) {
    showToast('No se pudo restaurar demo: ' + err.message, 'error');
  }
}

document.addEventListener('DOMContentLoaded', () => {
  switchTab('autodiagnostico');
  loadAllData();
});
