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
    "de": {
        "title": "Rituale · {time}",
        "title_private": "Rituale",
        "followup": "Erinnerung",
        "done": "Erledigt",
        "done_all": "Alles erledigt",
        "snooze": "{minutes} Min. später",
        "skip": "Überspringen",
        "open": "Öffnen",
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
    },
}
