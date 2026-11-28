# Abrir el equipo de agentes

```bash
bash ~/ClassProject/repo/tools/agentes/abrir-equipo.sh
```

Abre una ventana de Konsole con una pestaña por instancia de `instancias.conf` y dos pestañas auxiliares (`aux-1`, `aux-2`) en `~/ClassProject/repo`, para ejecutar comandos sueltos.

Cada pestaña de agente:

1. Clona el repo en `~/ClassProject/agentes/<nombre>` la primera vez. Cada instancia trabaja en su propia copia, nunca en la de otra.
2. Configura los commits de esa copia con el nombre de la instancia (`app-codex-1 <app-codex-1@classproject.invalid>`).
3. Actualiza `main` si la copia está limpia.
4. Abre la herramienta con el mensaje inicial: quién es, qué leer y que espere "encargo nuevo".

## Modos

| Modo | Claude Code | Codex | Antigravity |
|---|---|---|---|
| `total` (por defecto) | `--dangerously-skip-permissions` | `--dangerously-bypass-approvals-and-sandbox` | `/config` → Tool Permission → proceed-in-sandbox |
| `seguro` | `--permission-mode auto` | `--full-auto` con red | igual |

Para el modo seguro: `MODO_AGENTES=seguro bash tools/agentes/abrir-equipo.sh`.

En modo `total`, los agentes ejecutan cualquier comando con los permisos de JP: pueden leer cualquier archivo de su usuario y hacer push con su clave SSH a cualquier repo de su cuenta. Las reglas de `AGENTS.md` (trabajar solo en sus carpetas, nada de secretos, nunca fusionar a `main`) son lo único que los limita. Si un agente hace algo fuera de lo esperado, se cierra su pestaña.

## Agregar o quitar instancias

Edita `instancias.conf` (`nombre|herramienta|rol`) y crea su tablero en `docs/comunicaciones/privado/tableros/<nombre>.md`. Respeta los topes por fase de `docs/02-roles-y-equipo.md`.

## Atajo

```bash
mkdir -p ~/.local/bin && ln -sf ~/ClassProject/repo/tools/agentes/abrir-equipo.sh ~/.local/bin/equipo
```

Después basta con escribir `equipo` en cualquier terminal.
