(() => {
  "use strict";

  const $ = (sel, root = document) => root.querySelector(sel);
  const $$ = (sel, root = document) => Array.from(root.querySelectorAll(sel));
  const state = { publications: [], selected: null, screen: "catalog", fileAttached: false };

  function toast(message) {
    const el = $("#toast");
    el.textContent = message;
    el.classList.add("show");
    clearTimeout(toast._timer);
    toast._timer = setTimeout(() => el.classList.remove("show"), 2600);
  }

  async function api(path, options = {}) {
    const response = await fetch(path, {
      headers: { "Content-Type": "application/json" },
      ...options,
    });
    const data = await response.json();
    if (!response.ok) {
      const message = data?.error?.message || "Ошибка запроса";
      throw new Error(message);
    }
    return data;
  }

  function escapeHtml(value) {
    return String(value)
      .replaceAll("&", "&amp;")
      .replaceAll("<", "&lt;")
      .replaceAll(">", "&gt;")
      .replaceAll('"', "&quot;");
  }

  function showScreen(name) {
    state.screen = name;
    $$(".screen").forEach((el) => el.classList.toggle("active", el.id === name));
    $$(".nav-btn[data-screen]").forEach((el) => el.classList.toggle("active", el.dataset.screen === name));
  }

  function renderCards(items) {
    const box = $("#cards");
    if (!items.length) {
      box.innerHTML = '<div class="muted">Ничего не найдено. Измените запрос или фильтры.</div>';
      return;
    }
    box.innerHTML = items.map((item, index) => `
      <article class="card ${index === 0 ? "selected" : ""}" data-id="${escapeHtml(item.id)}">
        <div class="card-top">
          <div class="card-title">${escapeHtml(item.title)}</div>
          <div class="score"><b>${(0.96 - index * 0.04).toFixed(2).replace(".", ",")}</b><span>RRF</span></div>
        </div>
        <div class="card-meta">${escapeHtml(item.authors)} · ${item.year} · DOI: ${escapeHtml(item.doi)}</div>
        <div class="card-abstract">${escapeHtml(item.abstract)}</div>
      </article>
    `).join("");
    $$(".card", box).forEach((card) => {
      card.addEventListener("click", () => {
        $$(".card", box).forEach((el) => el.classList.remove("selected"));
        card.classList.add("selected");
        selectPublication(card.dataset.id);
      });
    });
  }

  function selectPublication(id) {
    const item = state.publications.find((p) => p.id === id);
    if (!item) return;
    state.selected = item;
    $("#detailTitle").textContent = item.title;
    $("#detailAuthors").textContent = `${item.authors} · ${item.year}`;
    $("#detailAbstract").textContent = item.abstract;
    $("#detailDoi").textContent = item.doi;
    $("#detailCitations").textContent = String(item.citations);
    $("#detailStatus").textContent = item.status;
    $("#detailYear").textContent = String(item.year);
  }

  async function loadPublications(query = "") {
    const data = await api(`/api/v1/publications?q=${encodeURIComponent(query)}&limit=20`);
    state.publications = data.items;
    renderCards(data.items);
    $("#resultsMeta").textContent = query
      ? `Найдено публикаций: ${data.count} по запросу «${query}»`
      : `В каталоге публикаций: ${data.count}`;
    if (data.items.length) selectPublication(data.items[0].id);
  }

  async function doSearch() {
    const query = $("#searchInput").value.trim();
    if (query.length < 2) {
      toast("Введите минимум 2 символа");
      return;
    }
    try {
      await loadPublications(query);
    } catch (error) {
      toast(error.message);
    }
  }

  function openPdf(item) {
    if (!item) return;
    $("#pdfTitle").textContent = item.title;
    $("#pdfPageTitle").textContent = item.title;
    $("#pdfPageAbstract").textContent = item.abstract;
    $("#pdfModal").classList.remove("hidden");
  }

  async function askQuestion() {
    const question = $("#qaInput").value.trim();
    if (question.length < 5) {
      toast("Сформулируйте вопрос подробнее");
      return;
    }
    $("#qaWaiting").classList.remove("hidden");
    $("#qaAnswer").classList.add("hidden");
    $("#askBtn").disabled = true;
    try {
      const data = await api("/api/v1/qa", {
        method: "POST",
        body: JSON.stringify({ question }),
      });
      $("#answerText").innerHTML = `<p>${escapeHtml(data.answer)}</p>`;
      $("#answerMeta").textContent = `Источников: ${data.citations.length} · Время синтеза: 0,8 с`;
      $("#confidence").textContent = `Confidence: ${Math.round((data.confidence || 0) * 100)}%`;
      $("#sourcesCount").textContent = String(data.citations.length);
      $("#sourcesList").innerHTML = data.citations.length
        ? data.citations.map((citation, index) => `
            <div class="source" data-id="${escapeHtml(citation.publication_id)}">
              <b>[${index + 1}] ${escapeHtml(citation.title)}</b>
              ${escapeHtml(citation.authors)}, ${citation.year} · стр. ${citation.page}
            </div>
          `).join("")
        : '<div class="muted">Источники не найдены.</div>';
      $$(".source").forEach((el) => {
        el.addEventListener("click", () => {
          const item = state.publications.find((p) => p.id === el.dataset.id);
          openPdf(item);
        });
      });
      $("#qaAnswer").classList.remove("hidden");
    } catch (error) {
      toast(error.message);
    } finally {
      $("#qaWaiting").classList.add("hidden");
      $("#askBtn").disabled = false;
    }
  }

  function openApplication() {
    $("#applicationModal").classList.remove("hidden");
    $("#formBody").classList.remove("hidden");
    $("#formSuccess").classList.add("hidden");
  }

  function closeApplication() {
    $("#applicationModal").classList.add("hidden");
  }

  function attachFile() {
    state.fileAttached = true;
    $("#fileName").textContent = "nasurov_rag_2026.pdf";
    $("#fileChip").classList.remove("hidden");
    toast("PDF прикреплён");
  }

  async function submitApplication() {
    const payload = {
      title: $("#fTitle").value,
      authors: $("#fAuthors").value,
      doi: $("#fDoi").value,
      reason: $("#fReason").value,
      file_name: state.fileAttached ? $("#fileName").textContent : "",
    };
    if (!payload.title || !payload.authors || !payload.doi || !payload.reason || !payload.file_name) {
      toast("Заполните все поля и прикрепите PDF");
      return;
    }
    try {
      const data = await api("/api/v1/applications", {
        method: "POST",
        body: JSON.stringify(payload),
      });
      $("#applicationNumber").textContent = `Заявка ${data.application.id} · ${data.application.status}`;
      $("#formBody").classList.add("hidden");
      $("#formSuccess").classList.remove("hidden");
    } catch (error) {
      toast(error.message);
    }
  }

  function fillDemoForm() {
    $("#fTitle").value = "Архитектура отказоустойчивых RAG-систем на основе квантованных моделей LLM";
    $("#fAuthors").value = "Насыров Р.В., Гиндуллин И.С.";
    $("#fDoi").value = "10.15829/resilib-2026-01";
    $("#fReason").value = "Статья соответствует тематике фонда и содержит экспериментальные данные по отказоустойчивости RAG-контура.";
    attachFile();
  }

  $$(".nav-btn[data-screen]").forEach((btn) => {
    btn.addEventListener("click", () => showScreen(btn.dataset.screen));
  });
  $("#searchBtn").addEventListener("click", doSearch);
  $("#searchInput").addEventListener("keydown", (event) => {
    if (event.key === "Enter") doSearch();
  });
  $("#askBtn").addEventListener("click", askQuestion);
  $("#qaInput").addEventListener("keydown", (event) => {
    if (event.key === "Enter") askQuestion();
  });
  $("#downloadBtn").addEventListener("click", () => openPdf(state.selected));
  $("#askAboutBtn").addEventListener("click", () => {
    showScreen("qa");
    if (state.selected) $("#qaInput").value = `Какие механизмы обеспечивает публикация «${state.selected.title}»?`;
    $("#qaInput").focus();
  });
  $("#openApplication").addEventListener("click", openApplication);
  $("#closeModal").addEventListener("click", closeApplication);
  $("#cancelModal").addEventListener("click", closeApplication);
  $("#attachBtn").addEventListener("click", attachFile);
  $("#removeFile").addEventListener("click", () => {
    state.fileAttached = false;
    $("#fileChip").classList.add("hidden");
  });
  $("#submitApplication").addEventListener("click", submitApplication);
  $("#closeSuccess").addEventListener("click", closeApplication);
  $("#closePdf").addEventListener("click", () => $("#pdfModal").classList.add("hidden"));
  $("#resetFilters").addEventListener("click", () => {
    $$(".facets input[type=checkbox]").forEach((el) => (el.checked = false));
    toast("Фильтры сброшены");
  });

  const params = new URLSearchParams(location.search);
  (async () => {
    try {
      await loadPublications(params.get("q") || "");
    } catch (error) {
      toast(error.message);
    }
    if (params.get("screen") === "qa") {
      showScreen("qa");
      if (params.get("demo") === "1") {
        $("#qaInput").value = "Какие механизмы обеспечивают отказоустойчивость RAG-контура при отказе GPU?";
        await askQuestion();
      }
    }
    if (params.get("modal") === "1") {
      openApplication();
      if (params.get("demo") === "1") fillDemoForm();
    }
  })();
})();
