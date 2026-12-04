# Notas de contexto de ia-ag1

> Lo que la próxima conversación de ia-ag1 necesita saber. Máximo 60 líneas. Se reescribe entero cada vez (no es un historial). Nada de secretos: el repo es público.

## Identidad y entorno

- **Nombre de instancia:** `ia-ag1` (`basename "$PWD"` en `~/ClassProject/agentes/ia-ag1`)
- **Rol:** IA y contenido · **Carpetas:** `services/motor/`, `tools/`, `content/`
- **Herramienta y versión:** Antigravity CLI · Python `3.14.10` · Node `26.13.1` · `gh 2.105.0` · `bwrap` · `qdbus6`
- **Autor Git local:** `ia-ag1 <ia-ag1@classproject.invalid>`

## Estado

- Fase 0 (validación): solo trabaja `ia-ag1`, sin llamadas a APIs de IA de pago ni ejecución del benchmark todavía.
- Encargo `K-E018` fusionado en `main` (PR #29, `621cbb8`).
- Encargo `K-E019` terminado (`2026-12-03`): candidata **Kit Local `0.3.0-pre2.36.30`** / extensión `0.3.36.30` (SHA256 instalador `5ac0afc3754421c8fb7fcd120d89b1cda78a7eb44263e0c4b6f11039c6506d5c`) en PR #30 (16/16 `test_stability.py` + 146/146 `test_update.py` OK tanto en repo completo como en paquete aislado de 3 archivos del actualizador `.28` con `bwrap`). Tablero libre.
- PRs abiertas pendientes de revisión por Cat y JP (no fusionar):
  - PR #1 (`K-E003`, rama `ia-ag1/k-e003-benchmark-en-repo`): `https://github.com/JP-777/ClassProject/pull/1`
  - PR #2 (`K-E004`, rama `ia-ag1/k-e004-temas-benchmark`): `https://github.com/JP-777/ClassProject/pull/2`
  - PR #30 (`K-E019`, rama `ia-ag1/k-e019-cierre-autonomia-30`, head `4528768c477dd8bbcc43c0909aa66449a2cda3d4`): `https://github.com/JP-777/ClassProject/pull/30`

## Decisiones y trampas

- El actualizador `.28` (`origin/kit-local/pre2.36.28`) solo extrae 3 archivos (`kit-local.py`, `test_stability.py`, `test_update.py`) en `bwrap` sin red, sin `HOME` ni repo anfitrión: cualquier test nuevo en `test_update.py` debe poder correr en ese paquete aislado sin depender de archivos externos ni omitir pruebas (usar `MICHI29_ISOLATED_ENGINE` / `FIREFOX_FILES` embebido cuando no existe el árbol completo, y motor/archivos reales cuando existe).
- En `tools/kit-local/`: `FIREFOX_FILES` embebido en `kit-local.py` debe coincidir byte a byte con `manifest.json`, `background.js`, `content.js` y `kit-firefox-host.py` del nivel raíz, y `MICHI_KNOWN_TESTS` debe listar todos los `test_*`. Verificar siempre con `update_inspect(bytes, version)`.
- `AGENTS` en `kit-local.py` es `tools/agentes/` (no `docs/comunicaciones/privado/agentes/`).
- Portal KDE local real (`org.freedesktop.portal.ScreenCast`) está en **v6** (`AvailableSourceTypes=7`, soporta `window`, `restore_protocol`, `persist_mode=1`). La restauración solo es válida si expone `id`/`mapping_id` coincidente; si no, vuelve al selector manual.
- `start_session`: la reutilización de `ia-ag1` libre con plan nuevo aplica solo en sesión ordinaria (`simulation=False`) para preservar restricciones y pruebas de Simulación 1 y 2.
- Comandos nativos `.30`: `<<<KIT-AGENT-PR-REVIEW>>>`, `<<<KIT-AGENT-PR-MERGE>>>`, `<<<KIT-RECOVER-FLOW>>>` (solo transporte nativo vinculado; rechazados por portapapeles).
- Comandos útiles: `python3 tools/kit-local/test_stability.py`, `python3 tools/kit-local/test_update.py`, `node --check tools/kit-local/content.js`.

## Reglas operativas

- `docs/comunicaciones/` se actualiza directo en `main` con commit y push inmediatos.
- Código/contenido (`services/motor/`, `tools/`, `content/`): rama `ia-ag1/<slug>` + PR pequeña; nunca fusionar a `main`.

## Archivos clave

- `docs/comunicaciones/privado/tableros/ia-ag1.md`
- `docs/comunicaciones/privado/notas/ia-ag1.md`
- `tools/kit-local/` (PR #30: `kit-local.py`, `kit-firefox-host.py`, `content.js`, `manifest.json`, `test_update.py`, `README.md`)
- `tools/benchmark/` (PR #1) · `content/benchmark/` (PR #2)

## Siguiente paso

- Esperar revisión/fusión de PR #30 (`K-E019`) y el próximo encargo en el tablero (validación real `.28 → .30` en KDE/Firefox o benchmark oficial tras revisión de PR #1/#2 y autorización de Dirección).
