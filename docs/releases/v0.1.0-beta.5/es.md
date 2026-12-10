Rituals beta 5: **correcciones y novedades tras la primera prueba real**. Los rituales existentes siguen funcionando sin volver a crearlos.

### Correcciones
1. **Nada antes de crear un ritual.** Un ritual creado por la tarde ya no muestra las horas de la mañana como pendientes, no las cuenta como perdidas ni envía recordatorios atrasados. Un ritual *N veces por semana* creado a mitad de semana tiene un objetivo prorrateado esa semana (`ceil(objetivo × días restantes / 7)`), y el primer día de un ritual *N veces al día* nunca cuenta como perdido. Un periodo en pausa con el interruptor *Activo* tampoco cuenta nunca como perdido. Los rituales creados con una versión anterior empiezan en su primera realización registrada, o en la actualización.
2. **Simples referencias.** *Sin seguimiento* + perfil *Ninguno* ya se acepta: el ritual aparece en el calendario y, atenuado, en el panel, sin notificación, tarea ni recuento.
3. **Hora indicativa de las cuotas** en el panel y la tarjeta: `~17:00` para una cuota semanal, el próximo recordatorio para una diaria.
7. **`via_device` obsoleto.** Los dispositivos de los rituales se vinculan ahora a la persona por id de dispositivo: ya no hay aviso en el registro (eliminación prevista en Home Assistant 2027.8).

### Novedades
4. **Programas:** `rest_seconds` opcional por bloque y por ejercicio (ejercicio > bloque > programa; en un superset o un circuito, el descanso llega tras el último ejercicio de la ronda), y `"per_side": true` para ejercicios unilaterales: el modo guiado pide izquierda y derecha, `rituals.log_session` acepta `[izquierda, derecha]` por serie, y la doble progresión sigue el lado más débil. Las repeticiones fijas (`min` = `max`) suben la carga tras `sessions_at_top` sesiones al máximo.
5. **Horas ancladas:** *Todos los días* y *Algunos días de la semana* pueden seguir una entidad con marca de tiempo (sensor de marca de tiempo, `sun.sun` con `next_rising`…), con un desfase en minutos y una hora de respaldo. Las realizaciones no se mueven cuando el anclaje cambia; el sensor de próximo vencimiento muestra los anclajes.
6. **Escalada de las cuotas semanales:** opción *Insistir cuando la semana se complica*. En cuanto los días que quedan después de hoy no superan las veces que faltan (1 de 3 el viernes), el recordatorio del día usa el perfil *Insistente*, y el panel muestra «quedan 2 en 3 días».
8. **Balance semanal:** `sensor.rituals_<persona>_week` añade `rituals` (hecho, previsto, omitido, perdido y racha por ritual), `sessions`, `period_start` y `period_end`; nuevo `sensor.rituals_<persona>_last_week`, fijo en la semana anterior, para un balance el lunes. Las referencias y los simples recordatorios quedan fuera.

### Requisitos
- Home Assistant **2026.3** o posterior. Recarga la página (o vacía la caché de la app complementaria) tras actualizar.
