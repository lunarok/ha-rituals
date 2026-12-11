Rituals **0.17.0**: **superseries y circuitos por rondas** en la sesión guiada. Nada que hacer: programas e historial no cambian.

### Novedades
1. **Un plan calculado por Home Assistant.** La sesión guiada muestra ahora una serie por pantalla. Una superserie o un circuito va por rondas (A1 serie 1, A2 serie 1, descanso, A1 serie 2…); un bloque single sigue ejercicio por ejercicio. Cada pantalla indica el bloque y la ronda (*Bloque A · Ronda 2/3*) y puntos para las series hechas del bloque.
2. **El descanso en su momento.** Tras el último ejercicio de cada ronda (descanso del bloque, si no del programa), con un temporizador que empieza solo, lo siguiente, *Saltar el descanso* y *+15 s*; dentro de una ronda, *Encadena: A2 …*. Una vibración o un sonido al final si el navegador lo permite.
3. **Un contador por serie**, prerrellenado con la misma serie de la sesión anterior, si no la serie anterior, si no el mínimo del rango; un temporizador de esfuerzo para los ejercicios `time`. *Saltar esta serie* además de *Saltar este ejercicio*; *Anterior* conserva los valores.
4. **Resumen antes de guardar**: todas las series, editables, y luego *Guardar la sesión*.
5. **Desarrollo de la sesión** en la pantalla de introducción: *Por rondas* o *Ejercicio por ejercicio*, recordado en el dispositivo.
6. **La pantalla se mantiene encendida** durante la sesión (Screen Wake Lock). Cerrar pide confirmación antes de perder las series; una sesión sin guardar se puede reanudar durante una hora.

### Cambios
- `rituals/session` devuelve `plan` y `plan_by_exercise`; `log_session` y el historial no cambian.
- Guía de usuario: nueva sección *Superseries y circuitos*. README actualizado.

### Requisitos
- Home Assistant **2026.3** o posterior.
