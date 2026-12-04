---
id: K-E019
titulo: Kit Local · Cierre de autonomía .30
para: ia-ag1
de: Kit
estado: terminado
prioridad: alta
contexto: nuevo
creado: 2026-12-03
terminado: 2026-12-03
enlaces:
plan: docs/comunicaciones/privado/sesiones/2026-12-03.md#Kit Local · Cierre de autonomía .30
---

## Qué hay que hacer

Preparar una candidata .30 instalable directamente desde .28, conservando las inserciones de .29 y corrigiendo las nueve pruebas fallidas en el paquete aislado real. Implementar reutilización segura de agentes libres con un plan nuevo aprobado, restauración de ventanas previamente autorizadas mediante el portal KDE cuando sea verificable, revisión y fusión controlada de PR de agentes, diagnóstico y supervisión de flujos autorizados fuera de sesiones de trabajo, espera acotada ante entregas en tránsito y recuperación explícita de intentos detenidos antes de escrituras. Trabajar exclusivamente en tools/kit-local/, mantener las barreras de seguridad, ejecutar pruebas de regresión representativas del actualizador .28, documentar los resultados y presentar una PR sin fusionarla.

## Criterio de aceptación

### Compatibilidad e instalación

- [x] Reproducir los errores de .29 mediante el paquete exacto de tres archivos del actualizador .28 en un entorno aislado equivalente.
- [x] Corregir la dependencia externa de kit-aplicar.py y los componentes Firefox ausentes en el paquete de pruebas, sin omitir pruebas ni reducir cobertura.
- [x] Ejecutar todas las pruebas en el repositorio completo y en el paquete aislado sin red, hogar ni repositorio anfitrión.
- [x] Verificar compatibilidad directa .28 a .30, versiones, hashes y sincronía de FIREFOX_FILES.
- [x] Conservar las inserciones documentales verificables de .29.

### Coordinación de agentes

- [x] Permitir reutilización de ia-ag1 libre con nuevo plan revisado y aprobado, sin cerrar Konsole ni abrir instancias duplicadas.
- [x] Verificar identidad, equipo, tablero y contexto antes de reutilizar.
- [x] No conservar autorizaciones caducadas del plan anterior.
- [x] Probar conflictos, agentes ocupados, identidades incorrectas y cambios concurrentes.

### Michi Eyes

- [x] Investigar y utilizar mecanismos oficiales de restauración del portal KDE cuando permitan verificar inequívocamente la ventana autorizada.
- [x] Mantener consentimiento vigente, captura exclusiva de ia-ag1 y revocación al finalizar.
- [x] Volver al selector cuando la restauración no sea verificable.
- [x] No simular clics, capturar el escritorio completo ni ampliar permisos.

### PR de agentes

- [x] Incorporar registro y revisión explícitos de PR de agentes con identidad de rama, head, base, alcance y hashes comprobados.
- [x] Verificar pruebas y reglas de GitHub.
- [x] Mantener confirmaciones, impedir fusiones de PR no revisadas y bloquear cambios posteriores de identidad.
- [x] No repetir escrituras de resultado incierto.

### Diagnóstico y recuperación

- [x] Supervisar flujos autorizados fuera de sesiones de Doctor y Eyes, sin permisos implícitos de captura.
- [x] Informar automáticamente bloqueos, expiraciones y operaciones detenidas.
- [x] Identificar la barrera concreta en lugar de limitarse a reason: unknown cuando exista una causa conocida.
- [x] Esperar de manera acotada entregas en tránsito durante comprobaciones previas de lectura y verificar nuevamente las barreras.
- [x] Implementar recuperación explícita de un solo uso para intentos inequívocamente detenidos antes de pruebas o escrituras.
- [x] Verificar que la recuperación no duplique operaciones ni reactive intentos inciertos.
- [x] Probar la interacción entre recibos de diagnóstico, entregas reclamadas y apertura del actualizador.

### Entrega

- [x] Mantener las protecciones y pruebas de .28 y .29.
- [x] Documentar comandos, autorizaciones, estados, límites y recuperación.
- [x] Entregar evidencia diferenciada de pruebas simuladas, pruebas aisladas y comprobaciones reales.
- [x] Presentar PR sin fusionarla, indicando head completo, versión y SHA256 del instalador.
- [x] No modificar documentos de Dirección ni otros componentes fuera del alcance aprobado, salvo actualizaciones administrativas del propio encargo y tablero.

## Leer antes de empezar

- docs/comunicaciones/privado/sesiones/2026-12-03.md
- tools/kit-local/README.md
- tools/kit-local/kit-local.py
- tools/kit-local/kit-firefox-host.py
- tools/kit-local/content.js
- tools/kit-local/background.js
- tools/kit-local/manifest.json
- tools/kit-local/test_update.py
- tools/kit-local/test_stability.py
- tools/kit-aplicar.py (solo lectura, para comprobar la integración existente).

## Resultado

- **Rama y PR (sin fusionar):** `ia-ag1/k-e019-cierre-autonomia-30` · PR #30 (`https://github.com/JP-777/ClassProject/pull/30`)
- **Head completo:** `4528768c477dd8bbcc43c0909aa66449a2cda3d4`
- **Versión candidata:** `0.3.0-pre2.36.30` · extensión Firefox `0.3.36.30` (siguiente generador `.31`)
- **SHA256 de `tools/kit-local/kit-local.py`:** `5ac0afc3754421c8fb7fcd120d89b1cda78a7eb44263e0c4b6f11039c6506d5c`
- **Alcance:** exclusivamente `tools/kit-local/` (`kit-local.py`, `kit-firefox-host.py`, `content.js`, `manifest.json`, `test_update.py`, `README.md`), conservando las inserciones documentales de `.29` y todas las protecciones de `.28` y `.29`.

### Qué se hizo

1. **Reproducción y corrección de las 9 pruebas fallidas en paquete aislado `.28 → .29`:** reproducidos exactamente los 9 errores de `Michi29Inserts` en el paquete de 3 archivos del actualizador `.28` bajo `bwrap` (`8` por `FileNotFoundError: /kit-aplicar.py` y `1` por `FileNotFoundError: /work/manifest.json`). Corregido en `test_update.py` usando `tools/kit-aplicar.py` real y archivos Firefox en disco cuando corre en el repositorio completo, y una réplica exacta del contrato de `kit-aplicar.py` + `update_inspect`/`compile`/`node --check` sobre `FIREFOX_FILES` embebido cuando corre en el paquete aislado de 3 archivos, sin omitir pruebas ni reducir cobertura. `reload_handshake` en `kit-firefox-host.py` admite saltos estrictamente posteriores (`.28 → .30`) manteniendo un solo uso.
2. **Reutilización segura de `ia-ag1` libre:** `start_session` permite reutilizar `ia-ag1` libre con plan ordinario nuevo/ampliado tras revisión (30 s) y confirmación (3 s), comprobando identidad D-Bus/Konsole, fase 0, equipo exacto, tablero libre y contexto, sin cerrar Konsole ni invocar `abrir-equipo.sh`, y revocando atómicamente todas las autorizaciones del plan anterior (`michi30_revoke_prior_auth`).
3. **Michi Eyes con restauración verificable en portal KDE:** `eyes_portal_capture` usa `persist_mode=1` (ámbito de aplicación, solo ventanas `source_type=2`, `version >= 4`), conserva `restore_token` únicamente en memoria y exige coincidencia exacta del identificador de stream (`id`/`mapping_id`) + `eyes_verify_tab`. Si no es verificable (`RESTORE_UNVERIFIABLE`), revoca el token, cierra la sesión y vuelve al selector manual con confirmación `manual=True` y `eyes_preview`. `eyes_auto_close` revoca token y leases al finalizar.
4. **PR de agentes controlada:** incorporados `<<<KIT-AGENT-PR-REVIEW NUM HEAD BASE>>>` y `<<<KIT-AGENT-PR-MERGE NUM HEAD BASE TREE_SHA256>>>` (solo transporte nativo vinculado), con verificación de rama/instancia de fase vigente, head, base/main local y remoto, alcance estricto por rol (nunca `docs/`, symlinks ni submódulos), sincronía de `FIREFOX_FILES`, reglas de GitHub y checks/statuses, confirmación cancelable de 15 s, bloqueo de PR no revisadas y de cambios de identidad, y prohibición de repetir escrituras inciertas (`state='merging'` -> `prior_uncertain`).
5. **Supervisión fuera de sesión, barreras concretas, espera acotada y recuperación de un solo uso:** `michi30_flow_supervise` informa bloqueos sostenidos, expiraciones y aperturas atascadas fuera de Doctor/Eyes sin permisos de captura; `update_idle`, `update_install`, `flow_execute` y `michi17_flow_failure` reportan barreras concretas en lugar de `unknown`; `michi30_wait_read_delivery` espera de forma acotada únicamente `delivery_claimed` y re-verifica barreras; `<<<KIT-RECOVER-FLOW <flow_id> <recovery_id> >>>` (un solo uso) recupera solo intentos detenidos inequívocamente antes de pruebas y escrituras (`tests_started=false`, `write_started=false`).
6. **Documentación:** actualizada en `tools/kit-local/README.md`.

### Evidencia diferenciada

- **Pruebas simuladas y en repositorio completo:** `test_stability.py` **16/16 OK** (0.419 s), `test_update.py` **146/146 OK** (13.740 s, contra `tools/kit-aplicar.py` real y archivos Firefox en disco), `node --check content.js` y `background.js` **OK**.
- **Pruebas en paquete aislado del actualizador `.28` (`bwrap --unshare-all --clearenv`, sin red, sin HOME ni repo anfitrión):** compatibilidad `.28 → .30`, `update_inspect` y sincronía byte a byte de `FIREFOX_FILES` **OK**; `test_stability.py` **16/16 OK** (0.422 s); `test_update.py` **146/146 OK** (12.445 s, 0 errores, 0 fallos, 0 omitidas); `node --check` en `bwrap` **OK**; integridad post-pruebas **OK**.
- **Comprobaciones reales de solo lectura en el host:** consulta a `org.freedesktop.portal.ScreenCast` vía `michi22_portal_capability()` devolvió `{"identity_guaranteed": false, "persist_mode": true, "restore_protocol": true, "version": 6, "window": true}` (sin solicitar permisos ni captura); herramientas disponibles `bwrap`, `gh`, `git`, `node`, `python3`, `qdbus6`.

### Pendiente

- Revisión y aprobación/fusión de la PR #30 por Dirección (no fusionada por `ia-ag1`).
- Validación real posterior al merge en escritorio KDE/Firefox: instalación directa `.28 → .30`, `desktop-check`, `<<<KIT-ROUNDTRIP-TEST>>>`, comportamiento real de `persist_mode=1`/`restore_token` en portal KDE v6, reutilización real de `ia-ag1` libre y revisión/fusión real de una PR de agente.
