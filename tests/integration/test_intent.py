"""Rituals intents: Assist sentences and AI agent tools."""

from datetime import datetime

import pytest
from freezegun.api import FrozenDateTimeFactory
from homeassistant.components.homeassistant.exposed_entities import async_expose_entity
from homeassistant.config_entries import ConfigSubentryData
from homeassistant.core import Context, HomeAssistant
from homeassistant.helpers import intent, llm
from homeassistant.setup import async_setup_component
from homeassistant.util import dt as dt_util
from pytest_homeassistant_custom_component.common import MockConfigEntry

DOMAIN = "rituals"
TODO = "todo.rituals_alex"


def ritual(name: str, at: str = "08:00", **extra) -> ConfigSubentryData:
    return ConfigSubentryData(
        subentry_type="ritual", title=name, unique_id=None,
        data={"created_at": "2026-01-01T00:00:00+01:00", "name": name,
              "kind": "intake", "rhythm": "daily", "times": [at],
              "profile": "simple", **extra},
    )


@pytest.fixture
async def entry(hass: HomeAssistant, freezer: FrozenDateTimeFactory) -> MockConfigEntry:
    await hass.config.async_set_time_zone("Europe/Paris")
    freezer.move_to(datetime(2026, 3, 10, 8, 5, tzinfo=dt_util.get_time_zone("Europe/Paris")))
    assert await async_setup_component(hass, "homeassistant", {})
    assert await async_setup_component(
        hass, "person", {"person": [{"id": "alex", "name": "Alex"}]})
    entry = MockConfigEntry(
        domain=DOMAIN, title="Alex", data={"person": "person.alex"},
        unique_id="person.alex", options={"snooze_minutes": 20},
        subentries_data=[
            ritual("Vitamine D", "08:00", stock_per_take=1, stock_unit="pills"),
            ritual("Thé vert", "10:00"),
            ritual("Secret", "08:00", assist=False),
            ritual("Stretch", "08:00", track=False),
        ],
    )
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    assert await async_setup_component(hass, "intent", {})
    await hass.async_block_till_done()
    return entry


async def handle(hass: HomeAssistant, intent_type: str, language: str = "en",
                 assistant: str | None = None, **slots) -> str:
    response = await intent.async_handle(
        hass, "test", intent_type, {k: {"value": v} for k, v in slots.items()},
        context=Context(), language=language, assistant=assistant)
    return response.speech["plain"]["speech"]


def ids(entry: MockConfigEntry) -> dict[str, str]:
    return {s.data["name"]: s.subentry_id for s in entry.subentries.values()}


def state_of(entry: MockConfigEntry, name: str) -> str:
    manager = entry.runtime_data
    occ = manager.current_for_ritual(ids(entry)[name])
    return occ.state.value if occ else "closed"


async def test_complete_by_spoken_name(hass: HomeAssistant, entry) -> None:
    # Case, accents and the to-do summary's time are ignored.
    assert await handle(hass, "RitualsComplete", "fr", name="vitamine d") == "Vitamine D : fait."
    assert state_of(entry, "Vitamine D") == "closed"
    assert await handle(hass, "RitualsComplete", name="The vert · 10:00") == "Thé vert: done."


async def test_partial_name_and_errors(hass: HomeAssistant, entry) -> None:
    assert await handle(hass, "RitualsSkip", name="thé") == "Thé vert: skipped."
    with pytest.raises(intent.IntentHandleError, match="can't find a ritual named Secret"):
        await handle(hass, "RitualsComplete", name="Secret")
    with pytest.raises(intent.IntentHandleError, match="reminder only"):
        await handle(hass, "RitualsComplete", name="stretch")
    with pytest.raises(intent.IntentHandleError, match="don't know Bob"):
        await handle(hass, "RitualsComplete", name="Vitamine D", person="Bob")
    assert await handle(hass, "RitualsComplete", name="Vitamine D", person="alex")


async def test_snooze_and_restock(hass: HomeAssistant, entry) -> None:
    assert await handle(hass, "RitualsSnooze", name="Vitamine D") == \
        "Vitamine D: postponed to 08:25."
    assert state_of(entry, "Vitamine D") == "snoozed"
    assert await handle(hass, "RitualsSnooze", "fr", name="Vitamine D", minutes=60) == \
        "Vitamine D : reporté à 09:05."
    assert await handle(hass, "RitualsRestock", name="Vitamine D", quantity=30) == \
        "Vitamine D: stock now 30 pills."
    with pytest.raises(intent.IntentHandleError, match="not followed"):
        await handle(hass, "RitualsRestock", name="Thé vert", quantity=3)


async def test_status(hass: HomeAssistant, entry) -> None:
    await handle(hass, "RitualsComplete", name="Vitamine D")
    speech = await handle(hass, "RitualsStatus", "fr")
    # Untracked reminders are listed but not counted; hidden rituals are left out.
    assert speech.startswith(
        "Reste à faire : Stretch à 08:00, Thé vert à 10:00. Fait : 1 sur 2. Cette semaine :")
    assert "Secret" not in speech
    tomorrow = await handle(hass, "RitualsStatus", day="tomorrow")
    assert tomorrow.startswith("Tomorrow: ") and "Thé vert at 10:00" in tomorrow
    assert "Secret" not in tomorrow
    one = await handle(hass, "RitualsStatus", name="Vitamine D")
    assert one.startswith("Vitamine D: done at 08:05.")
    assert "Next:" in one


async def test_only_exposed_people(hass: HomeAssistant, entry) -> None:
    assert await handle(hass, "RitualsComplete", assistant="conversation",
                        name="Vitamine D")
    async_expose_entity(hass, "conversation", TODO, False)
    with pytest.raises(intent.IntentHandleError, match="can't find"):
        await handle(hass, "RitualsComplete", assistant="conversation", name="Thé vert")


async def test_tools_offered_to_ai_agents(hass: HomeAssistant, entry) -> None:
    context = llm.LLMContext(platform="test", context=Context(), language="en",
                             assistant="conversation", device_id=None)
    api = await llm.async_get_api(hass, llm.LLM_API_ASSIST, context)
    tools = {tool.name: tool for tool in api.tools}
    for name in ("RitualsComplete", "RitualsSkip", "RitualsSnooze",
                 "RitualsStatus", "RitualsRestock"):
        assert name in tools
    assert "Rituals integration" in tools["RitualsComplete"].description
    # No exposed to-do list: no Rituals tools.
    async_expose_entity(hass, "conversation", TODO, False)
    api = await llm.async_get_api(hass, llm.LLM_API_ASSIST, context)
    assert "RitualsComplete" not in {tool.name for tool in api.tools}
