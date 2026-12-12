# Rituals: guía de uso

> **Estado:** versión 1.1 (estable). Esta guía se actualiza con cada versión.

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

1. nombre, tipo, ritmo, perfil de recordatorio, *Seguir la realización* y *Asistentes de voz y agentes de IA*;
2. horario: horas, días o número de veces, según el ritmo;
3. detalles: dosis e indicaciones para una toma, duración y enlace (audio
   guiado, vídeo) para una actividad.

Cada ritual es un dispositivo con sus propias entidades. *Editar el ritual*
lo cambia en cualquier momento.

### Instrucciones en Markdown

Las instrucciones de un ritual, y las de un ejercicio de un programa, admiten
**Markdown**: se muestran con formato en el panel, la tarjeta y la sesión
guiada, y como texto simple en el calendario (que Assist también lee).

- párrafos y saltos de línea simples;
- `**negrita**` y `*cursiva*`;
- listas `- elemento` y `1. elemento`;
- enlaces `[texto](https://…)`;
- títulos `### Título`;
- citas `> Cuidado…` para una advertencia.

Las imágenes y el HTML sin procesar no se admiten.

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

Un ritual empieza al crearse: las ocurrencias anteriores no existen, así
que nada de más temprano en el día aparece ni se pierde. Un ritual *N veces
por semana* creado a mitad de semana tiene un objetivo prorrateado esa semana
(3 por semana creado un jueves: 2). Pausar un ritual con su interruptor
*Activo* funciona igual: el periodo en pausa nunca cuenta como perdido.

En lugar de horas fijas (o además), *Todos los días* y *Algunos días de la
semana* pueden seguir una **entidad de anclaje** que contiene una marca de
tiempo (un sensor de marca de tiempo, o `sun.sun` con el atributo
`next_rising`), con un desfase en minutos. La hora sigue la hora del día de
la entidad; si no tiene, se usa una hora de respaldo.

*N veces por semana* puede **insistir cuando la semana se complica**: en
cuanto los días que quedan después de hoy no superan las veces que faltan
(1 de 3 el viernes), el recordatorio del día usa el perfil *Insistente*, y el
panel muestra cuántas faltan.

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

Con el seguimiento *desactivado* y el perfil *Ninguno*, el ritual es una
simple **referencia**: aparece en el calendario y, atenuado, en el panel,
pero nunca se notifica, nunca está en la lista de tareas y nunca se cuenta.

## Existencias de las tomas

Una toma puede seguir sus **existencias**: en los detalles del ritual,
indique *Existencias por toma* (1 cápsula, 2 gotas, 0,5 para media
pastilla…), opcionalmente su unidad y el *Aviso de existencias* (7 días por
defecto). Deje *Existencias por toma* vacío para no seguirlas.

- Indique las existencias una vez en el panel (ficha del ritual,
  *Existencias*: *Añadir* una caja nueva o *Fijar en* tras contar) o con
  `rituals.restock`.
- Cada toma marcada como hecha consume las *Existencias por toma*; deshacerla
  las devuelve. Mientras no se indiquen, no se descuenta nada.
- Los días restantes siguen el ritmo (dos tomas al día consumen el doble de
  rápido). Cuando llegan al aviso, la línea del ritual lo indica en el panel y
  en la notificación, y se emite una vez el evento `rituals_stock_low`, para
  sus propias automatizaciones (lista de la compra, mensaje…).
- El sensor *Existencias* del ritual da la cantidad, con `days_left` y `low`
  como atributos.

## Notificaciones

Rituals mantiene **como máximo una notificación** por persona en el
teléfono. Cuando algo vence, la notificación enumera todo lo pendiente
ahora, incluido lo que vence dentro de la **ventana de agrupación** (5 min
por defecto) y lo que se está recordando de nuevo. Cada nuevo recordatorio
**sustituye** la notificación en lugar de añadir otra. Marcar un elemento,
desde cualquier lugar, la actualiza **sin sonido**, o la quita si no queda
nada.

Un elemento sin respuesta tras sus propios recordatorios (y repeticiones)
se lista una vez más con el recordatorio del ritual siguiente, con su hora
(*desde las 08:00*), y luego sale de la notificación: los recordatorios ya
no se acumulan todo el día. Sigue abierto en el panel y la lista de
tareas hasta el final del día, cuando cuenta como perdido.

### Botones

El título muestra la hora del recordatorio que la ha disparado. Las
líneas siguen este orden: lo que vence ahora, luego los recordatorios
repetidos *(recordatorio)*, luego las cuotas *(1/3 esta semana)*. Un
elemento pendiente de antes conserva su propia hora *(desde las 12:00)*.
Un ritual *N veces por semana* o *N veces al día* solo aparece en sus
propios recordatorios, nunca arrastrado por el de otro ritual. Los puntos
de referencia nunca aparecen.

- Un elemento: *Hecho*, *Posponer*, *Omitir*.
- Varios elementos, todos pendientes ahora: *Todo hecho*, *Posponer*,
  *Abrir*.
- Dos elementos que no vencen ambos ahora (un retraso o una cuota): un
  botón *✓ nombre* por elemento, y *Abrir*.
- Más elementos: *✓ nombre* (o *✓ N*) marca solo lo que vence ahora,
  *Posponer*, *Abrir*. Los retrasos y las cuotas se marcan desde el panel.

Android muestra como máximo tres botones. Tras *Todo hecho* o *Posponer*,
la notificación se actualiza sin sonido y no vuelve con los demás
elementos. La duración del aplazamiento se ajusta en las opciones de la
persona (30 min por defecto). *Abrir* lleva al **panel Rituales**,
directamente al ritual cuando la notificación muestra solo uno (una sesión
se abre en modo guiado).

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

Opcional: `rest_seconds` en un bloque o un ejercicio (manda el del
ejercicio, luego el del bloque y luego el del programa; en un superset o un
circuito, el descanso llega tras el último ejercicio de la ronda), y
`"per_side": true` para un ejercicio unilateral: el modo guiado pide
izquierda y derecha, y la progresión sigue el lado más débil. Se aceptan
repeticiones fijas (`"reps": {"min": 12, "max": 12}`).

### Variantes más difíciles

Una carga `level` puede pasar a una **variante más difícil** del ejercicio
(flexiones de rodillas, luego flexiones). Un nivel es entonces un objeto con
sus propios `reps`, `instructions` y `media`; cada uno es opcional y
sustituye al del ejercicio mientras ese nivel sea la carga actual. Nombres
simples y variantes pueden mezclarse: los programas existentes siguen
siendo válidos.

```json
{"id": "pushups", "name": "Push-ups", "sets": 3, "reps": {"min": 8, "max": 15},
 "load": {"type": "level", "levels": [
   "Knee push-ups",
   {"name": "Push-ups", "reps": {"min": 5, "max": 10},
    "instructions": "Body straight, chest to the floor."}]}}
```

La progresión sigue el rango de repeticiones del nivel actual, y la
propuesta indica volver a empezar el nivel siguiente desde su propio mínimo
(aquí 5). El modo guiado muestra las repeticiones, instrucciones y medio del
nivel actual. En el editor, el botón junto a un nivel abre sus detalles;
dejar un campo vacío usa el del ejercicio.

### Notas

Dos textos Markdown opcionales: `notes` en el programa (reglas generales,
mostradas en la pantalla de introducción de la sesión guiada y en la
pestaña Sesiones) y `note` en un bloque (mostrada encima del primer
ejercicio del bloque). El editor tiene un campo para cada uno.

```json
{"name": "Full body A", "notes": "Espirar en el esfuerzo.",
 "blocks": [{"id": "A", "type": "superset",
   "note": "Alternar A1 y A2, descanso tras A2.", "exercises": []}]}
```

### Editar el programa

En el panel, pestaña **Sesiones**, *Programa* abre el editor (*Crear el
programa* para una sesión sin programa). Tiene dos pestañas:

- **Editor**: el nombre del programa y el descanso por defecto, luego una
  tarjeta por bloque (identificador, tipo *simple* / *superserie* /
  *circuito*, descanso opcional tras el último ejercicio de la vuelta) con
  sus ejercicios. Plegado, un ejercicio se lee `A1 · Squat · 3 × 12–15 ·
  10 kg`; despliéguelo para cambiar series, repeticiones (*Fijo* iguala el
  máximo al mínimo), *por lado*, carga (peso: unidad, paso, inicio; niveles:
  lista editable y nivel inicial; tiempo: paso en segundos; peso corporal),
  progresión, descanso, instrucciones (*Escribir* / *Vista previa*) y
  medio. Las flechas mueven bloques y ejercicios; un ejercicio se puede
  duplicar.
- **JSON**: el programa como texto, para pegar, descargar o cargar desde un
  archivo. El editor solo se recarga desde un JSON válido.

Home Assistant comprueba cada cambio: un error aparece bajo su campo y
*Guardar* queda desactivado hasta corregirlo. Antes de guardar, el editor
indica el efecto del cambio en el historial:

- ejercicio con historial eliminado: el historial se conserva pero ya no se
  muestra;
- nuevo identificador para el mismo ejercicio: el historial no lo sigue;
- carga inicial cambiada cuando el ejercicio ya tiene una carga actual: se
  conserva la carga actual, salvo si marca *Fijar la carga en…*;
- nivel actual retirado de la lista.

El **identificador** de un ejercicio se crea a partir de su nombre. En cuanto
el ejercicio tiene historial, queda bloqueado: el historial y la carga están
ligados a él.

### Registrar una sesión

`rituals.log_session` registra las repeticiones de cada serie (y la carga, si
cambió) y marca la sesión como hecha; es *parcial* si faltan series. Cada
ejercicio tiene un sensor: carga actual, desde cuándo, última sesión y si hay
una progresión propuesta.

### Superseries y circuitos

La sesión guiada sigue un **plan** calculado por Home Assistant: una
pantalla por serie, con un solo contador (dos para `per_side`).

- Una **superserie** o un **circuito** se hace **por rondas**: A1 serie 1,
  A2 serie 1, descanso, A1 serie 2, A2 serie 2, descanso… Un bloque tiene
  tantas rondas como su ejercicio con más series; el que tiene menos sale
  de las últimas rondas. Un bloque **single** se hace ejercicio por
  ejercicio, todas las series seguidas.
- El **descanso** llega tras el último ejercicio de cada ronda (el del
  bloque, si no el del programa), también antes del bloque siguiente;
  dentro de una ronda los ejercicios se encadenan (*Encadena: A2 …*) salvo
  si un ejercicio tiene su propio descanso. La pantalla de descanso empieza
  sola, anuncia lo siguiente y ofrece *Saltar el descanso* y *+15 s*; el
  teléfono vibra o suena al final si el navegador lo permite.
- El contador viene **prerrellenado** con la misma serie de la sesión
  anterior, si no la serie anterior de esta sesión, si no el mínimo del
  rango. Un ejercicio `time` tiene un temporizador de esfuerzo.
- *Anterior* conserva los valores introducidos. *Saltar esta serie* omite
  una serie; *Saltar este ejercicio* quita sus series restantes.
- Un **resumen** muestra todas las series antes de *Guardar la sesión*:
  ahí se corrige cualquier valor. El historial es el mismo que ejercicio
  por ejercicio.
- La pantalla de introducción ofrece el desarrollo (*Por rondas* o
  *Ejercicio por ejercicio*), recordado en este dispositivo. La pantalla
  se mantiene encendida durante la sesión; cerrarla pide confirmación
  antes de perder las series, y una sesión sin guardar se puede reanudar
  durante una hora.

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
Tiene seis pestañas:

- **Hoy**: la lista del día con *Hecho*, *Omitir*, *Posponer* y *Deshacer*.
  Toca un ritual para ver su detalle: dosis, instrucciones, enlace y un
  temporizador para las actividades con duración.
- **Mañana**: la lista del día siguiente, solo lectura, para ver lo que
  viene (una sesión muestra su pantalla de introducción).
- **Semana**: una cuadrícula ritual × día con el estado de cada ocurrencia y
  el avance de las cuotas semanales; recorre las semanas pasadas.
- **Sesiones**: el modo guiado, una serie a la vez (*Hecho* en la línea
  de una sesión también lo abre). Ajusta las
  repeticiones de cada serie con − / +, inicia el temporizador de descanso,
  salta un ejercicio, acepta o rechaza una progresión propuesta y mira la
  evolución de la carga. *Terminar la sesión* la registra. *Programa*
  abre el editor de programa.
  Una sesión se abre con una **pantalla de introducción**: nombre del
  programa, notas, instrucciones del ritual, resumen (bloques · ejercicios
  · ~minutos) y *Empezar*; ⓘ vuelve a mostrar las notas durante la sesión,
  y la nota de un bloque aparece encima de su primer ejercicio. Cada
  tarjeta de sesión muestra las notas del programa (plegadas si son largas)
  y una tabla de cargas actuales con las sesiones al máximo (↑: una
  progresión espera).
- **Estadísticas**: la regularidad semana a semana (global, y una fila por
  ritual) y la curva de carga de cada ejercicio, de 4 a 52 semanas.
  Se listan todos los rituales seguidos, aunque aún no tengan nada
  previsto; los periodos anteriores a la creación de un ritual aparecen
  rayados (*aún no creado*) y no cuentan. *Últimos 30 días* muestra una
  barra por día, la tasa del sensor del día al final de cada día.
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
| `sensor.rituals_<persona>_week` | tasa de realización de la semana, con las cuotas semanales y un balance por ritual y por sesión |
| `sensor.rituals_<persona>_last_week` | lo mismo para la semana anterior, fijo: útil para un balance el lunes |
| por ritual | próximo vencimiento, racha, interruptor *Activo* para pausarlo |
| por toma con existencias | existencias, días restantes, bajo |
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
| `rituals.restock` | añade a las existencias de una toma o las fija |
| `rituals.export` | exporta el historial (JSON o CSV) |

Cada servicio apunta a una ocurrencia (`occurrence_id`, el uid del elemento
de la lista), a un ritual (su dispositivo: la ocurrencia actual) o a una
persona (todo lo pendiente ahora).

## Assist y agentes de IA

Rituals añade cinco intents a Home Assistant:

| Intent | Efecto |
|---|---|
| `RitualsComplete` | marca un ritual como hecho, por su nombre |
| `RitualsSkip` | lo salta |
| `RitualsSnooze` | pospone su recordatorio (minutos) |
| `RitualsRestock` | añade una cantidad a las existencias de una toma |
| `RitualsStatus` | lo que queda hoy o lo previsto mañana, el avance del día y la tasa de la semana; con un nombre, el estado, la racha, la próxima hora y las existencias de ese ritual |

**Los agentes de IA** (agentes de conversación OpenAI, Anthropic, Ollama…
con la API *Assist*, y el servidor MCP) los reciben como herramientas en
cuanto la lista de tareas de Rituals de una persona está expuesta en
*Ajustes → Asistentes de voz → Exponer*. Nada más que configurar: «he
tomado mi vitamina D», «¿qué me queda por hacer?».

**El agente Assist integrado** solo entiende sus propias frases: copie el
archivo de ejemplo de su idioma, `custom_sentences/<lang>/rituals.yaml` en
la carpeta `docs` del repositorio, a `<config>/custom_sentences/<lang>/` y
reinicie Home Assistant. Adapte las frases a su gusto.

Quién y qué es accesible:

- los rituales de una persona solo si su lista de tareas está expuesta al
  asistente;
- sin persona en la petición, la persona vinculada al usuario que habla va
  primero;
- un ritual solo si su opción *Asistentes de voz y agentes de IA* está
  activada (por defecto). Desactívela para un ritual que prefiera mantener
  lejos de un agente en la nube, como un medicamento. La opción solo cubre
  los intents de Rituals: la lista de tareas y el calendario siguen su
  propia exposición;
- un simple recordatorio (sin seguimiento) se puede posponer pero no
  marcar; un hito nunca es accesible.

El nombre se reconoce sin mayúsculas ni acentos, y basta una parte cuando
solo coincide un ritual.

## Preguntas

**¿Es el difusor de perfume Rituals?** No. Esa es la integración *Rituals
Perfume Genie* (`rituals_perfume_genie`); ambas pueden instalarse a la vez.

**¿Qué pasa con mi historial?** Las ocurrencias se conservan un año por
defecto (*Conservar el historial de ocurrencias* en las opciones); las
sesiones de entrenamiento se conservarán siempre.

**¿Puede Assist responder preguntas sobre mi día?** Sí: expón
`calendar.rituals_<persona>` a Assist. Cada evento lleva la dosis, las
instrucciones y el enlace del ritual (y un resumen para una sesión con
programa), y luego su estado («Pendiente», «Hecho a las 08:12»…); las
referencias solo llevan sus instrucciones. Un ritual *N veces por semana*
aparece como un evento por día a su hora de recordatorio: los días en que se
hizo, y luego hoy y los días restantes mientras no se alcance el objetivo.

**El panel o la tarjeta se quedan en blanco tras una actualización.** Cada
versión sirve sus archivos en una dirección nueva, y una página abierta
durante una actualización muestra *Rituals se ha actualizado* con un botón
*Recargar*. Un recurso de panel añadido a mano en `/rituals_static/` ya no
funciona (la dirección se retiró en la 0.12.0): una reparación en *Ajustes →
Sistema → Reparaciones* lo indica; elimine el recurso, la tarjeta se carga
automáticamente.

**No llega ningún recordatorio al teléfono.** Si el servicio de notificación
elegido para una persona ya no existe (app complementaria eliminada,
teléfono renombrado), una reparación lo indica: elija el servicio
`notify.mobile_app_…` actual en las opciones de la persona.

**¿Qué adjuntar a un informe de error?** Los diagnósticos de la persona
(*Ajustes → Dispositivos y servicios → Rituals → ⋮ → Descargar
diagnósticos*). Los nombres, dosis, instrucciones y enlaces se ocultan.
