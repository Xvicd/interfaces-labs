/* Модуль фиксации событий ResiliLib (ЛР2)
   Формат события: JSONL (timestamp, actor, action, object, outcome, changes, context) */
(function () {
  'use strict';

  const STORAGE_KEY = 'resilib_event_log_v1';
  const MAX_EVENTS = 500;
  const SESSION_ID = 'sess_' + Math.random().toString(36).slice(2, 10);
  const ACTOR_ID = 'u_1042';

  let events = [];
  let currentScenario = null;
  let scenarioStart = null;
  let timerId = null;

  try {
    const raw = localStorage.getItem(STORAGE_KEY);
    if (raw) events = JSON.parse(raw);
    if (!Array.isArray(events)) events = [];
  } catch (e) {
    events = [];
  }

  function nowIso() {
    return new Date().toISOString();
  }

  function roleFromUI() {
    const el = document.getElementById('userRole');
    const text = (el ? el.textContent : '').toLowerCase();
    if (text.indexOf('модератор') !== -1) return 'moderator';
    if (text.indexOf('аналитик') !== -1) return 'analyst';
    if (text.indexOf('админ') !== -1) return 'admin';
    return 'researcher';
  }

  function persist() {
    try {
      localStorage.setItem(STORAGE_KEY, JSON.stringify(events.slice(-MAX_EVENTS)));
    } catch (e) {
      /* file:// или приватный режим — работаем в памяти */
    }
  }

  function sendEvent(ev) {
    if (location.protocol !== 'http:' && location.protocol !== 'https:') return;
    fetch('/api/events', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(ev),
      keepalive: true
    }).catch(function () { /* сервер недоступен — остаёмся в localStorage */ });
  }

  function pushEvent(ev) {
    events.push(ev);
    if (events.length > MAX_EVENTS) events.splice(0, events.length - MAX_EVENTS);
    persist();
    sendEvent(ev);
    render();
    return ev;
  }

  function logEvent(action, objectType, objectId, outcome, changes, extra) {
    const ev = {
      timestamp: nowIso(),
      actor: { id: ACTOR_ID, role: roleFromUI() },
      action: action,
      object: { type: objectType || 'system', id: objectId || '-' },
      outcome: outcome || 'success',
      changes: changes || null,
      context: Object.assign({
        ip: '192.168.1.10',
        user_agent: navigator.userAgent,
        correlation_id: SESSION_ID
      }, extra || {})
    };
    return pushEvent(ev);
  }

  window.resilibLog = logEvent;
  window.resilibEvents = function () { return events.slice(); };

  /* ---------- Панель журнала ---------- */
  const ui = document.createElement('div');
  ui.innerHTML = `
    <button id="logToggle" type="button">📋 Журнал событий <span class="log-count" id="logCount">0</span></button>
    <div id="logPanel">
      <div class="log-head">
        <b>Журнал событий интерфейса (JSONL / CSV)</b>
        <button class="log-close" type="button" id="logClose" title="Закрыть">×</button>
      </div>
      <div class="log-tools">
        <select id="logScenario">
          <option value="S1">С1: Поиск статьи и открытие PDF</option>
          <option value="S2">С2: RAG-вопрос и проверка цитаты</option>
          <option value="S3">С3: Подача заявки в фонд</option>
        </select>
        <button type="button" id="logStart">Старт</button>
        <button type="button" id="logStop">Финиш</button>
        <button type="button" class="sec" id="logJsonl">JSONL</button>
        <button type="button" class="sec" id="logCsv">CSV</button>
        <button type="button" class="sec" id="logClear">Очистить</button>
        <span class="log-timer" id="logTimer">0.00 с</span>
      </div>
      <div class="log-body">
        <table class="log-table">
          <thead><tr><th>Время</th><th>Роль</th><th>Действие</th><th>Объект</th><th>Итог</th></tr></thead>
          <tbody id="logRows"></tbody>
        </table>
      </div>
      <div class="log-foot">События сохраняются в localStorage и выгружаются в JSONL/CSV для анализа.</div>
    </div>`;
  document.body.appendChild(ui);

  const panel = document.getElementById('logPanel');
  const rows = document.getElementById('logRows');
  const count = document.getElementById('logCount');
  const timer = document.getElementById('logTimer');

  function esc(value) {
    return String(value == null ? '' : value)
      .replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;')
      .replace(/"/g, '&quot;');
  }

  function fmtTime(iso) {
    const d = new Date(iso);
    if (isNaN(d.getTime())) return iso;
    return d.toLocaleTimeString('ru-RU', { hour12: false }) + '.' + String(d.getMilliseconds()).padStart(3, '0');
  }

  function render() {
    if (!rows) return;
    count.textContent = String(events.length);
    const last = events.slice(-14).reverse();
    rows.innerHTML = last.map(function (ev) {
      const obj = ev.object ? ev.object.type + ':' + ev.object.id : '—';
      const outcomeClass = ev.outcome === 'failure' ? 'log-fail' : 'log-ok';
      return '<tr>' +
        '<td>' + esc(fmtTime(ev.timestamp)) + '</td>' +
        '<td>' + esc(ev.actor ? ev.actor.role : '') + '</td>' +
        '<td class="log-action">' + esc(ev.action) + '</td>' +
        '<td>' + esc(obj) + '</td>' +
        '<td class="' + outcomeClass + '">' + esc(ev.outcome) + '</td>' +
        '</tr>';
    }).join('') || '<tr><td colspan="5" style="color:#64748b">Пока нет событий</td></tr>';
  }

  function togglePanel(force) {
    const open = typeof force === 'boolean' ? force : !panel.classList.contains('open');
    panel.classList.toggle('open', open);
  }

  document.getElementById('logToggle').addEventListener('click', function () { togglePanel(); });
  document.getElementById('logClose').addEventListener('click', function () { togglePanel(false); });

  document.getElementById('logStart').addEventListener('click', function () {
    currentScenario = document.getElementById('logScenario').value;
    scenarioStart = performance.now();
    logEvent('scenario_start', 'scenario', currentScenario, 'success', null, {
      scenario_name: document.getElementById('logScenario').selectedOptions[0].textContent
    });
    if (timerId) clearInterval(timerId);
    timerId = setInterval(function () {
      timer.textContent = ((performance.now() - scenarioStart) / 1000).toFixed(2) + ' с';
    }, 100);
  });

  document.getElementById('logStop').addEventListener('click', function () {
    if (!currentScenario || scenarioStart == null) return;
    const duration = (performance.now() - scenarioStart) / 1000;
    logEvent('scenario_end', 'scenario', currentScenario, 'success', null, {
      duration_s: Number(duration.toFixed(3)),
      scenario_name: document.getElementById('logScenario').selectedOptions[0].textContent
    });
    currentScenario = null;
    scenarioStart = null;
    if (timerId) clearInterval(timerId);
    timerId = null;
  });

  function download(filename, text, mime) {
    const blob = new Blob([text], { type: mime || 'text/plain;charset=utf-8' });
    const a = document.createElement('a');
    a.href = URL.createObjectURL(blob);
    a.download = filename;
    document.body.appendChild(a);
    a.click();
    setTimeout(function () { URL.revokeObjectURL(a.href); a.remove(); }, 100);
  }

  function csvCell(value) {
    return '"' + String(value == null ? '' : value).replace(/"/g, '""') + '"';
  }

  document.getElementById('logJsonl').addEventListener('click', function () {
    download('resilib_events.jsonl', events.map(function (ev) { return JSON.stringify(ev); }).join('\n') + '\n', 'application/x-ndjson');
  });

  document.getElementById('logCsv').addEventListener('click', function () {
    const head = ['timestamp', 'actor_id', 'actor_role', 'action', 'object_type', 'object_id', 'outcome', 'changes', 'context'];
    const lines = [head.map(csvCell).join(',')];
    events.forEach(function (ev) {
      lines.push([
        ev.timestamp,
        ev.actor ? ev.actor.id : '',
        ev.actor ? ev.actor.role : '',
        ev.action,
        ev.object ? ev.object.type : '',
        ev.object ? ev.object.id : '',
        ev.outcome,
        ev.changes ? JSON.stringify(ev.changes) : '',
        ev.context ? JSON.stringify(ev.context) : ''
      ].map(csvCell).join(','));
    });
    download('resilib_events.csv', '\ufeff' + lines.join('\n'), 'text/csv;charset=utf-8');
  });

  document.getElementById('logClear').addEventListener('click', function () {
    events = [];
    persist();
    render();
  });

  /* ---------- Обёртки действий прототипа ---------- */
  function wrap(name, after) {
    const original = window[name];
    if (typeof original !== 'function') return;
    window[name] = function () {
      const result = original.apply(this, arguments);
      try { after.apply(this, arguments); } catch (e) { /* не ломаем интерфейс */ }
      return result;
    };
  }

  wrap('switchScreen', function (code) { logEvent('screen_view', 'screen', code); });
  wrap('openModal', function (key) { logEvent('modal_open', 'dialog', key); });
  wrap('closeModal', function () { logEvent('modal_close', 'dialog', 'modal'); });
  wrap('submitModal', function () {
    const title = document.getElementById('modalTitle');
    logEvent('modal_submit', 'dialog', title ? title.textContent.slice(0, 80) : 'modal');
  });
  wrap('setViewMode', function (blueprint) { logEvent('view_mode_change', 'view', blueprint ? 'blueprint' : 'ui'); });
  wrap('selectArticle', function (id) { logEvent('article_select', 'publication', 'pub_' + id); });
  wrap('openPDFVerify', function (docId, page) {
    logEvent('pdf_verify', 'document', 'doc_' + docId, 'success', null, { page: page });
  });
  wrap('toggleCircuitBreaker', function () { logEvent('circuit_breaker_test', 'system', 'rag-core'); });

  /* Поиск: фиксируем Enter в строке семантического поиска */
  function bindSearch() {
    const input = document.getElementById('globalSearchInput');
    if (!input || input.dataset.logBound) return;
    input.dataset.logBound = '1';
    input.addEventListener('keydown', function (e) {
      if (e.key === 'Enter') {
        logEvent('semantic_search', 'search_query', 'q_' + Date.now(), 'success', {
          query: input.value,
          search_type: 'hybrid_rrf'
        }, { query_length: input.value.length });
      }
    });
  }

  /* ---------- Демонстрационный режим для скриншотов ---------- */
  function seedDemo() {
    events = [];
    const base = Date.now() - 42000;
    const demo = [
      [0, 'session_start', 'session', SESSION_ID, 'success', null],
      [1800, 'screen_view', 'screen', 'E1', 'success', null],
      [4200, 'semantic_search', 'search_query', 'q_01', 'success', { query: 'отказоустойчивая RAG-архитектура', search_type: 'hybrid_rrf' }],
      [7600, 'article_select', 'publication', 'pub_1', 'success', null],
      [10200, 'screen_view', 'screen', 'E2', 'success', null],
      [13800, 'rag_question', 'rag_session', 'rag_02', 'success', { question: 'Какие методы обеспечивают отказоустойчивость RAG?' }],
      [22100, 'pdf_verify', 'document', 'doc_1', 'success', { page: 14 }],
      [25800, 'modal_open', 'dialog', 'M3', 'success', null],
      [27600, 'modal_submit', 'dialog', 'M3', 'success', null],
      [30100, 'feedback_positive', 'rag_session', 'rag_02', 'success', null],
      [33400, 'scenario_start', 'scenario', 'S1', 'success', { scenario_name: 'С1: Поиск статьи и открытие PDF' }],
      [41800, 'scenario_end', 'scenario', 'S1', 'success', { duration_s: 8.4 }]
    ];
    demo.forEach(function (item) {
      const ev = {
        timestamp: new Date(base + item[0]).toISOString(),
        actor: { id: ACTOR_ID, role: 'researcher' },
        action: item[1],
        object: { type: item[2], id: item[3] },
        outcome: item[4],
        changes: item[5] || null,
        context: { ip: '192.168.1.10', user_agent: navigator.userAgent, correlation_id: SESSION_ID }
      };
      events.push(ev);
    });
    persist();
    render();
    togglePanel(true);
  }

  const params = new URLSearchParams(window.location.search);
  if (params.get('resetLog') === '1') {
    events = [];
    persist();
  }
  if (params.get('demoLog') === '1') {
    seedDemo();
  } else {
    logEvent('session_start', 'session', SESSION_ID, 'success', null, {
      entry_screen: params.get('screen') || 'E1'
    });
  }

  bindSearch();
  render();
})();
