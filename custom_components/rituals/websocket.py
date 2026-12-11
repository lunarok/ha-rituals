"""Websocket API used by the panel and the card.

Every command is limited to the people the connected user may see: the person
linked to their account, or everyone for an administrator.
"""

from __future__ import annotations

import json
from datetime import timedelta
from pathlib import Path
from typing import Any

import voluptuous as vol
from homeassistant.components import websocket_api
from homeassistant.config_entries import ConfigEntryState
from homeassistant.core import HomeAssistant, callback
from homeassistant.exceptions import HomeAssistantError, ServiceValidationError
from homeassistant.util import dt as dt_util

from .const import CONF_SNOOZE_MINUTES, DEFAULT_SNOOZE_MINUTES, DOMAIN
from .engine import program as prog
from .engine import schedule
from .engine import session as session_engine
from .engine import stats as stats_engine
from .engine.levels import level_names
from .engine.model import Occurrence, QuotaPeriod
from .engine.texts import LANGUAGES
from .frontend import DATA_FRONTEND
from .manager import RitualsManager

I18N = Path(__file__).parent / "www" / "i18n"
HISTORY_MAX_DAYS = 400


@callback
def async_register_websocket(hass: HomeAssistant) -> None:
    """Register the commands."""
    for command in (
        ws_persons, ws_strings, ws_today, ws_week, ws_history, ws_subscribe,
        ws_action, ws_session, ws_log_session, ws_decide, ws_import_program,
        ws_validate_program, ws_set_load, ws_restock, ws_stats, ws_export,
    ):
        websocket_api.async_register_command(hass, command)


# -- access -----------------------------------------------------------------


def _visible(hass: HomeAssistant, connection: websocket_api.ActiveConnection
             ) -> list[RitualsManager]:
    user = connection.user
    result = []
    for entry in hass.config_entries.async_entries(DOMAIN):
        if entry.state is not ConfigEntryState.LOADED:
            continue
        manager: RitualsManager = entry.runtime_data
        person = hass.states.get(manager.person_entity_id)
        own = person is not None and person.attributes.get("user_id") == user.id
        if own or user.is_admin:
            result.append(manager)
    return result


def _manager(hass: HomeAssistant, connection: websocket_api.ActiveConnection,
             entry_id: str) -> RitualsManager:
    for manager in _visible(hass, connection):
        if manager.entry.entry_id == entry_id:
            return manager
    raise HomeAssistantError("unknown or forbidden person")


def _wrap(handler):
    """Turn validation errors into websocket errors."""

    async def run(hass, connection, msg):
        try:
            result = handler(hass, connection, msg)
            if hasattr(result, "__await__"):
                result = await result
        except ServiceValidationError as err:
            details = (err.translation_placeholders or {}).get("errors")
            connection.send_error(msg["id"], "invalid",
                                  details or str(err.translation_key or err))
            return
        except HomeAssistantError as err:
            connection.send_error(msg["id"], "forbidden", str(err))
            return
        connection.send_result(msg["id"], result)

    return run


# -- serialization ----------------------------------------------------------


def occurrence_dict(manager: RitualsManager, occ: Occurrence) -> dict[str, Any]:
    """An occurrence with what the frontend needs to show it."""
    cfg = manager.rituals[occ.ritual_id]
    now = dt_util.now()
    return {
        "id": occ.id,
        "ritual_id": occ.ritual_id,
        "name": cfg.name,
        "kind": cfg.kind.value,
        "day": occ.day.isoformat(),
        "due": occ.effective_due.isoformat(),
        "timed": occ.quota is None,
        "state": occ.state.value,
        "quota": occ.quota.value if occ.quota else None,
        "count": occ.count,
        "target": occ.target,
        "done_today": occ.quota is QuotaPeriod.WEEK
        and dt_util.now().date() in occ.days_done,
        "tracked": occ.tracked,
        "dose": cfg.dose,
        "instructions": cfg.instructions,
        "duration": cfg.duration,
        "link": cfg.link,
        "has_program": manager.program(occ.ritual_id) is not None,
        "stock": manager.stock(occ.ritual_id),
        "snooze_minutes": _snooze_minutes(manager),
        "hint": _hint(occ, now),
        "marker": cfg.is_marker,
        "tight": occ.tight,
        "left": max(0, occ.target - occ.count) if occ.quota else None,
        "days_left": schedule.days_left_in_week(now.date())
        if occ.quota is QuotaPeriod.WEEK else None,
    }


def _hint(occ: Occurrence, now) -> str | None:
    """Indicative time of a quota: the weekly hint, or the next daily reminder."""
    if occ.quota is QuotaPeriod.WEEK:
        return occ.due.strftime("%H:%M")
    if occ.quota is QuotaPeriod.DAY:
        reminders = sorted(occ.reminders or ())
        upcoming = [r for r in reminders if r >= now] or (
            reminders if occ.day != now.date() else [])
        return upcoming[0].strftime("%H:%M") if upcoming else None
    return None


def _snooze_minutes(manager: RitualsManager) -> int:
    return int(manager.entry.options.get(CONF_SNOOZE_MINUTES, DEFAULT_SNOOZE_MINUTES))


def _rituals(manager: RitualsManager) -> list[dict[str, Any]]:
    result = []
    for rid, cfg in manager.rituals.items():
        program = manager.program(rid)
        row = {
            "id": rid,
            "name": cfg.name,
            "kind": cfg.kind.value,
            "rhythm": cfg.rhythm.kind.value,
            "enabled": manager.is_enabled(rid),
            "tracked": cfg.track,
            "has_program": program is not None,
            "streak": manager.streak(rid) if cfg.track else None,
        }
        if program is not None:
            row["notes"] = program.get("notes")
            row["loads"] = [_load_row(manager, rid, exercise) for exercise in prog.exercises(program)]
        result.append(row)
    return result


def _load_row(manager: RitualsManager, ritual_id: str, exercise: dict[str, Any]) -> dict[str, Any]:
    """Current load of an exercise, for the Sessions tab."""
    state = manager.exercise_state(ritual_id, exercise["id"])
    load = exercise["load"]
    return {
        "id": exercise["id"], "name": exercise["name"], "type": load["type"],
        "unit": load.get("unit"), "load": state.get("load"),
        "at_top": prog.top_streak(exercise, state),
        "needed": int(exercise.get("progression", {}).get("sessions_at_top", 2)),
        "proposal": bool(state.get("proposal")),
    }


# -- commands ---------------------------------------------------------------


@websocket_api.websocket_command({vol.Required("type"): "rituals/persons"})
@websocket_api.async_response
@_wrap
async def ws_persons(hass, connection, msg):
    """People the user may see; ``self`` marks their own."""
    result = []
    for manager in _visible(hass, connection):
        person = hass.states.get(manager.person_entity_id)
        result.append({
            "entry_id": manager.entry.entry_id,
            "name": manager.entry.title,
            "person": manager.person_entity_id,
            "self": bool(person and person.attributes.get("user_id") == connection.user.id),
        })
    return {
        "persons": result,
        "admin": connection.user.is_admin,
        # Files version served now: a page loaded before an update compares it
        # with its own and offers to reload.
        "version": hass.data.get(DATA_FRONTEND, {}).get("version"),
    }


def _load_strings(language: str) -> dict[str, str]:
    base = json.loads((I18N / "en.json").read_text(encoding="utf-8"))
    lang = language.split("-")[0].lower()
    if lang != "en" and lang in LANGUAGES:
        base.update(json.loads((I18N / f"{lang}.json").read_text(encoding="utf-8")))
    return base


@websocket_api.websocket_command(
    {vol.Required("type"): "rituals/strings", vol.Optional("language", default="en"): str}
)
@websocket_api.async_response
@_wrap
async def ws_strings(hass, connection, msg):
    """Interface texts in the user's language (English fallback)."""
    return await hass.async_add_executor_job(_load_strings, msg["language"])


@websocket_api.websocket_command(
    {vol.Required("type"): "rituals/today", vol.Required("entry_id"): str,
     vol.Optional("offset", default=0): vol.All(int, vol.Range(0, 1))}
)
@websocket_api.async_response
@_wrap
async def ws_today(hass, connection, msg):
    """Occurrences of the day (``offset`` 1: tomorrow, no rate yet)."""
    manager = _manager(hass, connection, msg["entry_id"])
    day = dt_util.now().date() + timedelta(days=msg["offset"])
    occs = manager.day(day)
    return {
        "date": day.isoformat(),
        "rate": None if msg["offset"] else schedule.completion_rate(
            [o for o in occs if o.tracked], day),
        "items": [occurrence_dict(manager, o) for o in occs],
        "rituals": _rituals(manager),
    }


@websocket_api.websocket_command(
    {vol.Required("type"): "rituals/week", vol.Required("entry_id"): str,
     vol.Optional("offset", default=0): vol.All(int, vol.Range(-104, 0))}
)
@websocket_api.async_response
@_wrap
async def ws_week(hass, connection, msg):
    """A week grid: ritual × day, plus weekly quotas."""
    manager = _manager(hass, connection, msg["entry_id"])
    today = dt_util.now().date()
    start = schedule.week_start(today) + timedelta(weeks=msg["offset"])
    end = start + timedelta(days=6)
    occs = list(manager.between(start, end))
    past = [o for o in occs if o.day <= today and o.tracked]
    return {
        "start": start.isoformat(),
        "days": [(start + timedelta(days=i)).isoformat() for i in range(7)],
        "rate": schedule.completion_rate(past),
        "items": [occurrence_dict(manager, o) for o in occs],
        "rituals": _rituals(manager),
    }


@websocket_api.websocket_command(
    {vol.Required("type"): "rituals/history", vol.Required("entry_id"): str,
     vol.Optional("days", default=30): vol.All(int, vol.Range(1, HISTORY_MAX_DAYS))}
)
@websocket_api.async_response
@_wrap
async def ws_history(hass, connection, msg):
    """Past occurrences, newest first."""
    manager = _manager(hass, connection, msg["entry_id"])
    today = dt_util.now().date()
    start = today - timedelta(days=msg["days"])
    occs = [o for o in manager.between(start, today) if o.day < today or not o.is_open]
    occs.sort(key=lambda o: o.effective_due, reverse=True)
    return {"items": [occurrence_dict(manager, o) for o in occs if o.tracked]}


@websocket_api.websocket_command(
    {vol.Required("type"): "rituals/subscribe", vol.Required("entry_id"): str}
)
@callback
def ws_subscribe(hass, connection, msg):
    """Push an event each time the person's data changes."""
    try:
        manager = _manager(hass, connection, msg["entry_id"])
    except HomeAssistantError as err:
        connection.send_error(msg["id"], "forbidden", str(err))
        return

    @callback
    def changed() -> None:
        connection.send_message(websocket_api.event_message(msg["id"], {"changed": True}))

    connection.subscriptions[msg["id"]] = manager.async_add_listener(changed)
    connection.send_result(msg["id"])


@websocket_api.websocket_command(
    {
        vol.Required("type"): "rituals/action",
        vol.Required("entry_id"): str,
        vol.Required("occurrence_id"): str,
        vol.Required("action"): vol.In(["done", "skip", "snooze", "reopen"]),
        vol.Optional("minutes"): vol.All(int, vol.Range(1, 1440)),
    }
)
@websocket_api.async_response
@_wrap
async def ws_action(hass, connection, msg):
    """Tick, skip, snooze or reopen an occurrence."""
    manager = _manager(hass, connection, msg["entry_id"])
    occ_id, action = msg["occurrence_id"], msg["action"]
    if action == "done":
        manager.async_complete(occ_id)
    elif action == "skip":
        manager.async_skip(occ_id)
    elif action == "snooze":
        manager.async_snooze(occ_id, msg.get("minutes") or _snooze_minutes(manager))
    else:
        manager.async_reopen(occ_id)
    return {}


def _session_dict(manager: RitualsManager, ritual_id: str) -> dict[str, Any]:
    program = manager.program(ritual_id)
    exercises = {}
    if program:
        for exercise in prog.exercises(program):
            state = manager.exercise_state(ritual_id, exercise["id"])
            exercises[exercise["id"]] = {
                **state,
                "sessions_at_load": len(prog.sessions_at_current_load(state)),
                "rest": prog.rest_after(program, exercise["id"]),
            }
    cfg = manager.rituals[ritual_id]
    return {
        "ritual_id": ritual_id,
        "name": cfg.name,
        "instructions": cfg.instructions,
        "program": program,
        "minutes": prog.estimated_minutes(program) if program else None,
        # Steps of the guided session, by rounds (default) or exercise by exercise.
        "plan": session_engine.build_plan(program, "rounds") if program else [],
        "plan_by_exercise": session_engine.build_plan(program, "exercise") if program else [],
        "exercises": exercises,
    }


@websocket_api.websocket_command(
    {vol.Required("type"): "rituals/session", vol.Required("entry_id"): str,
     vol.Required("ritual_id"): str}
)
@websocket_api.async_response
@_wrap
async def ws_session(hass, connection, msg):
    """Program and exercise states of a session ritual."""
    manager = _manager(hass, connection, msg["entry_id"])
    if msg["ritual_id"] not in manager.rituals:
        raise ServiceValidationError(translation_domain=DOMAIN,
                                     translation_key="unknown_ritual")
    return _session_dict(manager, msg["ritual_id"])


@websocket_api.websocket_command(
    {
        vol.Required("type"): "rituals/log_session",
        vol.Required("entry_id"): str,
        vol.Required("ritual_id"): str,
        vol.Optional("occurrence_id"): str,
        vol.Required("exercises"): [
            {vol.Required("exercise"): str, vol.Required("reps"): [vol.Any(int, [int])],
             vol.Optional("load"): vol.Any(float, int, str)}
        ],
    }
)
@websocket_api.async_response
@_wrap
async def ws_log_session(hass, connection, msg):
    """Record a session from the panel."""
    manager = _manager(hass, connection, msg["entry_id"])
    proposals = manager.async_log_session(
        msg["ritual_id"], msg["exercises"], msg.get("occurrence_id")
    )
    return {"proposals": proposals, **_session_dict(manager, msg["ritual_id"])}


@websocket_api.websocket_command(
    {vol.Required("type"): "rituals/decide", vol.Required("entry_id"): str,
     vol.Required("ritual_id"): str, vol.Required("exercise"): str,
     vol.Required("accept"): bool}
)
@websocket_api.async_response
@_wrap
async def ws_decide(hass, connection, msg):
    """Accept or refuse a proposal."""
    manager = _manager(hass, connection, msg["entry_id"])
    manager.async_decide(msg["ritual_id"], msg["exercise"], msg["accept"])
    return _session_dict(manager, msg["ritual_id"])


@websocket_api.websocket_command(
    {vol.Required("type"): "rituals/import_program", vol.Required("entry_id"): str,
     vol.Required("ritual_id"): str, vol.Required("program"): vol.Any(dict, str)}
)
@websocket_api.async_response
@_wrap
async def ws_import_program(hass, connection, msg):
    """Import a program from the panel (object or JSON text)."""
    manager = _manager(hass, connection, msg["entry_id"])
    manager.async_import_program(msg["ritual_id"], _parse_program(msg["program"]))
    hass.config_entries.async_schedule_reload(manager.entry.entry_id)
    return {"ok": True}


def _parse_program(data: Any) -> Any:
    """A program sent as an object or as JSON text."""
    if not isinstance(data, str):
        return data
    try:
        return json.loads(data)
    except ValueError as err:
        raise ServiceValidationError(
            translation_domain=DOMAIN, translation_key="invalid_program",
            translation_placeholders={"errors": str(err)},
        ) from err


@websocket_api.websocket_command(
    {vol.Required("type"): "rituals/validate_program", vol.Required("entry_id"): str,
     vol.Required("ritual_id"): str, vol.Required("program"): vol.Any(dict, str)}
)
@websocket_api.async_response
@_wrap
async def ws_validate_program(hass, connection, msg):
    """Check a program before saving it: errors by field, and warnings."""
    manager = _manager(hass, connection, msg["entry_id"])
    data = msg["program"]
    if isinstance(data, str):
        try:
            data = json.loads(data)
        except ValueError as err:
            return {"valid": False, "warnings": [], "errors": [
                {"path": "", "code": "json", "message": str(err)}]}
    return manager.check_program(msg["ritual_id"], data)


@websocket_api.websocket_command(
    {vol.Required("type"): "rituals/set_load", vol.Required("entry_id"): str,
     vol.Required("ritual_id"): str, vol.Required("exercise"): str,
     vol.Required("load"): vol.Any(float, int, str)}
)
@websocket_api.async_response
@_wrap
async def ws_set_load(hass, connection, msg):
    """Set the current load of an exercise (program editor)."""
    manager = _manager(hass, connection, msg["entry_id"])
    manager.async_set_load(msg["ritual_id"], msg["exercise"], msg["load"])
    return _session_dict(manager, msg["ritual_id"])


@websocket_api.websocket_command(
    {vol.Required("type"): "rituals/restock", vol.Required("entry_id"): str,
     vol.Required("ritual_id"): str,
     vol.Required("quantity"): vol.All(vol.Coerce(float), vol.Range(min=0)),
     vol.Optional("mode", default="add"): vol.In(["add", "set"])}
)
@websocket_api.async_response
@_wrap
async def ws_restock(hass, connection, msg):
    """Add to or set the stock of an intake."""
    manager = _manager(hass, connection, msg["entry_id"])
    manager.async_restock(msg["ritual_id"], msg["quantity"], msg["mode"])
    return {"stock": manager.stock(msg["ritual_id"])}


@websocket_api.websocket_command(
    {vol.Required("type"): "rituals/stats", vol.Required("entry_id"): str,
     vol.Optional("weeks", default=12): vol.All(int, vol.Range(1, 52)),
     vol.Optional("granularity", default="week"): vol.In(["week", "day"]),
     vol.Optional("days", default=30): vol.All(int, vol.Range(7, 92))}
)
@websocket_api.async_response
@_wrap
async def ws_stats(hass, connection, msg):
    """Regularity week by week (or day by day), and the load curve of each exercise.

    Every tracked, active ritual is listed, even with nothing due yet in the
    period; ``since`` is its creation day (periods before it are "not created
    yet", not 0 %).
    """
    manager = _manager(hass, connection, msg["entry_id"])
    today = dt_util.now().date()
    since = {rid: (start.date() if (start := manager.start_of(rid)) else None)
             for rid in manager.rituals}
    if msg["granularity"] == "day":
        days = stats_engine.day_list(today, msg["days"])
        first = days[0]
        occs = [o for o in manager.between(first, today)
                if o.quota is QuotaPeriod.WEEK or not since[o.ritual_id] or o.day >= since[o.ritual_id]]
        rates = stats_engine.daily_rates(occs, days, today)
        periods = rates["days"]
    else:
        starts = stats_engine.week_starts(today, msg["weeks"])
        first = starts[0]
        occs = [o for o in manager.between(first, today)
                if o.quota is QuotaPeriod.WEEK or not since[o.ritual_id] or o.day >= since[o.ritual_id]]
        rates = stats_engine.weekly_rates(occs, starts, today)
        periods = rates["weeks"]
    rituals = [
        {"id": rid, "name": cfg.name, "kind": cfg.kind.value,
         "since": since[rid].isoformat() if since[rid] else None,
         "rates": rates["rituals"].get(rid) or [None] * len(periods),
         "streak": manager.streak(rid)}
        for rid, cfg in manager.rituals.items()
        if cfg.track and manager.is_enabled(rid)
    ]
    sessions = []
    for rid, cfg in manager.rituals.items():
        program = manager.program(rid)
        if not program:
            continue
        exercises = []
        for exercise in prog.exercises(program):
            state = manager.exercise_state(rid, exercise["id"])
            load = exercise["load"]
            exercises.append({
                "id": exercise["id"], "name": exercise["name"], "type": load["type"],
                "unit": load.get("unit"), "levels": level_names(load),
                "current": state.get("load"),
                "points": stats_engine.load_series(exercise, state, first),
            })
        sessions.append({"ritual_id": rid, "name": cfg.name, "exercises": exercises})
    return {"granularity": msg["granularity"], "periods": periods,
            "weeks": rates.get("weeks", []), "overall": rates["overall"],
            "rituals": rituals, "sessions": sessions}


@websocket_api.websocket_command(
    {vol.Required("type"): "rituals/export", vol.Required("entry_id"): str}
)
@websocket_api.async_response
@_wrap
async def ws_export(hass, connection, msg):
    """Everything about a person, as JSON."""
    return _manager(hass, connection, msg["entry_id"]).export()
