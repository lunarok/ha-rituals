Rituals **0.12.0**, the first stable release: **Markdown instructions, a visual program editor, and help when something is wrong**. Changes since 0.1.0-beta.7.

### New
1. **Instructions in Markdown.** The instructions of a ritual and of an exercise show formatted in the panel, the card and the guided session: bold, italic, lists, links, headings and quotes. The calendar (and Assist) gets clean plain text: `**Squat**` becomes `Squat`, a link becomes `text (url)`. The *Instructions* field says so in the ritual form.
2. **Visual program editor.** In the **Sessions** tab, *Program* opens an editor: blocks (type, rest), exercises (sets, reps, per side, load and levels, progression, rest, instructions with preview, media), moved with arrows, duplicated or removed. The JSON stays available in a second tab (paste, download, load a file). Every change is checked by Home Assistant: errors show under their field and block *Save*; before saving, the editor tells what the change does to the history (exercise removed, new identifier, start load changed while a current load exists, current level removed) and can set the new load. A session without a program offers *Create the program*.
3. **Update banner.** A panel or card left open across an update shows *Rituals has been updated* with *Reload*.
4. **Diagnostics** (names, doses, instructions and links redacted) and **repairs**: notification service not found for a person, outdated dashboard resource.

### Changes
- The unversioned address `/rituals_static/` is removed (deprecated since 0.1.0-beta.6). If a dashboard resource still points there, a repair asks you to remove it: the card is loaded automatically.
- README: screenshots. User guide: *Instructions in Markdown*, *Editing the program*, and the new questions.

### Requirements
- Home Assistant **2026.3** or newer.
