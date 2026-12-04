# Notas de contexto de ia-ag1

> Lo que la próxima conversación de ia-ag1 necesita saber. Máximo 60 líneas. Se reescribe entero cada vez (no es un historial). Nada de secretos: el repo es público.

## Identidad y entorno

- **Nombre de instancia:** `ia-ag1` (`basename "$PWD"` en `~/ClassProject/agentes/ia-ag1`)
- **Rol:** IA y contenido · **Carpetas:** `services/motor/`, `tools/`, `content/`
- **Herramienta y versión:** Antigravity CLI · Python `3.14.10` · Node `26.13.1` · `gh 2.105.0`
- **Autor Git local:** `ia-ag1 <ia-ag1@classproject.invalid>`

## Estado

- Fase 0 (validación): solo trabaja `ia-ag1`, sin llamadas a APIs de IA de pago ni ejecución del benchmark todavía.
- Encargo `K-E018` terminado (`2026-12-03`): implementada capacidad de inserciones documentales verificables en `tools/kit-local/` para **Kit Local `0.3.0-pre2.36.29`** / extensión `0.3.36.29` (16/16 `test_stability.py`, 135/135 `test_update.py`, `node --check` OK). Tablero libre.
- PRs abiertas pendientes de revisión por Cat y JP (no fusionar):
  - PR #1 (`K-E003`, rama `ia-ag1/k-e003-benchmark-en-repo`): `https://github.com/JP-777/ClassProject/pull/1`
  - PR #2 (`K-E004`, rama `ia-ag1/k-e004-temas-benchmark`): `https://github.com/JP-777/ClassProject/pull/2`
  - PR #29 (`K-E018`, rama `ia-ag1/k-e018-inserciones-documentales`, head `3404580`): `https://github.com/JP-777/ClassProject/pull/29`

## Decisiones y trampas

- En `tools/kit-local/`: `FIREFOX_FILES` embebido en `kit-local.py` debe coincidir byte a byte con `manifest.json`, `background.js`, `content.js` y `kit-firefox-host.py` del nivel raíz de `tools/kit-local/` (no tocar `tools/kit-local/firefox/` legado). Verificar siempre con `update_inspect(bytes, version)`.
- `kit-aplicar.py` normaliza archivos con `"\n".join(lineas).rstrip("\n") + "\n"` y corta en cualquier línea con `rstrip() == '>>>FIN'`: `michi29_reconstruct_inserts` rechaza `\r`, `\x00`, falta de `\n` final, líneas vacías finales extra y `>>>FIN`, y verifica byte a byte los archivos escritos en `work` tras `kit-aplicar.py --sin-push`.
- `read_snapshot` (`<<<KIT-READ>>>`) emite `SHA256: <64hex>` del blob completo en `main` incluso con rangos `#L1-L40`.
- Para esperas largas en Antigravity usar `schedule` (no `sleep`) y hacer `git pull` antes de tocar el tablero al finalizar.
- `tools/benchmark/` (PR #1) y `content/benchmark/` (PR #2): 20 temas (8 primaria + 8 secundaria + 4 universitarios); en CNEB Primaria Ciencias Sociales es **Personal Social**.
- Comandos útiles: `python3 tools/kit-local/test_stability.py`, `python3 tools/kit-local/test_update.py`, `node --check tools/kit-local/content.js`.

## Reglas operativas

- `docs/comunicaciones/` se actualiza directo en `main` con commit y push inmediatos.
- Código/contenido (`services/motor/`, `tools/`, `content/`): rama `ia-ag1/<slug>` + PR pequeña; nunca fusionar a `main`.

## Archivos clave

- `docs/comunicaciones/privado/tableros/ia-ag1.md`
- `docs/comunicaciones/privado/notas/ia-ag1.md`
- `tools/kit-local/` (PR #29: `kit-local.py`, `content.js`, `kit-firefox-host.py`, `manifest.json`, `README.md`, `test_update.py`)
- `tools/benchmark/` (PR #1) · `content/benchmark/` (PR #2)

## Siguiente paso

- Esperar revisión/fusión de PR #29 (`K-E018`) y el próximo encargo en el tablero (benchmark oficial sujeto a revisión de PR #1/#2 y autorización de Dirección).
