"""Services: occurrences (complete, skip, snooze) and workout sessions."""

from __future__ import annotations

import csv
import io
import json
from collections.abc import Callable
from typing import Any

import voluptuous as vol
from homeassistant.config_entries import ConfigEntryState
from homeassistant.core import (
    HomeAssistant,
    ServiceCall,
    ServiceResponse,
    SupportsResponse,
    callback,
)
from homeassistant.exceptions import ServiceValidationError
from homeassistant.helpers import config_validation as cv
from homeassistant.helpers import device_registry as dr

from .const import (
    ATTR_ACCEPT,
    ATTR_EXERCISE,
    ATTR_EXERCISES,
    ATTR_FORMAT,
    ATTR_LOAD,
    ATTR_MINUTES,
    ATTR_MODE,
    ATTR_OCCURRENCE_ID,
    ATTR_PERSON_ENTRY,
    ATTR_PROGRAM,
    ATTR_QUANTITY,
    ATTR_RITUAL,
    ATTR_SINCE,
    DOMAIN,
    EVENT_PROGRESSION_PROPOSED,
    SERVICE_ACCEPT_PROGRESSION,
    SERVICE_COMPLETE,
    SERVICE_EXPORT,
    SERVICE_IMPORT_PROGRAM,
    SERVICE_LOG_SESSION,
    SERVICE_RESTOCK,
    SERVICE_SET_LOAD,
    SERVICE_SKIP,
    SERVICE_SNOOZE,
)
from .manager import RitualsManager

BASE_SCHEMA = {
    vol.Optional(ATTR_PERSON_ENTRY): cv.string,
    vol.Optional(ATTR_RITUAL): cv.string,  # device id of a ritual
    vol.Optional(ATTR_OCCURRENCE_ID): cv.string,
}
SNOOZE_SCHEMA = {
    **BASE_SCHEMA,
    vol.Optional(ATTR_MINUTES, default=30): vol.All(vol.Coerce(int), vol.Range(1, 1440)),
}


def _program(value: Any) -> Any:
    """Accept a program as an object or as JSON text."""
    if isinstance(value, str):
        try:
            return json.loads(value)
        except ValueError as err:
            raise vol.Invalid(f"invalid JSON: {err}") from err
    return value


IMPORT_SCHEMA = vol.Schema(
    {vol.Required(ATTR_RITUAL): cv.string, vol.Required(ATTR_PROGRAM): _program}
)
LOG_SESSION_SCHEMA = vol.Schema(
    {
        vol.Required(ATTR_RITUAL): cv.string,
        vol.Optional(ATTR_OCCURRENCE_ID): cv.string,
        vol.Required(ATTR_EXERCISES): [
            vol.Schema(
                {
                    vol.Required(ATTR_EXERCISE): cv.string,
                    # One number per set, or [left, right] for a per-side exercise.
                    vol.Required("reps"): [vol.Any(
                        vol.All(vol.Coerce(int), vol.Range(0, 10000)),
                        vol.All([vol.All(vol.Coerce(int), vol.Range(0, 10000))],
                                vol.Length(min=1, max=2)),
                    )],
                    vol.Optional(ATTR_LOAD): vol.Any(vol.Coerce(float), cv.string),
                }
            )
        ],
    }
)
DECIDE_SCHEMA = vol.Schema(
    {
        vol.Required(ATTR_RITUAL): cv.string,
        vol.Required(ATTR_EXERCISE): cv.string,
        vol.Optional(ATTR_ACCEPT, default=True): cv.boolean,
    }
)
SET_LOAD_SCHEMA = vol.Schema(
    {
        vol.Required(ATTR_RITUAL): cv.string,
        vol.Required(ATTR_EXERCISE): cv.string,
        vol.Required(ATTR_LOAD): vol.Any(vol.Coerce(float), cv.string),
        vol.Optional(ATTR_SINCE): cv.date,
    }
)
RESTOCK_SCHEMA = vol.Schema(
    {
        vol.Required(ATTR_RITUAL): cv.string,
        vol.Required(ATTR_QUANTITY): vol.All(vol.Coerce(float), vol.Range(min=0)),
        vol.Optional(ATTR_MODE, default="add"): vol.In(["add", "set"]),
    }
)
EXPORT_SCHEMA = vol.Schema(
    {
        vol.Required(ATTR_PERSON_ENTRY): cv.string,
        vol.Optional(ATTR_FORMAT, default="json"): vol.In(["json", "csv"]),
    }
)


def _managers(hass: HomeAssistant) -> list[RitualsManager]:
    return [
        entry.runtime_data
        for entry in hass.config_entries.async_entries(DOMAIN)
        if entry.state is ConfigEntryState.LOADED
    ]


def _ritual(hass: HomeAssistant, device_id: str) -> tuple[RitualsManager, str]:
    """Manager and ritual id of a ritual device."""
    device = dr.async_get(hass).async_get(device_id)
    ritual_id = next(
        (ident for dom, ident in (device.identifiers if device else ()) if dom == DOMAIN),
        None,
    )
    for manager in _managers(hass):
        if ritual_id in manager.rituals:
            return manager, ritual_id
    raise ServiceValidationError(translation_domain=DOMAIN, translation_key="unknown_ritual")


def _person(hass: HomeAssistant, entry_id: str) -> RitualsManager:
    for manager in _managers(hass):
        if manager.entry.entry_id == entry_id:
            return manager
    raise ServiceValidationError(translation_domain=DOMAIN, translation_key="unknown_person")


def _csv(data: dict[str, Any]) -> str:
    """Sessions then occurrences, one row each."""
    out = io.StringIO()
    writer = csv.writer(out)
    writer.writerow(["kind", "date", "ritual", "exercise", "load", "reps", "state"])
    names = data["rituals"]
    for ritual_id, exercises in data["exercises"].items():
        for exercise_id, state in exercises.items():
            for entry in state.get("history", []):
                writer.writerow(
                    ["session", entry["date"], names.get(ritual_id, ritual_id), exercise_id,
                     entry.get("load"), " ".join(str(r) for r in entry["reps"]), ""]
                )
    for occ_id, record in sorted(data["occurrences"].items()):
        ritual_id, _, key = occ_id.partition(":")
        writer.writerow(
            ["occurrence", key, names.get(ritual_id, ritual_id), "", "", "",
             record.get("state", "")]
        )
    return out.getvalue()


def _resolve(hass: HomeAssistant, call: ServiceCall) -> list[tuple[RitualsManager, str]]:
    """Return (manager, occurrence id) pairs targeted by a call."""
    managers = _managers(hass)
    if occ_id := call.data.get(ATTR_OCCURRENCE_ID):
        ritual_id = occ_id.split(":", 1)[0]
        for manager in managers:
            if ritual_id in manager.rituals:
                return [(manager, occ_id)]
        raise ServiceValidationError(
            translation_domain=DOMAIN,
            translation_key="unknown_occurrence",
            translation_placeholders={"occurrence": occ_id},
        )
    if device_id := call.data.get(ATTR_RITUAL):
        device = dr.async_get(hass).async_get(device_id)
        ritual_id = next(
            (ident for dom, ident in (device.identifiers if device else ()) if dom == DOMAIN),
            None,
        )
        for manager in managers:
            if ritual_id in manager.rituals:
                occ = manager.current_for_ritual(ritual_id)
                if occ is None:
                    raise ServiceValidationError(
                        translation_domain=DOMAIN, translation_key="nothing_due"
                    )
                return [(manager, occ.id)]
        raise ServiceValidationError(
            translation_domain=DOMAIN, translation_key="unknown_ritual"
        )
    if entry_id := call.data.get(ATTR_PERSON_ENTRY):
        targets = [m for m in managers if m.entry.entry_id == entry_id]
        if not targets:
            raise ServiceValidationError(
                translation_domain=DOMAIN, translation_key="unknown_person"
            )
        due = targets[0].due_now()
        if not due:
            raise ServiceValidationError(
                translation_domain=DOMAIN, translation_key="nothing_due"
            )
        return [(targets[0], occ.id) for occ in due]
    raise ServiceValidationError(translation_domain=DOMAIN, translation_key="no_target")


@callback
def async_setup_services(hass: HomeAssistant) -> None:
    """Register services."""

    def handler(action: Callable[[RitualsManager, str, ServiceCall], None]):
        async def _handle(call: ServiceCall) -> None:
            for manager, occ_id in _resolve(hass, call):
                action(manager, occ_id, call)

        return _handle

    hass.services.async_register(
        DOMAIN, SERVICE_COMPLETE,
        handler(lambda m, o, c: m.async_complete(o)),
        schema=vol.Schema(BASE_SCHEMA),
    )
    hass.services.async_register(
        DOMAIN, SERVICE_SKIP,
        handler(lambda m, o, c: m.async_skip(o)),
        schema=vol.Schema(BASE_SCHEMA),
    )
    hass.services.async_register(
        DOMAIN, SERVICE_SNOOZE,
        handler(lambda m, o, c: m.async_snooze(o, c.data[ATTR_MINUTES])),
        schema=vol.Schema(SNOOZE_SCHEMA),
    )

    async def import_program(call: ServiceCall) -> ServiceResponse:
        manager, ritual_id = _ritual(hass, call.data[ATTR_RITUAL])
        had_program = manager.program(ritual_id) is not None
        program = manager.async_import_program(ritual_id, call.data[ATTR_PROGRAM])
        # Exercise sensors are created at setup: reload to add or remove them.
        hass.config_entries.async_schedule_reload(manager.entry.entry_id)
        return {
            "name": program["name"],
            "exercises": [e["id"] for b in program["blocks"] for e in b["exercises"]],
            "replaced": had_program,
        }

    async def log_session(call: ServiceCall) -> ServiceResponse:
        manager, ritual_id = _ritual(hass, call.data[ATTR_RITUAL])
        proposals = manager.async_log_session(
            ritual_id, call.data[ATTR_EXERCISES], call.data.get(ATTR_OCCURRENCE_ID)
        )
        for proposal in proposals:
            hass.bus.async_fire(
                EVENT_PROGRESSION_PROPOSED,
                {"config_entry_id": manager.entry.entry_id, "ritual": ritual_id, **proposal},
            )
        return {"proposals": proposals}

    async def accept_progression(call: ServiceCall) -> ServiceResponse:
        manager, ritual_id = _ritual(hass, call.data[ATTR_RITUAL])
        decided = manager.async_decide(
            ritual_id, call.data[ATTR_EXERCISE], call.data[ATTR_ACCEPT]
        )
        return {"accepted": call.data[ATTR_ACCEPT], **(decided or {})}

    async def set_load(call: ServiceCall) -> None:
        manager, ritual_id = _ritual(hass, call.data[ATTR_RITUAL])
        manager.async_set_load(
            ritual_id, call.data[ATTR_EXERCISE], call.data[ATTR_LOAD], call.data.get(ATTR_SINCE)
        )

    async def restock(call: ServiceCall) -> None:
        manager, ritual_id = _ritual(hass, call.data[ATTR_RITUAL])
        manager.async_restock(ritual_id, call.data[ATTR_QUANTITY], call.data[ATTR_MODE])

    async def export(call: ServiceCall) -> ServiceResponse:
        data = _person(hass, call.data[ATTR_PERSON_ENTRY]).export()
        if call.data[ATTR_FORMAT] == "csv":
            return {"csv": _csv(data)}
        return data

    hass.services.async_register(
        DOMAIN, SERVICE_IMPORT_PROGRAM, import_program, schema=IMPORT_SCHEMA,
        supports_response=SupportsResponse.OPTIONAL,
    )
    hass.services.async_register(
        DOMAIN, SERVICE_LOG_SESSION, log_session, schema=LOG_SESSION_SCHEMA,
        supports_response=SupportsResponse.OPTIONAL,
    )
    hass.services.async_register(
        DOMAIN, SERVICE_ACCEPT_PROGRESSION, accept_progression, schema=DECIDE_SCHEMA,
        supports_response=SupportsResponse.OPTIONAL,
    )
    hass.services.async_register(DOMAIN, SERVICE_SET_LOAD, set_load, schema=SET_LOAD_SCHEMA)
    hass.services.async_register(DOMAIN, SERVICE_RESTOCK, restock, schema=RESTOCK_SCHEMA)
    hass.services.async_register(
        DOMAIN, SERVICE_EXPORT, export, schema=EXPORT_SCHEMA,
        supports_response=SupportsResponse.ONLY,
    )
