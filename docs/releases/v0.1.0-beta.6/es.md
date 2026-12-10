Rituals beta 6: **el panel tras las actualizaciones y un calendario que dice qué hacer**. No tienes que hacer nada.

### Correcciones
1. **Panel o tarjeta en blanco tras una actualización.** El módulo común `rituals-common.js` se cargaba sin versión: un navegador podía conservar la copia antigua y romper el panel nuevo. Ahora todos los archivos se sirven en `/rituals_static/<version>/`: cada versión tiene direcciones nuevas y los archivos pueden guardarse en caché sin riesgo. Un recurso de Lovelace añadido a mano en `/rituals_static/` sigue funcionando por ahora (obsoleto).
2. **Los eventos del calendario llevan el contenido del ritual.** La descripción contiene la dosis, las instrucciones, un resumen para una sesión con programa (bloques, ejercicios, duración aproximada) y el enlace, y luego una línea de estado en el idioma del servidor («Pendiente», «Hecho a las 08:12», «Pospuesto hasta las 08:45», «Omitido», «Perdido»). Las referencias y los simples recordatorios no tienen línea de estado. Expón `calendar.rituals_<persona>` a Assist para preguntarle por tu día.

### Cambios
- Un ritual *N veces por semana* ya no aparece como un evento que cubre toda la semana: un evento por día a su hora de recordatorio (con su duración), para los días en que se hizo y, mientras no se alcance el objetivo, hoy y los días restantes.

### Requisitos
- Home Assistant **2026.3** o posterior.
