"""Constants for the Rituals integration."""

from __future__ import annotations

from typing import Final

DOMAIN: Final = "rituals"
SUBENTRY_RITUAL: Final = "ritual"

STORAGE_VERSION: Final = 1

# Config entry data
CONF_PERSON: Final = "person"

# Person options
CONF_NOTIFY_SERVICE: Final = "notify_service"
CONF_QUIET_START: Final = "quiet_start"
CONF_QUIET_END: Final = "quiet_end"
CONF_GROUP_WINDOW: Final = "group_window"
CONF_HIDE_LOCKSCREEN: Final = "hide_on_lockscreen"
CONF_INSISTENT_DELAYS: Final = "insistent_delays"
CONF_RETENTION_DAYS: Final = "retention_days"
CONF_SNOOZE_MINUTES: Final = "snooze_minutes"

DEFAULT_GROUP_WINDOW: Final = 5
DEFAULT_INSISTENT_DELAYS: Final = "15, 45"
DEFAULT_RETENTION_DAYS: Final = 365
DEFAULT_SNOOZE_MINUTES: Final = 30

# Companion app notification actions: RITUALS|<verb>|<entry_id>|<occurrence id or *>
ACTION_PREFIX: Final = "RITUALS"

# Ritual subentry data
CONF_NAME: Final = "name"
CONF_KIND: Final = "kind"
CONF_RHYTHM: Final = "rhythm"
CONF_TIMES: Final = "times"
CONF_WEEKDAYS: Final = "weekdays"
CONF_TARGET: Final = "target"
CONF_TRACK: Final = "track"
CONF_ASSIST: Final = "assist"  # reachable by voice assistants and AI agents
CONF_HINT_TIME: Final = "hint_time"
CONF_PROFILE: Final = "profile"
CONF_DOSE: Final = "dose"
CONF_INSTRUCTIONS: Final = "instructions"
CONF_DURATION: Final = "duration"
CONF_STOCK_PER_TAKE: Final = "stock_per_take"  # intake: empty = no stock
CONF_STOCK_UNIT: Final = "stock_unit"
CONF_STOCK_ALERT_DAYS: Final = "stock_alert_days"
CONF_LINK: Final = "link"
CONF_CREATED_AT: Final = "created_at"  # set at creation, not editable
CONF_ESCALATE: Final = "escalate"
CONF_ANCHOR_ENTITY: Final = "anchor_entity"
CONF_ANCHOR_ATTRIBUTE: Final = "anchor_attribute"
CONF_ANCHOR_OFFSET: Final = "anchor_offset"
CONF_ANCHOR_FALLBACK: Final = "anchor_fallback"

PROFILES: Final = ("none", "simple", "insistent", "night")
DEFAULT_PROFILE: Final = "simple"
DEFAULT_EVENT_MINUTES: Final = 15

ATTR_OCCURRENCE_ID: Final = "occurrence_id"
ATTR_RITUAL: Final = "ritual"
ATTR_PERSON_ENTRY: Final = "config_entry_id"
ATTR_MINUTES: Final = "minutes"

SERVICE_COMPLETE: Final = "complete"
SERVICE_SKIP: Final = "skip"
SERVICE_SNOOZE: Final = "snooze"
SERVICE_IMPORT_PROGRAM: Final = "import_program"
SERVICE_LOG_SESSION: Final = "log_session"
SERVICE_ACCEPT_PROGRESSION: Final = "accept_progression"
SERVICE_SET_LOAD: Final = "set_load"
SERVICE_EXPORT: Final = "export"
SERVICE_RESTOCK: Final = "restock"

ATTR_PROGRAM: Final = "program"
ATTR_EXERCISES: Final = "exercises"
ATTR_EXERCISE: Final = "exercise"
ATTR_ACCEPT: Final = "accept"
ATTR_LOAD: Final = "load"
ATTR_SINCE: Final = "since"
ATTR_FORMAT: Final = "format"
ATTR_QUANTITY: Final = "quantity"
ATTR_MODE: Final = "mode"

EVENT_PROGRESSION_PROPOSED: Final = "rituals_progression_proposed"
EVENT_STOCK_LOW: Final = "rituals_stock_low"
