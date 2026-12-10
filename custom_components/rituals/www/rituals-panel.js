// Rituals sidebar panel: today, week, sessions and history of one person.
// Deep links (used by the notification's "Open" button):
//   /rituals?person=<entry_id>&ritual=<ritual_id>&exercise=<id>&view=<tab>
import {
  RitualsApi, STYLES, download, esc, itemRow, loadStrings, openItemDialog,
  openSessionDialog, pickPerson, renderImport,
} from "./rituals-common.js";

const TABS = ["today", "week", "sessions", "history"];
const SYMBOLS = { done: "✓", partial: "◐", missed: "✗", skipped: "–", snoozed: "⏰", pending: "○" };

const PANEL_STYLES = `
  :host { background: var(--primary-background-color); min-height: 100vh; }
  .toolbar { display: flex; align-items: center; gap: 8px; height: var(--header-height, 56px);
    padding: 0 12px; background: var(--app-header-background-color, var(--primary-color));
    color: var(--app-header-text-color, var(--text-primary-color, #fff));
    position: sticky; top: 0; z-index: 2; }
  .toolbar .title { flex: 1; font-size: 20px; }
  .toolbar select { font: inherit; background: transparent; color: inherit;
    border: 1px solid currentColor; border-radius: 8px; padding: 4px 8px; }
  .toolbar select option { color: initial; }
  .tabs { display: flex; gap: 4px; padding: 8px 12px 0; overflow-x: auto;
    border-bottom: 1px solid var(--divider-color); background: var(--card-background-color); }
  .tabs button { border-radius: 0; background: none; border-bottom: 2px solid transparent;
    color: var(--secondary-text-color); }
  .tabs button.on { color: var(--primary-color); border-bottom-color: var(--primary-color); }
  main { max-width: 900px; margin: 0 auto; padding: 16px 12px 48px; }
  .summary { display: flex; align-items: center; gap: 12px; margin-bottom: 12px; }
  .summary .rate { font-size: 1.1em; flex: 1; }
  .grid { width: 100%; border-collapse: collapse; background: var(--card-background-color);
    border-radius: 12px; overflow: hidden; }
  .grid th, .grid td { padding: 8px 6px; text-align: center;
    border-bottom: 1px solid var(--divider-color); }
  .grid th:first-child, .grid td:first-child { text-align: left; }
  .grid td.today { background: rgba(var(--rgb-primary-color, 3,169,244), .08); }
  .sym { display: inline-block; min-width: 1.4em; font-weight: 600; }
  .sym.done, .sym.partial { color: var(--success-color, #43a047); }
  .sym.missed { color: var(--error-color, #db4437); }
  .sym.skipped { color: var(--warning-color, #ffa600); }
  .sym.pending, .sym.snoozed { color: var(--secondary-text-color); }
  .cards { display: grid; gap: 12px; grid-template-columns: repeat(auto-fill, minmax(260px, 1fr)); }
  .card { background: var(--card-background-color); border-radius: 12px; padding: 16px;
    border: 1px solid var(--divider-color); display: flex; flex-direction: column; gap: 8px; }
  .card h3 { margin: 0; font-size: 1.1em; }
  .day { margin: 16px 0 6px; font-weight: 500; color: var(--secondary-text-color); }
  .scroll { overflow-x: auto; }
`;

class RitualsPanel extends HTMLElement {
  constructor() {
    super();
    this.attachShadow({ mode: "open" });
    this._tab = "today";
    this._weekOffset = 0;
    this._historyDays = 30;
    this._data = null;
    this._started = false;
  }

  set hass(hass) {
    this._hass = hass;
    if (this._api) this._api.hass = hass;
    const menu = this.shadowRoot.querySelector("ha-menu-button");
    if (menu) menu.hass = hass;
    if (!this._started) {
      this._started = true;
      this._start();
    }
  }

  set narrow(narrow) {
    this._narrow = narrow;
    const menu = this.shadowRoot.querySelector("ha-menu-button");
    if (menu) menu.narrow = narrow;
  }

  set route(_route) {
    // A new deep link (notification tapped while the panel is open).
    if (this._ready) this._followLink();
  }

  disconnectedCallback() {
    this._unsubscribe();
    this._started = false;
    this._ready = false;
  }

  connectedCallback() {
    if (this._hass && !this._started) {
      this._started = true;
      this._start();
    }
  }

  async _start() {
    this.shadowRoot.innerHTML = `<style>${STYLES}${PANEL_STYLES}</style><p style="padding:16px">…</p>`;
    try {
      this._t = await loadStrings(this._hass);
      this._api = new RitualsApi(this._hass);
      const { persons } = await this._api.persons();
      this._persons = persons;
      const params = new URLSearchParams(location.search);
      this._person = pickPerson(persons, params.get("person"));
      this._layout();
      if (!this._person) return;
      await this._selectPerson(this._person.entry_id);
      this._ready = true;
      this._followLink();
    } catch (err) {
      this.shadowRoot.innerHTML = `<style>${STYLES}</style><p class="error" style="padding:16px">${esc(err.message || err.code || err)}</p>`;
    }
  }

  _layout() {
    const t = this._t;
    const persons = this._persons;
    this.shadowRoot.innerHTML = `<style>${STYLES}${PANEL_STYLES}</style>
      <div class="toolbar">
        <ha-menu-button></ha-menu-button>
        <div class="title">${t("title")}</div>
        ${persons.length > 1 ? `<select data-person aria-label="${t("person")}">${persons.map((p) =>
          `<option value="${esc(p.entry_id)}" ${p.entry_id === this._person?.entry_id ? "selected" : ""}>${esc(p.name)}</option>`).join("")}</select>` : ""}
      </div>
      <div class="tabs">${TABS.map((tab) => `<button data-tab="${tab}">${t(`tab_${tab}`)}</button>`).join("")}</div>
      <main>${this._person ? `<p class="muted">${t("loading")}</p>` : `<p>${t("no_person")}</p>`}</main>`;
    const menu = this.shadowRoot.querySelector("ha-menu-button");
    menu.hass = this._hass;
    menu.narrow = this._narrow;
    this.shadowRoot.querySelector("[data-person]")?.addEventListener("change", (ev) =>
      this._selectPerson(ev.target.value));
    this.shadowRoot.querySelector(".tabs").addEventListener("click", (ev) => {
      const button = ev.target.closest("[data-tab]");
      if (button) this._show(button.dataset.tab);
    });
    this._main = this.shadowRoot.querySelector("main");
    this._main.addEventListener("click", (ev) => this._click(ev));
    this._main.addEventListener("change", (ev) => {
      if (ev.target.matches("[data-days]")) {
        this._historyDays = Number(ev.target.value);
        this._load();
      }
    });
    this._markTab();
  }

  _markTab() {
    this.shadowRoot.querySelectorAll("[data-tab]").forEach((b) =>
      b.classList.toggle("on", b.dataset.tab === this._tab));
  }

  _unsubscribe() {
    if (this._unsub) {
      this._unsub.then((unsub) => unsub()).catch(() => {});
      this._unsub = null;
    }
  }

  async _selectPerson(entryId) {
    this._person = this._persons.find((p) => p.entry_id === entryId);
    this._unsubscribe();
    this._unsub = this._api.subscribe(entryId, () => this._refreshSoon());
    await this._load();
  }

  _refreshSoon() {
    clearTimeout(this._refreshHandle);
    this._refreshHandle = setTimeout(() => this._load(), 300);
  }

  _show(tab) {
    if (!TABS.includes(tab)) return;
    this._tab = tab;
    this._markTab();
    this._load();
  }

  get _entry() { return this._person.entry_id; }

  async _load() {
    const t = this._t;
    try {
      if (this._tab === "today") this._data = await this._api.today(this._entry);
      else if (this._tab === "week") this._data = await this._api.week(this._entry, this._weekOffset);
      else if (this._tab === "sessions") this._data = await this._api.today(this._entry);
      else this._data = await this._api.history(this._entry, this._historyDays);
    } catch (err) {
      this._main.innerHTML = `<p class="error">${t("error", { message: err.message || err.code })}</p>`;
      return;
    }
    this._render();
  }

  _render() {
    const renderers = {
      today: () => this._renderToday(),
      week: () => this._renderWeek(),
      sessions: () => this._renderSessions(),
      history: () => this._renderHistory(),
    };
    this._main.innerHTML = renderers[this._tab]();
  }

  _rate(rate, key) {
    return rate === null || rate === undefined
      ? this._t("no_rate")
      : this._t(key, { rate: Math.round(rate) });
  }

  _renderToday() {
    const { items, rate } = this._data;
    const t = this._t;
    return `<div class="summary"><span class="rate">${this._rate(rate, "rate_today")}</span></div>
      ${items.length
        ? `<div class="items">${items.map((item) => itemRow(item, t)).join("")}</div>`
        : `<p class="muted">${t("nothing_today")}</p>`}`;
  }

  _renderWeek() {
    const t = this._t;
    const { days, items, rituals, rate } = this._data;
    const today = new Date().toLocaleDateString("sv");
    const locale = this._hass.locale?.language || this._hass.language;
    const dayName = (iso) => new Date(`${iso}T12:00:00`).toLocaleDateString(locale, { weekday: "short", day: "numeric" });
    const rows = rituals.filter((r) => r.enabled).map((ritual) => {
      const mine = items.filter((i) => i.ritual_id === ritual.id);
      const weekly = mine.find((i) => i.quota === "week");
      const cells = days.map((day) => {
        if (weekly) return `<td class="${day === today ? "today" : ""}"></td>`;
        const symbols = mine.filter((i) => i.day === day).map((i) =>
          `<span class="sym ${i.state}" title="${esc(i.timed ? i.due.slice(11, 16) : "")} ${t(`state_${i.state}`)}">${SYMBOLS[i.state] || "?"}</span>`);
        return `<td class="${day === today ? "today" : ""}">${symbols.join("")}</td>`;
      });
      const quota = weekly ? t("quota_week", { count: weekly.count, target: weekly.target }) : "";
      return `<tr><td>${esc(ritual.name)}${quota ? `<div class="sub muted">${quota}</div>` : ""}</td>${cells.join("")}</tr>`;
    });
    return `<div class="summary">
        <button class="icon" data-week="-1" title="${t("week_previous")}"><ha-icon icon="mdi:chevron-left"></ha-icon></button>
        <span class="rate">${this._rate(rate, "rate_week")}</span>
        <button class="icon" data-week="1" title="${t("week_next")}" ${this._weekOffset >= 0 ? "disabled" : ""}><ha-icon icon="mdi:chevron-right"></ha-icon></button>
      </div>
      <div class="scroll"><table class="grid"><thead><tr><th></th>${days.map((d) =>
        `<th class="${d === today ? "today" : ""}">${esc(dayName(d))}</th>`).join("")}</tr></thead>
      <tbody>${rows.join("")}</tbody></table></div>`;
  }

  _renderSessions() {
    const t = this._t;
    const sessions = this._data.rituals.filter((r) => r.kind === "session");
    if (!sessions.length) return `<p class="muted">${t("no_sessions")}</p>`;
    return `<div class="cards">${sessions.map((r) => `<div class="card">
        <h3>${esc(r.name)}</h3>
        <div class="muted">${r.has_program ? "" : t("no_program_short")}
          ${r.streak ? t("streak", { count: r.streak }) : ""} ${r.enabled ? "" : `· ${t("paused")}`}</div>
        <div class="actions">
          <button data-program="${esc(r.id)}">${t("program")}</button>
          ${r.has_program ? `<button class="primary" data-start="${esc(r.id)}">${t("start_session")}</button>` : ""}
        </div></div>`).join("")}</div>`;
  }

  _renderHistory() {
    const t = this._t;
    const { items } = this._data;
    const choices = [7, 30, 90, 365];
    const head = `<div class="summary"><span class="rate">
        <select data-days>${choices.map((d) => `<option value="${d}" ${d === this._historyDays ? "selected" : ""}>${t("history_days", { days: d })}</option>`).join("")}</select>
      </span><button data-export>${t("export")}</button></div>`;
    if (!items.length) return `${head}<p class="muted">${t("no_history")}</p>`;
    const locale = this._hass.locale?.language || this._hass.language;
    const byDay = new Map();
    for (const item of items) {
      if (!byDay.has(item.day)) byDay.set(item.day, []);
      byDay.get(item.day).push(item);
    }
    return `${head}${[...byDay.entries()].map(([day, list]) => `
      <div class="day">${esc(new Date(`${day}T12:00:00`).toLocaleDateString(locale, { weekday: "long", day: "numeric", month: "long" }))}</div>
      <div class="items">${list.map((i) => `<div class="item">
        <span class="time">${i.timed ? i.due.slice(11, 16) : "·"}</span>
        <div class="main"><div class="name">${esc(i.name)}</div>
          ${i.quota ? `<div class="sub">${t(`quota_${i.quota}`, { count: i.count, target: i.target })}</div>` : ""}</div>
        <span class="chip ${i.state}">${t(`state_${i.state}`)}</span></div>`).join("")}</div>`).join("")}`;
  }

  _item(occId) {
    return (this._data.items || []).find((i) => i.id === occId);
  }

  async _click(ev) {
    const target = ev.target.closest("button, [data-open]");
    if (!target) return;
    const d = target.dataset;
    const onChange = () => this._refreshSoon();
    if (d.act) {
      const row = target.closest("[data-occ]");
      target.disabled = true;
      try {
        await this._api.action(this._entry, row.dataset.occ, d.act);
      } finally {
        this._load();
      }
    } else if (d.open) {
      const item = this._item(d.open);
      if (item) openItemDialog(this.shadowRoot, { api: this._api, entryId: this._entry, item, t: this._t, onChange });
    } else if (d.week) {
      this._weekOffset = Math.min(0, this._weekOffset + Number(d.week));
      this._load();
    } else if (d.start) {
      this._startSession(d.start);
    } else if (d.program) {
      this._openProgram(d.program);
    } else if (d.export !== undefined) {
      const data = await this._api.exportData(this._entry);
      download(`rituals-${this._person.name}.json`, data);
    }
  }

  _startSession(ritualId, exerciseId) {
    const items = this._data.items || [];
    const item = items.find((i) => i.ritual_id === ritualId && (i.state === "pending" || i.state === "snoozed"))
      || items.find((i) => i.ritual_id === ritualId);
    openSessionDialog(this.shadowRoot, {
      api: this._api, entryId: this._entry, ritualId, item, exerciseId, t: this._t,
      onChange: () => this._refreshSoon(),
    });
  }

  async _openProgram(ritualId) {
    const t = this._t;
    const data = await this._api.session(this._entry, ritualId);
    const dialog = document.createElement("dialog");
    dialog.innerHTML = `<div class="head"><h2>${esc(data.name)} · ${t("program")}</h2>
      <button class="icon" data-close><ha-icon icon="mdi:close"></ha-icon></button></div>
      <div class="body"></div><div class="foot"></div>`;
    this.shadowRoot.appendChild(dialog);
    dialog.querySelector("[data-close]").addEventListener("click", () => dialog.close());
    dialog.addEventListener("close", () => dialog.remove());
    renderImport(dialog, {
      api: this._api, entryId: this._entry, ritualId, t,
      intro: data.program ? t("program_help") : t("no_program"),
      current: data.program,
      onChange: () => this._refreshSoon(),
    });
    dialog.showModal();
  }

  /** Open what the URL asks for, once, then clean the URL. */
  async _followLink() {
    const params = new URLSearchParams(location.search);
    if (![...params.keys()].length) return;
    const wanted = params.get("person");
    if (wanted && wanted !== this._person?.entry_id && this._persons.some((p) => p.entry_id === wanted)) {
      const select = this.shadowRoot.querySelector("[data-person]");
      if (select) select.value = wanted;
      await this._selectPerson(wanted);
    }
    const view = params.get("view");
    const ritual = params.get("ritual");
    history.replaceState(history.state, "", location.pathname);
    if (view && TABS.includes(view) && view !== this._tab) {
      this._tab = view;
      this._markTab();
      await this._load();
    }
    if (!ritual) return;
    if (this._tab !== "today" && this._tab !== "sessions") {
      this._tab = "today";
      this._markTab();
      await this._load();
    }
    const info = this._data.rituals.find((r) => r.id === ritual);
    if (!info) return;
    if (info.kind === "session") {
      this._startSession(ritual, params.get("exercise"));
      return;
    }
    const items = this._data.items.filter((i) => i.ritual_id === ritual);
    const item = items.find((i) => i.state === "pending" || i.state === "snoozed") || items[0];
    if (item) {
      openItemDialog(this.shadowRoot, {
        api: this._api, entryId: this._entry, item, t: this._t, onChange: () => this._refreshSoon(),
      });
    }
  }
}

if (!customElements.get("rituals-panel")) customElements.define("rituals-panel", RitualsPanel);
