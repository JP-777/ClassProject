# Comunicaciones

> Actualizado: 2026-11-26
> Cómo se comunican JP, Cat, Kit y los agentes, y cómo se asignan los encargos. Léelo una vez; después cada uno lee solo lo suyo.

## Qué lee cada uno

| Carpeta | Para quién | Qué hay |
|---|---|---|
| `publico/` | Todos: chats y agentes | `avisos.md`: lo que todos deben saber (reglas nuevas, cambios de fase, congelamientos) |
| `privado/tableros/` | Cada uno lee **solo su tablero** | El kanban de cada chat o agente: en curso, pendientes y bloqueados |
| `privado/encargos/activos/` | Solo quien tiene el encargo en su tablero | Un archivo por encargo |
| `privado/encargos/terminados/` | Nadie, salvo que un encargo activo lo enlace | Archivo histórico |
| `privado/sesiones/` | Kit y Kit Local, al empezar la sesión | Plan de cada sesión, escrito por Cat: objetivo, agentes, trabajo en orden y contexto |
| `privado/notas/` | Cada agente lee **solo sus notas**, al comenzar una conversación | Notas de contexto de cada agente (máx. 60 líneas) para retomar sin conversaciones largas |
| `privado/canales/` | Solo los dos participantes del canal | Conversaciones: preguntas, avisos y revisiones entre dos |

"Privado" ordena qué lee cada uno para no gastar tokens. El repo es público: aquí nunca van secretos (API keys, contraseñas ni datos de alumnos).

## Encargos (kanban)

Un **encargo** es una tarea con un responsable. Cada chat o agente tiene un **tablero** en `privado/tableros/<nombre>.md`:

```text
# Tablero de <nombre>
## En curso        (máximo 1)
## Pendientes      (en orden: el primero es el siguiente)
## Bloqueados      (con el motivo)
## Terminados recientes   (los últimos 5, solo ID y título)
```

Cada línea del tablero enlaza al archivo del encargo:

```text
- [K-E003](../encargos/activos/K-E003-endpoint-salud.md) · Endpoint de salud de la API · alta
```

### Dos frases distintas

- **"Encargo nuevo"**: atiende tu siguiente encargo (el procedimiento de abajo).
- **"Crea un encargo para <quién>: ..."**: redacta un encargo y ponlo en el tablero de ese destinatario.

### Cuando te dicen "encargo nuevo"

1. Haz `git pull` y abre **solo tu tablero**.
2. Si hay algo en **En curso**, continúa ese encargo.
3. Si no, toma el **primer pendiente**: muévelo a En curso en el tablero y cambia `estado: en-curso` en su archivo. Haz commit y push enseguida, para que nadie más lo tome.
4. Lee el archivo del encargo y solo los archivos que te indica. No abras `terminados/` ni los tableros de otros.
5. Si no hay pendientes, responde "sin encargos" y termina.

### Al terminar un encargo

1. Llena la sección **Resultado** del archivo: qué hiciste, rama o PR, qué quedó pendiente.
2. Cambia `estado: terminado` y la fecha en `terminado:`.
3. Mueve el archivo a `privado/encargos/terminados/AAAA-MM/`.
4. En tu tablero: quítalo de En curso y agrégalo arriba de Terminados recientes (deja solo 5).
5. Commit `encargo: <ID> terminado` y push.

Si te bloqueas, muévelo a **Bloqueados** con el motivo en una línea, avisa a quien te lo dio por su canal y toma el siguiente pendiente.

### Cómo se crea un encargo

1. Copia `privado/encargos/PLANTILLA.md` a `privado/encargos/activos/<ID>-<titulo-corto>.md` y llénala.
2. Agrega la línea al final de **Pendientes** del tablero del destinatario (o más arriba, si es urgente).
3. Commit `encargo: <ID> nuevo para <destinatario>` y push.

**ID de un encargo:** `<prefijo>-E<número>` con el prefijo de quien lo crea y su propia cuenta: `J-E001` (JP), `C-E001` (Cat), `K-E001` (Kit). Un agente usa el nombre de su instancia: `app-cx1-E001`. Así dos autores nunca repiten un ID.

**Quién da encargos a quién:**
- JP: a cualquiera.
- Cat: a Kit y a los agentes de apoyo de dirección (por ejemplo, diseño).
- Kit: a las instancias de los roles de ejecución (Plataforma, App, IA y contenido, Calidad).
- Un agente: a otro rol, cuando necesita algo fuera de sus carpetas (en vez de tocarlas).

## Canales

Un canal es una conversación entre dos: `privado/canales/<a>-<b>.md` (por ejemplo `cat-kit.md`, `kit-plat-cl1.md`). Sirve para preguntas, avisos y revisiones. **Las tareas no van en el canal: van como encargo.**

Formato de un mensaje:

```text
### K-003 · Kit → Cat · pregunta · abierto
2026-11-27
Un tema por mensaje.

> **Cat · 2026-11-28:** respuesta.
```

- Tipos: `pregunta`, `aviso`, `revisión` (una decisión "pendiente de revisión" que Kit tomó con JP).
- Estados: `abierto` → `respondido` → `cerrado`. Responde quien recibe; cierra quien escribió o JP.
- Mensajes nuevos arriba, en "Abiertos". Los cerrados pasan a "Cerrados" y se guardan los últimos 10.
- Al empezar una sesión, lee solo la sección "Abiertos" de tus canales.

## Varios chats del mismo asistente

Puede haber varios chats de Kit (o de Cat) a la vez, cada uno con un tema: uno para un encargo, otro para una herramienta. No se ven entre sí; lo único que comparten es el repo.

- Un chat por tema. Al cambiar de tema, chat nuevo.
- Los archivos compartidos (bitácora, canal, tableros) los puede reescribir cualquiera de esos chats: **releer `main` justo antes de armar cada bloque**, no al principio de la conversación.
- Los bloques se aplican de a uno. Si un bloque se armó antes de que se aplicara otro, el script lo detecta (líneas que "desaparecen") y hay que pedir que se rehaga.

## Reglas generales

1. **Haz `git pull` antes de leer y push justo después de cambiar** un tablero, un encargo o un canal.
2. Los cambios en `docs/comunicaciones/` se suben directo a `main`. El código, siempre por rama y PR.
3. Una decisión nunca vive solo en un canal o un encargo: se anota en `docs/03-registro-de-decisiones.md`.
4. Si dos no coinciden, ninguno insiste: se le pregunta a JP con las dos posiciones.
5. Kit lee el repo con el conector de GitHub de ChatGPT, que **no puede escribir**. Kit entrega sus cambios en bloques `<<<ARCHIVO ruta` … `>>>FIN` (y `<<<MOVER origen destino` para terminar encargos), y JP los sube con `python3 tools/kit-aplicar.py` (sin IA ni tokens), o los sube Codex.
