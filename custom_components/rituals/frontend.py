"""Sidebar panel and dashboard card, shipped with the integration.

``www/`` is served at ``/rituals_static/<version>/``, the version being a hash
of the files: the entry points *and* the modules they import relatively
(``./rituals-common.js``) change URL with every release, so a browser cache
can never mix two versions, and the files can be cached for long.
The unversioned ``/rituals_static/`` path is gone since 0.12.0: a dashboard
resource still pointing there raises a repair issue. The panel (``/rituals``) is
registered while at least one person is set up; the card module is added to
every frontend page so ``custom:rituals-card`` works without a resource.
Both are plain ES modules: no build step.
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

from homeassistant.components.http import StaticPathConfig
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.start import async_at_started

from .const import DOMAIN

WWW = Path(__file__).parent / "www"
STATIC_URL = "/rituals_static"
PANEL_URL = "rituals"
PANEL_ELEMENT = "rituals-panel"
DATA_FRONTEND = f"{DOMAIN}_frontend"


def _version() -> str:
    digest = hashlib.sha256()
    for path in sorted(WWW.rglob("*")):
        if path.is_file():
            digest.update(path.read_bytes())
    return digest.hexdigest()[:12]


@callback
def _check_resources(hass: HomeAssistant) -> None:
    from .repairs import async_check_legacy_resources

    hass.async_create_task(async_check_legacy_resources(hass), eager_start=False)


def versioned_url(hass: HomeAssistant) -> str:
    """Base URL of this version's files (``/rituals_static/<hash>``)."""
    return f"{STATIC_URL}/{hass.data[DATA_FRONTEND]['version']}"


def _sidebar_title(language: str) -> str:
    """Panel title in the server language (the sidebar has a single title)."""
    for lang in (language.split("-")[0].lower(), "en"):
        path = WWW / "i18n" / f"{lang}.json"
        if path.is_file():
            return json.loads(path.read_text(encoding="utf-8"))["title"]
    return "Rituals"


async def async_register_frontend(hass: HomeAssistant) -> None:
    """Serve the files, add the card module and the sidebar panel (once)."""
    state = hass.data.setdefault(DATA_FRONTEND, {"static": False, "panel": False})
    if not state["static"]:
        state["version"] = await hass.async_add_executor_job(_version)
        await hass.http.async_register_static_paths(
            [StaticPathConfig(versioned_url(hass), str(WWW), cache_headers=True)]
        )
        async_at_started(hass, _check_resources)
        if "frontend" in hass.config.components:
            from homeassistant.components.frontend import add_extra_js_url

            add_extra_js_url(hass, f"{versioned_url(hass)}/rituals-card.js")
        state["static"] = True
    if not state["panel"] and "frontend" in hass.config.components:
        from homeassistant.components import panel_custom

        title = await hass.async_add_executor_job(_sidebar_title, hass.config.language)
        await panel_custom.async_register_panel(
            hass,
            frontend_url_path=PANEL_URL,
            webcomponent_name=PANEL_ELEMENT,
            sidebar_title=title,
            sidebar_icon="mdi:calendar-heart",
            module_url=f"{versioned_url(hass)}/rituals-panel.js",
            require_admin=False,
        )
        state["panel"] = True


def async_remove_panel(hass: HomeAssistant) -> None:
    """Remove the panel when the last person is unloaded."""
    state = hass.data.get(DATA_FRONTEND)
    if not state or not state["panel"]:
        return
    from homeassistant.components.frontend import async_remove_panel

    async_remove_panel(hass, PANEL_URL)
    state["panel"] = False
