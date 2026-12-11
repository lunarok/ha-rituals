// Shared code of the Rituals panel and card: API, texts, list and dialogs.
// Plain ES module, no build step. Dialogs use the native <dialog> element:
// it opens in the browser's top layer, so no position:fixed overlay to break
// inside the companion app.

export const esc = (value) =>
  String(value ?? "").replace(/[&<>"']/g, (c) => ({
    "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;",
  })[c]);

/** Markdown slot: the text waits in an attribute, never parsed as HTML. */
export const mdSlot = (text, cls = "block") =>
  text ? `<div class="${cls} md" data-md="${esc(text)}"></div>` : "";

let markdownLoading = null;

/** True once <ha-markdown> exists (it is loaded lazily by the frontend). */
function markdownReady() {
  if (customElements.get("ha-markdown")) return Promise.resolve(true);
  if (!markdownLoading) {
    markdownLoading = new Promise((resolve) => {
      customElements.whenDefined("ha-markdown").then(() => resolve(true));
      // Dashboards load it with the Markdown card: ask for one.
      Promise.resolve(window.loadCardHelpers && window.loadCardHelpers())
        .then((helpers) => helpers && helpers.createCardElement({ type: "markdown", content: "" }))
        .catch(() => {});
      setTimeout(() => resolve(false), 3000);
    }).then((ok) => {
      if (!ok) markdownLoading = null; // try again next time
      return ok;
    });
  }
  return markdownLoading;
}

/** Fill the Markdown slots of ``root``: plain text first, then <ha-markdown>. */
export function renderMarkdown(root) {
  root.querySelectorAll("[data-md]").forEach((slot) => {
    const text = slot.dataset.md;
    slot.removeAttribute("data-md");
    slot.classList.add("pre");
    slot.textContent = text;
    markdownReady().then((ok) => {
      if (!ok || !slot.isConnected) return;
      const element = document.createElement("ha-markdown");
      element.breaks = true;
      element.content = text;
      slot.classList.remove("pre");
      slot.replaceChildren(element);
    });
  });
}

/** Version of the files this page runs (``/rituals_static/<version>/``). */
export const LOADED_VERSION = (import.meta.url.match(/\/rituals_static\/([0-9a-f]{12})\//) || [])[1] || null;

/** Show a "reload" banner in ``host`` when the server serves newer files. */
export async function checkVersion(api, host, t) {
  if (!LOADED_VERSION || !host || host.querySelector(".update")) return;
  let served;
  try {
    served = (await api.persons()).version;
  } catch (_err) {
    return;
  }
  if (!served || served === LOADED_VERSION) return;
  const banner = document.createElement("div");
  banner.className = "update";
  banner.innerHTML = `<span>${t("update_available")}</span><button class="primary" data-reload>${t("reload")}</button>`;
  banner.querySelector("[data-reload]").addEventListener("click", () => location.reload());
  host.prepend(banner);
}

/** Call ``check`` each time the websocket connection comes back. */
export function onReconnect(hass, check) {
  const connection = hass && hass.connection;
  if (!connection || !connection.addEventListener) return () => {};
  connection.addEventListener("ready", check);
  return () => connection.removeEventListener("ready", check);
}

const stringsCache = new Map();

export async function loadStrings(hass) {
  const language = (hass.locale && hass.locale.language) || hass.language || "en";
  if (!stringsCache.has(language)) {
    stringsCache.set(language, hass.callWS({ type: "rituals/strings", language }));
  }
  const strings = await stringsCache.get(language);
  return (key, vars = {}) =>
    (strings[key] ?? key).replace(/\{(\w+)\}/g, (_, name) => esc(vars[name] ?? ""));
}

export class RitualsApi {
  constructor(hass) { this.hass = hass; }
  ws(type, data = {}) { return this.hass.callWS({ type: `rituals/${type}`, ...data }); }
  persons() { return this.ws("persons"); }
  today(entry_id, offset = 0) { return this.ws("today", { entry_id, offset }); }
  week(entry_id, offset) { return this.ws("week", { entry_id, offset }); }
  history(entry_id, days) { return this.ws("history", { entry_id, days }); }
  action(entry_id, occurrence_id, action) {
    return this.ws("action", { entry_id, occurrence_id, action });
  }
  session(entry_id, ritual_id) { return this.ws("session", { entry_id, ritual_id }); }
  logSession(entry_id, ritual_id, exercises, occurrence_id) {
    const data = { entry_id, ritual_id, exercises };
    if (occurrence_id) data.occurrence_id = occurrence_id;
    return this.ws("log_session", data);
  }
  decide(entry_id, ritual_id, exercise, accept) {
    return this.ws("decide", { entry_id, ritual_id, exercise, accept });
  }
  importProgram(entry_id, ritual_id, program) {
    return this.ws("import_program", { entry_id, ritual_id, program });
  }
  validateProgram(entry_id, ritual_id, program) {
    return this.ws("validate_program", { entry_id, ritual_id, program });
  }
  restock(entry_id, ritual_id, quantity, mode) {
    return this.ws("restock", { entry_id, ritual_id, quantity, mode });
  }
  setLoad(entry_id, ritual_id, exercise, load) {
    return this.ws("set_load", { entry_id, ritual_id, exercise, load });
  }
  stats(entry_id, weeks) {
    return weeks === "day"
      ? this.ws("stats", { entry_id, granularity: "day", days: 30 })
      : this.ws("stats", { entry_id, weeks });
  }
  exportData(entry_id) { return this.ws("export", { entry_id }); }
  subscribe(entry_id, callback) {
    return this.hass.connection.subscribeMessage(callback, {
      type: "rituals/subscribe", entry_id,
    });
  }
}

/** Pick the person to show: asked one, the user's own, else the first. */
export function pickPerson(persons, wanted) {
  return (
    persons.find((p) => p.entry_id === wanted) ||
    persons.find((p) => p.self) ||
    persons[0] ||
    null
  );
}

export const STYLES = `
  :host { display: block; }
  .muted { color: var(--secondary-text-color); }
  .error { color: var(--error-color); }
  .items { display: flex; flex-direction: column; gap: 4px; }
  .item { display: flex; align-items: center; gap: 12px; padding: 10px 12px;
    border-radius: 12px; background: var(--card-background-color);
    border: 1px solid var(--divider-color); }
  .item.closed { opacity: .6; }
  .item.marker { background: transparent; border-style: dashed; opacity: .75; }
  .item.tight { border-color: var(--warning-color, #ffa600); }
  .tight-note { color: var(--warning-color, #ffa600); }
  .time.hint { font-style: italic; opacity: .7; }
  .item .time { font-variant-numeric: tabular-nums; min-width: 3.2em;
    color: var(--secondary-text-color); }
  .item .main { flex: 1; min-width: 0; cursor: pointer; }
  .item .name { font-weight: 500; overflow: hidden; text-overflow: ellipsis; }
  .item .sub { font-size: .875em; color: var(--secondary-text-color); }
  .chip { font-size: .75em; padding: 2px 8px; border-radius: 10px;
    background: var(--secondary-background-color); white-space: nowrap; }
  .chip.done, .chip.partial { background: var(--success-color, #43a047); color: #fff; }
  .chip.missed { background: var(--error-color, #db4437); color: #fff; }
  .chip.skipped { background: var(--warning-color, #ffa600); color: #fff; }
  button { font: inherit; cursor: pointer; border: none; border-radius: 18px;
    padding: 8px 14px; background: var(--secondary-background-color);
    color: var(--primary-text-color); }
  button.primary { background: var(--primary-color); color: var(--text-primary-color, #fff); }
  button.icon { padding: 6px; width: 36px; height: 36px; border-radius: 50%;
    display: inline-flex; align-items: center; justify-content: center; }
  button:disabled { opacity: .4; cursor: default; }
  .actions { display: flex; gap: 6px; flex-wrap: wrap; }
  dialog { border: none; border-radius: 24px; padding: 0; width: min(560px, 100vw - 24px);
    max-height: calc(100vh - 48px); background: var(--card-background-color);
    color: var(--primary-text-color); box-shadow: 0 8px 32px rgba(0,0,0,.3); }
  dialog::backdrop { background: rgba(0,0,0,.4); }
  dialog .head { display: flex; align-items: center; gap: 8px; padding: 16px 16px 0 20px; }
  dialog .head h2 { flex: 1; margin: 0; font-size: 1.25em; font-weight: 500; }
  dialog .body { padding: 12px 20px 20px; overflow: auto; max-height: calc(100vh - 140px); }
  dialog .foot { display: flex; gap: 8px; justify-content: flex-end; flex-wrap: wrap;
    padding: 0 20px 20px; }
  .block { margin: 12px 0; }
  .block h3 { font-size: 1em; margin: 0 0 4px; }
  .pre { white-space: pre-wrap; }
  .sets { display: flex; flex-direction: column; gap: 8px; margin: 12px 0; }
  .set { display: flex; align-items: center; gap: 12px; }
  .set .label { flex: 1; }
  .set .side { font-size: .8em; color: var(--secondary-text-color); }
  .set .value { font-size: 1.6em; min-width: 2.2em; text-align: center;
    font-variant-numeric: tabular-nums; }
  .set button { width: 48px; height: 48px; border-radius: 50%; font-size: 1.4em; padding: 0; }
  .timer { font-size: 2em; font-variant-numeric: tabular-nums; text-align: center; margin: 8px 0; }
  .counter { display: flex; align-items: center; justify-content: center; gap: 16px; margin: 12px 0; }
  .counter .value { font-size: 2.2em; min-width: 2.2em; text-align: center; font-variant-numeric: tabular-nums; }
  .counter button { width: 56px; height: 56px; border-radius: 50%; font-size: 1.5em; padding: 0; }
  .sides { display: flex; gap: 8px; justify-content: space-around; flex-wrap: wrap; }
  .sides .side { display: block; text-align: center; font-size: .85em; color: var(--secondary-text-color); }
  .sides .counter { gap: 8px; margin: 4px 0; }
  .sides .counter button { width: 48px; height: 48px; }
  .dots { display: flex; gap: 14px; flex-wrap: wrap; margin: 6px 0; font-size: .85em; }
  .dots span { display: inline-flex; align-items: center; gap: 3px; }
  .dots b { margin-right: 3px; font-weight: 500; }
  .dots i { width: 9px; height: 9px; border-radius: 50%; border: 1.5px solid var(--primary-color); box-sizing: border-box; }
  .dots i.done { background: var(--primary-color); }
  .dots i.now { background: var(--primary-color); box-shadow: 0 0 0 3px rgba(var(--rgb-primary-color, 3,169,244), .3); }
  .dots i.skip { border-color: var(--disabled-text-color, #999); border-style: dashed; }
  .chain { text-align: center; padding: 6px; border-radius: 8px; margin-bottom: 6px; font-size: .9em;
    background: rgba(var(--rgb-primary-color, 3,169,244), .12); }
  .timer.big { font-size: 3.4em; margin: 16px 0; }
  .target { text-align: center; margin-top: 12px; }
  .row-actions { display: flex; align-items: center; justify-content: space-between; gap: 8px; flex-wrap: wrap; margin-top: 12px; font-size: .9em; }
  label.radio { display: flex; align-items: center; gap: 6px; padding: 4px 0; }
  table.recap { border-collapse: collapse; }
  table.recap th { text-align: left; font-weight: 500; padding: 4px 8px 4px 0; white-space: nowrap; }
  table.recap td { padding: 2px; }
  table.recap input { width: 3.6em; font: inherit; padding: 6px; border-radius: 6px; border: 1px solid var(--divider-color);
    background: var(--secondary-background-color); color: var(--primary-text-color); }
  .block-note { padding: 4px 12px; margin: 8px 0; border-left: 3px solid var(--primary-color);
    background: var(--secondary-background-color); border-radius: 0 8px 8px 0; font-size: .9em; }
  .block-note .block { margin: 4px 0; }
  .proposal { padding: 12px; border-radius: 12px;
    background: rgba(var(--rgb-primary-color, 3,169,244), .12); }
  textarea { width: 100%; box-sizing: border-box; min-height: 140px; font-family: monospace;
    background: var(--secondary-background-color); color: var(--primary-text-color);
    border: 1px solid var(--divider-color); border-radius: 8px; padding: 8px; }
  svg.spark { width: 100%; height: 48px; }
  .md ha-markdown { display: block; }
  .stock input { font: inherit; padding: 8px; border-radius: 8px; box-sizing: border-box;
    border: 1px solid var(--divider-color); background: var(--secondary-background-color);
    color: var(--primary-text-color); }
  .update { display: flex; align-items: center; gap: 12px; padding: 8px 12px; margin: 8px 0;
    border-radius: 12px; background: rgba(var(--rgb-primary-color, 3,169,244), .12); }
  .update span { flex: 1; }
`;

const fmtTime = (iso) => iso.slice(11, 16);

/** Time column: the time, the quota's indicative time (dimmed), or "·". */
export function timeCell(item, t) {
  if (item.timed) return `<span class="time">${fmtTime(item.due)}</span>`;
  if (item.hint) {
    return `<span class="time hint" title="${t("around", { time: item.hint })}">~${esc(item.hint)}</span>`;
  }
  return `<span class="time">·</span>`;
}

/** One row of a day list. */
export function itemRow(item, t, { compact = false } = {}) {
  const closed = !(item.state === "pending" || item.state === "snoozed") || item.done_today;
  const sub = [];
  if (item.quota) sub.push(t(`quota_${item.quota}`, { count: item.count, target: item.target }));
  if (item.dose) sub.push(esc(item.dose));
  if (item.marker) sub.push(t("landmark"));
  else if (!item.tracked) sub.push(t("reminder_only"));
  if (item.tight) sub.push(`<span class="tight-note">${t("tight", { left: item.left, days: item.days_left })}</span>`);
  if (item.stock?.low) sub.push(`<span class="tight-note">${stockText(item.stock, t)}</span>`);
  const state = item.done_today ? "done" : item.state;
  // A session with a program: "Done" opens the guided mode to log the sets.
  const guided = item.kind === "session" && item.has_program;
  // Tomorrow's items are shown, not acted on.
  const buttons = !item.tracked || item.upcoming
    ? ""
    : closed
      ? `<button class="icon" data-act="reopen" title="${t("undo")}"><ha-icon icon="mdi:undo"></ha-icon></button>`
      : `<button class="icon" data-act="snooze" title="${t("snooze", { minutes: item.snooze_minutes })}"><ha-icon icon="mdi:alarm-snooze"></ha-icon></button>
         <button class="icon" data-act="skip" title="${t("skip")}"><ha-icon icon="mdi:debug-step-over"></ha-icon></button>
         ${guided
           ? `<button class="icon primary" data-open="${esc(item.id)}" title="${t("start_session")}"><ha-icon icon="mdi:check"></ha-icon></button>`
           : `<button class="icon primary" data-act="done" title="${t("done")}"><ha-icon icon="mdi:check"></ha-icon></button>`}`;
  const cls = item.marker ? "marker" : closed ? "closed" : item.tight ? "tight" : "";
  return `<div class="item ${cls}" data-occ="${esc(item.id)}">
    ${timeCell(item, t)}
    <div class="main" data-open="${esc(item.id)}">
      <div class="name">${esc(item.name)}</div>
      ${compact || !sub.length ? "" : `<div class="sub">${sub.join(" · ")}</div>`}
    </div>
    ${state !== "pending" && item.tracked ? `<span class="chip ${state}">${t(`state_${state}`)}</span>` : ""}
    <div class="actions">${buttons}</div>
  </div>`;
}

/** "24 capsules · 12 days left", or "unknown". */
export function stockText(stock, t) {
  if (stock.quantity === null || stock.quantity === undefined) return t("stock_unknown");
  const quantity = `${Number(stock.quantity)}${stock.unit ? ` ${stock.unit}` : ""}`;
  return stock.days_left === null || stock.days_left === undefined
    ? t("stock_quantity", { quantity })
    : t("stock_left", { quantity, days: Math.floor(stock.days_left) });
}

function stockBlock(stock, t) {
  return `<div class="block stock"><h3>${t("stock")}</h3>
    <div data-stock-text class="${stock.low ? "tight-note" : ""}">${stockText(stock, t)}</div>
    <div class="actions" style="margin-top:8px;align-items:center">
      <input type="number" min="0" step="any" inputmode="decimal" data-stock-qty
        aria-label="${t("stock_quantity_label")}" placeholder="${t("stock_quantity_label")}" style="width:7em">
      <button data-restock="add">${t("restock_add")}</button>
      <button data-restock="set">${t("restock_set")}</button>
    </div></div>`;
}

export function makeDialog(root, title) {
  const dialog = document.createElement("dialog");
  dialog.innerHTML = `<div class="head"><h2>${esc(title)}</h2>
    <button class="icon" data-close><ha-icon icon="mdi:close"></ha-icon></button></div>
    <div class="body"></div><div class="foot"></div>`;
  root.appendChild(dialog);
  dialog.querySelector("[data-close]").addEventListener("click", () => dialog.close());
  dialog.addEventListener("close", () => {
    dialog.dispatchEvent(new CustomEvent("rituals-closed", { bubbles: true, composed: true }));
    dialog.remove();
  });
  dialog.showModal();
  return dialog;
}

/** Details of an intake or activity, with its buttons and timer. */
export function openItemDialog(root, { api, entryId, item, t, onChange }) {
  if (item.kind === "session") {
    return openSessionDialog(root, { api, entryId, ritualId: item.ritual_id, item, t, onChange, preview: !!item.upcoming });
  }
  const dialog = makeDialog(root, item.name);
  const body = dialog.querySelector(".body");
  const parts = [`<div class="muted">${t(`kind_${item.kind}`)}${item.timed ? ` · ${fmtTime(item.due)}` : item.hint ? ` · ${t("around", { time: item.hint })}` : ""}</div>`];
  if (item.quota) parts.push(`<div class="block">${t(`quota_${item.quota}`, { count: item.count, target: item.target })}</div>`);
  if (item.dose) parts.push(`<div class="block"><h3>${esc(item.dose)}</h3></div>`);
  if (item.instructions) parts.push(mdSlot(item.instructions));
  if (item.link) parts.push(`<div class="block"><a href="${esc(item.link)}" target="_blank" rel="noopener">${t("open_link")}</a></div>`);
  if (item.stock) parts.push(stockBlock(item.stock, t));
  if (item.duration) parts.push(`<div class="timer" data-timer>${String(item.duration).padStart(2, "0")}:00</div>
    <div class="actions" style="justify-content:center"><button data-timer-btn>${t("timer_start", { minutes: item.duration })}</button></div>`);
  body.innerHTML = parts.join("");
  renderMarkdown(body);
  if (item.duration) countdown(dialog, item.duration * 60, t);
  body.addEventListener("click", async (ev) => {
    const button = ev.target.closest("[data-restock]");
    if (!button) return;
    const input = body.querySelector("[data-stock-qty]");
    const quantity = Number(input.value);
    if (input.value === "" || !(quantity >= 0)) { input.focus(); return; }
    button.disabled = true;
    try {
      const { stock } = await api.restock(entryId, item.ritual_id, quantity, button.dataset.restock);
      const shown = body.querySelector("[data-stock-text]");
      shown.innerHTML = stockText(stock, t);
      shown.className = stock.low ? "tight-note" : "";
      input.value = "";
      onChange && onChange();
    } catch (err) {
      body.querySelector("[data-stock-text]").innerHTML = `<span class="error">${t("error", { message: esc(err.message || err.code) })}</span>`;
    } finally {
      button.disabled = false;
    }
  });
  const foot = dialog.querySelector(".foot");
  const open = item.state === "pending" || item.state === "snoozed";
  if (item.tracked && open && !item.done_today && !item.upcoming) {
    foot.innerHTML = `<button data-act="snooze">${t("snooze", { minutes: item.snooze_minutes })}</button>
      <button data-act="skip">${t("skip")}</button>
      <button class="primary" data-act="done">${t("done")}</button>`;
  } else {
    foot.innerHTML = `<button data-close-foot>${t("close")}</button>`;
  }
  foot.addEventListener("click", async (ev) => {
    const button = ev.target.closest("button");
    if (!button) return;
    if (button.dataset.act) {
      button.disabled = true;
      await api.action(entryId, item.id, button.dataset.act);
      onChange && onChange();
    }
    dialog.close();
  });
  return dialog;
}

function countdown(dialog, total, t, display = "[data-timer]", control = "[data-timer-btn]") {
  const shown = dialog.querySelector(display);
  const button = dialog.querySelector(control);
  let left = total;
  let handle = null;
  const draw = () => {
    shown.textContent = `${String(Math.floor(left / 60)).padStart(2, "0")}:${String(left % 60).padStart(2, "0")}`;
  };
  draw();
  button.addEventListener("click", () => {
    if (handle) {
      clearInterval(handle);
      handle = null;
      button.textContent = t("timer_resume");
      return;
    }
    if (left <= 0) left = total;
    button.textContent = t("timer_pause");
    handle = setInterval(() => {
      left -= 1;
      draw();
      if (left <= 0) {
        clearInterval(handle);
        handle = null;
        shown.textContent = t("timer_done");
        button.textContent = t("timer_resume");
        if (navigator.vibrate) navigator.vibrate([200, 100, 200]);
      }
    }, 1000);
  });
  dialog.addEventListener("close", () => handle && clearInterval(handle));
}

/** The exercise as done at its current level: a level variant's reps, instructions and media win. */
export function atLevel(exercise, level) {
  const load = exercise.load || {};
  if (load.type !== "level") return exercise;
  const name = level ?? load.start;
  const variant = (load.levels || []).find((l) => l && typeof l === "object" && l.name === name);
  if (!variant) return exercise;
  const out = { ...exercise };
  for (const key of ["reps", "instructions", "media"]) if (variant[key] != null) out[key] = variant[key];
  return out;
}

function loadLabel(exercise, state, t) {
  const load = exercise.load || {};
  if (load.type === "bodyweight") return t("bodyweight");
  if (state.load === null || state.load === undefined) return "—";
  if (load.type === "weight") return `${state.load} ${load.unit}`;
  if (load.type === "time") return `${state.load} ${t("seconds")}`;
  return esc(state.load);
}

function sparkline(history) {
  const values = history.map((h) => (typeof h.load === "number" ? h.load : h.reps.reduce((a, b) => a + b, 0)));
  if (values.length < 2) return "";
  const min = Math.min(...values);
  const max = Math.max(...values);
  const span = max - min || 1;
  const points = values.map((v, i) => `${(i / (values.length - 1)) * 100},${44 - ((v - min) / span) * 40}`);
  return `<svg class="spark" viewBox="0 0 100 48" preserveAspectRatio="none">
    <polyline fill="none" stroke="var(--primary-color)" stroke-width="2" vector-effect="non-scaling-stroke"
      points="${points.join(" ")}"/></svg>`;
}

function download(name, data) {
  const blob = new Blob([JSON.stringify(data, null, 2)], { type: "application/json" });
  const link = document.createElement("a");
  link.href = URL.createObjectURL(blob);
  link.download = name;
  link.click();
  setTimeout(() => URL.revokeObjectURL(link.href), 1000);
}
export { download };

const MODE_KEY = "rituals.session_mode";
const RESUME_MS = 3600 * 1000;
const MULTI = ["superset", "circuit"];

/** localStorage / sessionStorage that never throws (private mode, quotas). */
const storage = {
  get(area, key) { try { return JSON.parse(window[area].getItem(key)); } catch (err) { return null; } },
  set(area, key, value) { try { window[area].setItem(key, JSON.stringify(value)); } catch (err) { /* ignore */ } },
  del(area, key) { try { window[area].removeItem(key); } catch (err) { /* ignore */ } },
};

/** Short vibration and beep at the end of a rest, when the browser allows it. */
function restEndSignal() {
  try { if (navigator.vibrate) navigator.vibrate([200, 100, 200]); } catch (err) { /* ignore */ }
  try {
    const Ctx = window.AudioContext || window.webkitAudioContext;
    if (!Ctx) return;
    const ctx = new Ctx();
    const osc = ctx.createOscillator();
    const gain = ctx.createGain();
    osc.frequency.value = 880;
    gain.gain.value = 0.08;
    osc.connect(gain).connect(ctx.destination);
    osc.start();
    osc.stop(ctx.currentTime + 0.25);
    osc.onended = () => ctx.close();
  } catch (err) { /* ignore */ }
}

/** Keeps the screen on while the dialog is open (Screen Wake Lock), if available. */
function keepAwake(dialog) {
  let lock = null;
  let active = true;
  const request = async () => {
    try { if (active && navigator.wakeLock && document.visibilityState === "visible") lock = await navigator.wakeLock.request("screen"); } catch (err) { lock = null; }
  };
  const onVisible = () => { if (document.visibilityState === "visible" && (!lock || lock.released)) request(); };
  document.addEventListener("visibilitychange", onVisible);
  dialog.addEventListener("close", () => {
    active = false;
    document.removeEventListener("visibilitychange", onVisible);
    try { lock && lock.release(); } catch (err) { /* ignore */ }
  });
  request();
}

const clock = (seconds) => `${String(Math.floor(seconds / 60)).padStart(2, "0")}:${String(seconds % 60).padStart(2, "0")}`;

/**
 * Guided session following the plan computed by Home Assistant: one screen
 * per set; supersets and circuits round by round (or exercise by exercise),
 * rest screens, a recap to correct the values, then log_session.
 */
export async function openSessionDialog(root, { api, entryId, ritualId, item, exerciseId, t, onChange, preview = false }) {
  const dialog = makeDialog(root, item ? item.name : "…");
  const body = dialog.querySelector(".body");
  const foot = dialog.querySelector(".foot");
  body.innerHTML = `<p class="muted">${t("loading")}</p>`;
  let data;
  try {
    data = await api.session(entryId, ritualId);
  } catch (err) {
    body.innerHTML = `<p class="error">${t("error", { message: err.message || err.code })}</p>`;
    return dialog;
  }
  dialog.querySelector("h2").textContent = data.name;
  if (!data.program) {
    body.innerHTML = `${mdSlot(data.instructions)}<p>${t("no_program_short")}</p>`;
    renderMarkdown(body);
    foot.innerHTML = `<button class="primary" data-create>${t("create_program")}</button>`;
    foot.querySelector("[data-create]").addEventListener("click", async () => {
      dialog.close();
      const { openProgramEditor } = await import("./rituals-editor.js");
      openProgramEditor(root, { api, entryId, ritualId, t, onChange });
    });
    return dialog;
  }
  const blocks = data.program.blocks;
  const exercises = blocks.flatMap((b) => b.exercises);
  const byId = Object.fromEntries(exercises.map((e) => [e.id, e]));
  const blockOf = {};
  for (const block of blocks) for (const e of block.exercises) blockOf[e.id] = block;
  const hasRounds = blocks.some((b) => MULTI.includes(b.type) && b.exercises.length > 1);
  const notes = data.program.notes;
  const instructions = data.instructions && data.instructions.trim() !== (notes || "").trim() ? data.instructions : "";
  const saveKey = `rituals.session.${entryId}.${ritualId}`;
  const fresh = () => ({
    mode: storage.get("localStorage", MODE_KEY) === "exercise" ? "exercise" : "rounds",
    pos: 0, values: {}, done: {}, skipped: {}, skippedEx: {}, started: false, since: Date.now(),
  });
  let st = fresh();
  const saved = storage.get("sessionStorage", saveKey);
  let pending = saved && saved.started && Date.now() - saved.ts < RESUME_MS ? saved : null;
  let screen = exerciseId || preview ? (preview ? "intro" : "step") : "intro";
  let chainNote = "";
  let finished = false;

  const key = (step) => `${step.exercise}|${step.set}`;
  const steps = () => ((st.mode === "exercise" ? data.plan_by_exercise : data.plan) || [])
    .filter((s) => !st.skippedEx[s.exercise] || st.done[key(s)]);
  const persist = () => { if (st.started && !finished) storage.set("sessionStorage", saveKey, { ...st, ts: Date.now() }); };
  const anyDone = () => Object.keys(st.done).length > 0;
  if (exerciseId) {
    st.started = true;
    st.pos = Math.max(0, steps().findIndex((s) => s.exercise === exerciseId));
  }
  const stateOf = (id) => data.exercises[id] || {};
  const exAt = (id) => atLevel(byId[id], stateOf(id).load);
  // Last session's values, if done at the same level (a new level restarts at its min).
  const lastOf = (id) => {
    const state = stateOf(id);
    return (state.history || []).slice(-1).filter((h) => byId[id].load?.type !== "level" || h.load === state.load)[0];
  };
  /** Pre-fill: same set last session, else previous set today, else the bottom of the range. */
  const valueOf = (step) => {
    const mine = (st.values[step.exercise] = st.values[step.exercise] || {});
    if (mine[step.set] !== undefined) return mine[step.set];
    const ex = exAt(step.exercise);
    const last = lastOf(step.exercise);
    const i = step.set - 1;
    let value;
    if (last && last.reps[i] !== undefined) {
      value = ex.per_side ? (last.sides && last.sides[i] ? [...last.sides[i]] : [last.reps[i], last.reps[i]]) : last.reps[i];
    } else if (mine[step.set - 1] !== undefined) {
      value = Array.isArray(mine[step.set - 1]) ? [...mine[step.set - 1]] : mine[step.set - 1];
    } else {
      const base = ex.load?.type === "time" && typeof stateOf(step.exercise).load === "number" ? stateOf(step.exercise).load : ex.reps.min;
      value = ex.per_side ? [base, base] : base;
    }
    mine[step.set] = value;
    return value;
  };

  // Close: ask before losing the sets entered.
  const oldClose = dialog.querySelector("[data-close]");
  const closeButton = oldClose.cloneNode(true);
  oldClose.replaceWith(closeButton);
  const askClose = () => {
    if (!st.started || finished || !anyDone()) { storage.del("sessionStorage", saveKey); dialog.close(); return; }
    screen = "confirm";
    render();
  };
  closeButton.addEventListener("click", askClose);
  dialog.addEventListener("cancel", (ev) => { ev.preventDefault(); askClose(); });
  if (notes || instructions) {
    const info = document.createElement("button");
    info.className = "icon";
    info.dataset.notes = "";
    info.title = t("program_notes");
    info.innerHTML = `<ha-icon icon="mdi:information-outline"></ha-icon>`;
    closeButton.before(info);
    info.addEventListener("click", () => { screen = "intro"; render(); });
  }

  let timer = null;
  const stopTimer = () => { if (timer) clearInterval(timer); timer = null; };
  dialog.addEventListener("close", stopTimer);

  const stepper = (value, side) => `<div class="counter"><button data-step="-1" ${side !== undefined ? `data-side="${side}"` : ""}>−</button>
      <span class="value">${value}</span>
      <button data-step="1" ${side !== undefined ? `data-side="${side}"` : ""}>+</button></div>`;
  const where = (step) => (st.mode === "rounds" && MULTI.includes(blockOf[step.exercise].type) && blockOf[step.exercise].exercises.length > 1
    ? t("round_of", { round: step.round, rounds: step.rounds })
    : t("set_of", { set: step.set, sets: step.sets }));
  const progress = (step) => {
    const block = blockOf[step.exercise];
    return `<div class="dots">${block.exercises.filter((e) => !st.skippedEx[e.id] || Object.keys(st.done).some((k) => k.startsWith(`${e.id}|`))).map((e) => {
      const index = block.exercises.indexOf(e);
      const dots = Array.from({ length: e.sets }, (_, i) => {
        const k = `${e.id}|${i + 1}`;
        const cls = k === key(step) ? "now" : st.done[k] ? "done" : st.skipped[k] ? "skip" : "";
        return `<i class="${cls}"></i>`;
      }).join("");
      return `<span><b>${esc(block.id)}${index + 1}</b> ${dots}</span>`;
    }).join("")}</div>`;
  };
  const nextLabel = (step) => {
    const ex = byId[step.exercise];
    return MULTI.includes(blockOf[step.exercise].type) && st.mode === "rounds" && blockOf[step.exercise].exercises.length > 1
      ? t("next_up", { label: step.label, name: ex.name, round: step.round })
      : t("next_up_set", { label: step.label, name: ex.name, set: step.set });
  };

  const renderIntro = () => {
    const resumable = pending && !st.started;
    body.innerHTML = `<h3 style="margin:4px 0">${esc(data.program.name)}</h3>
      <div class="muted">${t("session_summary", { blocks: blocks.length, exercises: exercises.length, minutes: data.minutes ?? "?" })}</div>
      ${mdSlot(notes)}${mdSlot(instructions)}
      ${hasRounds && !preview ? `<div class="block"><div class="muted">${t("mode_label")}</div>
        <label class="radio"><input type="radio" name="mode" value="rounds" ${st.mode === "rounds" ? "checked" : ""} ${st.started ? "disabled" : ""}> ${t("mode_rounds")}</label>
        <label class="radio"><input type="radio" name="mode" value="exercise" ${st.mode === "exercise" ? "checked" : ""} ${st.started ? "disabled" : ""}> ${t("mode_exercise")}</label></div>` : ""}
      ${resumable ? `<p class="proposal">${t("resume_found", { time: new Date(pending.since).toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" }) })}</p>` : ""}`;
    renderMarkdown(body);
    foot.innerHTML = preview ? `<button data-close-foot>${t("close")}</button>`
      : resumable ? `<button data-restart>${t("restart")}</button><button class="primary" data-resume>${t("resume")}</button>`
        : `<button class="primary" data-begin>${t(st.started ? "resume" : "begin")}</button>`;
  };

  const renderStep = () => {
    const list = steps();
    if (!list.length) { screen = "recap"; renderRecap(); return; }
    st.pos = Math.min(st.pos, list.length - 1);
    const step = list[st.pos];
    const ex = exAt(step.exercise);
    const state = stateOf(step.exercise);
    const value = valueOf(step);
    const unit = ex.load?.type === "time" ? t("seconds") : t("reps");
    const block = blockOf[step.exercise];
    const firstOfExercise = list.findIndex((s) => s.exercise === step.exercise) === st.pos;
    const note = step.first_in_block && block.note && !list.slice(0, st.pos).some((s) => s.block === step.block)
      ? `<div class="block-note">${mdSlot(block.note)}</div>` : "";
    const guide = ex.instructions
      ? (step.round > 1 || step.set > 1 ? `<details class="block"><summary>${t("instructions")}</summary>${mdSlot(ex.instructions)}</details>` : mdSlot(ex.instructions))
      : "";
    const proposal = firstOfExercise && state.proposal ? `<div class="proposal block">${t("progression", { from: state.proposal.from, to: state.proposal.to, reps: state.proposal.reps })}
        <div class="actions" style="margin-top:8px"><button data-decide="0">${t("refuse")}</button>
        <button class="primary" data-decide="1">${t("accept")}</button></div></div>` : "";
    const last = lastOf(step.exercise);
    body.innerHTML = `${chainNote ? `<div class="chain">${esc(chainNote)}</div>` : ""}
      <div class="muted">${t("block", { id: block.id })} · ${where(step)}</div>
      ${progress(step)}${note}
      <h3 style="margin:4px 0">${esc(step.label)} · ${esc(ex.name)}</h3>
      <div>${t("load")}: <b>${loadLabel(ex, state, t)}</b>
        ${state.since ? `<span class="muted">${t("since", { date: state.since })}</span>` : ""}</div>
      ${last ? `<div class="muted">${t("last_session", { date: last.date, reps: last.reps.join(" · ") })}</div>` : ""}
      ${proposal}${guide}
      ${ex.media ? `<div class="block"><a href="${esc(ex.media)}" target="_blank" rel="noopener">${t("media")}</a></div>` : ""}
      <div class="muted target">${t("set", { index: step.set })} · ${ex.reps.min === ex.reps.max ? ex.reps.min : `${ex.reps.min}–${ex.reps.max}`} ${unit}${ex.per_side ? ` ${t("per_side")}` : ""}</div>
      ${ex.per_side
        ? `<div class="sides"><div><span class="side">${t("left")}</span>${stepper(value[0], 0)}</div><div><span class="side">${t("right")}</span>${stepper(value[1], 1)}</div></div>`
        : stepper(value)}
      ${step.timed ? `<div class="timer" data-effort>${clock(Number(ex.per_side ? value[0] : value))}</div>
        <div class="actions" style="justify-content:center"><button data-effort-btn>${t("effort_start")}</button></div>` : ""}
      <div class="row-actions"><button data-skip-set>${t("skip_set")}</button>
        <label><input type="checkbox" data-skip-ex> ${t("skip_exercise")}</label></div>`;
    chainNote = "";
    renderMarkdown(body);
    foot.innerHTML = `<button data-prev ${st.pos === 0 ? "disabled" : ""}>${t("previous")}</button>
      <button class="primary" data-set-done>${t("set_done")}</button>`;
  };

  const renderRest = (seconds, next) => {
    stopTimer();
    let left = seconds;
    body.innerHTML = `<div class="muted" style="text-align:center">${t("rest_title")}</div>
      <div class="timer big" data-rest>${clock(left)}</div>
      <p style="text-align:center">${esc(next ? nextLabel(next) : "")}</p>
      <div class="actions" style="justify-content:center"><button data-plus>${t("plus15")}</button></div>`;
    foot.innerHTML = `<button data-prev>${t("previous")}</button><button class="primary" data-skip-rest>${t("skip_rest")}</button>`;
    const shown = body.querySelector("[data-rest]");
    timer = setInterval(() => {
      left -= 1;
      shown.textContent = clock(Math.max(0, left));
      if (left <= 0) {
        stopTimer();
        restEndSignal();
        go(1);
      }
    }, 1000);
    body.querySelector("[data-plus]").addEventListener("click", () => { left += 15; shown.textContent = clock(left); });
  };

  const renderRecap = () => {
    const rows = exercises.map((e) => {
      const sets = Array.from({ length: e.sets }, (_, i) => i + 1).filter((n) => st.done[`${e.id}|${n}`]);
      if (!sets.length) return "";
      const cells = sets.map((n) => {
        const v = st.values[e.id][n];
        return e.per_side
          ? `<td><input type="number" min="0" inputmode="numeric" data-recap="${esc(e.id)}" data-set="${n}" data-side="0" value="${v[0]}">
              <input type="number" min="0" inputmode="numeric" data-recap="${esc(e.id)}" data-set="${n}" data-side="1" value="${v[1]}"></td>`
          : `<td><input type="number" min="0" inputmode="numeric" data-recap="${esc(e.id)}" data-set="${n}" value="${v}"></td>`;
      }).join("");
      return `<tr><th>${esc(e.name)}</th>${cells}</tr>`;
    }).join("");
    const most = Math.max(0, ...exercises.map((e) => e.sets));
    const head = `<tr><th></th>${Array.from({ length: most }, (_, i) => `<td class="muted" style="text-align:center">${i + 1}</td>`).join("")}</tr>`;
    body.innerHTML = `<h3 style="margin:4px 0">${t("recap_title")}</h3>
      ${rows ? `<div class="scroll"><table class="recap">${head}${rows}</table></div>` : `<p class="muted">${t("recap_empty")}</p>`}`;
    foot.innerHTML = `<button data-prev>${t("previous")}</button>
      <button class="primary" data-save ${rows ? "" : "disabled"}>${t("save_session")}</button>`;
  };

  const renderConfirm = () => {
    body.innerHTML = `<p>${t("abandon_title")}</p>`;
    foot.innerHTML = `<button data-abandon>${t("abandon")}</button><button class="primary" data-keep>${t("keep_going")}</button>`;
  };

  let back = "step";
  const render = () => {
    stopTimer();
    if (screen !== "confirm") back = screen === "rest" ? "step" : screen;
    if (screen === "intro") renderIntro();
    else if (screen === "recap") renderRecap();
    else if (screen === "confirm") renderConfirm();
    else renderStep();
  };
  const go = (delta) => {
    const list = steps();
    const pos = st.pos + delta;
    if (pos >= list.length) { screen = "recap"; render(); persist(); return; }
    st.pos = Math.max(0, pos);
    screen = "step";
    render();
    persist();
  };
  const start = () => {
    if (!st.started) {
      st.started = true;
      st.since = Date.now();
      keepAwake(dialog);
    }
    screen = "step";
    render();
    persist();
  };

  body.addEventListener("click", async (ev) => {
    const button = ev.target.closest("button");
    if (!button) return;
    const list = steps();
    const step = list[st.pos];
    if (button.dataset.step && step) {
      const delta = Number(button.dataset.step);
      const mine = st.values[step.exercise];
      let shown;
      if (button.dataset.side !== undefined) {
        const side = Number(button.dataset.side);
        mine[step.set][side] = Math.max(0, mine[step.set][side] + delta);
        shown = mine[step.set][side];
      } else {
        mine[step.set] = Math.max(0, mine[step.set] + delta);
        shown = mine[step.set];
      }
      button.parentElement.querySelector(".value").textContent = shown;
      const effort = body.querySelector("[data-effort]");
      if (effort && !timer) effort.textContent = clock(Number(Array.isArray(mine[step.set]) ? mine[step.set][0] : mine[step.set]));
      persist();
    } else if (button.dataset.decide && step) {
      data = { ...data, ...(await api.decide(entryId, ritualId, step.exercise, button.dataset.decide === "1")) };
      render();
      onChange && onChange();
    } else if (button.dataset.skipSet !== undefined && step) {
      st.skipped[key(step)] = true;
      delete st.done[key(step)];
      go(1);
    } else if (button.dataset.effortBtn !== undefined && step) {
      if (timer) { stopTimer(); button.textContent = t("effort_start"); return; }
      const value = st.values[step.exercise][step.set];
      let left = Number(Array.isArray(value) ? value[0] : value);
      const shown = body.querySelector("[data-effort]");
      button.textContent = t("timer_pause");
      timer = setInterval(() => {
        left -= 1;
        shown.textContent = clock(Math.max(0, left));
        if (left <= 0) { stopTimer(); shown.textContent = t("timer_done"); button.textContent = t("effort_start"); restEndSignal(); }
      }, 1000);
    }
  });
  body.addEventListener("change", (ev) => {
    const el = ev.target;
    if (el.matches("[name=mode]")) {
      st.mode = el.value;
      storage.set("localStorage", MODE_KEY, el.value);
    } else if (el.matches("[data-skip-ex]") && el.checked) {
      const step = steps()[st.pos];
      st.skippedEx[step.exercise] = true;
      // The remaining sets go; the ones done stay.
      const list = steps();
      const next = list.findIndex((s, i) => i >= st.pos && s.exercise !== step.exercise);
      st.pos = next < 0 ? list.length : next;
      if (st.pos >= list.length) { screen = "recap"; render(); } else render();
      persist();
    } else if (el.matches("[data-recap]")) {
      const values = st.values[el.dataset.recap];
      const n = Number(el.dataset.set);
      const v = Math.max(0, Math.round(Number(el.value) || 0));
      if (el.dataset.side !== undefined) values[n][Number(el.dataset.side)] = v;
      else values[n] = v;
      persist();
    }
  });
  foot.addEventListener("click", async (ev) => {
    const button = ev.target.closest("button");
    if (!button) return;
    const d = button.dataset;
    if (d.closeFoot !== undefined) { dialog.close(); return; }
    if (d.begin !== undefined) { start(); return; }
    if (d.resume !== undefined) {
      st = { ...fresh(), ...pending };
      pending = null;
      st.started = false;
      start();
      return;
    }
    if (d.restart !== undefined) {
      pending = null;
      storage.del("sessionStorage", saveKey);
      render();
      return;
    }
    if (d.keep !== undefined) { screen = back; render(); return; }
    if (d.abandon !== undefined) { finished = true; storage.del("sessionStorage", saveKey); dialog.close(); return; }
    if (d.prev !== undefined) {
      if (screen === "recap") { screen = "step"; st.pos = Math.max(0, steps().length - 1); render(); return; }
      if (screen === "rest") { screen = "step"; render(); return; }
      go(-1);
      return;
    }
    if (d.skipRest !== undefined) { go(1); return; }
    if (d.setDone !== undefined) {
      const list = steps();
      const step = list[st.pos];
      st.done[key(step)] = true;
      delete st.skipped[key(step)];
      const next = list[st.pos + 1];
      if (!next) { screen = "recap"; render(); persist(); return; }
      if (step.rest_after > 0) {
        screen = "rest";
        persist();
        renderRest(step.rest_after, next);
        return;
      }
      chainNote = t("chain", { label: next.label, name: byId[next.exercise].name });
      go(1);
      return;
    }
    if (d.save !== undefined) {
      button.disabled = true;
      const payload = exercises.map((e) => {
        const sets = Array.from({ length: e.sets }, (_, i) => i + 1).filter((n) => st.done[`${e.id}|${n}`]);
        return { exercise: e.id, reps: sets.map((n) => st.values[e.id][n]) };
      }).filter((row) => row.reps.length);
      try {
        const result = await api.logSession(entryId, ritualId, payload, item && item.id);
        finished = true;
        storage.del("sessionStorage", saveKey);
        body.innerHTML = `<p>${t("session_saved")}</p>${result.proposals.length
          ? `<p>${t("proposals")}</p><ul>${result.proposals.map((p) => `<li>${esc(p.name)}: ${esc(p.from)} → ${esc(p.to)}</li>`).join("")}</ul>`
          : ""}`;
        foot.innerHTML = `<button class="primary" data-close-foot>${t("close")}</button>`;
        onChange && onChange();
      } catch (err) {
        button.disabled = false;
        body.insertAdjacentHTML("afterbegin", `<p class="error">${t("error", { message: err.message || err.code })}</p>`);
      }
    }
  });
  if (screen === "step") keepAwake(dialog);
  render();
  return dialog;
}
