"""Texts of the phone notification, in every supported language.

Home Assistant translation files do not cover free text sent to a phone, so
these live here. tests/test_translations.py checks every language has the
same keys and placeholders as English.
"""

from __future__ import annotations

import re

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
        "stock_low": "stock: {days} d left",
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
        "stock_low": "stock : encore {days} j",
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
        "stock_low": "Vorrat: noch {days} T.",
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
        "stock_low": "existencias: {days} d",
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
        "stock_low": "stok: {days} hari lagi",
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


# Spoken answers of the Rituals intents (Assist and AI agents).
ASSIST_TEXTS: dict[str, dict[str, str]] = {
    "en": {
        "done": "{name}: done.",
        "done_count": "{name}: done, {count}/{target}.",
        "skipped": "{name}: skipped.",
        "snoozed": "{name}: postponed to {time}.",
        "restocked": "{name}: stock now {quantity} {unit}.",
        "at": "{name} at {time}",
        "left": "Still to do: {items}.",
        "all_done": "Nothing left to do today.",
        "tomorrow": "Tomorrow: {items}.",
        "tomorrow_none": "Nothing planned tomorrow.",
        "progress": "Done: {done} of {total}.",
        "week": "This week: {rate}%.",
        "person": "{person}: {text}",
        "state": "{name}: {state}.",
        "streak": "Streak: {days} days.",
        "next": "Next: {when}.",
        "stock": "Stock: {quantity} {unit}, about {days} days.",
        "err_person": "I don't know {person} in Rituals.",
        "err_ritual": "I can't find a ritual named {name}.",
        "err_ambiguous": "Several rituals match {name}: {names}.",
        "err_nothing_open": "Nothing left to do for {name} today.",
        "err_not_tracked": "{name} is a reminder only: there is nothing to tick.",
        "err_no_stock": "The stock of {name} is not followed.",
    },
    "fr": {
        "done": "{name} : fait.",
        "done_count": "{name} : fait, {count}/{target}.",
        "skipped": "{name} : sauté.",
        "snoozed": "{name} : reporté à {time}.",
        "restocked": "{name} : stock de {quantity} {unit}.",
        "at": "{name} à {time}",
        "left": "Reste à faire : {items}.",
        "all_done": "Plus rien à faire aujourd'hui.",
        "tomorrow": "Demain : {items}.",
        "tomorrow_none": "Rien de prévu demain.",
        "progress": "Fait : {done} sur {total}.",
        "week": "Cette semaine : {rate} %.",
        "person": "{person} : {text}",
        "state": "{name} : {state}.",
        "streak": "Série : {days} jours.",
        "next": "Prochain : {when}.",
        "stock": "Stock : {quantity} {unit}, environ {days} jours.",
        "err_person": "Je ne connais pas {person} dans Rituels.",
        "err_ritual": "Je ne trouve pas de rituel nommé {name}.",
        "err_ambiguous": "Plusieurs rituels correspondent à {name} : {names}.",
        "err_nothing_open": "Plus rien à faire pour {name} aujourd'hui.",
        "err_not_tracked": "{name} est un simple rappel : rien à valider.",
        "err_no_stock": "Le stock de {name} n'est pas suivi.",
    },
    "de": {
        "done": "{name}: erledigt.",
        "done_count": "{name}: erledigt, {count}/{target}.",
        "skipped": "{name}: übersprungen.",
        "snoozed": "{name}: verschoben auf {time}.",
        "restocked": "{name}: Vorrat jetzt {quantity} {unit}.",
        "at": "{name} um {time}",
        "left": "Noch zu tun: {items}.",
        "all_done": "Heute ist nichts mehr zu tun.",
        "tomorrow": "Morgen: {items}.",
        "tomorrow_none": "Morgen ist nichts geplant.",
        "progress": "Erledigt: {done} von {total}.",
        "week": "Diese Woche: {rate} %.",
        "person": "{person}: {text}",
        "state": "{name}: {state}.",
        "streak": "Serie: {days} Tage.",
        "next": "Nächstes Mal: {when}.",
        "stock": "Vorrat: {quantity} {unit}, etwa {days} Tage.",
        "err_person": "{person} ist in Rituale nicht bekannt.",
        "err_ritual": "Ich finde kein Ritual namens {name}.",
        "err_ambiguous": "Mehrere Rituale passen zu {name}: {names}.",
        "err_nothing_open": "Für {name} ist heute nichts mehr zu tun.",
        "err_not_tracked": "{name} ist nur eine Erinnerung: nichts abzuhaken.",
        "err_no_stock": "Der Vorrat von {name} wird nicht verfolgt.",
    },
    "es": {
        "done": "{name}: hecho.",
        "done_count": "{name}: hecho, {count}/{target}.",
        "skipped": "{name}: saltado.",
        "snoozed": "{name}: pospuesto a las {time}.",
        "restocked": "{name}: existencias ahora {quantity} {unit}.",
        "at": "{name} a las {time}",
        "left": "Queda por hacer: {items}.",
        "all_done": "No queda nada por hacer hoy.",
        "tomorrow": "Mañana: {items}.",
        "tomorrow_none": "Nada previsto mañana.",
        "progress": "Hecho: {done} de {total}.",
        "week": "Esta semana: {rate} %.",
        "person": "{person}: {text}",
        "state": "{name}: {state}.",
        "streak": "Racha: {days} días.",
        "next": "Próximo: {when}.",
        "stock": "Existencias: {quantity} {unit}, unos {days} días.",
        "err_person": "No conozco a {person} en Rituales.",
        "err_ritual": "No encuentro ningún ritual llamado {name}.",
        "err_ambiguous": "Varios rituales coinciden con {name}: {names}.",
        "err_nothing_open": "No queda nada por hacer para {name} hoy.",
        "err_not_tracked": "{name} es solo un recordatorio: no hay nada que marcar.",
        "err_no_stock": "Las existencias de {name} no se siguen.",
    },
    "id": {
        "done": "{name}: selesai.",
        "done_count": "{name}: selesai, {count}/{target}.",
        "skipped": "{name}: dilewati.",
        "snoozed": "{name}: ditunda hingga {time}.",
        "restocked": "{name}: stok sekarang {quantity} {unit}.",
        "at": "{name} pukul {time}",
        "left": "Masih harus dikerjakan: {items}.",
        "all_done": "Tidak ada lagi yang harus dikerjakan hari ini.",
        "tomorrow": "Besok: {items}.",
        "tomorrow_none": "Tidak ada rencana besok.",
        "progress": "Selesai: {done} dari {total}.",
        "week": "Minggu ini: {rate}%.",
        "person": "{person}: {text}",
        "state": "{name}: {state}.",
        "streak": "Beruntun: {days} hari.",
        "next": "Berikutnya: {when}.",
        "stock": "Stok: {quantity} {unit}, sekitar {days} hari.",
        "err_person": "Saya tidak mengenal {person} di Rituals.",
        "err_ritual": "Saya tidak menemukan ritual bernama {name}.",
        "err_ambiguous": "Beberapa ritual cocok dengan {name}: {names}.",
        "err_nothing_open": "Tidak ada lagi yang harus dikerjakan untuk {name} hari ini.",
        "err_not_tracked": "{name} hanya pengingat: tidak ada yang perlu ditandai.",
        "err_no_stock": "Stok {name} tidak dipantau.",
    },
}


def assist_texts(language: str) -> dict[str, str]:
    """Assist texts in ``language`` (``fr-CA`` → ``fr``), English otherwise."""
    lang = (language or "en").split("-")[0].lower()
    return ASSIST_TEXTS.get(lang, ASSIST_TEXTS["en"])


# -- Markdown → plain text ---------------------------------------------------

_LINK = re.compile(r"!?\[([^\]]*)\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)")
_HEADING = re.compile(r"^\s{0,3}#{1,6}\s+(.*?)\s*#*\s*$")
_QUOTE = re.compile(r"^\s{0,3}>\s?")
_RULE = re.compile(r"^\s{0,3}([-*_])(\s*\1){2,}\s*$")
_BULLET = re.compile(r"^(\s*)[*+-]\s+")
_STRONG = re.compile(r"(\*\*|__)(?=\S)(.+?)(?<=\S)\1")
_EM_STAR = re.compile(r"(?<![\w*])\*(?=\S)(.+?)(?<=\S)\*(?![\w*])")
_EM_UNDERSCORE = re.compile(r"(?<!\w)_(?=\S)(.+?)(?<=\S)_(?!\w)")
_STRIKE = re.compile(r"~~(?=\S)(.+?)(?<=\S)~~")
_CODE = re.compile(r"`([^`]*)`")
_TAG = re.compile(r"</?[A-Za-z][^>]*>")


def plain_text(markdown: str | None) -> str:
    """Instructions written in Markdown, as readable plain text.

    For the calendar (read by apps and Assist) and anything else that is not
    the panel: emphasis and heading marks go, bullets become ``- `` and
    numbers stay, a link ``[text](url)`` becomes ``text (url)``, a quote loses
    its ``>``. Raw HTML tags are dropped.
    """
    if not markdown:
        return ""
    lines: list[str] = []
    for raw in markdown.replace("\r\n", "\n").split("\n"):
        line = raw.rstrip()
        if _RULE.match(line):
            continue
        line = _QUOTE.sub("", line)
        if heading := _HEADING.match(line):
            line = heading.group(1)
        line = _BULLET.sub(lambda m: f"{m.group(1)}- ", line)
        line = _CODE.sub(lambda m: m.group(1), line)
        line = _LINK.sub(
            lambda m: m.group(2) if m.group(1) in ("", m.group(2))
            else f"{m.group(1)} ({m.group(2)})",
            line,
        )
        line = _TAG.sub("", line)
        line = _STRONG.sub(lambda m: m.group(2), line)
        line = _STRIKE.sub(lambda m: m.group(1), line)
        line = _EM_STAR.sub(lambda m: m.group(1), line)
        line = _EM_UNDERSCORE.sub(lambda m: m.group(1), line)
        lines.append(line)
    text = "\n".join(lines)
    return re.sub(r"\n{3,}", "\n\n", text).strip("\n").rstrip()
