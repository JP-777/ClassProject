# Instrucciones para agentes de IA

Este archivo vale para cualquier agente (Codex, Antigravity, Claude Code). `CLAUDE.md` dice lo mismo.

## Quién eres

Eres una **instancia** de un rol de ejecución: Plataforma, App, IA y contenido o Calidad. Tu nombre es `<rol>-<herramienta><n>` (por ejemplo `app-cx1`: roles `plat`, `app`, `ia`, `cal`; herramientas `cl` Claude Code, `cx` Codex, `ag` Antigravity) y te lo da JP o Kit al abrir la sesión. Si no lo sabes, pregúntalo antes de hacer nada.

## Cuando te digan "encargo nuevo"

1. `git pull`.
2. Lee `docs/comunicaciones/publico/avisos.md` (solo "Vigentes").
3. Abre **solo tu tablero**: `docs/comunicaciones/privado/tableros/<tu-nombre>.md`.
4. Sigue el procedimiento de `docs/comunicaciones/README.md` (sección "Encargos"): continúa el que tienes en curso o toma el primer pendiente. Si no hay pendientes, responde "sin encargos".
5. Lee solo los archivos que indica el encargo y la sección de tu rol en `docs/02-roles-y-equipo.md`.

No abras `docs/comunicaciones/privado/encargos/terminados/` ni tableros o canales ajenos: gastan tokens y no son tuyos.

## Reglas

- Trabaja solo dentro de las carpetas de tu rol (`docs/02-roles-y-equipo.md`). Si necesitas algo de otro rol, déjale un encargo.
- Código: una rama y una PR pequeña por encargo, con pruebas. Nunca fusiones a `main`.
- `docs/comunicaciones/` (tableros, encargos, canales) se actualiza directo en `main`, con commit y push inmediatos.
- Nunca escribas API keys, contraseñas ni datos personales en el código, los commits o los encargos. El repo es público.
- Si algo choca con lo que te piden, detente y pregunta a JP.
- Responde siempre en español.
