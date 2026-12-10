"""Texts of the phone notification, in every supported language.

Home Assistant translation files do not cover free text sent to a phone, so
these live here. tests/test_translations.py checks every language has the
same keys and placeholders as English.
"""

from __future__ import annotations

LANGUAGES: tuple[str, ...] = ("en", "fr", "de", "es", "id")

NOTIFICATION_TEXTS: dict[str, dict[str, str]] = {
    "en": {
        "title": "Rituals · {time}",
        "title_private": "Rituals",
        "followup": "reminder",
        "done": "Done",
        "done_all": "All done",
        "snooze": "Snooze {minutes} min",
        "skip": "Skip",
        "open": "Open",
        "late": "since {time}",
        "quota_week": "{count}/{target} this week",
        "quota_day": "{count}/{target} today",
        "done_one": "✓ {name}",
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
        "late": "depuis {time}",
        "quota_week": "{count}/{target} cette semaine",
        "quota_day": "{count}/{target} aujourd'hui",
        "done_one": "✓ {name}",
    },
    "de": {
        "title": "Rituale · {time}",
        "title_private": "Rituale",
        "followup": "Erinnerung",
        "done": "Erledigt",
        "done_all": "Alles erledigt",
        "snooze": "{minutes} Min. später",
        "skip": "Überspringen",
        "open": "Öffnen",
        "late": "seit {time}",
        "quota_week": "{count}/{target} diese Woche",
        "quota_day": "{count}/{target} heute",
        "done_one": "✓ {name}",
    },
    "es": {
        "title": "Rituales · {time}",
        "title_private": "Rituales",
        "followup": "recordatorio",
        "done": "Hecho",
        "done_all": "Todo hecho",
        "snooze": "Posponer {minutes} min",
        "skip": "Omitir",
        "open": "Abrir",
        "late": "desde las {time}",
        "quota_week": "{count}/{target} esta semana",
        "quota_day": "{count}/{target} hoy",
        "done_one": "✓ {name}",
    },
    "id": {
        "title": "Ritual · {time}",
        "title_private": "Ritual",
        "followup": "pengingat ulang",
        "done": "Selesai",
        "done_all": "Semua selesai",
        "snooze": "Tunda {minutes} mnt",
        "skip": "Lewati",
        "open": "Buka",
        "late": "sejak {time}",
        "quota_week": "{count}/{target} minggu ini",
        "quota_day": "{count}/{target} hari ini",
        "done_one": "✓ {name}",
    },
}

# Last line of a calendar event (and the session summary line), in the
# server language: the event description is read by people, apps and Assist.
CALENDAR_TEXTS: dict[str, dict[str, str]] = {
    "en": {
        "pending": "To do",
        "done": "Done at {time}",
        "done_day": "Done",
        "partial": "Partly done at {time}",
        "snoozed": "Snoozed until {time}",
        "skipped": "Skipped",
        "missed": "Missed",
        "quota_week": "{count}/{target} this week",
        "quota_day": "{count}/{target} today",
        "session": "{blocks} blocks, {exercises} exercises, about {minutes} min",
    },
    "fr": {
        "pending": "À faire",
        "done": "Fait à {time}",
        "done_day": "Fait",
        "partial": "Fait en partie à {time}",
        "snoozed": "Reporté à {time}",
        "skipped": "Passé",
        "missed": "Manqué",
        "quota_week": "{count}/{target} cette semaine",
        "quota_day": "{count}/{target} aujourd'hui",
        "session": "{blocks} blocs, {exercises} exercices, environ {minutes} min",
    },
    "de": {
        "pending": "Offen",
        "done": "Erledigt um {time}",
        "done_day": "Erledigt",
        "partial": "Teilweise erledigt um {time}",
        "snoozed": "Verschoben auf {time}",
        "skipped": "Übersprungen",
        "missed": "Verpasst",
        "quota_week": "{count}/{target} diese Woche",
        "quota_day": "{count}/{target} heute",
        "session": "{blocks} Blöcke, {exercises} Übungen, etwa {minutes} Min.",
    },
    "es": {
        "pending": "Pendiente",
        "done": "Hecho a las {time}",
        "done_day": "Hecho",
        "partial": "Hecho en parte a las {time}",
        "snoozed": "Pospuesto hasta las {time}",
        "skipped": "Omitido",
        "missed": "Perdido",
        "quota_week": "{count}/{target} esta semana",
        "quota_day": "{count}/{target} hoy",
        "session": "{blocks} bloques, {exercises} ejercicios, unos {minutes} min",
    },
    "id": {
        "pending": "Belum dikerjakan",
        "done": "Selesai pukul {time}",
        "done_day": "Selesai",
        "partial": "Selesai sebagian pukul {time}",
        "snoozed": "Ditunda hingga {time}",
        "skipped": "Dilewati",
        "missed": "Terlewat",
        "quota_week": "{count}/{target} minggu ini",
        "quota_day": "{count}/{target} hari ini",
        "session": "{blocks} blok, {exercises} latihan, sekitar {minutes} mnt",
    },
}


def calendar_texts(language: str) -> dict[str, str]:
    """Calendar texts in ``language`` (``fr-CA`` → ``fr``), English otherwise."""
    lang = (language or "en").split("-")[0].lower()
    return CALENDAR_TEXTS.get(lang, CALENDAR_TEXTS["en"])
