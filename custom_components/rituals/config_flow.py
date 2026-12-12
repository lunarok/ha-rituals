"""Config flow: one entry per person, one subentry per ritual."""

from __future__ import annotations

from typing import Any

import voluptuous as vol
from homeassistant.config_entries import (
    SOURCE_RECONFIGURE,
    ConfigEntry,
    ConfigFlow,
    ConfigFlowResult,
    ConfigSubentryFlow,
    OptionsFlow,
    SubentryFlowResult,
)
from homeassistant.core import callback
from homeassistant.helpers import selector
from homeassistant.util import dt as dt_util

from .const import (
    CONF_ANCHOR_ATTRIBUTE,
    CONF_ANCHOR_ENTITY,
    CONF_ANCHOR_FALLBACK,
    CONF_ANCHOR_OFFSET,
    CONF_ASSIST,
    CONF_CREATED_AT,
    CONF_DOSE,
    CONF_DURATION,
    CONF_ESCALATE,
    CONF_GROUP_WINDOW,
    CONF_HIDE_LOCKSCREEN,
    CONF_HINT_TIME,
    CONF_INSISTENT_DELAYS,
    CONF_INSTRUCTIONS,
    CONF_KIND,
    CONF_LINK,
    CONF_NAME,
    CONF_NOTIFY_SERVICE,
    CONF_PERSON,
    CONF_PROFILE,
    CONF_QUIET_END,
    CONF_QUIET_START,
    CONF_RETENTION_DAYS,
    CONF_RHYTHM,
    CONF_SNOOZE_MINUTES,
    CONF_STOCK_ALERT_DAYS,
    CONF_STOCK_PER_TAKE,
    CONF_STOCK_UNIT,
    CONF_TARGET,
    CONF_TIMES,
    CONF_TRACK,
    CONF_WEEKDAYS,
    DEFAULT_GROUP_WINDOW,
    DEFAULT_INSISTENT_DELAYS,
    DEFAULT_PROFILE,
    DEFAULT_RETENTION_DAYS,
    DEFAULT_SNOOZE_MINUTES,
    DOMAIN,
    PROFILES,
    SUBENTRY_RITUAL,
)
from .engine.model import WEEKDAYS, RhythmKind, RitualKind
from .manager import parse_time


def _select(options: list[str] | tuple[str, ...], key: str, *,
            multiple: bool = False) -> selector.SelectSelector:
    return selector.SelectSelector(
        selector.SelectSelectorConfig(
            options=list(options),
            translation_key=key,
            multiple=multiple,
            mode=selector.SelectSelectorMode.DROPDOWN
            if not multiple
            else selector.SelectSelectorMode.LIST,
        )
    )


ANCHOR_KEYS = (CONF_ANCHOR_ENTITY, CONF_ANCHOR_ATTRIBUTE, CONF_ANCHOR_OFFSET,
               CONF_ANCHOR_FALLBACK)


def _valid_times(values: list[str]) -> list[str] | None:
    """Normalize a list of ``HH:MM`` strings, or None if one is invalid."""
    result = []
    for value in values:
        try:
            parsed = parse_time(value)
        except ValueError:
            return None
        result.append(f"{parsed.hour:02d}:{parsed.minute:02d}")
    return sorted(set(result))


class RitualsConfigFlow(ConfigFlow, domain=DOMAIN):
    """Add a person."""

    VERSION = 1

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Choose the person."""
        if user_input is not None:
            person = user_input[CONF_PERSON]
            await self.async_set_unique_id(person)
            self._abort_if_unique_id_configured()
            state = self.hass.states.get(person)
            title = state.name if state else person.split(".", 1)[-1]
            return self.async_create_entry(title=title, data={CONF_PERSON: person})
        return self.async_show_form(
            step_id="user",
            data_schema=vol.Schema(
                {
                    vol.Required(CONF_PERSON): selector.EntitySelector(
                        selector.EntitySelectorConfig(domain="person")
                    )
                }
            ),
        )

    @staticmethod
    @callback
    def async_get_options_flow(config_entry: ConfigEntry) -> OptionsFlow:
        """Person settings."""
        return RitualsOptionsFlow()

    @classmethod
    @callback
    def async_get_supported_subentry_types(
        cls, config_entry: ConfigEntry
    ) -> dict[str, type[ConfigSubentryFlow]]:
        """Rituals are subentries of a person."""
        return {SUBENTRY_RITUAL: RitualSubentryFlow}


class RitualsOptionsFlow(OptionsFlow):
    """Notification and retention settings of a person."""

    async def async_step_init(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Manage the options."""
        errors: dict[str, str] = {}
        if user_input is not None:
            try:
                delays = [
                    int(x) for x in str(user_input.get(CONF_INSISTENT_DELAYS, "")).split(",")
                    if x.strip()
                ]
                if any(d <= 0 for d in delays):
                    raise ValueError
            except ValueError:
                errors[CONF_INSISTENT_DELAYS] = "invalid_delays"
            else:
                return self.async_create_entry(data=user_input)

        notify_services = sorted(
            f"notify.{name}"
            for name in self.hass.services.async_services_for_domain("notify")
            if name.startswith("mobile_app_")
        )
        options = self.config_entry.options
        schema = vol.Schema(
            {
                vol.Optional(CONF_NOTIFY_SERVICE): selector.SelectSelector(
                    selector.SelectSelectorConfig(options=notify_services, custom_value=True)
                ),
                vol.Optional(CONF_QUIET_START): selector.TimeSelector(),
                vol.Optional(CONF_QUIET_END): selector.TimeSelector(),
                vol.Required(
                    CONF_GROUP_WINDOW, default=DEFAULT_GROUP_WINDOW
                ): selector.NumberSelector(
                    selector.NumberSelectorConfig(
                        min=0, max=60, step=1, unit_of_measurement="min",
                        mode=selector.NumberSelectorMode.BOX,
                    )
                ),
                vol.Required(
                    CONF_INSISTENT_DELAYS, default=DEFAULT_INSISTENT_DELAYS
                ): selector.TextSelector(),
                vol.Required(
                    CONF_SNOOZE_MINUTES, default=DEFAULT_SNOOZE_MINUTES
                ): selector.NumberSelector(
                    selector.NumberSelectorConfig(
                        min=1, max=240, step=1, unit_of_measurement="min",
                        mode=selector.NumberSelectorMode.BOX,
                    )
                ),
                vol.Required(CONF_HIDE_LOCKSCREEN, default=False): selector.BooleanSelector(),
                vol.Required(
                    CONF_RETENTION_DAYS, default=DEFAULT_RETENTION_DAYS
                ): selector.NumberSelector(
                    selector.NumberSelectorConfig(
                        min=30, max=3650, step=1, unit_of_measurement="d",
                        mode=selector.NumberSelectorMode.BOX,
                    )
                ),
            }
        )
        return self.async_show_form(
            step_id="init",
            data_schema=self.add_suggested_values_to_schema(
                schema, user_input or dict(options)
            ),
            errors=errors,
        )


class RitualSubentryFlow(ConfigSubentryFlow):
    """Add or edit a ritual: what, when, details."""

    def __init__(self) -> None:
        """Initialize."""
        self._data: dict[str, Any] = {}

    @property
    def _reconfiguring(self) -> bool:
        return self.source == SOURCE_RECONFIGURE

    async def async_step_reconfigure(
        self, user_input: dict[str, Any] | None = None
    ) -> SubentryFlowResult:
        """Edit an existing ritual."""
        self._data = dict(self._get_reconfigure_subentry().data)
        return await self.async_step_user()

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> SubentryFlowResult:
        """Name, type, rhythm and reminder profile."""
        errors: dict[str, str] = {}
        if user_input is not None:
            # Not tracked + no reminder is allowed: a plain calendar landmark.
            self._data.update(user_input)
            return await self.async_step_schedule()
        schema = vol.Schema(
            {
                vol.Required(CONF_NAME): selector.TextSelector(),
                vol.Required(CONF_KIND, default=RitualKind.INTAKE.value): _select(
                    [k.value for k in RitualKind], "kind"
                ),
                vol.Required(CONF_RHYTHM, default=RhythmKind.DAILY.value): _select(
                    [k.value for k in RhythmKind], "rhythm"
                ),
                vol.Required(CONF_PROFILE, default=DEFAULT_PROFILE): _select(
                    PROFILES, "profile"
                ),
                vol.Required(CONF_TRACK, default=True): selector.BooleanSelector(),
                vol.Required(CONF_ASSIST, default=True): selector.BooleanSelector(),
            }
        )
        return self.async_show_form(
            step_id="user",
            data_schema=self.add_suggested_values_to_schema(
                schema, user_input or self._data
            ),
            errors=errors,
        )

    async def async_step_schedule(
        self, user_input: dict[str, Any] | None = None
    ) -> SubentryFlowResult:
        """Times, days or quota depending on the rhythm."""
        rhythm = RhythmKind(self._data[CONF_RHYTHM])
        errors: dict[str, str] = {}
        if user_input is not None:
            anchored = bool(user_input.get(CONF_ANCHOR_ENTITY))
            if anchored and user_input.get(CONF_ANCHOR_FALLBACK):
                user_input[CONF_ANCHOR_FALLBACK] = user_input[CONF_ANCHOR_FALLBACK][:5]
            if CONF_ANCHOR_OFFSET in user_input:
                user_input[CONF_ANCHOR_OFFSET] = int(user_input[CONF_ANCHOR_OFFSET])
            if rhythm is RhythmKind.WEEKLY_QUOTA:
                user_input[CONF_TARGET] = int(user_input[CONF_TARGET])
                user_input.setdefault(CONF_TIMES, [])
            elif rhythm is RhythmKind.DAILY_QUOTA:
                user_input[CONF_TARGET] = int(user_input[CONF_TARGET])
                times = _valid_times(user_input.get(CONF_TIMES) or [])
                if times is None:
                    errors[CONF_TIMES] = "invalid_time"
                else:
                    user_input[CONF_TIMES] = times
            else:
                times = _valid_times(user_input.get(CONF_TIMES) or [])
                if times is None:
                    errors[CONF_TIMES] = "invalid_time"
                elif not times and not anchored:
                    errors["base"] = "no_time"
                else:
                    user_input[CONF_TIMES] = times
                if rhythm is RhythmKind.WEEKDAYS and not user_input.get(CONF_WEEKDAYS):
                    errors[CONF_WEEKDAYS] = "no_weekday"
            if not errors:
                for key in (CONF_TIMES, CONF_WEEKDAYS, CONF_TARGET, CONF_HINT_TIME,
                            CONF_ESCALATE, *ANCHOR_KEYS):
                    self._data.pop(key, None)
                self._data.update(user_input)
                return await self.async_step_details()

        fields: dict[Any, Any] = {}
        if rhythm is RhythmKind.WEEKDAYS:
            fields[vol.Required(CONF_WEEKDAYS)] = _select(WEEKDAYS, "weekday", multiple=True)
        if rhythm is RhythmKind.WEEKLY_QUOTA:
            fields[vol.Required(CONF_TARGET, default=3)] = selector.NumberSelector(
                selector.NumberSelectorConfig(min=1, max=21, step=1,
                                              mode=selector.NumberSelectorMode.BOX)
            )
            fields[vol.Required(CONF_HINT_TIME, default="17:00:00")] = selector.TimeSelector()
            fields[vol.Required(CONF_ESCALATE, default=False)] = selector.BooleanSelector()
        elif rhythm is RhythmKind.DAILY_QUOTA:
            fields[vol.Required(CONF_TARGET, default=3)] = selector.NumberSelector(
                selector.NumberSelectorConfig(min=1, max=50, step=1,
                                              mode=selector.NumberSelectorMode.BOX)
            )
            fields[vol.Optional(CONF_TIMES)] = selector.TextSelector(
                selector.TextSelectorConfig(multiple=True)
            )
        else:
            fields[vol.Optional(CONF_TIMES)] = selector.TextSelector(
                selector.TextSelectorConfig(multiple=True)
            )
            fields[vol.Optional(CONF_ANCHOR_ENTITY)] = selector.EntitySelector()
            fields[vol.Optional(CONF_ANCHOR_ATTRIBUTE)] = selector.TextSelector()
            fields[vol.Optional(CONF_ANCHOR_OFFSET, default=0)] = selector.NumberSelector(
                selector.NumberSelectorConfig(min=-720, max=720, step=1,
                                              unit_of_measurement="min",
                                              mode=selector.NumberSelectorMode.BOX)
            )
            fields[vol.Optional(CONF_ANCHOR_FALLBACK)] = selector.TimeSelector()
        schema = vol.Schema(fields)
        return self.async_show_form(
            step_id="schedule",
            data_schema=self.add_suggested_values_to_schema(
                schema, user_input or self._data
            ),
            errors=errors,
        )

    async def async_step_details(
        self, user_input: dict[str, Any] | None = None
    ) -> SubentryFlowResult:
        """Type-specific details."""
        kind = RitualKind(self._data[CONF_KIND])
        if user_input is not None:
            for key in (CONF_DOSE, CONF_DURATION, CONF_LINK, CONF_INSTRUCTIONS,
                        CONF_STOCK_PER_TAKE, CONF_STOCK_UNIT, CONF_STOCK_ALERT_DAYS):
                self._data.pop(key, None)
            self._data.update(user_input)
            return self._finish()

        fields: dict[Any, Any] = {}
        if kind is RitualKind.INTAKE:
            fields[vol.Optional(CONF_DOSE)] = selector.TextSelector()
            # Stock: leave "per take" empty not to follow it.
            fields[vol.Optional(CONF_STOCK_PER_TAKE)] = selector.NumberSelector(
                selector.NumberSelectorConfig(min=0, max=1000, step="any",
                                              mode=selector.NumberSelectorMode.BOX)
            )
            fields[vol.Optional(CONF_STOCK_UNIT)] = selector.TextSelector()
            fields[vol.Optional(CONF_STOCK_ALERT_DAYS, default=7)] = selector.NumberSelector(
                selector.NumberSelectorConfig(min=1, max=90, step=1, unit_of_measurement="d",
                                              mode=selector.NumberSelectorMode.BOX)
            )
        if kind is RitualKind.ACTIVITY:
            fields[vol.Optional(CONF_DURATION)] = selector.NumberSelector(
                selector.NumberSelectorConfig(min=1, max=240, step=1,
                                              unit_of_measurement="min",
                                              mode=selector.NumberSelectorMode.BOX)
            )
            fields[vol.Optional(CONF_LINK)] = selector.TextSelector(
                selector.TextSelectorConfig(type=selector.TextSelectorType.URL)
            )
        fields[vol.Optional(CONF_INSTRUCTIONS)] = selector.TextSelector(
            selector.TextSelectorConfig(multiline=True)
        )
        return self.async_show_form(
            step_id="details",
            data_schema=self.add_suggested_values_to_schema(vol.Schema(fields), self._data),
        )

    def _finish(self) -> SubentryFlowResult:
        title = self._data[CONF_NAME]
        if self._reconfiguring:
            return self.async_update_and_abort(
                self._get_entry(),
                self._get_reconfigure_subentry(),
                title=title,
                data=self._data,
            )
        # Nothing exists before the creation: no past "to do" nor "missed".
        self._data[CONF_CREATED_AT] = dt_util.now().isoformat()
        return self.async_create_entry(title=title, data=self._data)
