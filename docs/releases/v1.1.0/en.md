Rituals **1.1.0**: Assist and AI agents can now tick, skip, snooze and ask about your rituals by name.

### New
1. **Voice and chat.** Five intents: mark a ritual done, skip it, snooze it, restock an intake, and ask what is left today, what is planned tomorrow or how one ritual is going (state, streak, next time, stock). Answers are spoken in English, French, German, Spanish and Indonesian.
2. **AI agents** (conversation agents using the Assist API, MCP server) get them as tools as soon as a person's Rituals to-do list is exposed in *Voice assistants*. Without a person in the request, the speaking user's person comes first.
3. **Built-in Assist agent**: ready-made example sentences in `docs/custom_sentences/<lang>/rituals.yaml`, to copy to `<config>/custom_sentences/<lang>/`.
4. **New ritual option *Voice assistants and AI agents*** (on by default): turn it off to keep a ritual, such as a medication, out of reach of the intents.

### Changes
- User guide: new section "Assist and AI agents".
- No change to existing rituals: they all stay reachable until you turn the option off.

### Requirements
- Home Assistant **2026.3** or newer.
