Rituals **0.16.0**: **notas de programa, una pestaña Mañana y estadísticas más completas**. Nada que hacer: los programas existentes siguen siendo válidos.

### Novedades
1. **Notas de programa y de bloque.** Un programa puede llevar `notes` y un bloque una `note` (Markdown, opcional). La sesión guiada empieza ahora con una pantalla de introducción: nombre del programa, notas, instrucciones del ritual, resumen (bloques · ejercicios · ~minutos) y *Empezar*. El botón ⓘ vuelve a mostrar las notas durante la sesión, y la nota de un bloque aparece encima de su primer ejercicio. El editor visual tiene un campo para cada una, con vista previa.
2. **Pestaña Mañana.** Entre Hoy y Semana, la lista del día siguiente, solo lectura.
3. **Pestaña Sesiones.** Cada sesión muestra las notas del programa (plegadas si son largas) y una tabla de cargas actuales con las sesiones al máximo, además de un enlace a las curvas.
4. **Estadísticas.** Se listan todos los rituales seguidos, aunque aún no tengan nada previsto. Los periodos anteriores a la creación de un ritual aparecen rayados y ya no cuentan. Nueva vista *Últimos 30 días*: una barra por día, la tasa del sensor del día al final de cada día.

### Cambios
- Editor: *Fijo* se marca cuando el mínimo y el máximo de un ejercicio son iguales; desmarcarlo conserva el valor, y el JSON no cambia si no se edita nada.
- Websocket: `rituals/stats` acepta `granularity` (`week` o `day`) y `days`; `rituals/today` acepta `offset` (1 = mañana); `rituals/session` devuelve `instructions` y `minutes`.
- Guía de usuario y README actualizados.

### Requisitos
- Home Assistant **2026.3** o posterior.
