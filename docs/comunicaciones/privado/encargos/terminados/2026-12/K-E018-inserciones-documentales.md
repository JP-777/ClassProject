---
id: K-E018
titulo: Kit Local · Inserciones documentales verificables
para: ia-ag1
de: Kit
estado: terminado
prioridad: alta
contexto: nuevo
creado: 2026-12-03
terminado: 2026-12-03
plan: docs/comunicaciones/privado/sesiones/2026-12-03.md#Kit Local · Inserciones documentales verificables
---

## Qué hay que hacer

Implementar para la siguiente versión una capacidad acotada de inserción documental sobre una base Git exacta, exclusivamente en tools/kit-local/. La herramienta debe reconstruir internamente los archivos completos, verificar su integridad y entregar el resultado al flujo existente de Michi Validator y publicación. Incorporar pruebas de regresión, documentar el protocolo y presentar una PR sin fusionarla.

## Criterio de aceptación

- [x] Validar SHA base y hash del documento original.
- [x] Admitir únicamente rutas Markdown autorizadas.
- [x] Exigir anclas de inserción inequívocas.
- [x] Rechazar duplicados, bases antiguas y discrepancias.
- [x] Preservar todas las líneas originales.
- [x] Reconstruir archivos completos antes de pasar al validador existente.
- [x] Mantener revisión del diff, temporizadores y autorizaciones.
- [x] Probar documentos extensos, anclas ambiguas y rutas prohibidas.
- [x] No ampliar permisos de Firefox ni habilitar ejecución arbitraria.
- [x] Ejecutar pruebas de regresión de Kit Local.
- [x] Documentar sintaxis, límites y recuperación.
- [x] Presentar PR sin fusionarla.

No modificar documentos de Dirección ni otros componentes fuera del alcance aprobado, salvo las actualizaciones administrativas de este encargo y del tablero propio.

## Leer antes de empezar

- tools/kit-local/README.md
- tools/kit-local/kit-local.py
- tools/kit-local/kit-firefox-host.py
- tools/kit-local/content.js
- tools/kit-local/background.js
- tools/kit-local/test_update.py
- docs/comunicaciones/privado/sesiones/2026-12-03.md
- docs/comunicaciones/privado/sesiones/2026-12-03-kit-local.md

## Resultado

- **Rama y PR (sin fusionar):** rama `ia-ag1/k-e018-inserciones-documentales`, commit `3404580`, PR #29 (`https://github.com/JP-777/ClassProject/pull/29`).
- **Alcance:** exclusivamente `tools/kit-local/` (`kit-local.py`, `content.js`, `kit-firefox-host.py`, `manifest.json`, `README.md`, `test_update.py`), preparando **Kit Local `0.3.0-pre2.36.29`** / extensión `0.3.36.29` (SHA256 de `tools/kit-local/kit-local.py`: `76fcb79903050c72b27b403c77cd5be6b30849845c54a3ae203d0576a9f1b9ae`).
- **Qué se implementó:**
  - Directiva `<<<INSERTAR docs/ruta.md <sha256_original> <ANTES|DESPUES>` con bloques `<<<ANCLA ... >>>FIN-ANCLA` y `<<<CONTENIDO ... >>>FIN` dentro de `<<<COMMIT kit: ...` + `<<<BASE <sha40>`.
  - Emisión de `SHA256: <64hex>` del archivo completo en `read_snapshot` (`<<<KIT-READ>>>`), incluso al solicitar rangos `#L1-L40`.
  - Reconstrucción e integridad (`michi29_reconstruct_inserts`) antes de `michi21_validate_documents` y `kit-aplicar.py`: valida SHA base, hash SHA-256 exacto del blob original, rutas autorizadas (`docs/*.md` sin symlinks ni traversal), ancla única (1–50 líneas, ≤ 16 KiB), rechazo de duplicados de ruta/contenido, preservación íntegra de líneas originales, comprobación byte a byte tras `kit-aplicar.py`, conservación de diff, temporizadores (3/15/30 s), `HISTORIAL PROTEGIDO` y permisos de Firefox sin cambios.
  - Actualización de `isAutoBlock`/`michi21Assessment` en `content.js`, versión `0.3.36.29` en `manifest.json` y `content.js`, sincronía exacta de `FIREFOX_FILES`, documentación en `tools/kit-local/README.md` y 9 pruebas de regresión nuevas (`Michi29Inserts`) en `tools/kit-local/test_update.py`.
- **Pruebas ejecutadas:** `python3 tools/kit-local/test_stability.py` (16/16 OK), `python3 tools/kit-local/test_update.py` (135/135 OK), `node --check tools/kit-local/content.js` y `background.js` (OK), `update_inspect` y sincronía `FIREFOX_FILES` (OK).
- **Pendiente:** revisión de PR #29 por Dirección/Cat, fusión y validación real en Firefox/KDE posterior a la instalación.
