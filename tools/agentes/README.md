# Abrir el equipo de agentes

```bash
bash ~/ClassProject/repo/tools/agentes/abrir-equipo.sh
```

Primero prepara la carpeta de cada agente en `~/ClassProject/agentes/<nombre>`: la clona si no existe y la actualiza si está limpia. Después abre una ventana de Konsole con el perfil **"Profile 1"**: una pestaña por instancia de `instancias.conf`, cada una en su carpeta, y dos pestañas auxiliares (`aux-1`, `aux-2`) en `~/ClassProject/repo` para comandos sueltos.

- Solo algunos agentes, con conversación nueva o retomando: `bash tools/agentes/abrir-equipo.sh ia-ag1:nuevo cal-cl1:continuar`
- Según el plan de sesión: `bash tools/agentes/abrir-equipo.sh --plan docs/comunicaciones/privado/sesiones/<fecha>.md`
- Otro perfil: `PERFIL_KONSOLE="Mi perfil" bash tools/agentes/abrir-equipo.sh`
- Solo preparar las carpetas, sin abrir nada: `bash tools/agentes/abrir-equipo.sh --solo-carpetas`

Cada pestaña de agente:

1. Trabaja en su propia copia del repo, nunca en la de otra instancia.
2. Configura los commits de esa copia con el nombre de la instancia (`app-cx1 <app-cx1@classproject.invalid>`).
3. Actualiza `main` si la copia está limpia.
4. Abre la herramienta con el mensaje inicial: quién es, qué leer y que espere "encargo nuevo".

## Conversaciones: se retoman

Cada agente trabaja siempre en la misma carpeta, y las tres herramientas guardan sus conversaciones por carpeta. Al cerrar Konsole y volver a abrir el equipo, **cada agente retoma su conversación anterior** (`claude --continue`, `codex resume --last`, `agy --continue`). La carpeta funciona como un "proyecto": además, `CLAUDE.md` y `AGENTS.md` se cargan en cada conversación, y el estado real del trabajo está en el repo.

Cuando la conversación de un agente se hace muy larga, conviene empezar de cero:

```bash
bash ~/ClassProject/repo/tools/agentes/agente.sh --nuevo app-cx1   # solo ese agente
bash ~/ClassProject/repo/tools/agentes/abrir-equipo.sh --nuevo     # todos
```

## Modos

| Modo | Claude Code | Codex | Antigravity |
|---|---|---|---|
| `total` (por defecto) | `--dangerously-skip-permissions` | `--dangerously-bypass-approvals-and-sandbox` | `/config` → Tool Permission → proceed-in-sandbox |
| `seguro` | `--permission-mode auto` | `--full-auto` con red | igual |

Para el modo seguro: `MODO_AGENTES=seguro bash tools/agentes/abrir-equipo.sh`.

En modo `total`, los agentes ejecutan cualquier comando con los permisos de JP: pueden leer cualquier archivo de su usuario y hacer push con su clave SSH a cualquier repo de su cuenta. Las reglas de `AGENTS.md` (trabajar solo en sus carpetas, nada de secretos, nunca fusionar a `main`) son lo único que los limita. Si un agente hace algo fuera de lo esperado, se cierra su pestaña.

## Avisar "encargo nuevo" sin ir a la pestaña

```bash
bash tools/agentes/encargo-nuevo.sh ia-ag1          # escribe "encargo nuevo" + Enter en su pestaña
bash tools/agentes/encargo-nuevo.sh --lista         # qué pestañas están registradas y abiertas
```

Cada pestaña abierta con `agente.sh` se registra en `~/.local/state/classproject/sesiones/`. El script solo envía ese texto fijo. Kit Local lo usa para avisar a los agentes después de publicar encargos (encargo C-E003). Requiere `qdbus6` (en Arch: `sudo pacman -S qt6-tools`).

## Agregar o quitar instancias

Edita `instancias.conf` (`nombre|herramienta|rol`) y crea su tablero en `docs/comunicaciones/privado/tableros/<nombre>.md`. Respeta los topes por fase de `docs/02-roles-y-equipo.md`.

## Atajo

```bash
mkdir -p ~/.local/bin && ln -sf ~/ClassProject/repo/tools/agentes/abrir-equipo.sh ~/.local/bin/equipo
```

Después basta con escribir `equipo` en cualquier terminal.
