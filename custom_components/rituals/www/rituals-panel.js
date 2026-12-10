// Rituals sidebar panel: today, week, sessions and history of one person.
// Deep links (used by the notification's "Open" button):
//   /rituals?person=<entry_id>&ritual=<ritual_id>&exercise=<id>&view=<tab>
import {
  RitualsApi, STYLES, checkVersion, download, esc, itemRow, loadStrings, onReconnect,
  mdSlot, openItemDialog, openSessionDialog, pickPerson, renderMarkdown, timeCell,
} from "./rituals-common.js";
import { openProgramEditor } from "./rituals-editor.js";

const TABS = ["today", "tomorrow", "week", "sessions", "stats", "history"];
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
  .stats h2 { font-size: 1.1em; font-weight: 500; margin: 20px 0 8px; }
  .stats .panel-card { background: var(--card-background-color); border-radius: 12px;
    border: 1px solid var(--divider-color); padding: 12px; }
  .stats svg { width: 100%; height: auto; display: block; overflow: visible; }
  .stats svg text { font-size: 10px; fill: var(--secondary-text-color); }
  .stats svg.bars { max-width: 560px; margin: 0 auto 8px; }
  .heat { width: 100%; border-collapse: separate; border-spacing: 3px; }
  .heat td { padding: 0; }
  .heat td.name { padding-right: 8px; white-space: nowrap; overflow: hidden;
    text-overflow: ellipsis; max-width: 40vw; }
  .heat td.cell { height: 22px; border-radius: 4px; min-width: 10px;
    background: var(--secondary-background-color); }
  .heat td.rate { padding-left: 8px; text-align: right; color: var(--secondary-text-color);
    font-variant-numeric: tabular-nums; white-space: nowrap; }
  .heat.days { border-spacing: 1px 3px; }
  .heat.days td.cell { min-width: 3px; border-radius: 2px; }
  .heat td.cell.empty { background: none; box-shadow: inset 0 0 0 1px var(--divider-color); }
  .heat td.cell.before, .legend .cell.before { background: repeating-linear-gradient(45deg,
    transparent 0 3px, var(--divider-color) 3px 4px); }
  .legend { font-size: .8em; margin-top: 6px; display: flex; align-items: center; gap: 6px; flex-wrap: wrap; }
  .legend .cell { display: inline-block; width: 14px; height: 14px; border-radius: 3px; }
  .legend .cell.empty { box-shadow: inset 0 0 0 1px var(--divider-color); }
  .legend .cell + * { margin-right: 8px; }
  table.loads { width: 100%; border-collapse: collapse; font-size: .9em; }
  table.loads th { text-align: left; font-weight: 500; color: var(--secondary-text-color); padding: 2px 4px; }
  table.loads td { padding: 4px; border-top: 1px solid var(--divider-color); }
  table.loads td:last-child, table.loads th:last-child { text-align: right; white-space: nowrap; }
  table.loads td.up { color: var(--primary-color); font-weight: 500; }
  .notes { font-size: .9em; }
  .notes summary { cursor: pointer; color: var(--secondary-text-color); }
  .ex-cards { display: grid; gap: 12px; grid-template-columns: repeat(auto-fill, minmax(260px, 1fr)); }
  .ex-cards .panel-card h3 { margin: 0 0 2px; font-size: 1em; }
  .banner { max-width: 900px; margin: 0 auto; padding: 0 12px; }
  .banner:empty { display: none; }
`;

class RitualsPanel extends HTMLElement {
  constructor() {
    super();
    this.attachShadow({ mode: "open" });
    this._tab = "today";
    this._weekOffset = 0;
    this._historyDays = 30;
    this._statsWeeks = 12;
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
    if (this._offReconnect) this._offReconnect();
    this._offReconnect = null;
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
      this._checkVersion();
      if (!this._offReconnect) this._offReconnect = onReconnect(this._hass, () => this._checkVersion());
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
      <div class="banner"></div>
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
      } else if (ev.target.matches("[data-weeks]")) {
        // "day": the last 30 days; otherwise a number of weeks.
        this._statsWeeks = ev.target.value === "day" ? "day" : Number(ev.target.value);
        this._load();
      }
    });
    this._markTab();
  }

  _checkVersion() {
    if (this._main) checkVersion(this._api, this.shadowRoot.querySelector(".banner"), this._t);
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
      else if (this._tab === "tomorrow") {
        this._data = await this._api.today(this._entry, 1);
        for (const item of this._data.items) item.upcoming = true;
      }
      else if (this._tab === "week") this._data = await this._api.week(this._entry, this._weekOffset);
      else if (this._tab === "sessions") this._data = await this._api.today(this._entry);
      else if (this._tab === "stats") this._data = await this._api.stats(this._entry, this._statsWeeks);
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
      tomorrow: () => this._renderTomorrow(),
      week: () => this._renderWeek(),
      sessions: () => this._renderSessions(),
      stats: () => this._renderStats(),
      history: () => this._renderHistory(),
    };
    this._main.innerHTML = renderers[this._tab]();
    renderMarkdown(this._main);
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

  _renderTomorrow() {
    const { items, date } = this._data;
    const t = this._t;
    const locale = this._hass.locale?.language || this._hass.language;
    const day = new Date(`${date}T12:00:00`).toLocaleDateString(locale, { weekday: "long", day: "numeric", month: "long" });
    return `<div class="summary"><span class="rate">${esc(day)}</span></div>
      ${items.length
        ? `<div class="items">${items.map((item) => itemRow(item, t)).join("")}</div>`
        : `<p class="muted">${t("nothing_tomorrow")}</p>`}`;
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
          `<span class="sym ${i.state}" title="${esc(i.timed ? i.due.slice(11, 16) : i.hint || "")} ${t(`state_${i.state}`)}">${SYMBOLS[i.state] || "?"}</span>`);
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
        ${this._notesBlock(r.notes)}
        ${this._loadsTable(r.loads)}
        <div class="actions">
          <button data-program="${esc(r.id)}">${r.has_program ? t("program") : t("create_program")}</button>
          ${r.has_program ? `<button class="primary" data-start="${esc(r.id)}">${t("start_session")}</button>` : ""}
        </div></div>`).join("")}</div>`;
  }

  /** Program notes: shown whole when short, folded after a few lines. */
  _notesBlock(notes) {
    if (!notes) return "";
    const lines = notes.trim().split("\n");
    if (lines.length <= 3 && notes.length <= 240) return `<div class="notes">${mdSlot(notes, "")}</div>`;
    return `<details class="notes"><summary>${esc(lines[0].replace(/[#*_>`]/g, "").trim())}…</summary>${mdSlot(notes, "")}</details>`;
  }

  /** Current loads of a program's exercises, with a link to their curves. */
  _loadsTable(loads) {
    if (!loads || !loads.length) return "";
    const t = this._t;
    const value = (l) => (l.type === "bodyweight" ? t("bodyweight") : l.load === null || l.load === undefined ? "—"
      : l.type === "weight" ? `${l.load} ${l.unit}` : l.type === "time" ? `${l.load} ${t("seconds")}` : l.load);
    return `<table class="loads"><thead><tr><th>${t("exercise")}</th><th>${t("load")}</th><th>${t("at_top_head")}</th></tr></thead>
      <tbody>${loads.map((l) => `<tr><td>${esc(l.name)}</td><td>${esc(value(l))}</td>
        <td class="${l.proposal ? "up" : ""}" title="${l.proposal ? t("progression_pending") : ""}">${l.at_top}/${l.needed}${l.proposal ? " ↑" : ""}</td></tr>`).join("")}</tbody></table>
      <a href="#" class="muted" data-goto="stats">${t("see_curves")}</a>`;
  }

  _renderStats() {
    const t = this._t;
    const { granularity, periods, overall, rituals, sessions } = this._data;
    const byDay = granularity === "day";
    const locale = this._hass.locale?.language || this._hass.language;
    const short = (iso) => new Date(`${iso}T12:00:00`).toLocaleDateString(locale, { day: "numeric", month: "short" });
    const pct = (v) => (v === null || v === undefined ? "—" : `${Math.round(v)} %`);
    const choices = [["day", t("stats_days", { days: 30 })], ...[4, 12, 26, 52].map((w) => [String(w), t("stats_weeks", { weeks: w })])];
    const current = byDay ? "day" : String(this._statsWeeks);
    const head = `<div class="summary"><span class="rate">
        <select data-weeks>${choices.map(([v, label]) => `<option value="${v}" ${v === current ? "selected" : ""}>${label}</option>`).join("")}</select>
      </span></div>`;
    // Overall: one bar per week (or day).
    const n = periods.length;
    const bw = 300 / n;
    const bars = overall.map((v, i) => {
      const h = v === null ? 0 : (v / 100) * 80;
      return `<rect x="${i * bw + bw * 0.15}" y="${90 - h}" width="${bw * 0.7}" height="${Math.max(h, v === null ? 0 : 1)}" rx="${byDay ? 1 : 2}"
        fill="var(--primary-color)"><title>${esc(short(periods[i]))} · ${pct(v)}</title></rect>`;
    }).join("");
    const step = Math.ceil(n / 6);
    // Labels counted from the latest period, so the last one is always shown.
    const labels = periods.map((w, i) => ((n - 1 - i) % step === 0)
      ? `<text x="${i * bw + bw / 2}" y="104" text-anchor="middle">${esc(short(w))}</text>` : "").join("");
    const grid = [0, 50, 100].map((v) => `<line x1="0" x2="300" y1="${90 - v * 0.8}" y2="${90 - v * 0.8}" stroke="var(--divider-color)" stroke-dasharray="${v ? "2 3" : ""}"/>
      <text x="-4" y="${93 - v * 0.8}" text-anchor="end">${v}</text>`).join("");
    // A period that ends before the ritual existed is "not created yet", not 0 %.
    const periodEnd = (iso) => {
      const d = new Date(`${iso}T12:00:00`);
      if (!byDay) d.setDate(d.getDate() + 6);
      return d.toLocaleDateString("sv");
    };
    const cell = (r, v, i) => {
      if (r.since && periodEnd(periods[i]) < r.since) {
        return `<td class="cell before" title="${esc(short(periods[i]))} · ${t("stats_not_created")}"></td>`;
      }
      if (v === null) return `<td class="cell empty" title="${esc(short(periods[i]))} · ${t("stats_no_data")}"></td>`;
      return `<td class="cell" title="${esc(short(periods[i]))} · ${pct(v)}" style="background: rgba(var(--rgb-primary-color, 3,169,244), ${0.12 + (v / 100) * 0.88})"></td>`;
    };
    const regularity = `<h2>${t("stats_regularity")}</h2>
      <div class="panel-card"><svg class="bars" viewBox="-24 0 328 110" role="img" aria-label="${t("stats_regularity")}">${grid}${bars}${labels}</svg>
      ${rituals.length ? `<table class="heat ${byDay ? "days" : ""}">${rituals.map((r) => `<tr><td class="name">${esc(r.name)}</td>
        ${r.rates.map((v, i) => cell(r, v, i)).join("")}
        <td class="rate">${pct(r.rates.filter((v) => v !== null).slice(-1)[0])}</td></tr>`).join("")}</table>
        <div class="legend muted"><span class="cell before"></span> ${t("stats_not_created")} <span class="cell empty"></span> ${t("stats_no_data")}</div>` : ""}
      </div>`;
    const loads = sessions.length ? `<h2>${t("stats_loads")}</h2>${sessions.map((s) => `
      ${sessions.length > 1 ? `<div class="day">${esc(s.name)}</div>` : ""}
      <div class="ex-cards">${s.exercises.map((ex) => this._exerciseCard(ex, short)).join("")}</div>`).join("")}` : "";
    return `<div class="stats">${head}${regularity}${loads}</div>`;
  }

  _exerciseCard(ex, short) {
    const t = this._t;
    const unit = ex.type === "weight" ? ` ${ex.unit}` : ex.type === "time" ? ` ${t("seconds")}` : "";
    const current = ex.type === "bodyweight" ? t("bodyweight") : ex.current === null || ex.current === undefined ? "—" : `${ex.current}${unit}`;
    const points = ex.points.filter((p) => p.value !== null);
    let chart = `<p class="muted">${t("stats_no_session")}</p>`;
    if (points.length) {
      const values = points.map((p) => p.value);
      let min = Math.min(...values);
      let max = Math.max(...values);
      if (ex.type === "level") { min = 0; max = Math.max(max, (ex.levels || []).length - 1, 1); }
      if (min === max) { min -= 1; max += 1; }
      const x = (i) => (points.length === 1 ? 150 : (i / (points.length - 1)) * 300);
      const y = (v) => 80 - ((v - min) / (max - min)) * 70;
      const label = (v) => (ex.type === "level" ? (ex.levels || [])[Math.round(v)] ?? "" : `${Math.round(v * 10) / 10}`);
      const path = points.map((p, i) => `${x(i)},${y(p.value)}`).join(" ");
      const dots = points.map((p, i) => `<circle cx="${x(i)}" cy="${y(p.value)}" r="3" fill="var(--primary-color)">
        <title>${esc(p.date)} · ${esc(ex.type === "bodyweight" ? `${p.total} ${t("reps")}` : `${p.load}${unit}`)} · ${esc(p.reps.join(" · "))}</title></circle>`).join("");
      const ticks = (ex.type === "level" ? [...new Set([min, max, ...values])] : [min, max]).map((v) =>
        `<text x="-4" y="${y(v) + 3}" text-anchor="end">${esc(label(v))}</text>`).join("");
      chart = `<svg viewBox="${ex.type === "level" ? -70 : -30} 0 ${ex.type === "level" ? 374 : 334} 100" role="img" aria-label="${esc(ex.name)}">
        <line x1="0" x2="300" y1="80" y2="80" stroke="var(--divider-color)"/>${ticks}
        <polyline fill="none" stroke="var(--primary-color)" stroke-width="2" points="${path}"/>${dots}
        <text x="0" y="96">${esc(short(points[0].date))}</text>
        ${points.length > 1 ? `<text x="300" y="96" text-anchor="end">${esc(short(points[points.length - 1].date))}</text>` : ""}</svg>`;
    }
    return `<div class="panel-card"><h3>${esc(ex.name)}</h3>
      <div class="muted">${t("load")}: <b>${esc(current)}</b> · ${t("stats_sessions", { count: ex.points.length })}</div>${chart}</div>`;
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
        ${timeCell(i, t)}
        <div class="main"><div class="name">${esc(i.name)}</div>
          ${i.quota ? `<div class="sub">${t(`quota_${i.quota}`, { count: i.count, target: i.target })}</div>` : ""}</div>
        <span class="chip ${i.state}">${t(`state_${i.state}`)}</span></div>`).join("")}</div>`).join("")}`;
  }

  _item(occId) {
    return (this._data.items || []).find((i) => i.id === occId);
  }

  async _click(ev) {
    const target = ev.target.closest("button, [data-open], [data-goto]");
    if (!target) return;
    const d = target.dataset;
    if (d.goto) {
      ev.preventDefault();
      this._show(d.goto);
      return;
    }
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

  _openProgram(ritualId) {
    openProgramEditor(this.shadowRoot, {
      api: this._api, entryId: this._entry, ritualId, t: this._t,
      onChange: () => this._refreshSoon(),
    });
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
