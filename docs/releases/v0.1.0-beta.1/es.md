Primera vista previa de **Rituals**, un seguimiento de hábitos y rutinas de bienestar para Home Assistant. Esta beta sienta las bases: los recordatorios por notificación, las sesiones de entrenamiento y el panel lateral llegarán en las próximas versiones.

### Personas y rituales
Añade una entrada por persona (`person.*`) y luego un **ritual** por subentrada: un tipo (*toma*, *sesión de entrenamiento*, *actividad*), un ritmo (todos los días a horas fijas, algunos días de la semana, N veces al día sin hora fija, N veces por semana en días flexibles), un perfil de recordatorio (ninguno, simple, insistente, noche) y si se **sigue** la realización (desactivado: un simple recordatorio, nada que marcar).

### Entidades
- `todo.rituals_<persona>`: la lista del día, marcar un elemento lo da por hecho (desde Assist, los mosaicos y la app).
- `calendar.rituals_<persona>`: ocurrencias pasadas y próximas.
- `sensor.rituals_<persona>_today` y `_week`: tasas de realización; cuotas semanales en los atributos.
- Por ritual: próximo vencimiento, racha y un interruptor *Activo* para pausarlo.

### Servicios
`rituals.complete`, `rituals.skip`, `rituals.snooze`: por ocurrencia, por ritual o para una persona (todo lo pendiente ahora).

### No es el difusor de perfume
Esta integración (`rituals`) no tiene relación con *Rituals Perfume Genie* (`rituals_perfume_genie`); ambas pueden instalarse a la vez.

### Requisitos
- Home Assistant **2026.3** o posterior (icono incluido con la integración).
- Interfaz en inglés y francés.
