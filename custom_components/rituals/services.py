"""Services: complete, skip, snooze."""

from __future__ import annotations

from collections.abc import Callable

import voluptuous as vol
from homeassistant.config_entries import ConfigEntryState
from homeassistant.core import HomeAssistant, ServiceCall, callback
from homeassistant.exceptions import ServiceValidationError
from homeassistant.helpers import config_validation as cv
from homeassistant.helpers import device_registry as dr

from .const import (
    ATTR_MINUTES,
    ATTR_OCCURRENCE_ID,
    ATTR_PERSON_ENTRY,
    ATTR_RITUAL,
    DOMAIN,
    SERVICE_COMPLETE,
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


def _managers(hass: HomeAssistant) -> list[RitualsManager]:
    return [
        entry.runtime_data
        for entry in hass.config_entries.async_entries(DOMAIN)
        if entry.state is ConfigEntryState.LOADED
    ]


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
