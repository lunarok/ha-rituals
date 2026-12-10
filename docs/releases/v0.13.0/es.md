Rituals **0.13.0**: **las existencias de las tomas**. Nada cambia para una toma mientras no active sus existencias.

### Novedades
1. **Existencias de una toma.** En los detalles del ritual: *Existencias por toma* (1 cápsula, 2 gotas, 0,5…), una unidad opcional y el *Aviso de existencias* (7 días por defecto). Deje *Existencias por toma* vacío para no seguirlas.
2. **Reposición** desde el panel (ficha del ritual, *Existencias*: *Añadir* una caja o *Fijar en* tras contar) o con la nueva acción `rituals.restock`.
3. **Descuento automático.** Cada toma marcada como hecha consume existencias y deshacerla las devuelve (también para *N veces al día*).
4. **Días restantes según el ritmo previsto**, y un **aviso de existencias bajas**:
   - en la línea del ritual, en el panel y en la notificación;
   - con el evento `rituals_stock_low`, emitido una vez, para sus propias automatizaciones.
5. **Sensor *Existencias*** por ritual: la cantidad, con `days_left`, `low` y `since` como atributos.

### Cambios
- La exportación JSON y los diagnósticos incluyen las existencias.
- Guía: nueva sección *Existencias de las tomas*.

### Requisitos
- Home Assistant **2026.3** o posterior.
