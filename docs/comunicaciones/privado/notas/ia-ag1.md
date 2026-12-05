# Notas de contexto de ia-ag1

> Lo que la próxima conversación de ia-ag1 necesita saber. Máximo 60 líneas. Se reescribe entero cada vez (no es un historial). Nada de secretos: el repo es público.

## Identidad y entorno

- **Nombre de instancia:** `ia-ag1` (`basename "$PWD"` en `~/ClassProject/agentes/ia-ag1`)
- **Rol:** IA y contenido · **Carpetas:** `services/motor/`, `tools/`, `content/`
- **Herramienta y versión:** Antigravity CLI · Python `3.14.10` · Node `26.13.1` · `gh 2.105.0` · `bwrap` · `qdbus6`
- **Autor Git local:** `ia-ag1 <ia-ag1@classproject.invalid>`

## Estado

- Fase 0 (validación): solo trabaja `ia-ag1` (con excepción puntual autorizada por JP el `2026-12-05` para simulación de recepción de tres agentes), sin llamadas a APIs de IA de pago ni ejecución del benchmark todavía.
- Encargo `K-E024` terminado (`2026-12-05`): Prueba `AGY-180` de recepción/espera local acotada (`13:09:41-05:00` → `13:12:59-05:00`, `197.59 s` transcurridos, resultado `AGY-180`), sin cambios de código ni servicios externos. Tablero libre.
- Encargo `K-E021` terminado (`2026-12-04`): PR #30 actualizada sin incrementar versión (**Kit Local `0.3.0-pre2.36.30`** / extensión `0.3.36.30`, head `2ba5ae5b6587ebd61e4a26001cc577850c3c51a0`, SHA256 instalador `e2b10f6e0e92146591cdb24c09936d8c853e6ab850e66177bd728fc631d85837`). Pruebas **16/16** `test_stability.py` + **154/154** `test_update.py` OK en repo completo y en paquete aislado de 3 archivos del actualizador `.28` bajo `bwrap`.
- PRs abiertas pendientes de revisión por Cat y JP (no fusionar):
  - PR #1 (`K-E003`, rama `ia-ag1/k-e003-benchmark-en-repo`): `https://github.com/JP-777/ClassProject/pull/1`
  - PR #2 (`K-E004`, rama `ia-ag1/k-e004-temas-benchmark`): `https://github.com/JP-777/ClassProject/pull/2`
  - PR #30 (`K-E019` + `K-E020` + `K-E021`, rama `ia-ag1/k-e019-cierre-autonomia-30`, head `2ba5ae5b6587ebd61e4a26001cc577850c3c51a0`): `https://github.com/JP-777/ClassProject/pull/30`

## Decisiones y trampas

- El actualizador `.28` extrae solo 3 archivos (`kit-local.py`, `test_stability.py`, `test_update.py`) en `bwrap` sin red, sin `HOME` ni repo anfitrión: todo test en `test_update.py` debe correr en ese paquete sin omitir pruebas.
- En `tools/kit-local/`: `FIREFOX_FILES` embebido en `kit-local.py` debe coincidir byte a byte con `manifest.json`, `background.js`, `content.js` y `kit-firefox-host.py`; `MICHI_KNOWN_TESTS` debe listar los 170 `test_*`. Verificar siempre con `update_inspect(bytes, version)`.
- Michi Eyes: reutiliza misma sesión/nodo PipeWire (`reused`), preserva token solo en memoria dentro de autorización vigente, pero NO acepta `id`/`mapping_id` de ScreenCast como identidad persistente entre sesiones (`identity_guaranteed=False` -> `RESTORE_UNVERIFIABLE` -> selector manual + `eyes_preview`). En `eyes_autonomous`, `dialog.lock` se libera siempre antes de llamar a `timed_dialog`/`eyes_preview` (`@gui_guard`) para evitar deadlock.
- PR de agentes (`michi30_verify_agent_pr`): usa `michi30_validate_agent_pr_meta` (dejando `michi_pr_validate` estricto para Michi Build), separa `reported_base` (`p.base.sha`), `merge-base` y `main` actual (`base`), exige `merge-base <= reported_base <= base` (`base_outside_history`), verifica `expected_tree` con `git merge-tree --write-tree`, y tras el merge valida padres `[base, head]` y `merged^{tree} == expected_tree` (`tree_mismatch`). Límite documentado: GitHub no fija `main` atómicamente en `PUT /merge`.
- Watchdog autónomo: `<<<KIT-WATCHDOG-START desarrollo|trabajo 30|60>>>` y `<<<KIT-WATCHDOG-STOP>>>` (solo transporte nativo vinculado, `source='kit'`, `capture_allowed=false`). `michi30_watchdog_tick` emite avisos únicos de desactivación.
- Cola bloqueada (`michi30_queue_supervise`): corre en `watch()` sin Doctor/Eyes/red; emite `queue-report-*` en `queue_lane` tras 20 s, caducidad 15 min, cooldown 900 s, máx 3 informes por firma.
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

- Esperar revisión/fusión de PR #30 (`K-E019` + `K-E020` + `K-E021`) y el próximo encargo en el tablero (validación real `.28 → .30` en KDE/Firefox o benchmark oficial tras autorización de Dirección).
