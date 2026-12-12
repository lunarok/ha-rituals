Rituals **1.1.0**: Assist y los agentes de IA ya pueden marcar, saltar, posponer y consultar tus rituales por su nombre.

### Novedades
1. **Por voz y por chat.** Cinco intents: marcar un ritual como hecho, saltarlo, posponerlo, reponer las existencias de una toma y preguntar qué queda hoy, qué hay previsto mañana o cómo va un ritual (estado, racha, próxima hora, existencias). Respuestas en español, inglés, francés, alemán e indonesio.
2. **Los agentes de IA** (agentes de conversación con la API Assist, servidor MCP) los reciben como herramientas en cuanto la lista de tareas de Rituals de una persona está expuesta en *Asistentes de voz*. Sin persona en la petición, la persona del usuario que habla va primero.
3. **Agente Assist integrado**: frases de ejemplo listas para usar en `docs/custom_sentences/<lang>/rituals.yaml`, para copiar en `<config>/custom_sentences/<lang>/`.
4. **Nueva opción de ritual *Asistentes de voz y agentes de IA*** (activada por defecto): desactívala para mantener un ritual, como un medicamento, fuera del alcance de los intents.

### Cambios
- Guía de usuario: nueva sección «Assist y agentes de IA».
- Ningún cambio en los rituales existentes: siguen accesibles hasta que desactives la opción.

### Requisitos
- Home Assistant **2026.3** o posterior.
