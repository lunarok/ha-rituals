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

/** Guided session: one exercise at a time, sets, rest timer, progression. */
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
  const exercises = data.program.blocks.flatMap((b) => b.exercises);
  // Block note shown on the first exercise of its block.
  const blockNotes = {};
  for (const block of data.program.blocks) if (block.note && block.exercises.length) blockNotes[block.exercises[0].id] = block.note;
  const notes = data.program.notes;
  const instructions = data.instructions && data.instructions.trim() !== (notes || "").trim() ? data.instructions : "";
  // Intro screen first (not when the link asks for a given exercise).
  let intro = !exerciseId || preview;
  let started = !intro;
  if (notes || instructions) {
    const info = document.createElement("button");
    info.className = "icon";
    info.dataset.notes = "";
    info.title = t("program_notes");
    info.innerHTML = `<ha-icon icon="mdi:information-outline"></ha-icon>`;
    dialog.querySelector("[data-close]").before(info);
    info.addEventListener("click", () => { intro = true; render(); });
  }
  const logged = {};
  const skipped = new Set();
  let index = Math.max(0, exercises.findIndex((e) => e.id === exerciseId));
  for (const base of exercises) {
    const state = data.exercises[base.id] || {};
    const ex = atLevel(base, state.load);
    // A new level is a new variant: start from its min, not from the last level's reps.
    const last = (state.history || []).slice(-1)
      .filter((h) => base.load?.type !== "level" || h.load === state.load)[0];
    logged[ex.id] = Array.from({ length: ex.sets }, (_, i) => {
      const value = (last && last.reps[i]) ?? ex.reps.min;
      if (!ex.per_side) return value;
      return (last && last.sides && last.sides[i]) ? [...last.sides[i]] : [value, value];
    });
  }
  const restOf = (ex) => data.exercises[ex.id]?.rest ?? data.program.rest_seconds;
  const stepper = (value, i, side) => `<button data-step="-1" data-set="${i}" ${side !== undefined ? `data-side="${side}"` : ""}>−</button>
        <span class="value">${value}</span>
        <button data-step="1" data-set="${i}" ${side !== undefined ? `data-side="${side}"` : ""}>+</button>`;
  const renderIntro = () => {
    body.innerHTML = `<h3 style="margin:4px 0">${esc(data.program.name)}</h3>
      <div class="muted">${t("session_summary", { blocks: data.program.blocks.length, exercises: exercises.length, minutes: data.minutes ?? "?" })}</div>
      ${mdSlot(notes)}${mdSlot(instructions)}`;
    renderMarkdown(body);
    foot.innerHTML = preview ? `<button data-close-foot>${t("close")}</button>`
      : `<button class="primary" data-begin>${t(started ? "resume" : "begin")}</button>`;
  };
  const render = () => {
    if (intro) { renderIntro(); return; }
    const state = data.exercises[exercises[index].id] || {};
    const ex = atLevel(exercises[index], state.load);
    const history = state.history || [];
    const last = history.slice(-1)[0];
    const unit = ex.load?.type === "time" ? t("seconds") : t("reps");
    const proposal = state.proposal;
    body.innerHTML = `
      <div class="muted">${t("exercise_of", { index: index + 1, total: exercises.length })}</div>
      ${blockNotes[ex.id] ? `<div class="block-note">${mdSlot(blockNotes[ex.id])}</div>` : ""}
      <h3 style="margin:4px 0">${esc(ex.name)}</h3>
      <div>${t("load")}: <b>${loadLabel(ex, state, t)}</b>
        ${state.since ? `<span class="muted">${t("since", { date: state.since })}</span>` : ""}</div>
      ${last ? `<div class="muted">${t("last_session", { date: last.date, reps: last.reps.join(" · ") })}</div>` : ""}
      ${proposal ? `<div class="proposal block">${t("progression", { from: proposal.from, to: proposal.to, reps: proposal.reps })}
        <div class="actions" style="margin-top:8px"><button data-decide="0">${t("refuse")}</button>
        <button class="primary" data-decide="1">${t("accept")}</button></div></div>` : ""}
      ${mdSlot(ex.instructions)}
      ${ex.media ? `<div class="block"><a href="${esc(ex.media)}" target="_blank" rel="noopener">${t("media")}</a></div>` : ""}
      <div class="muted">${ex.reps.min === ex.reps.max ? ex.reps.min : `${ex.reps.min}–${ex.reps.max}`} ${unit}${ex.per_side ? ` ${t("per_side")}` : ""}</div>
      <div class="sets">${logged[ex.id].map((value, i) => ex.per_side
        ? `<div class="set"><span class="label">${t("set", { index: i + 1 })}</span>
            <span class="side">${t("left")}</span>${stepper(value[0], i, 0)}
            <span class="side">${t("right")}</span>${stepper(value[1], i, 1)}</div>`
        : `<div class="set"><span class="label">${t("set", { index: i + 1 })}</span>${stepper(value, i)}</div>`).join("")}</div>
      <label><input type="checkbox" data-skip ${skipped.has(ex.id) ? "checked" : ""}> ${t("skip_exercise")}</label>
      ${restOf(ex) > 0
        ? `<div class="timer" data-rest>${restOf(ex)}</div>
           <div class="actions" style="justify-content:center"><button data-rest-btn>${t("rest", { seconds: restOf(ex) })}</button></div>`
        : `<p class="muted" style="text-align:center">${t("chained")}</p>`}
      ${sparkline(history)}`;
    renderMarkdown(body);
    if (restOf(ex) > 0) countdown(dialog, restOf(ex), t, "[data-rest]", "[data-rest-btn]");
    foot.innerHTML = `<button data-nav="-1" ${index === 0 ? "disabled" : ""}>${t("previous")}</button>
      ${index < exercises.length - 1
        ? `<button class="primary" data-nav="1">${t("next")}</button>`
        : `<button class="primary" data-finish>${t("finish")}</button>`}`;
  };
  body.addEventListener("click", async (ev) => {
    const button = ev.target.closest("button");
    if (!button) return;
    const ex = exercises[index];
    if (button.dataset.step) {
      const i = Number(button.dataset.set);
      const step = Number(button.dataset.step);
      let shown;
      if (button.dataset.side !== undefined) {
        const side = Number(button.dataset.side);
        logged[ex.id][i][side] = Math.max(0, logged[ex.id][i][side] + step);
        shown = logged[ex.id][i][side];
      } else {
        logged[ex.id][i] = Math.max(0, logged[ex.id][i] + step);
        shown = logged[ex.id][i];
      }
      const value = step < 0 ? button.nextElementSibling : button.previousElementSibling;
      value.textContent = shown;
    } else if (button.dataset.decide) {
      data = { ...data, ...(await api.decide(entryId, ritualId, ex.id, button.dataset.decide === "1")) };
      render();
      onChange && onChange();
    }
  });
  body.addEventListener("change", (ev) => {
    if (ev.target.matches("[data-skip]")) {
      const id = exercises[index].id;
      ev.target.checked ? skipped.add(id) : skipped.delete(id);
    }
  });
  foot.addEventListener("click", async (ev) => {
    const button = ev.target.closest("button");
    if (!button) return;
    if (button.dataset.closeFoot !== undefined) { dialog.close(); return; }
    if (button.dataset.begin !== undefined) {
      intro = false;
      started = true;
      render();
      return;
    }
    if (button.dataset.nav) {
      index += Number(button.dataset.nav);
      render();
      return;
    }
    if (button.dataset.finish !== undefined) {
      button.disabled = true;
      const payload = exercises.filter((e) => !skipped.has(e.id))
        .map((e) => ({ exercise: e.id, reps: logged[e.id] }));
      try {
        const result = await api.logSession(entryId, ritualId, payload, item && item.id);
        body.innerHTML = `<p>${t("session_saved")}</p>${result.proposals.length
          ? `<p>${t("proposals")}</p><ul>${result.proposals.map((p) => `<li>${esc(p.name)}: ${esc(p.from)} → ${esc(p.to)}</li>`).join("")}</ul>`
          : ""}`;
        foot.innerHTML = `<button class="primary" data-close-end>${t("close")}</button>`;
        foot.querySelector("[data-close-end]").addEventListener("click", () => dialog.close());
        onChange && onChange();
      } catch (err) {
        button.disabled = false;
        body.insertAdjacentHTML("afterbegin", `<p class="error">${t("error", { message: err.message || err.code })}</p>`);
      }
    }
  });
  render();
  return dialog;
}
