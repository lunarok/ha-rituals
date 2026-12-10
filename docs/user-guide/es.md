# Rituals: guía de uso

> **Estado:** versión 0.1 (beta). Esta guía se actualiza con cada versión.

## Qué hace la integración

Rituals sigue las pequeñas cosas que quieres hacer con regularidad: las
**tomas** (suplementos, tratamientos), las **sesiones de entrenamiento** y
las **actividades** (respiración, estiramientos, caminar…). Te las recuerda
en el momento adecuado, en una sola notificación, y lleva la cuenta de lo
hecho, omitido o perdido.

Cada ritual genera **ocurrencias** con fecha. Una ocurrencia está
*pendiente*, *hecha*, *pospuesta*, *omitida* o *perdida* (una vez pasado su
día, o su semana para una cuota semanal).

## Primeros pasos

### Añadir una persona

*Ajustes → Dispositivos y servicios → Añadir integración → Rituals*, y
elige una persona (`person.*`). Cada persona del hogar tiene su propia
entrada, con sus rituales, notificaciones e historial.

Después abre *Configurar* en la entrada de la persona para elegir el
**servicio de notificación** (su app Companion) y los ajustes de los
recordatorios.

### Añadir un ritual

En la entrada de la persona, *Añadir un ritual*. Tres pasos:

1. nombre, tipo, ritmo, perfil de recordatorio y *Seguir la realización*;
2. horario: horas, días o número de veces, según el ritmo;
3. detalles: dosis e indicaciones para una toma, duración y enlace (audio
   guiado, vídeo) para una actividad.

Cada ritual es un dispositivo con sus propias entidades. *Editar el ritual*
lo cambia en cualquier momento.

## Tipos y ritmos

Un ritual combina un **tipo** (qué) y un **ritmo** (cuándo).

| Ritmo | Ejemplo | Recordatorios |
|---|---|---|
| Todos los días | 08:00 y 19:00 | a cada hora |
| Algunos días de la semana | lunes, miércoles, viernes a las 18:00 | a cada hora, esos días |
| N veces al día | 3 veces, sin hora fija | a las horas de recordatorio opcionales |
| N veces por semana | 3 veces, días flexibles | a la hora de recordatorio, los días aún no hechos |

Para *N veces al día* y *N veces por semana*, la ocurrencia es un contador
(0…N) del día o de la semana.

## Perfiles de recordatorio y seguimiento

| Perfil | Notificación | Repeticiones |
|---|---|---|
| Ninguno | no | no |
| Simple | sí | no |
| Insistente | sí | sí (15 y 45 min por defecto) |
| Noche | sí, sin sonido | no |

**Seguir la realización** decide si el ritual cuenta:

- *activado*: el ritual aparece en la lista del día, tiene un botón
  *Hecho*, y una ocurrencia omitida cuenta como **no hecha** en las tasas y
  las rachas;
- *desactivado*: un simple recordatorio. Aparece una vez en la notificación
  y desaparece en la siguiente actualización; no hay nada que marcar y
  nunca se cuenta.

Un ritual sin recordatorio ni seguimiento no haría nada: el formulario lo
rechaza.

## Notificaciones

Rituals mantiene **como máximo una notificación** por persona en el
teléfono. Cuando algo vence, la notificación enumera todo lo pendiente
ahora, incluido lo que vence dentro de la **ventana de agrupación** (5 min
por defecto) y lo que se está recordando de nuevo. Cada nuevo recordatorio
**sustituye** la notificación en lugar de añadir otra. Marcar un elemento,
desde cualquier lugar, la actualiza **sin sonido**, o la quita si no queda
nada.

### Botones

- Varios elementos: *Todo hecho*, *Posponer*, *Abrir*.
- Un elemento: *Hecho*, *Posponer*, *Omitir*.

La duración del aplazamiento se ajusta en las opciones de la persona
(30 min por defecto). *Abrir* lleva al **panel Rituales**, directamente al ritual cuando la
notificación muestra solo uno (una sesión se abre en modo guiado).

### Horas de silencio y privacidad

Los recordatorios que caen en las **horas de silencio** se aplazan hasta su
final, agrupados en una notificación. *Ocultar el detalle en la pantalla de
bloqueo* hace que la notificación sea privada en Android: el contenido se
muestra al desbloquear el teléfono.

## Sesiones de entrenamiento

### Programa

Un ritual de tipo *sesión de entrenamiento* sigue un **programa**: un
documento JSON con bloques (simple, superserie, circuito) de ejercicios. Cada
ejercicio tiene un número de series, un rango de repeticiones y una carga.
Impórtalo con `rituals.import_program` (destino: el dispositivo del ritual);
importarlo de nuevo lo sustituye y conserva el historial de los ejercicios
que siguen presentes.

```json
{"name": "Full body A", "rest_seconds": 90, "blocks": [
  {"id": "A", "type": "superset", "exercises": [
    {"id": "squat", "name": "Squat", "sets": 4, "reps": {"min": 8, "max": 15},
     "load": {"type": "weight", "unit": "kg", "step": 2.5, "start": 20}}]}]}
```

| Tipo de carga | Ajustes | Progresión |
|---|---|---|
| `weight` | unidad (kg o lb), escalón, inicio | + escalón |
| `level` | lista ordenada de niveles, inicio | nivel siguiente |
| `bodyweight` | ninguno | solo repeticiones |
| `time` | escalón en segundos, inicio | + escalón (las repeticiones son segundos) |

### Registrar una sesión

`rituals.log_session` registra las repeticiones de cada serie (y la carga, si
cambió) y marca la sesión como hecha; es *parcial* si faltan series. Cada
ejercicio tiene un sensor: carga actual, desde cuándo, última sesión y si hay
una progresión propuesta.

### Doble progresión

Cada ejercicio tiene un rango de repeticiones [min, max]. Cuando **todas las
series** alcanzan max durante `sessions_at_top` sesiones seguidas (2 por
defecto), Rituals **propone** el siguiente escalón (carga + escalón o nivel
siguiente) y volver a empezar desde min. Nunca se aplica solo: responde con
`rituals.accept_progression`. Una propuesta rechazada vuelve tras el mismo
número de sesiones. `rituals.set_load` fija una carga a mano. El historial
nunca se borra.

## Panel y tarjeta

### Panel lateral

La entrada **Rituales** de la barra lateral está abierta a todos los
usuarios: cada uno ve su propia persona (la vinculada a su usuario de Home
Assistant) y los administradores pueden cambiar entre todas las personas.
Tiene cuatro pestañas:

- **Hoy**: la lista del día con *Hecho*, *Omitir*, *Posponer* y *Deshacer*.
  Toca un ritual para ver su detalle: dosis, instrucciones, enlace y un
  temporizador para las actividades con duración.
- **Semana**: una cuadrícula ritual × día con el estado de cada ocurrencia y
  el avance de las cuotas semanales; recorre las semanas pasadas.
- **Sesiones**: el modo guiado, un ejercicio a la vez (*Hecho* en la línea
  de una sesión también lo abre). Ajusta las
  repeticiones de cada serie con − / +, inicia el temporizador de descanso,
  salta un ejercicio, acepta o rechaza una progresión propuesta y mira la
  evolución de la carga. *Terminar la sesión* la registra. *Programa*
  muestra, importa o descarga el programa JSON.
- **Historial**: los últimos días (de 7 a 365) y la exportación JSON.

Todo se actualiza al instante cuando un ritual se marca en otro lugar
(notificación, lista de tareas, automatización).

### Tarjeta del panel de control

La tarjeta muestra los rituales del día con sus botones y un acceso directo
al panel. No hace falta añadir ningún recurso: busca *Rituals* en el
selector de tarjetas o usa YAML:

```yaml
type: custom:rituals-card
title: Rituals          # optional
entry_id: 0123abcd...   # optional: the viewer's own person by default
hide_closed: false      # optional
```

## Entidades

| Entidad | Contenido |
|---|---|
| `todo.rituals_<persona>` | lista del día: marcar un elemento lo da por hecho |
| `calendar.rituals_<persona>` | ocurrencias pasadas y próximas |
| `sensor.rituals_<persona>_today` | tasa de realización del día, con las listas de pendientes y hechos |
| `sensor.rituals_<persona>_week` | tasa de realización de la semana, con las cuotas semanales |
| por ritual | próximo vencimiento, racha, interruptor *Activo* para pausarlo |
| por ejercicio | carga actual, desde cuándo, progresión propuesta |

## Servicios

| Servicio | Efecto |
|---|---|
| `rituals.complete` | marca como hecho |
| `rituals.skip` | omite |
| `rituals.snooze` | pospone el recordatorio (minutos) |
| `rituals.import_program` | importa un programa de entrenamiento |
| `rituals.log_session` | registra una sesión |
| `rituals.accept_progression` | acepta o rechaza un escalón propuesto |
| `rituals.set_load` | fija una carga a mano |
| `rituals.export` | exporta el historial (JSON o CSV) |

Cada servicio apunta a una ocurrencia (`occurrence_id`, el uid del elemento
de la lista), a un ritual (su dispositivo: la ocurrencia actual) o a una
persona (todo lo pendiente ahora).

## Preguntas

**¿Es el difusor de perfume Rituals?** No. Esa es la integración *Rituals
Perfume Genie* (`rituals_perfume_genie`); ambas pueden instalarse a la vez.

**¿Qué pasa con mi historial?** Las ocurrencias se conservan un año por
defecto (*Conservar el historial de ocurrencias* en las opciones); las
sesiones de entrenamiento se conservarán siempre.
