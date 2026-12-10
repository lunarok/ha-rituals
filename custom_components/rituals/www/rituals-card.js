// Rituals dashboard card: the rituals of the day, with their buttons.
//   type: custom:rituals-card
//   entry_id: <person entry>   # optional: the viewer's own person by default
//   title: My rituals          # optional
//   hide_closed: false         # optional: hide what is done, skipped or missed
import {
  RitualsApi, STYLES, checkVersion, esc, itemRow, loadStrings, onReconnect, openItemDialog,
  pickPerson,
} from "./rituals-common.js";

const CARD_STYLES = `
  ha-card { padding: 12px 12px 16px; }
  .header { display: flex; align-items: center; gap: 8px; padding: 4px 4px 12px; }
  .header .title { flex: 1; font-size: 1.25em; }
  .header .rate { color: var(--secondary-text-color); font-size: .9em; }
`;

function navigate(path) {
  history.pushState(null, "", path);
  window.dispatchEvent(new CustomEvent("location-changed", { detail: { replace: false } }));
}

class RitualsCard extends HTMLElement {
  constructor() {
    super();
    this.attachShadow({ mode: "open" });
    this._config = {};
  }

  static getStubConfig() { return {}; }

  setConfig(config) {
    this._config = config || {};
    if (this._hass) this._restart();
  }

  getCardSize() { return 1 + (this._data?.items.length || 3); }

  getGridOptions() { return { columns: 12, min_columns: 6, rows: "auto" }; }

  set hass(hass) {
    this._hass = hass;
    if (this._api) this._api.hass = hass;
    if (!this._started && this.isConnected) this._restart();
  }

  connectedCallback() {
    if (this._hass && !this._started) this._restart();
  }

  disconnectedCallback() {
    this._stop();
  }

  _stop() {
    this._started = false;
    if (this._offReconnect) this._offReconnect();
    this._offReconnect = null;
    if (this._unsub) {
      this._unsub.then((unsub) => unsub()).catch(() => {});
      this._unsub = null;
    }
  }

  async _restart() {
    this._stop();
    this._started = true;
    try {
      this._t = await loadStrings(this._hass);
      this._api = new RitualsApi(this._hass);
      const { persons } = await this._api.persons();
      this._person = pickPerson(persons, this._config.entry_id);
      if (!this._person) {
        this._frame(`<p class="muted">${this._t("no_person")}</p>`);
        return;
      }
      this._unsub = this._api.subscribe(this._person.entry_id, () => this._refreshSoon());
      await this._load();
      this._checkVersion();
      this._offReconnect = onReconnect(this._hass, () => this._checkVersion());
    } catch (err) {
      this._frame(`<p class="error">${esc(err.message || err.code || err)}</p>`);
    }
  }

  _checkVersion() {
    if (this._card) checkVersion(this._api, this._banner, this._t);
  }

  _refreshSoon() {
    clearTimeout(this._handle);
    this._handle = setTimeout(() => this._load(), 300);
  }

  async _load() {
    if (!this._person) return;
    this._data = await this._api.today(this._person.entry_id);
    this._render();
  }

  _frame(content, rate = "") {
    const t = this._t || ((k) => k);
    // Only the card's content is replaced: an open dialog (and its timer)
    // lives next to it and survives live refreshes.
    if (!this._card) {
      this.shadowRoot.innerHTML = `<style>${STYLES}${CARD_STYLES}</style><ha-card><div class="banner"></div><div class="content"></div></ha-card>`;
      this._card = this.shadowRoot.querySelector("ha-card .content");
      this._banner = this.shadowRoot.querySelector("ha-card .banner");
      this._card.addEventListener("click", (ev) => this._click(ev));
    }
    this._card.innerHTML = `
      <div class="header"><span class="title">${esc(this._config.title || t("card_title"))}</span>
        <span class="rate">${rate}</span>
        ${this._person ? `<button class="icon" data-panel title="${t("open_panel")}"><ha-icon icon="mdi:open-in-app"></ha-icon></button>` : ""}
      </div>${content}`;
  }

  _render() {
    const t = this._t;
    const { items, rate } = this._data;
    const closed = (i) => i.done_today || !(i.state === "pending" || i.state === "snoozed");
    const shown = this._config.hide_closed ? items.filter((i) => !closed(i)) : items;
    const rateText = rate === null || rate === undefined ? "" : `${Math.round(rate)} %`;
    this._frame(shown.length
      ? `<div class="items">${shown.map((item) => itemRow(item, t, { compact: true })).join("")}</div>`
      : `<p class="muted">${t("nothing_today")}</p>`, rateText);
  }

  async _click(ev) {
    const target = ev.target.closest("button, [data-open]");
    if (!target) return;
    const entryId = this._person.entry_id;
    if (target.dataset.panel !== undefined) {
      navigate(`/rituals?person=${encodeURIComponent(entryId)}`);
    } else if (target.dataset.act) {
      target.disabled = true;
      try {
        await this._api.action(entryId, target.closest("[data-occ]").dataset.occ, target.dataset.act);
      } finally {
        this._load();
      }
    } else if (target.dataset.open) {
      const item = this._data.items.find((i) => i.id === target.dataset.open);
      if (item) {
        openItemDialog(this.shadowRoot, {
          api: this._api, entryId, item, t: this._t, onChange: () => this._refreshSoon(),
        });
      }
    }
  }
}

if (!customElements.get("rituals-card")) {
  customElements.define("rituals-card", RitualsCard);
  window.customCards = window.customCards || [];
  window.customCards.push({
    type: "rituals-card",
    name: "Rituals",
    description: "Rituals of the day, with Done / Skip / Snooze buttons.",
    preview: true,
    documentationURL: "https://github.com/lunarok/ha-rituals",
  });
}
