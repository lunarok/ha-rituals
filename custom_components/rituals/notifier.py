"""The single grouped notification of a person.

At most one Rituals notification per person is on the phone: it always uses
the same tag, so each update replaces the previous one.

- Reminder events (an occurrence becomes due, a follow-up) wake the notifier
  and produce an *audible* update listing everything due now.
- Any other change (an item ticked, snoozed, skipped, a new day) produces a
  *silent* update that only removes items, or clears the notification.
- Quiet hours postpone events to their end; nothing is sent meanwhile.
"""

from __future__ import annotations

import logging
from datetime import datetime
from typing import Any

from homeassistant.core import CALLBACK_TYPE, Event, HomeAssistant, callback
from homeassistant.exceptions import ServiceValidationError
from homeassistant.helpers.event import async_track_point_in_time
from homeassistant.util import dt as dt_util

from .const import (
    ACTION_PREFIX,
    CONF_HIDE_LOCKSCREEN,
    CONF_INSISTENT_DELAYS,
    CONF_NOTIFY_SERVICE,
    CONF_QUIET_END,
    CONF_QUIET_START,
    CONF_SNOOZE_MINUTES,
    DEFAULT_INSISTENT_DELAYS,
    DEFAULT_SNOOZE_MINUTES,
)
from .engine.model import Occurrence
from .engine.notify import (
    DEFAULT_PROFILES,
    Notification,
    Profile,
    QuietHours,
    build_notification,
    next_wakeup,
)
from .manager import RitualsManager, parse_time

_LOGGER = logging.getLogger(__name__)

EVENT_ACTION = "mobile_app_notification_action"

TEXTS: dict[str, dict[str, str]] = {
    "en": {
        "title": "Rituals · {time}",
        "title_private": "Rituals",
        "followup": "reminder",
        "done": "Done",
        "done_all": "All done",
        "snooze": "Snooze {minutes} min",
        "skip": "Skip",
        "open": "Open",
    },
    "fr": {
        "title": "Rituels · {time}",
        "title_private": "Rituels",
        "followup": "relance",
        "done": "Fait",
        "done_all": "Tout fait",
        "snooze": "Reporter {minutes} min",
        "skip": "Sauter",
        "open": "Ouvrir",
    },
}


def parse_delays(value: str | None) -> tuple[int, ...]:
    """Parse ``"15, 45"``."""
    return tuple(int(x) for x in (value or "").split(",") if x.strip())


def action_id(verb: str, entry_id: str, target: str = "*") -> str:
    """Build a companion app action identifier."""
    return f"{ACTION_PREFIX}|{verb}|{entry_id}|{target}"


class RitualsNotifier:
    """Sends and maintains the grouped notification of one person."""

    def __init__(self, hass: HomeAssistant, manager: RitualsManager) -> None:
        """Initialize from the person's options."""
        self.hass = hass
        self.manager = manager
        entry = manager.entry
        options = entry.options
        self.entry_id = entry.entry_id
        self.tag = f"rituals_{entry.entry_id}"
        self.service: str | None = options.get(CONF_NOTIFY_SERVICE) or None
        self.hide_details: bool = bool(options.get(CONF_HIDE_LOCKSCREEN, False))
        self.snooze_minutes = int(options.get(CONF_SNOOZE_MINUTES, DEFAULT_SNOOZE_MINUTES))
        delays = parse_delays(options.get(CONF_INSISTENT_DELAYS, DEFAULT_INSISTENT_DELAYS))
        self.profiles: dict[str, Profile] = {
            **DEFAULT_PROFILES,
            "insistent": Profile("insistent", followups=delays),
        }
        start, end = options.get(CONF_QUIET_START), options.get(CONF_QUIET_END)
        self.quiet: QuietHours | None = (
            QuietHours(parse_time(start), parse_time(end)) if start and end else None
        )
        self._horizon: datetime | None = None  # last audible dispatch + window
        self._shown: list[str] = []  # occurrence ids on the phone
        self._unsub_timer: CALLBACK_TYPE | None = None
        self._unsubs: list[CALLBACK_TYPE] = []

    # -- lifecycle ----------------------------------------------------------

    @property
    def enabled(self) -> bool:
        """Return True when a notification service is configured."""
        return self.service is not None

    @callback
    def async_start(self) -> None:
        """Listen to manager changes and phone actions, plan the first wake-up."""
        if not self.enabled:
            return
        # Events already past at start-up are not replayed with a sound.
        self._horizon = dt_util.now() + self.manager.group_window
        self._unsubs.append(self.manager.async_add_listener(self._handle_change))
        self._unsubs.append(self.hass.bus.async_listen(EVENT_ACTION, self._handle_action))
        self._schedule()

    @callback
    def async_stop(self) -> None:
        """Stop timers and listeners."""
        if self._unsub_timer:
            self._unsub_timer()
            self._unsub_timer = None
        while self._unsubs:
            self._unsubs.pop()()

    # -- computation --------------------------------------------------------

    def _ritual_profiles(self) -> dict[str, str]:
        return {rid: cfg.profile for rid, cfg in self.manager.rituals.items()}

    def _occurrences(self) -> list[Occurrence]:
        return self.manager.today()

    @callback
    def _schedule(self) -> None:
        if self._unsub_timer:
            self._unsub_timer()
            self._unsub_timer = None
        # Events after the last audible horizon are still to be played, even if
        # their time has just passed (a silent update must not swallow them).
        after = self._horizon or dt_util.now()
        wake = next_wakeup(
            self._occurrences(), self._ritual_profiles(), self.profiles, after, self.quiet
        )
        if wake is None:
            return
        if wake <= dt_util.now():
            self.hass.async_create_task(self.async_refresh(silent=False))
        else:
            self._unsub_timer = async_track_point_in_time(self.hass, self._handle_timer, wake)

    @callback
    def _handle_timer(self, _now: datetime) -> None:
        self._unsub_timer = None
        self.hass.async_create_task(self.async_refresh(silent=False))

    @callback
    def _handle_change(self) -> None:
        self.hass.async_create_task(self.async_refresh(silent=True))

    async def async_refresh(self, *, silent: bool) -> None:
        """Recompute the notification and update the phone if needed."""
        now = dt_util.now()
        window = self.manager.group_window
        notification = build_notification(
            self._occurrences(),
            self._ritual_profiles(),
            self.profiles,
            now,
            window=window,
            since=self._horizon,
            quiet=self.quiet,
            silent=silent,
        )
        if notification is not None:
            if silent:
                # A silent update never brings new items: they wait for their
                # own (audible) reminder event.
                notification.items = [
                    i for i in notification.items if i.occurrence.id in self._shown
                ]
            else:
                self._horizon = now + window
            await self._async_dispatch(notification, now)
        self._schedule()

    # -- phone --------------------------------------------------------------

    def _texts(self) -> dict[str, str]:
        return TEXTS.get(self.hass.config.language.split("-")[0], TEXTS["en"])

    def _line(self, occ: Occurrence, followup: bool) -> str:
        cfg = self.manager.rituals[occ.ritual_id]
        line = cfg.name
        if occ.quota:
            line += f" ({occ.count}/{occ.target})"
        if cfg.dose:
            line += f" — {cfg.dose}"
        if followup:
            line += f" ({self._texts()['followup']})"
        return f"• {line}"

    def _open_url(self, occs: list[Occurrence]) -> str:
        # The sidebar panel will take over (/rituals?ritual=<id>); until then,
        # open the person's list of the day.
        slug = self.manager.person_entity_id.split(".", 1)[-1]
        return f"/todo?entity_id=todo.rituals_{slug}"

    async def _async_dispatch(self, notification: Notification, now: datetime) -> None:
        ids = [i.occurrence.id for i in notification.items]
        if notification.empty:
            if self._shown:
                self._shown = []
                await self._async_send("clear_notification", {"tag": self.tag})
            return
        if ids == self._shown and not notification.sound:
            return
        self._shown = ids
        texts = self._texts()
        notification.items.sort(
            key=lambda i: (i.occurrence.due, self.manager.rituals[i.occurrence.ritual_id].name)
        )
        occs = [i.occurrence for i in notification.items]
        first_due = min(o.due for o in occs)
        title = texts["title"].format(time=f"{dt_util.as_local(first_due):%H:%M}")
        message = "\n".join(self._line(i.occurrence, i.followup) for i in notification.items)
        url = self._open_url(occs)
        snooze = texts["snooze"].format(minutes=self.snooze_minutes)
        if len(occs) == 1:
            target = occs[0].id
            actions = [
                {"action": action_id("done", self.entry_id, target), "title": texts["done"]},
                {"action": action_id("snooze", self.entry_id, target), "title": snooze},
                {"action": action_id("skip", self.entry_id, target), "title": texts["skip"]},
            ]
        else:
            actions = [
                {"action": action_id("done", self.entry_id), "title": texts["done_all"]},
                {"action": action_id("snooze", self.entry_id), "title": snooze},
                {"action": "URI", "title": texts["open"], "uri": url},
            ]
        data: dict[str, Any] = {
            "tag": self.tag,
            "group": "rituals",
            "channel": "Rituals",
            "actions": actions,
            "clickAction": url,
            "url": url,
            # Android: updates replacing the notification stay silent.
            "alert_once": not notification.sound,
            "push": {"interruption-level": "active" if notification.sound else "passive"},
        }
        if self.hide_details:
            data["visibility"] = "private"
            data["subject"] = texts["title_private"]
        await self._async_send(message, data, title=title)

    async def _async_send(self, message: str, data: dict[str, Any],
                          title: str | None = None) -> None:
        assert self.service
        domain, _, name = self.service.partition(".")
        payload: dict[str, Any] = {"message": message, "data": data}
        if title:
            payload["title"] = title
        try:
            await self.hass.services.async_call(domain, name, payload, blocking=True)
        except Exception:
            _LOGGER.exception("Could not send the Rituals notification with %s", self.service)

    # -- actions from the phone --------------------------------------------

    @callback
    def _handle_action(self, event: Event) -> None:
        action = str(event.data.get("action", ""))
        parts = action.split("|", 3)
        if len(parts) != 4 or parts[0] != ACTION_PREFIX or parts[2] != self.entry_id:
            return
        verb, target = parts[1], parts[3]
        targets = [target] if target != "*" else list(self._shown)
        for occ_id in targets:
            try:
                occ = self.manager.find(occ_id)
            except ServiceValidationError:
                _LOGGER.debug("Ignoring action on unknown occurrence %s", occ_id)
                continue
            if not occ.is_open:
                continue
            if verb == "done":
                self.manager.async_complete(occ_id)
            elif verb == "skip":
                self.manager.async_skip(occ_id)
            elif verb == "snooze":
                self.manager.async_snooze(occ_id, self.snooze_minutes)

