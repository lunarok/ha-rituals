Rituals beta 7: **una notificación agrupada que dice cuándo y solo valida lo que vence**. No tiene que hacer nada.

### Correcciones
1. **El título muestra la hora del recordatorio que la disparó**, no la del elemento más antiguo. Orden de las líneas: lo que vence ahora, luego recordatorios repetidos *(recordatorio)*, luego cuotas *(1/3 esta semana)*. Un elemento pendiente de antes conserva su propia hora *(desde las 12:00)*.
2. **Una cuota ya no se cuela.** Un ritual *N veces por semana* o *N veces al día* solo se añade en sus propios recordatorios (hora indicativa, repeticiones, escalada de fin de semana), no en cada recordatorio de otro ritual.
3. **Todo hecho solo valida lo que vence ahora** (el recordatorio actual y sus repeticiones). La etiqueta solo dice *Todo hecho* si se marcarán todos los elementos listados; si no, los botones nombran lo que marcan.
4. Tras *Todo hecho* o *Posponer*, la actualización es silenciosa y no vuelve con los elementos que no vencían. Los puntos de referencia nunca aparecen en la notificación.

### Cambios
- Botones (Android muestra como máximo tres):
  - un elemento: *Hecho*, *Posponer*, *Omitir*;
  - varios elementos, todos pendientes ahora: *Todo hecho*, *Posponer*, *Abrir*;
  - dos elementos que no vencen ambos ahora: *✓ nombre* para cada uno, y *Abrir*;
  - más elementos: *✓ nombre* (o *✓ N*) para lo que vence ahora, *Posponer*, *Abrir*.
- Guía: *Notificaciones › Botones* describe el título, el orden de las líneas y los botones.

### Requisitos
- Home Assistant **2026.3** o posterior.
