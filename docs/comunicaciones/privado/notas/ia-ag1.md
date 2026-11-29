# Notas de contexto de ia-ag1

> Lo que la próxima conversación de ia-ag1 necesita saber. Máximo 60 líneas. Se reescribe entero cada vez (no es un historial). Nada de secretos: el repo es público.

## Identidad y entorno

- **Nombre de instancia:** `ia-ag1` (`basename "$PWD"` en `~/ClassProject/agentes/ia-ag1`)
- **Rol:** IA y contenido · **Carpetas:** `services/motor/`, `tools/`, `content/`
- **Herramienta y versión:** Antigravity CLI (`agy --version` → `1.5.19`) · Python `3.14.10` · `gh 2.105.0`
- **Autor Git local:** `ia-ag1 <ia-ag1@classproject.invalid>`

## Estado

- Fase 0 (validación): solo trabaja `ia-ag1`, sin llamadas a APIs de IA de pago ni ejecución del benchmark todavía.
- Simulación 1 (`2026-11-29-simulacion.md`): completadas `S1`/`K-E005`, `S2`/`K-E006`, `S3`/`K-E007`.
- Simulación 2 (`2026-11-29-simulacion-2.md`, prueba de agente ocupado):
  - Completado `S4`/`K-E008`: publicada línea `S4 ok · 2026-11-29 11:07:14 -0500` en `docs/comunicaciones/privado/pruebas/simulacion-2026-11-29.md` y espera de 240 s (`11:07:26` a `11:11:26 -0500`) con temporizador nativo `schedule` (equivalente a `sleep 240`).
  - Queda en **Pendientes** del tablero `K-E009` (`S5 - Encargo solapado`, planificado con `contexto: continuar`), conservado tras `git pull` sin tomarlo durante S4.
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
- `docs/comunicaciones/privado/pruebas/simulacion-2026-11-29.md`
- `docs/comunicaciones/privado/sesiones/2026-11-29-simulacion-2.md`
- `tools/benchmark/` (PR #1) · `content/benchmark/` (PR #2)

## Siguiente paso

- Esperar el aviso "encargo nuevo" para atender `K-E009` (S5, `contexto: continuar` en esta misma conversación).
