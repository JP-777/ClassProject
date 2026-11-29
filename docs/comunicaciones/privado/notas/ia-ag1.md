# Notas de contexto de ia-ag1

> Lo que la próxima conversación de ia-ag1 necesita saber. Máximo 60 líneas. Se reescribe entero cada vez (no es un historial). Nada de secretos: el repo es público.

## Identidad y entorno

- **Nombre de instancia:** `ia-ag1` (`basename "$PWD"` en `~/ClassProject/agentes/ia-ag1`)
- **Rol:** IA y contenido · **Carpetas:** `services/motor/`, `tools/`, `content/`
- **Herramienta y versión:** Antigravity CLI (`agy --version` → `1.5.19`) · Python `3.14.10` · `gh 2.105.0`

## Estado

- Fase 0 (validación): solo trabaja `ia-ag1`, sin llamadas a APIs de IA de pago ni ejecución del benchmark todavía.
- Último encargo completado: `K-E003` (Benchmark en el repositorio). PR #1 abierta: `https://github.com/JP-777/ClassProject/pull/1` (rama `ia-ag1/k-e003-benchmark-en-repo`, pendiente de revisión por Cat y JP; no fusionar).
- Tablero limpio (`En curso`, `Pendientes` y `Bloqueados` vacíos) al cierre de `K-E003`.

## Decisiones y trampas

- En `tools/benchmark/precios.json` (consultado `2026-11-28` en `https://ai.google.dev/gemini-api/docs/pricing`):
  - `gemini-4-hydrogen`: `1.50` / `7.50` USD por 1M tokens (entrada/salida).
  - `gemini-4-carbon`: `4.00` / `20.00` (vigente desde `2026-12-01`).
  - `gemini-3.8-flash`: `0.75` / `3.75` (tarifa introductoria hasta `2026-12-31`; desde `2027-01-01` pasa a `1.50` / `7.50`).
  - `gemini-3.5-flash-lite`: `0.30` / `2.50`.
- En `tools/benchmark/medir_clases.py`: `--temas` usa `dest="archivo_temas"` para no chocar con los temas posicionales; acepta UTF-8 (con o sin BOM) e ignora líneas vacías y `#`.
- `costo_usd` se calcula por modelo (acepta prefijos `proveedor/modelo` o `proveedor:modelo`) y queda vacío (`""`) si algún modelo no tiene tarifa, la unidad no es `token` o no se midieron tokens (nunca muestra `0` falso).
- Comandos útiles: `python3 -m unittest discover -s tools/benchmark -v` y `python3 tools/benchmark/medir_clases.py --help`.
- En este entorno `.git` puede requerir permisos fuera del sandbox para escritura (`git add/commit/push/checkout` y `gh`).

## Reglas operativas

- `docs/comunicaciones/` se actualiza directo en `main` con commit y push inmediatos.
- Código/contenido (`services/motor/`, `tools/`, `content/`): rama `ia-ag1/<slug>` + PR pequeña; nunca fusionar a `main`.

## Archivos clave

- `docs/comunicaciones/privado/tableros/ia-ag1.md`
- `docs/comunicaciones/privado/notas/ia-ag1.md`
- `docs/comunicaciones/publico/avisos.md`
- `tools/benchmark/medir_clases.py`, `tools/benchmark/precios.json`, `tools/benchmark/test_medir_clases.py`, `tools/benchmark/README.md` (en PR #1)

## Siguiente paso

- Esperar el siguiente encargo en el tablero (`encargo nuevo`), previsto en el plan de sesión 2026-11-28 para los 20 temas de referencia (`content/benchmark/temas-referencia.md` y `content/benchmark/temas.txt`, formato compatible con `--temas`).
