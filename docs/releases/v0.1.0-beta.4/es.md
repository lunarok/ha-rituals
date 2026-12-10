Rituals beta 4: **panel lateral y tarjeta del panel de control**.

### Panel lateral
Una entrada **Rituales** en la barra lateral, abierta a todos los usuarios: cada uno ve su propia persona y los administradores pueden cambiar de persona.
- **Hoy**: la lista del día con Hecho, Omitir, Posponer y Deshacer; toca un ritual para ver su dosis, instrucciones, enlace y temporizador.
- **Semana**: una cuadrícula ritual × día con el estado de cada ocurrencia y las cuotas semanales.
- **Sesiones**: modo guiado (también con *Hecho* en la línea de una sesión), un ejercicio a la vez: repeticiones por serie con − / +, temporizador de descanso, saltar un ejercicio, aceptar o rechazar una progresión propuesta, evolución de la carga. Importación y descarga del programa.
- **Historial**: los últimos 7 a 365 días y la exportación JSON.
- Actualización al instante cuando un ritual se marca en otro lugar.

### Tarjeta del panel de control
`custom:rituals-card` muestra los rituales del día con sus botones y un acceso directo al panel. No hace falta añadir ningún recurso: está en el selector de tarjetas.

### Notificaciones
El botón *Abrir* lleva ahora al panel, directamente al ritual cuando la notificación muestra solo uno.

### Requisitos
- Home Assistant **2026.3** o posterior. Tras actualizar, recarga la página (o vacía la caché de la app complementaria) para cargar el panel.
