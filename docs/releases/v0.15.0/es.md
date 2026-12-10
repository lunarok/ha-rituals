Rituals **0.15.0**: **variantes de ejercicios más difíciles**. Nada que hacer: los programas existentes siguen siendo válidos.

### Novedades
1. **Un nivel puede ser una variante más difícil.** En una carga `level`, un nivel puede ser ahora un objeto con sus propios `reps`, `instructions` y `media` (por ejemplo flexiones de rodillas a 8–15, luego flexiones a 5–10). Cada campo es opcional y sustituye al del ejercicio mientras ese nivel sea la carga actual. Nombres simples y variantes pueden mezclarse.
2. **Progresión por variante.** La doble progresión sigue el rango de repeticiones del nivel actual, y la propuesta indica volver a empezar el nivel siguiente desde su propio mínimo.
3. **Modo guiado y editor.** El modo guiado muestra las repeticiones, instrucciones y medio del nivel actual, y empieza un nivel nuevo en su mínimo. En el editor visual, el botón junto a un nivel abre sus detalles.

### Cambios
- `reps_min` y `reps_max` del sensor de ejercicio siguen el nivel actual.
- Guía de usuario: nueva sección sobre variantes más difíciles. README actualizado.

### Requisitos
- Home Assistant **2026.3** o posterior.
