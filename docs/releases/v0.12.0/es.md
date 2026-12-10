Rituals **0.12.0**, la primera versión estable: **instrucciones en Markdown, un editor visual de programas y ayuda cuando algo falla**. Cambios desde la 0.1.0-beta.7.

### Novedades
1. **Instrucciones en Markdown.** Las instrucciones de un ritual y de un ejercicio se muestran con formato en el panel, la tarjeta y la sesión guiada: negrita, cursiva, listas, enlaces, títulos y citas. El calendario (y Assist) recibe texto simple y limpio: `**Squat**` pasa a `Squat`, un enlace pasa a `texto (url)`. El campo *Instrucciones* del formulario lo indica.
2. **Editor visual de programas.** En la pestaña **Sesiones**, *Programa* abre un editor: bloques (tipo, descanso), ejercicios (series, repeticiones, por lado, carga y niveles, progresión, descanso, instrucciones con vista previa, medio), que se mueven con flechas, se duplican o se eliminan. El JSON sigue disponible en una segunda pestaña (pegar, descargar, cargar un archivo). Home Assistant comprueba cada cambio: los errores aparecen bajo su campo y bloquean *Guardar*; antes de guardar, el editor indica el efecto en el historial (ejercicio eliminado, nuevo identificador, carga inicial cambiada con una carga actual, nivel actual retirado) y puede fijar la nueva carga. Una sesión sin programa ofrece *Crear el programa*.
3. **Aviso de actualización.** Un panel o una tarjeta abiertos durante una actualización muestran *Rituals se ha actualizado* con *Recargar*.
4. **Diagnósticos** (nombres, dosis, instrucciones y enlaces ocultos) y **reparaciones**: servicio de notificación no encontrado para una persona, recurso de panel obsoleto.

### Cambios
- Se retira la dirección sin versión `/rituals_static/` (obsoleta desde la 0.1.0-beta.6). Si un recurso de panel aún apunta allí, una reparación pide eliminarlo: la tarjeta se carga automáticamente.
- README: capturas de pantalla. Guía: *Instrucciones en Markdown*, *Editar el programa* y las nuevas preguntas.

### Requisitos
- Home Assistant **2026.3** o posterior.
