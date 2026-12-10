"""Today's list per person."""

from __future__ import annotations

from homeassistant.components.todo import (
    TodoItem,
    TodoItemStatus,
    TodoListEntity,
    TodoListEntityFeature,
)
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from . import RitualsConfigEntry
from .engine.model import Occurrence, OccurrenceState, QuotaPeriod
from .entity import PersonEntity, person_slug
from .manager import RitualsManager


async def async_setup_entry(
    hass: HomeAssistant,
    entry: RitualsConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Set up the today list."""
    async_add_entities([RitualsTodayList(entry.runtime_data)])


def describe(manager: RitualsManager, occ: Occurrence) -> tuple[str, str | None]:
    """Summary and description of an occurrence."""
    cfg = manager.rituals[occ.ritual_id]
    if occ.quota:
        summary = f"{cfg.name} ({occ.count}/{occ.target})"
    else:
        summary = f"{cfg.name} · {occ.effective_due:%H:%M}"
    parts = [p for p in (cfg.dose, cfg.instructions) if p]
    if occ.state is OccurrenceState.SKIPPED:
        parts.insert(0, "⤼")
    return summary, " — ".join(parts) or None


class RitualsTodayList(PersonEntity, TodoListEntity):
    """Occurrences of the day; ticking an item marks it done."""

    _attr_name = None
    _attr_translation_key = "today"
    _attr_supported_features = TodoListEntityFeature.UPDATE_TODO_ITEM

    def __init__(self, manager: RitualsManager) -> None:
        """Initialize."""
        super().__init__(manager, "today_list")
        self.entity_id = f"todo.rituals_{person_slug(manager)}"

    def _refresh(self) -> None:
        """Items of the day."""
        items = []
        for occ in self.manager.today():
            if not occ.tracked:
                continue  # pure reminder: nothing to tick
            summary, description = describe(self.manager, occ)
            done_today = (
                occ.quota is QuotaPeriod.WEEK and occ.due.date() in occ.days_done
            )
            items.append(
                TodoItem(
                    uid=occ.id,
                    summary=summary,
                    description=description,
                    due=occ.effective_due,
                    status=TodoItemStatus.NEEDS_ACTION
                    if occ.is_open and not done_today
                    else TodoItemStatus.COMPLETED,
                )
            )
        self._attr_todo_items = items

    async def async_update_todo_item(self, item: TodoItem) -> None:
        """Tick or untick an occurrence."""
        assert item.uid
        occ = self.manager.find(item.uid)
        if item.status == TodoItemStatus.COMPLETED:
            if occ.is_open:
                self.manager.async_complete(item.uid)
        elif not occ.is_open or occ.quota:
            self.manager.async_reopen(item.uid)
