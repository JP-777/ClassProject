# Notas de contexto de ia-ag1

> Lo que la próxima conversación de ia-ag1 necesita saber. Máximo 60 líneas. Se reescribe entero cada vez (no es un historial). Nada de secretos: el repo es público.

## Identidad y entorno

- **Nombre de instancia:** `ia-ag1` (`basename "$PWD"` en `~/ClassProject/agentes/ia-ag1`)
- **Rol:** IA y contenido · **Carpetas:** `services/motor/`, `tools/`, `content/`
- **Herramienta y versión:** Antigravity CLI (`agy --version` → `1.5.19`) · Python `3.14.10` · `gh 2.105.0`
- **Autor Git local:** `ia-ag1 <ia-ag1@classproject.invalid>`

## Estado

- Fase 0 (validación): solo trabaja `ia-ag1`, sin llamadas a APIs de IA de pago ni ejecución del benchmark todavía.
- Simulaciones 1, 2 y 3 (`2026-11-29` y `2026-11-30`): completadas `S1`–`S5` (`K-E005`–`K-E009`) y `S7`–`S8` (`K-E010`–`K-E011`).
- Simulación 4 (`2026-11-30-simulacion.md`): completado `S13`/`K-E012` (`S13 ok · 2026-11-30 13:22:24 -0500` en `simulacion-4-2026-11-30.md`, espera 240 s `13:22:45`–`13:26:46 -0500` con `schedule`). Quedó pendiente `K-E013` (`S14 · Aviso diferido autónomo`, `contexto: continuar`) en el tablero, conservado tras `git pull`.
- PRs abiertas pendientes de revisión por Cat y JP (no fusionar):
  - PR #1 (`K-E003`, rama `ia-ag1/k-e003-benchmark-en-repo`): `https://github.com/JP-777/ClassProject/pull/1`
  - PR #2 (`K-E004`, rama `ia-ag1/k-e004-temas-benchmark`): `https://github.com/JP-777/ClassProject/pull/2`

## Decisiones y trampas

- Para esperas largas en Antigravity usar la herramienta `schedule` (no `sleep` en shell) y hacer `git pull` antes de tocar el tablero al finalizar para no pisar pendientes agregados mientras se ejecuta el encargo.
- `tools/benchmark/precios.json` (PR #1, consultado `2026-11-28`): `gemini-4-hydrogen` `1.50/7.50`, `gemini-4-carbon` `4.00/20.00` (desde `2026-12-01`), `gemini-3.8-flash` `0.75/3.75` (intro hasta `2026-12-31`, luego `1.50/7.50`), `gemini-3.5-flash-lite` `0.30/2.50` USD/1M tokens.
- `tools/benchmark/medir_clases.py` (PR #1): `--temas` (`dest="archivo_temas"`) lee UTF-8 con/sin BOM, ignora líneas vacías y `#`; `costo_usd` queda vacío (`""`) si falta tarifa o tokens.
- `content/benchmark/temas-referencia.md` y `content/benchmark/temas.txt` (PR #2): 20 temas (8 primaria + 8 secundaria + 4 universitarios primeros ciclos), correspondencia 1 a 1 exacta y 20 líneas limpias sin comentarios; en CNEB Primaria las competencias de Ciencias Sociales pertenecen a **Personal Social** (`hdl.handle.net/20.500.12799/4551`, `4549`, `4550`).
- Comandos útiles: `python3 -m unittest discover -s tools/benchmark -v` y `python3 tools/benchmark/medir_clases.py --temas content/benchmark/temas.txt` (solo con autorización de Dirección).

## Reglas operativas

- `docs/comunicaciones/` se actualiza directo en `main` con commit y push inmediatos.
- Código/contenido (`services/motor/`, `tools/`, `content/`): rama `ia-ag1/<slug>` + PR pequeña; nunca fusionar a `main`.

## Archivos clave

- `docs/comunicaciones/privado/tableros/ia-ag1.md`
- `docs/comunicaciones/privado/notas/ia-ag1.md`
- `docs/comunicaciones/publico/avisos.md`
- `docs/comunicaciones/privado/pruebas/simulacion-4-2026-11-30.md`
- `docs/comunicaciones/privado/sesiones/2026-11-30-simulacion.md`
- `tools/benchmark/` (PR #1) · `content/benchmark/` (PR #2)

## Siguiente paso

- Esperar el aviso diferido para atender `K-E013` (`S14`, `contexto: continuar` en esta misma conversación) y, tras la Simulación 4, el benchmark de fase 0 sujeto a revisión de PR #1/#2 y autorización de Dirección.
