# Notas de contexto de ia-ag1

> Lo que la próxima conversación de ia-ag1 necesita saber. Máximo 60 líneas. Se reescribe entero cada vez (no es un historial). Nada de secretos: el repo es público.

## Identidad y entorno

- **Nombre de instancia:** `ia-ag1` (`basename "$PWD"` en `~/ClassProject/agentes/ia-ag1`)
- **Rol:** IA y contenido · **Carpetas:** `services/motor/`, `tools/`, `content/`
- **Herramienta y versión:** Antigravity CLI (`agy --version` → `1.5.19`) · Python `3.14.10` · `gh 2.105.0`

## Estado

- Fase 0 (validación): solo trabaja `ia-ag1`, sin llamadas a APIs de IA de pago ni ejecución del benchmark todavía.
- Plan de sesión `2026-11-28` completado para `ia-ag1` (trabajos 1, 2 y 3 terminados). Tablero limpio (`En curso`, `Pendientes` y `Bloqueados` vacíos).
- PRs abiertas pendientes de revisión por Cat y JP (no fusionar):
  - PR #1 (`K-E003`, rama `ia-ag1/k-e003-benchmark-en-repo`): `https://github.com/JP-777/ClassProject/pull/1`
  - PR #2 (`K-E004`, rama `ia-ag1/k-e004-temas-benchmark`): `https://github.com/JP-777/ClassProject/pull/2`

## Decisiones y trampas

- `tools/benchmark/precios.json` (PR #1, consultado `2026-11-28` en `https://ai.google.dev/gemini-api/docs/pricing`): `gemini-4-hydrogen` `1.50/7.50`, `gemini-4-carbon` `4.00/20.00` (desde `2026-12-01`), `gemini-3.8-flash` `0.75/3.75` (intro hasta `2026-12-31`, luego `1.50/7.50`), `gemini-3.5-flash-lite` `0.30/2.50` USD/1M tokens.
- `tools/benchmark/medir_clases.py` (PR #1): `--temas` (`dest="archivo_temas"`) lee UTF-8 con/sin BOM, ignora líneas vacías y `#`; `costo_usd` queda vacío (`""`) si falta tarifa o tokens.
- `content/benchmark/temas-referencia.md` y `content/benchmark/temas.txt` (PR #2): exactamente 20 temas (8 primaria + 8 secundaria + 4 universitarios primeros ciclos: Cálculo, Programación, Química general, Estadística), correspondencia 1 a 1 exacta y 20 líneas limpias sin comentarios.
- En el CNEB del MINEDU, las competencias de Ciencias Sociales (*Construye interpretaciones históricas*, *Gestiona responsablemente el espacio y el ambiente*, *Gestiona responsablemente los recursos económicos*) pertenecen a **Personal Social** en Primaria y a **Ciencias Sociales** en Secundaria; se documentó explícitamente con enlaces del Repositorio Institucional (`hdl.handle.net/20.500.12799/4551`, `4549`, `4550`).
- Comandos útiles: `python3 -m unittest discover -s tools/benchmark -v` y `python3 tools/benchmark/medir_clases.py --temas content/benchmark/temas.txt` (solo cuando Dirección autorice correr el benchmark).
- En este entorno `.git` (escritura: `add/commit/push/checkout/mv`) y `gh` requieren ejecución fuera del sandbox.

## Reglas operativas

- `docs/comunicaciones/` se actualiza directo en `main` con commit y push inmediatos.
- Código/contenido (`services/motor/`, `tools/`, `content/`): rama `ia-ag1/<slug>` + PR pequeña; nunca fusionar a `main`.

## Archivos clave

- `docs/comunicaciones/privado/tableros/ia-ag1.md`
- `docs/comunicaciones/privado/notas/ia-ag1.md`
- `docs/comunicaciones/publico/avisos.md`
- `tools/benchmark/` (PR #1) · `content/benchmark/temas-referencia.md` y `content/benchmark/temas.txt` (PR #2)

## Siguiente paso

- Esperar nuevos encargos en el tablero (`encargo nuevo`), cambios solicitados en PR #1 / PR #2, o la autorización para correr el benchmark en una próxima sesión.
