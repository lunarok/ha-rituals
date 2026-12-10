Rituals **0.15.0**: **harder exercise variants**. Nothing to do on your side: existing programs keep working.

### New
1. **A level can be a harder variant.** In a `level` load, a level can now be an object with its own `reps`, `instructions` and `media` (for example knee push-ups at 8–15, then push-ups at 5–10). Each field is optional and replaces the exercise's own while that level is the current load. Plain names and variants can be mixed.
2. **Progression per variant.** The double progression follows the rep range of the current level, and the proposal says to start the next level again from its own min.
3. **Guided mode and editor.** The guided mode shows the reps, instructions and media of the current level, and starts a new level from its min. In the visual editor, the button next to a level opens its details.

### Changes
- The exercise sensor's `reps_min` and `reps_max` follow the current level.
- User guide: new section on harder variants. README updated.

### Requirements
- Home Assistant **2026.3** or newer.
