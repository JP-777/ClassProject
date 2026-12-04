# Notas de contexto de ia-ag1

> Lo que la próxima conversación de ia-ag1 necesita saber. Máximo 60 líneas. Se reescribe entero cada vez (no es un historial). Nada de secretos: el repo es público.

## Identidad y entorno

- **Nombre de instancia:** `ia-ag1` (`basename "$PWD"` en `~/ClassProject/agentes/ia-ag1`)
- **Rol:** IA y contenido · **Carpetas:** `services/motor/`, `tools/`, `content/`
- **Herramienta y versión:** Antigravity CLI · Python `3.14.10` · Node `26.13.1` · `gh 2.105.0` · `bwrap` · `qdbus6`
- **Autor Git local:** `ia-ag1 <ia-ag1@classproject.invalid>`

## Estado

- Fase 0 (validación): solo trabaja `ia-ag1`, sin llamadas a APIs de IA de pago ni ejecución del benchmark todavía.
- Encargo `K-E020` terminado (`2026-12-04`): PR #30 actualizada sin incrementar versión (**Kit Local `0.3.0-pre2.36.30`** / extensión `0.3.36.30`, head `bc29d2322070f83d22a31f2d429d8209476dca5f`, SHA256 instalador `4614dd4b4876d11fe3aec981b51fa95dd42d8990fd237500c52092fa4bf20857`). Pruebas **16/16** `test_stability.py` + **152/152** `test_update.py` OK en repo completo y en paquete aislado de 3 archivos del actualizador `.28` bajo `bwrap`. Tablero libre.
- PRs abiertas pendientes de revisión por Cat y JP (no fusionar):
  - PR #1 (`K-E003`, rama `ia-ag1/k-e003-benchmark-en-repo`): `https://github.com/JP-777/ClassProject/pull/1`
  - PR #2 (`K-E004`, rama `ia-ag1/k-e004-temas-benchmark`): `https://github.com/JP-777/ClassProject/pull/2`
  - PR #30 (`K-E019` + `K-E020`, rama `ia-ag1/k-e019-cierre-autonomia-30`, head `bc29d2322070f83d22a31f2d429d8209476dca5f`): `https://github.com/JP-777/ClassProject/pull/30`

## Decisiones y trampas

- El actualizador `.28` extrae solo 3 archivos (`kit-local.py`, `test_stability.py`, `test_update.py`) en `bwrap` sin red, sin `HOME` ni repo anfitrión: todo test en `test_update.py` debe correr en ese paquete sin omitir pruebas.
- En `tools/kit-local/`: `FIREFOX_FILES` embebido en `kit-local.py` debe coincidir byte a byte con `manifest.json`, `background.js`, `content.js` y `kit-firefox-host.py`; `MICHI_KNOWN_TESTS` debe listar los 168 `test_*`. Verificar siempre con `update_inspect(bytes, version)`.
- Michi Eyes (`eyes_portal_capture`): ante `CAPTURE_PORTAL` en sesión retenida, cierra handle D-Bus y preserva solo `{restore_token, stream_id, portal_version, source_type}` en memoria; ante fallo de restauración o no recuperable limpia `retained` entero.
- PR de agentes (`michi30_verify_agent_pr`): distingue `head`, `base` (SHA actual de `main`) y `merge-base`; admite avance administrativo en `docs/comunicaciones/privado/` y `docs/04-bitacora-y-traspaso.md` verificado con `git merge-tree --write-tree`; rechaza cambios relevantes (`main_non_admin_changes`) o conflictos (`merge_conflict`).
- Watchdog autónomo: `<<<KIT-WATCHDOG-START desarrollo|trabajo 30|60>>>` y `<<<KIT-WATCHDOG-STOP>>>` (solo transporte nativo vinculado, `source='kit'`, `capture_allowed=false`). `watchdogStop` y `doctor_session_end` registran `watchdog_last_event` (`notified=false`) sin insertar en `jobs` para preservar contratos de `.26`/`.27`; `michi30_watchdog_tick` emite el aviso único.
- Cola bloqueada (`michi30_queue_supervise`): corre en `watch()` sin Doctor/Eyes/red; emite `queue-report-*` en `queue_lane` tras 20 s, caducidad 15 min, cooldown 900 s, máx 3 informes por firma; excluye `queue-report-*`/`queue-resolution-*`/`watchdog-status-*` para evitar bucles.
- Comandos útiles: `python3 tools/kit-local/test_stability.py`, `python3 tools/kit-local/test_update.py`, `node --check tools/kit-local/content.js && node --check tools/kit-local/background.js`.

## Reglas operativas

- `docs/comunicaciones/` se actualiza directo en `main` con commit y push inmediatos.
- Código/contenido (`services/motor/`, `tools/`, `content/`): rama `ia-ag1/<slug>` + PR pequeña; nunca fusionar a `main`.

## Archivos clave

- `docs/comunicaciones/privado/tableros/ia-ag1.md`
- `docs/comunicaciones/privado/notas/ia-ag1.md`
- `tools/kit-local/` (PR #30: `kit-local.py`, `kit-firefox-host.py`, `content.js`, `background.js`, `manifest.json`, `test_update.py`, `README.md`)
- `tools/benchmark/` (PR #1) · `content/benchmark/` (PR #2)

## Siguiente paso

- Esperar revisión/fusión de PR #30 (`K-E019` + `K-E020`) y el próximo encargo en el tablero (validación real `.28 → .30` en KDE/Firefox o benchmark oficial tras autorización de Dirección).
