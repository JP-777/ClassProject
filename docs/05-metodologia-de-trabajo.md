# Metodología de trabajo

> Actualizado: 2026-11-28
> Cómo es una sesión de trabajo: qué hace JP, qué le dice a cada uno y en qué orden. Complementa a `02-roles-y-equipo.md` (quién hace qué) y a `comunicaciones/README.md` (cómo se escriben encargos y mensajes).

## La idea en una línea

**JP decide y aprueba; Kit organiza y asigna; los agentes ejecutan; Cat revisa y aconseja.** JP no reparte tareas a mano: habla con Kit, y a los agentes solo les dice "encargo nuevo".

## Frases que usa JP

| A quién | Frase | Qué pasa |
|---|---|---|
| Kit | **"Inicio de sesión"** | Kit lee avisos, tableros, canal, registro y bitácora; responde con el estado del proyecto y propone el plan de la sesión: qué encargos crear y para quién |
| Kit | **"Crea un encargo para <quién>: …"** | Kit redacta el encargo y entrega el bloque; JP lo publica con Kit Local |
| Kit | **"Estado"** | Kit resume qué hace cada agente, qué está bloqueado y qué PR esperan revisión |
| Kit | **"Cierre de sesión"** | Kit actualiza su bitácora, deja en el canal lo que Cat debe revisar y propone lo de la próxima sesión |
| Agente | **"Encargo nuevo"** | El agente abre su tablero y toma su siguiente encargo (o responde "sin encargos") |
| Agente | **"Guarda contexto"** | El agente escribe sus notas de contexto y queda listo para una conversación nueva |
| Cat | **"Revisión"** | Cat lee lo que pasó desde su última sesión (canal, bitácora, commits y PR), revisa lo "pendiente de revisión" y da su opinión |
| Cat | Cualquier decisión | Cat analiza opciones y recomienda; JP decide y Cat lo registra |

No hace falta explicarle nada más a un agente: su identidad, sus reglas y su procedimiento ya están en `AGENTS.md`, `CLAUDE.md` y su tablero.

## Una sesión, paso a paso

1. **Abrir** (2 minutos): `equipo` en la terminal abre una pestaña por agente, cada uno en su carpeta.
2. **Planificar con Kit** (10 minutos): "Inicio de sesión". JP ajusta el plan y aprueba. Kit entrega los encargos como bloques y JP los publica con Kit Local.
3. **Arrancar a los agentes**: en la pestaña de cada agente que tenga encargos, "encargo nuevo". Solo los roles permitidos en la fase actual (topes de `02-roles-y-equipo.md`).
4. **Dejar trabajar**: JP no tiene que mirar cada paso. Responde solo si un agente pregunta algo. Mientras tanto puede trabajar en su parte (diseño, personajes, pruebas con usuarios).
5. **Cuando un agente termina**:
   - Si fue un cambio de código, abre una PR. Kit crea el encargo de revisión para Calidad (`cal-cl1` revisa lo de Codex; lo de Claude Code lo revisa una instancia de Codex).
   - Con la revisión de Calidad, Kit le resume la PR a JP. **JP aprueba y fusiona en GitHub.** Ningún agente fusiona a `main`.
   - Al mismo agente se le dice otra vez "encargo nuevo" para que siga con lo siguiente.
6. **Si algo se traba**: el agente mueve su encargo a Bloqueados y avisa. JP se lo cuenta a Kit ("Estado") y deciden. Si es una decisión importante, se consulta a Cat.
7. **Cerrar** (10 minutos): "Cierre de sesión" a Kit. Al final del día, o al empezar el siguiente, "Revisión" a Cat.

## Cuándo abrir una conversación nueva

Una conversación larga cuesta cada vez más: cada mensaje reenvía todo lo anterior. La conversación se conserva solo cuando el trabajo necesita ese contexto.

| Situación | Qué se hace |
|---|---|
| Empieza un encargo nuevo (lo normal) | Conversación nueva. El agente se orienta con el encargo y sus notas |
| El encargo dice `contexto: continuar` | Se sigue en la misma conversación. Kit lo marca solo cuando el encargo depende directamente del anterior del mismo agente |
| A mitad de un encargo, el indicador de contexto de la herramienta pasa del **60 % usado** (Claude Code y Codex lo muestran) | "Guarda contexto" → conversación nueva → "encargo nuevo" |
| El agente se repite, se confunde o olvida reglas | Igual que el anterior, aunque no llegue al 60 % |

Para limpiar sin cerrar la pestaña: `bash tools/agentes/encargo-nuevo.sh --limpio <nombre>`. Envía el comando para empezar de cero de esa herramienta (`/clear` en Claude Code y Antigravity, `/new` en Codex) y después "encargo nuevo". Kit Local lo hará solo cuando el siguiente encargo diga `contexto: nuevo`.

Las notas de contexto de cada agente están en `docs/comunicaciones/privado/notas/<nombre>.md`: máximo 60 líneas, se reescriben al terminar cada encargo y al decir "guarda contexto".

## Reglas prácticas

- **Un encargo a la vez por agente.** Si JP quiere que un agente haga más cosas, se agregan como pendientes en su tablero, no se le piden por chat.
- **Lo que no está en el repo, no existe.** Si JP decide algo hablando con un agente, se lo cuenta a Kit o a Cat para que quede registrado.
- **Cerrar Konsole no borra nada.** Al volver a abrir el equipo, cada agente retoma su conversación anterior. Para abrir uno de cero: `bash ~/ClassProject/repo/tools/agentes/agente.sh --nuevo <nombre>`.
- **Si un agente hace algo fuera de lo esperado** (toca carpetas ajenas, otros repos o pide secretos), se cierra su pestaña y se le avisa a Kit. Los agentes trabajan sin confirmaciones con los permisos de JP.
- **El límite real es cuánto puede revisar JP.** Si se acumulan PR sin revisar, se abren menos agentes, no más.
- **Si se acaba la cuota de Cat**, Kit dirige solo y marca sus decisiones como "pendiente de revisión". Si se acaba la de un agente, sus encargos esperan o Kit los pasa a otra herramienta.

## Ritmo con 8 horas al día

| Momento | Qué |
|---|---|
| Inicio | Inicio de sesión con Kit; arrancar agentes |
| Mitad de la mañana y de la tarde | "Estado" a Kit; revisar y fusionar las PR listas |
| Final | Cierre de sesión con Kit; Revisión con Cat |
| Viernes | Cat revisa la semana contra la hoja de ruta y la puerta de la fase |
