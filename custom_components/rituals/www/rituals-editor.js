// Visual editor of a session program, with the raw JSON as a second tab.
// The draft is the program object itself; every change is checked by the
// server (rituals/validate_program, nothing saved) and errors are shown under
// their field. Saving imports the program (rituals/import_program).
import { download, esc, makeDialog, mdSlot, renderMarkdown } from "./rituals-common.js";

const BLOCK_TYPES = ["single", "superset", "circuit"];
const LOAD_TYPES = ["weight", "level", "time", "bodyweight"];
const CHECK_DELAY = 400;

const EDITOR_STYLES = `
  .ed-tabs { display: flex; gap: 4px; margin-bottom: 12px; border-bottom: 1px solid var(--divider-color); }
  .ed-tabs button { border-radius: 0; background: none; border-bottom: 2px solid transparent;
    color: var(--secondary-text-color); }
  .ed-tabs button.on { color: var(--primary-color); border-bottom-color: var(--primary-color); }
  .ed label.f { display: flex; flex-direction: column; gap: 2px; font-size: .85em;
    color: var(--secondary-text-color); flex: 1 1 120px; min-width: 0; }
  .ed input:not([type=checkbox]), .ed select, .ed textarea.md-src {
    font: inherit; font-size: 1rem; color: var(--primary-text-color);
    background: var(--secondary-background-color); border: 1px solid var(--divider-color);
    border-radius: 8px; padding: 8px; box-sizing: border-box; width: 100%; min-width: 0; }
  .ed input[readonly] { opacity: .7; }
  .ed textarea.md-src { min-height: 96px; font-family: inherit; }
  .ed .row { display: flex; gap: 8px; flex-wrap: wrap; align-items: flex-end; margin: 8px 0; }
  .ed .check { display: flex; align-items: center; gap: 6px; font-size: .9em; padding: 8px 0; }
  .ed .blk { border: 1px solid var(--divider-color); border-radius: 12px; padding: 8px 12px;
    margin: 12px 0; background: var(--card-background-color); }
  .ed .blk-head { display: flex; align-items: center; gap: 4px; }
  .ed .blk-head b { flex: 1; }
  .ed .ex { border-top: 1px solid var(--divider-color); padding: 6px 0; }
  .ed .ex-head { display: flex; align-items: center; gap: 4px; cursor: pointer; min-height: 40px; }
  .ed .ex-head .sum { flex: 1; min-width: 0; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
  .ed .ex.bad .ex-head .sum { color: var(--error-color); }
  .ed .ex-body { padding: 4px 0 8px 8px; }
  .ed .help { font-size: .8em; color: var(--secondary-text-color); }
  .ed .ferr { font-size: .8em; color: var(--error-color); }
  .ed .ferr:empty { display: none; }
  .ed .lvl { display: flex; gap: 4px; align-items: center; margin: 4px 0; }
  .ed .lvl button[data-on] { color: var(--primary-color); }
  .ed .lvl-body { margin: 0 0 8px 12px; padding-left: 8px; border-left: 2px solid var(--divider-color); }
  .ed .seg { display: inline-flex; gap: 2px; }
  .ed .seg button { padding: 4px 10px; font-size: .85em; }
  .ed .seg button.on { background: var(--primary-color); color: var(--text-primary-color, #fff); }
  .ed button.icon { width: 32px; height: 32px; }
  .ed-msg { margin: 8px 0; }
  .ed-warn { padding: 8px 12px; border-radius: 12px; margin: 8px 0;
    background: rgba(255, 166, 0, .15); }
  .ed-warn ul { margin: 4px 0; padding-left: 20px; }
  .ed-json textarea { min-height: 320px; }
`;

const clone = (value) => JSON.parse(JSON.stringify(value));
/** Name of a level: a plain name or a variant object {name, reps, instructions, media}. */
const lname = (level) => (level && typeof level === "object" ? level.name ?? "" : level ?? "");

/** Set or clear one detail of a level; a level left with only its name becomes a plain name again. */
function setLevelField(levels, i, field, value) {
  const level = typeof levels[i] === "object" && levels[i] ? levels[i] : { name: levels[i] };
  if (field === "reps.min" || field === "reps.max") {
    const key = field.slice(5);
    const reps = { ...(level.reps || {}) };
    if (value === undefined) delete reps[key];
    else reps[key] = value;
    if (Object.keys(reps).length) level.reps = reps;
    else delete level.reps;
  } else if (value === undefined) delete level[field];
  else level[field] = value;
  levels[i] = Object.keys(level).length === 1 ? level.name : level;
}

/** Defaults the editor needs on a program loaded from JSON. */
function normalize(program) {
  const out = clone(program || {});
  out.name = out.name ?? "";
  out.rest_seconds = out.rest_seconds ?? 90;
  out.blocks = Array.isArray(out.blocks) ? out.blocks : [];
  for (const block of out.blocks) {
    block.type = block.type || "single";
    block.exercises = Array.isArray(block.exercises) ? block.exercises : [];
    for (const ex of block.exercises) {
      ex.sets = ex.sets ?? 3;
      ex.reps = ex.reps || { min: 8, max: 12 };
      ex.load = ex.load || { type: "bodyweight" };
      ex.progression = ex.progression || { rule: "double", sessions_at_top: 2 };
      ex.per_side = !!ex.per_side;
    }
  }
  return out;
}

export function slug(text) {
  return String(text || "").normalize("NFD").replace(/[̀-ͯ]/g, "").toLowerCase()
    .replace(/[^a-z0-9]+/g, "-").replace(/^-+|-+$/g, "") || "exercise";
}

function getPath(obj, path) {
  return path.split(".").reduce((o, k) => (o == null ? undefined : o[k]), obj);
}

function setPath(obj, path, value) {
  const keys = path.split(".");
  const last = keys.pop();
  const target = keys.reduce((o, k) => (o[k] = o[k] || {}), obj);
  if (value === undefined) delete target[last];
  else target[last] = value;
}

/** Open the editor. ``program`` null: a new program with one empty exercise. */
export async function openProgramEditor(root, { api, entryId, ritualId, t, onChange }) {
  const dialog = makeDialog(root, t("program"));
  const style = document.createElement("style");
  style.textContent = EDITOR_STYLES;
  dialog.prepend(style);
  const body = dialog.querySelector(".body");
  const foot = dialog.querySelector(".foot");
  body.innerHTML = `<p class="muted">${t("loading")}</p>`;
  let session;
  try {
    session = await api.session(entryId, ritualId);
  } catch (err) {
    body.innerHTML = `<p class="error">${t("error", { message: err.message || err.code })}</p>`;
    return dialog;
  }
  dialog.querySelector("h2").textContent = `${session.name} · ${t("program")}`;
  const states = session.exercises || {};
  const stored = session.program;
  const withHistory = new Set(Object.entries(states)
    .filter(([, s]) => (s.history || []).length).map(([id]) => id));

  const meta = new WeakMap(); // exercise → { open, fresh, idTouched, preview }
  const info = (ex) => {
    if (!meta.has(ex)) meta.set(ex, { open: false, fresh: false, idTouched: false, preview: false });
    return meta.get(ex);
  };
  const newExercise = () => {
    const ex = { id: "", name: "", sets: 3, reps: { min: 8, max: 12 },
      load: { type: "bodyweight" }, progression: { rule: "double", sessions_at_top: 2 }, per_side: false };
    Object.assign(info(ex), { open: true, fresh: true });
    return ex;
  };
  const blockLetter = () => {
    const used = new Set(draft.blocks.map((b) => b.id));
    for (let i = 0; i < 26; i += 1) {
      const letter = String.fromCharCode(65 + i);
      if (!used.has(letter)) return letter;
    }
    return String(draft.blocks.length + 1);
  };

  let draft;
  if (stored) {
    draft = normalize(stored);
  } else {
    draft = { name: session.name, rest_seconds: 90, blocks: [] };
    draft.blocks.push({ id: "A", type: "single", exercises: [newExercise()] });
  }
  let tab = "editor";
  let check = { valid: !!stored, errors: [], warnings: [] };
  let checking = null;
  let confirmWarnings = false;
  const setLoads = new Set();

  const allIds = (except) => draft.blocks.flatMap((b) => b.exercises).filter((e) => e !== except).map((e) => e.id);
  const uniqueId = (base, ex) => {
    const taken = new Set(allIds(ex));
    let id = base;
    for (let n = 2; taken.has(id); n += 1) id = `${base}-${n}`;
    return id;
  };
  // "Fixed" reps: ticked on load when min = max; then the user's choice.
  const fixedOf = (ex) => {
    const m = info(ex);
    if (m.fixed === undefined) m.fixed = Number(ex.reps.min) === Number(ex.reps.max);
    return m.fixed;
  };
  let notesPreview = false;
  const blockPreview = new WeakSet();
  /** A Markdown field with Write / Preview (program notes, block note). */
  const mdField = (label, path, attrs, text, preview, act, help) => `<div class="f">${label}
      <span class="seg"><button data-act="${act}-write" class="${preview ? "" : "on"}">${t("write")}</button><button data-act="${act}-preview" class="${preview ? "on" : ""}">${t("preview")}</button></span></div>
    ${preview
      ? mdSlot(text || "", "block") || `<p class="muted">—</p>`
      : `<textarea class="md-src" ${attrs} data-type="opt-str">${esc(text || "")}</textarea>
         <div class="help">${help} ${t("markdown_help")}</div>`}
    <span class="ferr" data-err="${path}"></span>`;
  const locked = (ex) => !info(ex).fresh && withHistory.has(ex.id);

  // -- rendering ------------------------------------------------------------

  const field = (label, path, input, help = "") => `<label class="f">${label}${input}
      ${help ? `<span class="help">${help}</span>` : ""}<span class="ferr" data-err="${path}"></span></label>`;
  const num = (attrs, value, step = 1) =>
    `<input type="number" inputmode="decimal" step="${step}" min="0" ${attrs} value="${value ?? ""}">`;
  const select = (attrs, options, value) => `<select ${attrs}>${options.map(([v, label]) =>
    `<option value="${esc(v)}" ${String(v) === String(value) ? "selected" : ""}>${label}</option>`).join("")}</select>`;
  const iconButton = (attrs, icon, title, disabled = false) =>
    `<button class="icon" ${attrs} title="${title}" ${disabled ? "disabled" : ""}><ha-icon icon="${icon}"></ha-icon></button>`;

  const loadText = (ex) => {
    const load = ex.load || {};
    const current = states[ex.id]?.load ?? load.start;
    if (load.type === "bodyweight") return t("bodyweight");
    if (load.type === "time") return current != null ? `${current} ${t("seconds")}` : t("load_time");
    if (load.type === "weight") return `${current ?? 0} ${load.unit || "kg"}`;
    return current ?? lname((load.levels || [])[0]);
  };
  const summary = (block, ex, e) => {
    const reps = ex.reps.min === ex.reps.max ? ex.reps.min : `${ex.reps.min}–${ex.reps.max}`;
    return `${esc(block.id)}${e + 1} · ${esc(ex.name || t("new_exercise"))} · ${ex.sets} × ${reps}${
      ex.per_side ? ` ${t("per_side")}` : ""} · ${esc(loadText(ex))}`;
  };

  const loadFields = (ex, at) => {
    const load = ex.load;
    const p = `${at}.load`;
    if (load.type === "weight") {
      return `<div class="row">
        ${field(t("unit"), `${p}.unit`, select(`data-f="load.unit"`, [["kg", "kg"], ["lb", "lb"]], load.unit || "kg"))}
        ${field(t("step"), `${p}.step`, num(`data-f="load.step" data-type="num"`, load.step, "any"))}
        ${field(t("start"), `${p}.start`, num(`data-f="load.start" data-type="num"`, load.start, "any"))}
      </div>`;
    }
    if (load.type === "level") {
      const levels = load.levels || [];
      const open = info(ex).levels || new Set();
      const names = levels.map(lname);
      return `<div class="f">${t("levels")}</div>
        <div class="help">${t("levels_help")}</div>
        ${levels.map((level, i) => {
          const variant = typeof level === "object" && level ? level : {};
          const lp = `${p}.levels[${i}]`;
          const details = open.has(i) ? `<div class="lvl-body">
            <div class="row">
              ${field(t("reps_min"), `${lp}.reps`, num(`data-lv="${i}" data-lf="reps.min" data-type="opt-int"`, variant.reps?.min))}
              ${field(t("reps_max"), `${lp}.reps.max`, num(`data-lv="${i}" data-lf="reps.max" data-type="opt-int"`, variant.reps?.max))}
            </div>
            <div class="help">${t("level_inherit_help")}</div>
            <label class="f">${t("instructions")}<textarea class="md-src" data-lv="${i}" data-lf="instructions" data-type="opt-str">${esc(variant.instructions || "")}</textarea>
              <span class="help">${t("markdown_help")}</span><span class="ferr" data-err="${lp}.instructions"></span></label>
            <div class="row">${field(t("media_url"), `${lp}.media`, `<input type="url" data-lv="${i}" data-lf="media" data-type="opt-str" value="${esc(variant.media || "")}">`)}</div>
            </div>` : "";
          return `<div class="lvl">
          <input data-level="${i}" value="${esc(lname(level))}" aria-label="${t("levels")} ${i + 1}">
          ${iconButton(`data-act="lvl-details" data-i="${i}" ${Object.keys(variant).length > 1 ? "data-on" : ""}`, "mdi:tune-variant", t("level_details"))}
          ${iconButton(`data-act="lvl-up" data-i="${i}"`, "mdi:arrow-up", t("move_up"), i === 0)}
          ${iconButton(`data-act="lvl-down" data-i="${i}"`, "mdi:arrow-down", t("move_down"), i === levels.length - 1)}
          ${iconButton(`data-act="lvl-del" data-i="${i}"`, "mdi:delete-outline", t("remove"))}
        </div><span class="ferr" data-err="${lp}"></span><span class="ferr" data-err="${lp}.name"></span>${details}`;
        }).join("")}
        <span class="ferr" data-err="${p}.levels"></span>
        <div class="row"><button data-act="lvl-add">${t("add_level")}</button>
        ${field(t("start_level"), `${p}.start`, select(`data-f="load.start"`, names.map((l) => [l, esc(l)]), load.start ?? names[0]))}</div>`;
    }
    if (load.type === "time") {
      return `<div class="row">${field(t("step_seconds"), `${p}.step`, num(`data-f="load.step" data-type="int"`, load.step ?? 5), t("time_help"))}</div>`;
    }
    return "";
  };

  const exerciseHtml = (block, b, ex, e) => {
    const at = `blocks[${b}].exercises[${e}]`;
    const m = info(ex);
    const count = block.exercises.length;
    const head = `<div class="ex-head" data-toggle>
        <ha-icon icon="${m.open ? "mdi:chevron-down" : "mdi:chevron-right"}"></ha-icon>
        <span class="sum">${summary(block, ex, e)}</span></div>`;
    if (!m.open) return `<div class="ex" data-b="${b}" data-e="${e}" data-at="${at}">${head}</div>`;
    const fixed = fixedOf(ex);
    const isLocked = locked(ex);
    return `<div class="ex" data-b="${b}" data-e="${e}" data-at="${at}">${head}<div class="ex-body">
      <div class="row">${field(t("ex_name"), `${at}.name`, `<input data-f="name" value="${esc(ex.name)}">`)}</div>
      <div class="row">${field(t("ex_id"), `${at}.id`,
        `<input data-f="id" value="${esc(ex.id)}" ${isLocked ? "readonly" : ""}>`,
        `${isLocked ? "🔒 " : ""}${t(isLocked ? "ex_id_locked" : "ex_id_help")}`)}</div>
      <div class="row">
        ${field(t("sets"), `${at}.sets`, num(`data-f="sets" data-type="int"`, ex.sets))}
        ${field(t("reps_min"), `${at}.reps`, num(`data-f="reps.min" data-type="int"`, ex.reps.min))}
        ${fixed ? "" : field(t("reps_max"), `${at}.reps.max`, num(`data-f="reps.max" data-type="int"`, ex.reps.max))}
      </div>
      <div class="row">
        <label class="check"><input type="checkbox" data-fixed ${fixed ? "checked" : ""}> ${t("reps_fixed")}</label>
        <label class="check"><input type="checkbox" data-f="per_side" data-type="bool" ${ex.per_side ? "checked" : ""}> ${t("per_side_label")}</label>
      </div>
      <div class="row">${field(t("load_type"), `${at}.load.type`, select(`data-f="load.type" data-rerender`,
        LOAD_TYPES.map((k) => [k, t(`load_${k}`)]), ex.load.type))}</div>
      ${loadFields(ex, at)}
      <div class="row">
        ${field(t("progression_label"), `${at}.progression`, select(`data-f="progression.rule"`,
          [["double", t("rule_double")], ["none", t("rule_none")]], ex.progression.rule))}
        ${field(t("sessions_at_top"), `${at}.progression.sessions_at_top`,
          num(`data-f="progression.sessions_at_top" data-type="int"`, ex.progression.sessions_at_top))}
      </div>
      <div class="row">${field(t("ex_rest"), `${at}.rest_seconds`, num(`data-f="rest_seconds" data-type="opt-int"`, ex.rest_seconds))}</div>
      <div class="f">${t("instructions")}
        <span class="seg"><button data-act="write" class="${m.preview ? "" : "on"}">${t("write")}</button><button data-act="preview" class="${m.preview ? "on" : ""}">${t("preview")}</button></span></div>
      ${m.preview
        ? mdSlot(ex.instructions || "", "block") || `<p class="muted">—</p>`
        : `<textarea class="md-src" data-f="instructions" data-type="opt-str">${esc(ex.instructions || "")}</textarea>
           <div class="help">${t("markdown_help")}</div>`}
      <div class="row">${field(t("media_url"), `${at}.media`, `<input type="url" data-f="media" data-type="opt-str" value="${esc(ex.media || "")}">`)}</div>
      <div class="actions">
        ${iconButton(`data-act="ex-up"`, "mdi:arrow-up", t("move_up"), e === 0 && b === 0)}
        ${iconButton(`data-act="ex-down"`, "mdi:arrow-down", t("move_down"), e === count - 1 && b === draft.blocks.length - 1)}
        ${iconButton(`data-act="ex-dup"`, "mdi:content-copy", t("duplicate"))}
        ${iconButton(`data-act="ex-del"`, "mdi:delete-outline", t("remove"))}
      </div></div></div>`;
  };

  const blockHtml = (block, b) => {
    const at = `blocks[${b}]`;
    return `<div class="blk" data-b="${b}" data-at="${at}">
      <div class="blk-head"><b>${t("block", { id: block.id })}</b>
        ${iconButton(`data-act="blk-up"`, "mdi:arrow-up", t("move_up"), b === 0)}
        ${iconButton(`data-act="blk-down"`, "mdi:arrow-down", t("move_down"), b === draft.blocks.length - 1)}
        ${iconButton(`data-act="blk-del"`, "mdi:delete-outline", t("remove"))}</div>
      <div class="row">
        ${field(t("block_id"), `${at}.id`, `<input data-bf="id" value="${esc(block.id)}">`)}
        ${field(t("block_type"), `${at}.type`, select(`data-bf="type"`, BLOCK_TYPES.map((k) => [k, t(`block_${k}`)]), block.type))}
        ${field(t("block_rest"), `${at}.rest_seconds`, num(`data-bf="rest_seconds" data-type="opt-int"`, block.rest_seconds), t("block_rest_help"))}
      </div>
      ${mdField(t("block_note"), `${at}.note`, `data-bf="note"`, block.note, blockPreview.has(block), "bnote", t("block_note_help"))}
      <span class="ferr" data-err="${at}.exercises"></span>
      ${block.exercises.map((ex, e) => exerciseHtml(block, b, ex, e)).join("")}
      <button data-act="ex-add">${t("add_exercise")}</button></div>`;
  };

  const tabs = () => `<div class="ed-tabs">
      <button data-tab="editor" class="${tab === "editor" ? "on" : ""}">${t("editor_tab")}</button>
      <button data-tab="json" class="${tab === "json" ? "on" : ""}">${t("json_tab")}</button></div>`;

  const render = () => {
    if (tab === "json") {
      body.innerHTML = `${tabs()}<div class="ed-json">
        <p class="muted">${t("program_help")}</p>
        <textarea data-json spellcheck="false">${esc(JSON.stringify(draft, null, 2))}</textarea>
        <div class="ed-msg" data-msg></div></div>`;
      foot.innerHTML = `<button data-dl>${t("export_program")}</button>
        <input type="file" accept="application/json,.json" data-file hidden>
        <button data-pick>${t("import_file")}</button>
        <button data-cancel>${t("cancel")}</button>
        <button class="primary" data-save>${t("save")}</button>`;
    } else {
      body.innerHTML = `${tabs()}<div class="ed">
        <div class="row">
          ${field(t("program_name"), "name", `<input data-pf="name" value="${esc(draft.name)}">`)}
          ${field(t("rest_default"), "rest_seconds", num(`data-pf="rest_seconds" data-type="int"`, draft.rest_seconds))}
        </div>
        ${mdField(t("program_notes"), "notes", `data-pf="notes"`, draft.notes, notesPreview, "pnotes", t("program_notes_help"))}
        <span class="ferr" data-err="blocks"></span><span class="ferr" data-err=""></span>
        ${draft.blocks.map(blockHtml).join("")}
        <button data-act="blk-add">${t("add_block")}</button>
        <div class="ed-msg" data-msg></div></div>`;
      foot.innerHTML = `<button data-cancel>${t("cancel")}</button>
        <button class="primary" data-save>${t("save")}</button>`;
      renderMarkdown(body);
    }
    showCheck();
  };

  // -- validation -----------------------------------------------------------

  const showCheck = () => {
    const msg = body.querySelector("[data-msg]");
    const save = foot.querySelector("[data-save]");
    body.querySelectorAll(".ferr").forEach((el) => { el.textContent = ""; });
    body.querySelectorAll(".ex.bad").forEach((el) => el.classList.remove("bad"));
    const loose = [];
    for (const error of check.errors) {
      const text = t(`err_${error.code}`) !== `err_${error.code}` ? t(`err_${error.code}`) : esc(error.message);
      const slot = tab === "editor" && body.querySelector(`.ferr[data-err="${CSS.escape(error.path)}"]`);
      if (slot) slot.innerHTML = text;
      else loose.push(`${error.path ? `${esc(error.path)}: ` : ""}${text}`);
      const ex = error.path.match(/^blocks\[\d+\]\.exercises\[\d+\]/);
      if (ex) body.querySelector(`.ex[data-at="${CSS.escape(ex[0])}"]`)?.classList.add("bad");
    }
    let html = "";
    if (checking) html = `<p class="muted">${t("checking")}</p>`;
    else if (check.errors.length) {
      html = `<p class="error">${t("errors_left", { count: check.errors.length })}</p>${
        loose.length ? `<ul class="error">${loose.map((l) => `<li>${l}</li>`).join("")}</ul>` : ""}`;
    } else if (confirmWarnings && check.warnings.length) {
      html = `<div class="ed-warn"><b>${t("warnings_title")}</b><ul>${check.warnings.map((w) => `<li>${t(`warn_${w.code}`, {
        name: w.name, old: w.exercise, load: `${w.load ?? ""}${w.unit ? ` ${w.unit}` : ""}` })}${
        w.code === "start_changed" ? `<br><label class="check"><input type="checkbox" data-setload="${esc(w.exercise)}" ${
          setLoads.has(w.exercise) ? "checked" : ""}> ${t("set_load_to", { start: `${w.start}${w.unit ? ` ${w.unit}` : ""}` })}</label>` : ""
      }</li>`).join("")}</ul></div>`;
    }
    if (msg) msg.innerHTML = html;
    if (save) {
      save.disabled = !!checking || !check.valid;
      save.textContent = confirmWarnings && check.warnings.length ? t("save_anyway") : t("save");
    }
  };

  let timer = null;
  const scheduleCheck = (program = draft) => {
    confirmWarnings = false;
    clearTimeout(timer);
    checking = checking || Promise.resolve();
    showCheck();
    timer = setTimeout(async () => {
      const run = api.validateProgram(entryId, ritualId, program);
      checking = run;
      try {
        const result = await run;
        if (checking !== run) return;
        check = result;
      } catch (err) {
        check = { valid: false, warnings: [], errors: [{ path: "", code: "", message: err.message || String(err.code) }] };
      }
      checking = null;
      showCheck();
    }, CHECK_DELAY);
  };
  const jsonText = () => body.querySelector("[data-json]")?.value ?? "";

  // -- edits ----------------------------------------------------------------

  const value = (el) => {
    const type = el.dataset.type;
    if (type === "bool") return el.checked;
    const raw = el.value;
    if (type === "int") return raw === "" ? null : Number.isInteger(Number(raw)) ? Number(raw) : Number(raw);
    if (type === "num") return raw === "" ? null : Number(raw);
    if (type === "opt-int") return raw === "" ? undefined : Number(raw);
    if (type === "opt-str") return raw.trim() === "" ? undefined : raw;
    return raw;
  };
  const where = (el) => {
    const exEl = el.closest(".ex");
    const blkEl = el.closest(".blk");
    const block = blkEl ? draft.blocks[Number(blkEl.dataset.b)] : null;
    const ex = exEl ? block.exercises[Number(exEl.dataset.e)] : null;
    return { block, ex, exEl, b: blkEl ? Number(blkEl.dataset.b) : -1, e: exEl ? Number(exEl.dataset.e) : -1 };
  };
  const refreshSummary = (el) => {
    const { block, ex, exEl, e } = where(el);
    if (ex && exEl) exEl.querySelector(".sum").innerHTML = summary(block, ex, e);
  };

  body.addEventListener("input", (ev) => {
    const el = ev.target;
    if (el.matches("[data-json]")) { scheduleCheck(el.value); return; }
    if (el.dataset.pf) setPath(draft, el.dataset.pf, value(el));
    else if (el.dataset.bf) {
      const { block } = where(el);
      setPath(block, el.dataset.bf, value(el));
      if (el.dataset.bf === "id") el.closest(".blk").querySelector(".blk-head b").innerHTML = t("block", { id: block.id });
    } else if (el.dataset.level !== undefined) {
      const { ex } = where(el);
      const levels = ex.load.levels;
      const i = Number(el.dataset.level);
      const old = lname(levels[i]);
      if (typeof levels[i] === "object" && levels[i]) levels[i].name = el.value;
      else levels[i] = el.value;
      if (ex.load.start === old) ex.load.start = el.value;
    } else if (el.dataset.lv !== undefined) {
      const { ex } = where(el);
      setLevelField(ex.load.levels, Number(el.dataset.lv), el.dataset.lf, value(el));
    } else if (el.dataset.f && !el.matches("select")) {
      const { ex } = where(el);
      const f = el.dataset.f;
      setPath(ex, f, value(el));
      const m = info(ex);
      if (f === "id") m.idTouched = true;
      if (f === "name" && m.fresh && !m.idTouched) {
        ex.id = uniqueId(slug(ex.name), ex);
        const idInput = el.closest(".ex").querySelector('[data-f="id"]');
        if (idInput) idInput.value = ex.id;
      }
      if (f === "reps.min" && fixedOf(ex)) {
        ex.reps.max = ex.reps.min;
      }
    } else return;
    refreshSummary(el);
    scheduleCheck();
  });

  body.addEventListener("change", (ev) => {
    const el = ev.target;
    if (el.matches("[data-setload]")) {
      el.checked ? setLoads.add(el.dataset.setload) : setLoads.delete(el.dataset.setload);
      return;
    }
    if (el.matches("[data-fixed]")) {
      const { ex } = where(el);
      // Checked: max follows min. Unchecked: max is editable again, same value.
      info(ex).fixed = el.checked;
      if (el.checked) ex.reps.max = ex.reps.min;
      render();
      scheduleCheck();
      return;
    }
    if (!el.matches("select")) return;
    if (el.dataset.pf) setPath(draft, el.dataset.pf, el.value);
    else if (el.dataset.bf) setPath(where(el).block, el.dataset.bf, el.value);
    else if (el.dataset.f === "load.type") {
      const { ex } = where(el);
      const kind = el.value;
      ex.load = kind === "weight" ? { type: kind, unit: "kg", step: 2.5, start: 0 }
        : kind === "level" ? { type: kind, levels: [t("level_default", { index: 1 })], start: t("level_default", { index: 1 }) }
          : kind === "time" ? { type: kind, step: 5 } : { type: kind };
      render();
    } else if (el.dataset.f) setPath(where(el).ex, el.dataset.f, el.value);
    refreshSummary(el);
    scheduleCheck();
  });

  const move = (list, from, to) => {
    if (to < 0 || to >= list.length) return;
    const [item] = list.splice(from, 1);
    list.splice(to, 0, item);
  };

  body.addEventListener("click", (ev) => {
    const tabButton = ev.target.closest("[data-tab]");
    if (tabButton) { switchTab(tabButton.dataset.tab); return; }
    if (ev.target.closest("[data-toggle]")) {
      const { ex } = where(ev.target);
      info(ex).open = !info(ex).open;
      render();
      return;
    }
    const button = ev.target.closest("button[data-act]");
    if (!button) return;
    const act = button.dataset.act;
    const { block, ex, b, e } = where(button);
    if (act === "blk-add") {
      draft.blocks.push({ id: blockLetter(), type: "single", exercises: [newExercise()] });
    } else if (act === "blk-up") move(draft.blocks, b, b - 1);
    else if (act === "blk-down") move(draft.blocks, b, b + 1);
    else if (act === "blk-del") draft.blocks.splice(b, 1);
    else if (act === "ex-add") block.exercises.push(newExercise());
    else if (act === "ex-up" || act === "ex-down") {
      const step = act === "ex-up" ? -1 : 1;
      const to = e + step;
      if (to >= 0 && to < block.exercises.length) move(block.exercises, e, to);
      else if (draft.blocks[b + step]) {
        // Past the end of the block: into the next or previous block.
        const [item] = block.exercises.splice(e, 1);
        const target = draft.blocks[b + step].exercises;
        step < 0 ? target.push(item) : target.unshift(item);
      }
    } else if (act === "ex-dup") {
      const copy = clone(ex);
      copy.id = uniqueId(ex.id || slug(ex.name), copy);
      copy.name = ex.name;
      Object.assign(info(copy), { open: true, fresh: true, idTouched: true });
      block.exercises.splice(e + 1, 0, copy);
    } else if (act === "ex-del") block.exercises.splice(e, 1);
    else if (act === "write" || act === "preview") info(ex).preview = act === "preview";
    else if (act === "pnotes-write" || act === "pnotes-preview") notesPreview = act === "pnotes-preview";
    else if (act === "bnote-write" || act === "bnote-preview") {
      if (act === "bnote-preview") blockPreview.add(block);
      else blockPreview.delete(block);
    }
    else if (act.startsWith("lvl-")) {
      const levels = ex.load.levels = ex.load.levels || [];
      const i = Number(button.dataset.i);
      const m = info(ex);
      m.levels = m.levels || new Set();
      if (act === "lvl-details") {
        m.levels.has(i) ? m.levels.delete(i) : m.levels.add(i);
        render();
        return;
      }
      m.levels.clear(); // positions change: fold the details
      if (act === "lvl-add") levels.push(t("level_default", { index: levels.length + 1 }));
      else if (act === "lvl-up") move(levels, i, i - 1);
      else if (act === "lvl-down") move(levels, i, i + 1);
      else if (act === "lvl-del") {
        const [gone] = levels.splice(i, 1);
        if (ex.load.start === lname(gone)) ex.load.start = lname(levels[0]);
      }
    }
    render();
    if (!/(^|-)(write|preview)$/.test(act)) scheduleCheck();
  });

  const switchTab = (wanted) => {
    if (wanted === tab) return;
    if (wanted === "json") {
      tab = "json";
      render();
      return;
    }
    // Back to the editor only from valid JSON.
    let parsed;
    try {
      parsed = JSON.parse(jsonText());
    } catch (err) {
      check = { valid: false, warnings: [], errors: [{ path: "", code: "json", message: err.message }] };
      showCheck();
      body.querySelector("[data-msg]").insertAdjacentHTML("afterbegin", `<p class="error">${t("json_invalid")}</p>`);
      return;
    }
    api.validateProgram(entryId, ritualId, parsed).then((result) => {
      check = result;
      if (!result.valid) {
        showCheck();
        body.querySelector("[data-msg]").insertAdjacentHTML("afterbegin", `<p class="error">${t("json_invalid")}</p>`);
        return;
      }
      draft = normalize(parsed);
      tab = "editor";
      render();
    });
  };

  // -- footer: save, cancel, files ------------------------------------------

  const save = async (button) => {
    const program = tab === "json" ? jsonText() : draft;
    button.disabled = true;
    if (!confirmWarnings) {
      clearTimeout(timer);
      checking = null;
      check = await api.validateProgram(entryId, ritualId, program);
      if (!check.valid) { showCheck(); return; }
      if (check.warnings.length) {
        confirmWarnings = true;
        for (const w of check.warnings) if (w.code === "start_changed") setLoads.add(w.exercise);
        showCheck();
        return;
      }
    }
    try {
      await api.importProgram(entryId, ritualId, program);
      const wanted = check.warnings.filter((w) => w.code === "start_changed" && setLoads.has(w.exercise));
      for (const w of wanted) await setLoadWhenReady(w.exercise, w.start);
      onChange && onChange();
      body.innerHTML = `<p>${t("saved")}</p>`;
      foot.innerHTML = `<button class="primary" data-cancel>${t("close")}</button>`;
    } catch (err) {
      button.disabled = false;
      body.querySelector("[data-msg]").innerHTML = `<p class="error">${t("error", { message: esc(err.message || err.code) })}</p>`;
    }
  };

  // The import reloads the person: retry while it comes back.
  const setLoadWhenReady = async (exercise, load) => {
    for (let attempt = 0; attempt < 10; attempt += 1) {
      try {
        await api.setLoad(entryId, ritualId, exercise, load);
        return;
      } catch (err) {
        await new Promise((resolve) => setTimeout(resolve, 500));
      }
    }
  };

  foot.addEventListener("click", async (ev) => {
    const button = ev.target.closest("button");
    if (!button) return;
    if (button.dataset.cancel !== undefined) dialog.close();
    else if (button.dataset.save !== undefined) save(button);
    else if (button.dataset.dl !== undefined) {
      let data = draft;
      try { data = JSON.parse(jsonText()); } catch (_err) { /* keep the draft */ }
      download(`${data.name || "program"}.json`, data);
    } else if (button.dataset.pick !== undefined) foot.querySelector("[data-file]").click();
  });
  foot.addEventListener("change", async (ev) => {
    const file = ev.target.matches("[data-file]") && ev.target.files[0];
    if (!file) return;
    const text = await file.text();
    body.querySelector("[data-json]").value = text;
    scheduleCheck(text);
  });

  render();
  if (!stored) scheduleCheck();
  return dialog;
}
