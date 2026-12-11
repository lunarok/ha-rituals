Rituals **0.17.0**: **supersets and circuits round by round** in the guided session. Nothing to do on your side: programs and history are unchanged.

### New
1. **A plan computed by Home Assistant.** The guided session now shows one set per screen. A superset or circuit goes round by round (A1 set 1, A2 set 1, rest, A1 set 2…); a single block stays exercise by exercise. Each screen shows the block and round (*Block A · Round 2/3*) and dots for the sets done in the block.
2. **Rest at the right time.** After the last exercise of each round (block rest, else program rest), with a timer that starts by itself, what comes next, *Skip the rest* and *+15 s*; inside a round, *Chain: A2 …*. A vibration or a beep at the end when the browser allows it.
3. **One counter per set**, pre-filled with the same set of the last session, else the previous set, else the bottom of the range; an effort timer for `time` exercises. *Skip this set* in addition to *Skip this exercise*; *Previous* keeps the values.
4. **Recap before saving**: every set, editable, then *Save the session*.
5. **Order of the session** on the intro screen: *By rounds* or *Exercise by exercise*, remembered on the device.
6. **The screen stays on** during the session (Screen Wake Lock). Closing asks before losing the sets; an unsaved session can be resumed within the hour.

### Changes
- `rituals/session` returns `plan` and `plan_by_exercise`; `log_session` and the history are unchanged.
- User guide: new section *Supersets and circuits*. README updated.

### Requirements
- Home Assistant **2026.3** or newer.
