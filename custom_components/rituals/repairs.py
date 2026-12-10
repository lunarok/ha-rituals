"""Repair issues: what the user has to fix in their setup.

- ``notify_service_missing``: the notification service chosen for a person
  does not exist (phone removed, companion app renamed). Checked once Home
  Assistant has started, and again each time a notification is sent.
- ``legacy_resource``: a dashboard resource still loads the card from
  ``/rituals_static/``. The card is added to every page automatically, and
  the unversioned path was removed in 0.12.0.
"""

from __future__ import annotations

import logging

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers import issue_registry as ir

from .const import DOMAIN

_LOGGER = logging.getLogger(__name__)

ISSUE_NOTIFY = "notify_service_missing"
ISSUE_LEGACY = "legacy_resource"
STATIC_PREFIX = "/rituals_static/"


def notify_issue_id(entry_id: str) -> str:
    """Issue id of one person."""
    return f"{ISSUE_NOTIFY}_{entry_id}"


@callback
def async_check_notify_service(hass: HomeAssistant, entry: ConfigEntry,
                               service: str | None) -> bool:
    """Raise or clear the issue; return True if the service exists."""
    issue_id = notify_issue_id(entry.entry_id)
    domain, _, name = (service or "").partition(".")
    if not service or hass.services.has_service(domain, name):
        ir.async_delete_issue(hass, DOMAIN, issue_id)
        return True
    ir.async_create_issue(
        hass, DOMAIN, issue_id,
        is_fixable=False,
        severity=ir.IssueSeverity.WARNING,
        translation_key=ISSUE_NOTIFY,
        translation_placeholders={"person": entry.title, "service": service},
    )
    return False


@callback
def async_remove_entry_issues(hass: HomeAssistant, entry_id: str) -> None:
    """Forget the issues of a removed person."""
    ir.async_delete_issue(hass, DOMAIN, notify_issue_id(entry_id))


async def async_check_legacy_resources(hass: HomeAssistant) -> None:
    """Raise an issue if a dashboard resource points to ``/rituals_static/``."""
    lovelace = hass.data.get("lovelace")
    resources = getattr(lovelace, "resources", None)
    if resources is None:
        return
    try:
        if not getattr(resources, "loaded", True):
            await resources.async_load()
            resources.loaded = True
        urls = [str(item.get("url", "")) for item in resources.async_items()]
    except Exception:
        _LOGGER.debug("Could not read the dashboard resources", exc_info=True)
        return
    legacy = [url for url in urls if STATIC_PREFIX in url]
    if not legacy:
        ir.async_delete_issue(hass, DOMAIN, ISSUE_LEGACY)
        return
    ir.async_create_issue(
        hass, DOMAIN, ISSUE_LEGACY,
        is_fixable=False,
        severity=ir.IssueSeverity.WARNING,
        translation_key=ISSUE_LEGACY,
        translation_placeholders={"url": ", ".join(legacy)},
    )
