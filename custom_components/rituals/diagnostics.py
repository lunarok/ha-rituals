"""Diagnostics: setup, schedule and notification state, without personal text.

Names, doses, instructions, links and the person are redacted: what remains
is enough to understand a scheduling or notification problem.
"""

from __future__ import annotations

from typing import Any

from homeassistant.components.diagnostics import async_redact_data
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.loader import async_get_integration

from .const import (
    CONF_ANCHOR_ENTITY,
    CONF_DOSE,
    CONF_INSTRUCTIONS,
    CONF_LINK,
    CONF_NAME,
    CONF_NOTIFY_SERVICE,
    CONF_PERSON,
    DOMAIN,
)
from .engine import program as prog
from .frontend import DATA_FRONTEND

REDACT = {CONF_NAME, CONF_DOSE, CONF_INSTRUCTIONS, CONF_LINK, CONF_ANCHOR_ENTITY,
          CONF_PERSON, CONF_NOTIFY_SERVICE}


async def async_get_config_entry_diagnostics(hass: HomeAssistant,
                                             entry: ConfigEntry) -> dict[str, Any]:
    """Diagnostics of one person."""
    manager = entry.runtime_data
    integration = await async_get_integration(hass, DOMAIN)
    service = entry.options.get(CONF_NOTIFY_SERVICE)
    domain, _, name = (service or "").partition(".")
    rituals = {}
    for ritual_id, subentry in entry.subentries.items():
        program = manager.program(ritual_id)
        rituals[ritual_id] = {
            "config": async_redact_data(dict(subentry.data), REDACT),
            "enabled": manager.is_enabled(ritual_id),
            "stock": manager.stock(ritual_id),
            "program": None if program is None else {
                "blocks": len(program.get("blocks", [])),
                "exercises": len(list(prog.exercises(program))),
            },
        }
    return {
        "version": str(integration.version),
        "frontend_version": hass.data.get(DATA_FRONTEND, {}).get("version"),
        "entry": {
            "data": async_redact_data(dict(entry.data), REDACT),
            "options": async_redact_data(dict(entry.options), REDACT),
        },
        "notify_service_available": bool(service) and hass.services.has_service(domain, name),
        "rituals": rituals,
        "today": [
            {
                "ritual": occ.ritual_id,
                "due": occ.effective_due.isoformat(),
                "state": occ.state.value,
                "quota": occ.quota.value if occ.quota else None,
                "count": occ.count,
                "target": occ.target,
                "tracked": occ.tracked,
                "tight": occ.tight,
            }
            for occ in manager.today()
        ],
    }
