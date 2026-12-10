Rituals beta 3: **sesiones de entrenamiento con doble progresión**.

### Programas
Un ritual de tipo *sesión de entrenamiento* sigue un programa JSON: bloques (simple, superserie, circuito) de ejercicios, cada uno con series, un rango de repeticiones y una carga (`weight` en kg o lb, `level`, `bodyweight`, `time`). Impórtalo con `rituals.import_program`; importarlo de nuevo lo sustituye y conserva el historial de los ejercicios que siguen presentes. El formato está en la guía de uso.

### Registro y progresión
- `rituals.log_session` registra las repeticiones de cada serie (y la carga si cambió) y marca la sesión como hecha, o *parcial* si faltan series.
- **Doble progresión**: cuando todas las series alcanzan el máximo del rango durante 2 sesiones seguidas (ajustable por ejercicio), Rituals propone el siguiente escalón y volver a empezar desde el mínimo. Nunca es automático: responde con `rituals.accept_progression`; una propuesta rechazada vuelve más tarde.
- `rituals.set_load` fija una carga a mano, con la fecha en que se alcanzó.
- `rituals.export` exporta los programas, el historial de sesiones y las ocurrencias (JSON o CSV).
- El evento `rituals_progression_proposed` permite que una automatización te avise de una propuesta.

### Entidades
Un sensor por ejercicio: carga actual, desde cuándo, última sesión y progresión propuesta. El historial de sesiones nunca se borra.

### Requisitos
- Home Assistant **2026.3** o posterior. Las sesiones se registran con servicios hasta que llegue el panel lateral.
