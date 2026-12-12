Rituals **1.0.0**: la primera versión mayor, con dos correcciones de notificaciones. Nada que hacer.

### Novedades
1. **Rituals 1.0.** Todo lo construido desde la 0.12 (instrucciones en Markdown, editor visual de programas, existencias de tomas, estadísticas, variantes de nivel, notas de programa, pestaña Mañana, sesiones por rondas) pasa a la versión 1.0. Los formatos (programas, historial, exportación) son estables.

### Cambios
- **Los recordatorios ya no se acumulan.** Un elemento sin respuesta tras sus propios recordatorios y repeticiones se lista una vez más con el recordatorio del ritual siguiente y luego sale de la notificación. Antes, cada elemento ignorado se quedaba hasta el final del día, y la notificación se convertía en una lista larga. El elemento sigue abierto en el panel y la lista de tareas, y cuenta como perdido al final del día.
- **«Todo hecho» ya no hace volver la notificación.** Hecho en varias líneas las cierra todas y actualiza el teléfono una sola vez. Antes, la notificación podía volver enseguida con los elementos más recientes.
- Guía de usuario: versión 1.0, y cómo los elementos atrasados salen de la notificación.
- Las versiones se publican solas cuando una pull request fusionada cambia la versión en `manifest.json` (README).

### Requisitos
- Home Assistant **2026.3** o posterior.
