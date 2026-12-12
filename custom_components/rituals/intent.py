"""Intents: tick, skip, snooze, restock and ask about rituals by voice or chat.

Registered intents become tools of AI agents (Assist LLM API) as soon as a
to-do list is exposed, and can be called by the built-in Assist agent through
custom sentences (examples in docs/custom_sentences/).

Scope: a person's rituals are reachable only if that person's Rituals to-do
list is exposed to the assistant; a ritual is reachable only if its
"Voice assistants and AI agents" option is on. Without a person in the
request, the person linked to the speaking user comes first.
"""

from __future__ import annotations

import re
import unicodedata
from dataclasses import dataclass
from datetime import timedelta
from typing import Any

import voluptuous as vol
from homeassistant.components.homeassistant.exposed_entities import async_should_expose
from homeassistant.config_entries import ConfigEntryState
from homeassistant.core import HomeAssistant
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers import intent
from homeassistant.util import dt as dt_util

from .const import CONF_SNOOZE_MINUTES, DEFAULT_SNOOZE_MINUTES, DOMAIN
from .engine import schedule
from .engine.model import Occurrence, OccurrenceState
from .engine.texts import assist_texts, calendar_texts
from .manager import RitualConfig, RitualsManager

INTENT_COMPLETE = "RitualsComplete"
INTENT_SKIP = "RitualsSkip"
INTENT_SNOOZE = "RitualsSnooze"
INTENT_STATUS = "RitualsStatus"
INTENT_RESTOCK = "RitualsRestock"
INTENTS = (INTENT_COMPLETE, INTENT_SKIP, INTENT_SNOOZE, INTENT_STATUS, INTENT_RESTOCK)

SLOT_NAME = "name"
SLOT_PERSON = "person"
SLOT_MINUTES = "minutes"
SLOT_QUANTITY = "quantity"
SLOT_DAY = "day"

_NAME_HELP = (
    "Name of the ritual as shown in the person's Rituals to-do list, "
    "without the time (e.g. 'Vitamin D')"
)
_PERSON_HELP = "Optional: the person, if not the one speaking"


def _texts(intent_obj: intent.Intent) -> dict[str, str]:
    return assist_texts(intent_obj.language)


def _norm(text: str) -> str:
    """Case, accents and spacing folded; a to-do summary loses its time."""
    text = re.sub(r"\s*·\s*\d{1,2}:\d{2}\s*$", "", text)  # "Tea · 08:00"
    text = re.sub(r"\s*\(\d+/\d+\)\s*$", "", text)  # "Grip (1/3)"
    text = unicodedata.normalize("NFKD", text)
    text = "".join(c for c in text if not unicodedata.combining(c))
    return " ".join(text.casefold().replace("'", " ").replace("’", " ").split())


class RitualsIntentError(intent.IntentHandleError):
    """An error whose message is spoken back."""

    def __init__(self, intent_obj: intent.Intent, key: str, **values: Any) -> None:
        """Build the spoken message."""
        super().__init__(_texts(intent_obj)[key].format(**values), key)


def _todo_entity_id(hass: HomeAssistant, manager: RitualsManager) -> str | None:
    return er.async_get(hass).async_get_entity_id(
        "todo", DOMAIN, f"{manager.entry.entry_id}_today_list")


def _person_name(hass: HomeAssistant, manager: RitualsManager) -> str:
    state = hass.states.get(manager.person_entity_id)
    return state.name if state else manager.entry.title


def _managers(hass: HomeAssistant, intent_obj: intent.Intent,
              person: str | None) -> list[RitualsManager]:
    """People reachable by this assistant, the asked one or the speaker first."""
    managers: list[RitualsManager] = []
    for entry in hass.config_entries.async_entries(DOMAIN):
        if entry.state is not ConfigEntryState.LOADED:
            continue
        manager: RitualsManager = entry.runtime_data
        if intent_obj.assistant:
            entity_id = _todo_entity_id(hass, manager)
            if entity_id is None or not async_should_expose(
                    hass, intent_obj.assistant, entity_id):
                continue
        managers.append(manager)
    if person:
        key = _norm(person)
        chosen = [
            m for m in managers
            if key in (_norm(_person_name(hass, m)), _norm(m.entry.title),
                       _norm(m.person_entity_id.split(".", 1)[-1].replace("_", " ")))
        ]
        if not chosen:
            raise RitualsIntentError(intent_obj, "err_person", person=person)
        return chosen
    user_id = intent_obj.context.user_id
    if user_id:
        mine = [
            m for m in managers
            if (state := hass.states.get(m.person_entity_id))
            and state.attributes.get("user_id") == user_id
        ]
        if mine:
            return mine
    return managers


@dataclass(slots=True)
class _Target:
    manager: RitualsManager
    ritual_id: str

    @property
    def cfg(self) -> RitualConfig:
        return self.manager.rituals[self.ritual_id]


def _find(hass: HomeAssistant, intent_obj: intent.Intent, slots: dict) -> _Target:
    """The ritual named in the request, among the reachable ones."""
    name = slots[SLOT_NAME]["value"]
    person = slots.get(SLOT_PERSON, {}).get("value")
    pool = [
        _Target(m, rid)
        for m in _managers(hass, intent_obj, person)
        for rid, cfg in m.rituals.items()
        if cfg.assist and not cfg.is_marker and m.is_enabled(rid)
    ]
    key = _norm(name)
    matches = [t for t in pool if _norm(t.cfg.name) == key]
    if not matches and key:
        matches = [t for t in pool if key in _norm(t.cfg.name)
                   or _norm(t.cfg.name) in key]
    if not matches:
        raise RitualsIntentError(intent_obj, "err_ritual", name=name)
    if len(matches) > 1:
        names = [
            t.cfg.name if len({m.manager for m in matches}) == 1
            else f"{t.cfg.name} ({_person_name(hass, t.manager)})"
            for t in matches
        ]
        raise RitualsIntentError(intent_obj, "err_ambiguous", name=name,
                                 names=", ".join(names))
    return matches[0]


def _current(intent_obj: intent.Intent, target: _Target) -> Occurrence:
    occ = target.manager.current_for_ritual(target.ritual_id)
    if occ is None:
        raise RitualsIntentError(intent_obj, "err_nothing_open", name=target.cfg.name)
    return occ


def _speak(intent_obj: intent.Intent, text: str) -> intent.IntentResponse:
    response = intent_obj.create_response()
    response.async_set_speech(text)
    return response


def _hhmm(moment: Any) -> str:
    return f"{dt_util.as_local(moment):%H:%M}"


class _RitualsIntent(intent.IntentHandler):
    """Common slots: the ritual name and an optional person."""

    platforms = {"todo"}  # noqa: RUF012  # offered to agents when a to-do list is exposed

    @property
    def slot_schema(self) -> dict | None:
        """Ritual name and optional person."""
        return {
            vol.Required(SLOT_NAME, description=_NAME_HELP): intent.non_empty_string,
            vol.Optional(SLOT_PERSON, description=_PERSON_HELP): intent.non_empty_string,
        }


class CompleteIntent(_RitualsIntent):
    """Mark the current occurrence of a ritual done."""

    intent_type = INTENT_COMPLETE
    description = (
        "Marks a ritual of the Rituals integration (habit, medication, "
        "exercise, routine) as done for now. Use it instead of completing "
        "the Rituals to-do item."
    )

    async def async_handle(self, intent_obj: intent.Intent) -> intent.IntentResponse:
        """Tick the ritual."""
        slots = self.async_validate_slots(intent_obj.slots)
        target = _find(intent_obj.hass, intent_obj, slots)
        if not target.cfg.track:
            raise RitualsIntentError(intent_obj, "err_not_tracked", name=target.cfg.name)
        occ = _current(intent_obj, target)
        target.manager.async_complete(occ.id)
        texts = _texts(intent_obj)
        after = target.manager.find(occ.id)
        if after.quota:
            return _speak(intent_obj, texts["done_count"].format(
                name=target.cfg.name, count=after.count, target=after.target))
        return _speak(intent_obj, texts["done"].format(name=target.cfg.name))


class SkipIntent(_RitualsIntent):
    """Skip the current occurrence of a ritual."""

    intent_type = INTENT_SKIP
    description = (
        "Skips a ritual of the Rituals integration for now (not done on "
        "purpose, e.g. rest day)."
    )

    async def async_handle(self, intent_obj: intent.Intent) -> intent.IntentResponse:
        """Skip the ritual."""
        slots = self.async_validate_slots(intent_obj.slots)
        target = _find(intent_obj.hass, intent_obj, slots)
        if not target.cfg.track:
            raise RitualsIntentError(intent_obj, "err_not_tracked", name=target.cfg.name)
        occ = _current(intent_obj, target)
        target.manager.async_skip(occ.id)
        return _speak(intent_obj, _texts(intent_obj)["skipped"].format(
            name=target.cfg.name))


class SnoozeIntent(_RitualsIntent):
    """Postpone the reminder of a ritual."""

    intent_type = INTENT_SNOOZE
    description = "Postpones the reminder of a ritual of the Rituals integration."

    @property
    def slot_schema(self) -> dict | None:
        """Name, person and minutes."""
        return {
            **(super().slot_schema or {}),
            vol.Optional(SLOT_MINUTES, description="Delay in minutes"): vol.All(
                vol.Coerce(int), vol.Range(min=1, max=1440)),
        }

    async def async_handle(self, intent_obj: intent.Intent) -> intent.IntentResponse:
        """Snooze the ritual."""
        slots = self.async_validate_slots(intent_obj.slots)
        target = _find(intent_obj.hass, intent_obj, slots)
        occ = _current(intent_obj, target)
        minutes = slots.get(SLOT_MINUTES, {}).get("value") or int(
            target.manager.entry.options.get(CONF_SNOOZE_MINUTES, DEFAULT_SNOOZE_MINUTES))
        target.manager.async_snooze(occ.id, minutes)
        until = dt_util.now() + timedelta(minutes=minutes)
        return _speak(intent_obj, _texts(intent_obj)["snoozed"].format(
            name=target.cfg.name, time=_hhmm(until)))


class RestockIntent(_RitualsIntent):
    """Add a new box to the stock of an intake."""

    intent_type = INTENT_RESTOCK
    description = (
        "Adds a quantity (a new box, pills...) to the stock of an intake "
        "followed by the Rituals integration."
    )

    @property
    def slot_schema(self) -> dict | None:
        """Name, person and quantity."""
        return {
            **(super().slot_schema or {}),
            vol.Required(SLOT_QUANTITY, description="Quantity added"): vol.All(
                vol.Coerce(float), vol.Range(min=0, min_included=False)),
        }

    async def async_handle(self, intent_obj: intent.Intent) -> intent.IntentResponse:
        """Restock the intake."""
        slots = self.async_validate_slots(intent_obj.slots)
        target = _find(intent_obj.hass, intent_obj, slots)
        if not target.cfg.has_stock:
            raise RitualsIntentError(intent_obj, "err_no_stock", name=target.cfg.name)
        target.manager.async_restock(target.ritual_id, slots[SLOT_QUANTITY]["value"])
        status = target.manager.stock(target.ritual_id) or {}
        return _speak(intent_obj, _clean(_texts(intent_obj)["restocked"].format(
            name=target.cfg.name, quantity=_num(status.get("quantity")),
            unit=target.cfg.stock_unit or "")))


def _num(value: Any) -> str:
    if isinstance(value, float) and value.is_integer():
        return str(int(value))
    return str(value)


def _clean(text: str) -> str:
    """Drop the gap of an empty unit."""
    return re.sub(r"\s+([,.])", r"\1", re.sub(r" {2,}", " ", text))


class StatusIntent(intent.IntentHandler):
    """What is left today or planned tomorrow, or how one ritual is going."""

    intent_type = INTENT_STATUS
    description = (
        "Tells what is left to do today in the Rituals integration (or what "
        "is planned tomorrow), with today's progress and the week's rate; with "
        "a ritual name, tells its state, streak, next time and stock."
    )
    platforms = {"todo"}  # noqa: RUF012

    @property
    def slot_schema(self) -> dict | None:
        """Optional ritual name, person and day."""
        return {
            vol.Optional(SLOT_NAME, description=_NAME_HELP): intent.non_empty_string,
            vol.Optional(SLOT_PERSON, description=_PERSON_HELP): intent.non_empty_string,
            vol.Optional(SLOT_DAY, description="today (default) or tomorrow"): vol.In(
                ["today", "tomorrow"]),
        }

    async def async_handle(self, intent_obj: intent.Intent) -> intent.IntentResponse:
        """Answer the question."""
        hass = intent_obj.hass
        slots = self.async_validate_slots(intent_obj.slots)
        if SLOT_NAME in slots:
            return _speak(intent_obj, self._ritual(intent_obj, _find(hass, intent_obj, slots)))
        managers = _managers(hass, intent_obj, slots.get(SLOT_PERSON, {}).get("value"))
        tomorrow = slots.get(SLOT_DAY, {}).get("value") == "tomorrow"
        parts = []
        for manager in managers:
            text = (self._tomorrow if tomorrow else self._today)(intent_obj, manager)
            if len(managers) > 1:
                text = _texts(intent_obj)["person"].format(
                    person=_person_name(hass, manager), text=text)
            parts.append(text)
        return _speak(intent_obj, " ".join(parts))

    @staticmethod
    def _item(texts: dict[str, str], manager: RitualsManager, occ: Occurrence) -> str:
        name = manager.rituals[occ.ritual_id].name
        if occ.quota:
            return f"{name} ({occ.count}/{occ.target})"
        return texts["at"].format(name=name, time=_hhmm(occ.effective_due))

    @staticmethod
    def _visible(manager: RitualsManager, occs: list[Occurrence]) -> list[Occurrence]:
        return [o for o in occs if manager.rituals[o.ritual_id].assist
                and not manager.rituals[o.ritual_id].is_marker]

    def _today(self, intent_obj: intent.Intent, manager: RitualsManager) -> str:
        texts = _texts(intent_obj)
        occs = self._visible(manager, manager.today())
        left = [o for o in occs if o.is_open]
        tracked = [o for o in occs if o.tracked and o.state is not OccurrenceState.SKIPPED]
        done = [o for o in tracked if not o.is_open]
        out = [
            texts["left"].format(items=", ".join(
                self._item(texts, manager, o) for o in left))
            if left else texts["all_done"]
        ]
        if tracked:
            out.append(texts["progress"].format(done=len(done), total=len(tracked)))
        rate = schedule.completion_rate(manager.week())
        if rate is not None:
            out.append(texts["week"].format(rate=round(rate)))
        return " ".join(out)

    def _tomorrow(self, intent_obj: intent.Intent, manager: RitualsManager) -> str:
        texts = _texts(intent_obj)
        occs = self._visible(manager, manager.day(dt_util.now().date() + timedelta(days=1)))
        if not occs:
            return texts["tomorrow_none"]
        return texts["tomorrow"].format(items=", ".join(
            self._item(texts, manager, o) for o in occs))

    @staticmethod
    def _ritual(intent_obj: intent.Intent, target: _Target) -> str:
        texts = _texts(intent_obj)
        cal = calendar_texts(intent_obj.language)
        manager, cfg = target.manager, target.cfg
        occs = [o for o in manager.today() if o.ritual_id == target.ritual_id]
        out = []
        if occs:
            occ = next((o for o in occs if o.is_open), occs[-1])
            if occ.quota:
                state = (cal["quota_week"] if occ.quota.value == "week"
                         else cal["quota_day"]).format(count=occ.count, target=occ.target)
            else:
                state = _state(cal, occ)
            out.append(texts["state"].format(name=cfg.name, state=state.lower()))
        if cfg.track and (days := manager.streak(target.ritual_id)):
            out.append(texts["streak"].format(days=days))
        if (nxt := manager.next_due(target.ritual_id)) is not None:
            local = dt_util.as_local(nxt)
            when = (f"{local:%H:%M}" if local.date() == dt_util.now().date()
                    else f"{local:%d/%m %H:%M}")
            out.append(texts["next"].format(when=when))
        if (stock := manager.stock(target.ritual_id)) and stock.get("quantity") is not None:
            out.append(_clean(texts["stock"].format(
                quantity=_num(stock["quantity"]), unit=cfg.stock_unit or "",
                days=stock.get("days_left") if stock.get("days_left") is not None else "?")))
        return " ".join(out) or texts["err_nothing_open"].format(name=cfg.name)


def _state(cal: dict[str, str], occ: Occurrence) -> str:
    """State of one timed occurrence, as the calendar words it."""
    if occ.state is OccurrenceState.DONE and occ.done_at:
        return cal["done"].format(time=_hhmm(occ.done_at))
    if occ.state is OccurrenceState.PARTIAL and occ.done_at:
        return cal["partial"].format(time=_hhmm(occ.done_at))
    if occ.state is OccurrenceState.SNOOZED and occ.snoozed_until:
        return cal["snoozed"].format(time=_hhmm(occ.snoozed_until))
    return cal.get(occ.state.value, cal["pending"]).format(time="")


async def async_setup_intents(hass: HomeAssistant) -> None:
    """Register the intents (called by the intent integration)."""
    for handler in (CompleteIntent(), SkipIntent(), SnoozeIntent(),
                    StatusIntent(), RestockIntent()):
        intent.async_register(hass, handler)
