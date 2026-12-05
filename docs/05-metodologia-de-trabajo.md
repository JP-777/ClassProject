# Metodología de trabajo

> Actualizado: 2026-11-28
> Cómo es una sesión de trabajo: qué hace JP, qué le dice a cada uno y en qué orden. Complementa a `02-roles-y-equipo.md` (quién hace qué) y a `comunicaciones/README.md` (cómo se escriben encargos y mensajes).

## La idea en una línea

**JP decide y aprueba; Cat define el trabajo de cada sesión y lo revisa al final; Kit lo convierte en encargos y dirige a los agentes; los agentes ejecutan.** JP no reparte tareas a mano: habla con Kit, y a los agentes solo les dice "encargo nuevo".

## Frases que usa JP

| A quién | Frase | Qué pasa |
|---|---|---|
| Cat | **"Plan de sesión"** | Cat escribe el plan del día (`docs/comunicaciones/privado/sesiones/AAAA-MM-DD.md`): objetivo, qué agentes trabajan, el trabajo de cada uno en orden y si cada trabajo necesita el contexto anterior. JP lo aprueba |
| Kit | **"Inicio de sesión"** | Kit lee el plan del día, el estado del repo y crea los encargos del primer trabajo de cada agente |
| Kit | **"Crea un encargo para <quién>: …"** | Kit redacta el encargo y entrega el bloque; JP lo publica con Kit Local |
| Kit | **"Estado"** | Kit resume qué hace cada agente, qué está bloqueado y qué PR esperan revisión |
| Kit | **"Cierre de sesión"** | Kit actualiza su bitácora, deja en el canal lo que Cat debe revisar y propone lo de la próxima sesión |
| Agente | **"Encargo nuevo"** | El agente abre su tablero y toma su siguiente encargo (o responde "sin encargos") |
| Agente | **"Guarda contexto"** | El agente escribe sus notas de contexto y queda listo para una conversación nueva |
| Cat | **"Revisión"** | Cat lee lo que pasó desde su última sesión (canal, bitácora, commits y PR), revisa lo "pendiente de revisión" y da su opinión |
| Cat | Cualquier decisión | Cat analiza opciones y recomienda; JP decide y Cat lo registra |

No hace falta explicarle nada más a un agente: su identidad, sus reglas y su procedimiento ya están en `AGENTS.md`, `CLAUDE.md` y su tablero.

## Una sesión, paso a paso

1. **Plan (Cat, 10 minutos):** JP le dice a Cat "Plan de sesión". Cat toma el siguiente módulo de `06-hoja-de-ruta.md`, revisa el estado y escribe el plan del día con la línea `equipo:` (qué agentes y con qué contexto). JP lo aprueba.
2. **Arranque (Kit y Kit Local):** JP le dice a Kit "Inicio de sesión". Kit entrega los encargos del primer trabajo de cada agente; JP los publica con Kit Local. Kit Local abre el equipo según el plan (`abrir-equipo.sh --plan`) y escribe "encargo nuevo" en la pestaña de cada agente.
3. **Trabajo:** los agentes trabajan solos. JP responde solo si preguntan algo y avanza en lo suyo.
4. **Cuando un agente termina:** Kit Local avisa a JP. Con un clic, el resultado le llega a Kit, que crea el siguiente encargo de ese agente según el plan. JP lo publica y Kit Local se lo avisa al agente. Si fue código, el siguiente paso es la revisión de Calidad y la PR que JP aprueba y fusiona en GitHub.
5. **Si algo se traba:** el agente mueve su encargo a Bloqueados. JP lo ve con Kit ("Estado"); si es una decisión importante, la consulta con Cat.
6. **Cierre:** cuando se acaba el plan o el tiempo, "Cierre de sesión" a Kit y "Revisión" a Cat. Cat compara lo hecho con el plan y prepara lo que pasa al siguiente.

Mientras Kit Local no tenga estas funciones (encargo C-E003), los pasos de Kit Local se hacen a mano: `bash tools/agentes/abrir-equipo.sh --plan <archivo>` y "encargo nuevo" en cada pestaña.

## Cuándo abrir una conversación nueva

Una conversación larga cuesta cada vez más: cada mensaje reenvía todo lo anterior. La conversación se conserva solo cuando el trabajo necesita ese contexto.

| Situación | Qué se hace |
|---|---|
| Empieza un encargo nuevo (lo normal) | Conversación nueva. El agente se orienta con el encargo y sus notas |
| El encargo dice `contexto: continuar` | Se sigue en la misma conversación. Lo define Cat en el plan de sesión, solo cuando el trabajo depende directamente del anterior del mismo agente; Kit lo copia al encargo |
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
| Inicio | Plan de sesión con Cat; Inicio de sesión con Kit |
| Mitad de la mañana y de la tarde | "Estado" a Kit; revisar y fusionar las PR listas |
| Final | Cierre de sesión con Kit; Revisión con Cat |
| Viernes | Cat revisa la semana contra la hoja de ruta y la puerta de la fase |
