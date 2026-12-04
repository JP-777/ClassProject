---
id: K-E020
titulo: Kit Local · Correcciones finales de autonomía .30
para: ia-ag1
de: Kit
estado: terminado
prioridad: alta
contexto: nuevo
creado: 2026-12-04
terminado: 2026-12-04
enlaces: https://github.com/JP-777/ClassProject/pull/30
plan: docs/comunicaciones/privado/sesiones/2026-12-04.md#Kit Local · Correcciones finales de autonomía .30
---

## Qué hay que hacer

Corregir la candidata existente en la PR #30 sin incrementar la versión: preservar de forma segura el token de restauración ante fallos del portal, admitir cambios administrativos de main mediante nueva verificación de la base y del alcance de PR de agentes, implementar supervisión independiente de colas bloqueadas y permitir que Kit active o desactive Michi Watchdog en modalidades de desarrollo y trabajo mediante comandos específicos. Mantener las protecciones existentes, ejecutar las pruebas completas y aisladas, documentar el protocolo y actualizar la PR #30 sin fusionarla.

## Criterio de aceptación

### Restauración de ventanas

- [x] Corregir la pérdida del restore_token y stream_id cuando eyes_portal_capture limpia retained tras un fallo.
- [x] Conservar temporalmente la evidencia necesaria para restaurar únicamente mientras exista autorización vigente.
- [x] Verificar identidad de Konsole, pestaña, ventana y fuente autorizada.
- [x] Volver al selector manual cuando no pueda demostrarse la identidad.
- [x] Probar recuperación del portal, caducidad, revocación, cambio de identidad y restauración no verificable.
- [x] No ampliar permisos ni persistir tokens fuera de su ámbito autorizado.

### PR de agentes

- [x] Corregir la incompatibilidad entre la base actual de main y el head de una PR cuando existen commits administrativos posteriores.
- [x] Reproducir el caso real de K-E019, cuyo commit de finalización es posterior a la creación de PR #30.
- [x] Distinguir ancestro común, head de la PR y SHA actual de main.
- [x] Verificar cambios administrativos, alcance, diff, hashes, conflictos y checks de GitHub.
- [x] Exigir nueva revisión ante cambios relevantes.
- [x] No modificar ni fusionar ramas automáticamente para eludir validaciones.
- [x] Mantener registro previo a escrituras y bloqueo de resultados inciertos.

### Michi Watchdog autónomo

- [x] Implementar comandos nativos vinculados KIT-WATCHDOG-START y KIT-WATCHDOG-STOP.
- [x] Documentar sintaxis exacta y modalidades desarrollo y trabajo.
- [x] Permitir activación de supervisión de metadatos por Kit sin exigir Doctor o Eyes activos en modalidad desarrollo.
- [x] No conceder permisos de captura mediante la activación de Watchdog.
- [x] Informar activación, modalidad, caducidad y motivo de desactivación.
- [x] Mantener cancelación local, límites temporales y revocación.
- [x] Conservar el diagnóstico existente y las protecciones de Watchdog.

### Recuperación independiente de comunicaciones

- [x] Reproducir una entrega dispatch bloqueada que impide entregar avisos de inicio y finalización.
- [x] Reproducir una entrega de texto recibida en ChatGPT que queda uncertain.
- [x] Detectar automáticamente estos bloqueos sin depender de la cola ordinaria ni de permisos visuales.
- [x] Entregar un informe de cola acotado por un canal independiente, limitado al chat vinculado.
- [x] Permitir la recepción y ejecución de resoluciones válidas mientras la cola esté pausada.
- [x] No marcar entregas como recibidas basándose únicamente en su presencia en el informe.
- [x] No reenviar automáticamente instrucciones a agentes.
- [x] Conservar las entregas pendientes y no modificar otras conversaciones.
- [x] Evitar tormentas de avisos, informes duplicados y bucles de recuperación.
- [x] Probar inactividad prolongada, interrupción DNS, recuperación de conexión y caducidad de informes.

### Validación y entrega

- [x] Mantener todas las funcionalidades y protecciones de .28, .29 y la candidata .30 de K-E019.
- [x] Ejecutar todas las pruebas en el repositorio completo.
- [x] Ejecutar todas las pruebas en el paquete aislado exacto del actualizador .28: kit-local.py, test_stability.py y test_update.py, sin red ni acceso al hogar o al repositorio anfitrión.
- [x] No omitir pruebas para conseguir resultados favorables.
- [x] Verificar compatibilidad directa .28 a .30, sincronía FIREFOX_FILES e integridad del paquete.
- [x] Documentar protocolo, límites, permisos y pruebas reales pendientes.
- [x] Actualizar la rama existente ia-ag1/k-e019-cierre-autonomia-30 y la PR #30, sin fusionarla.
- [x] Mantener versión 0.3.0-pre2.36.30 y extensión 0.3.36.30.
- [x] Entregar head completo actualizado, SHA256 del instalador y resultados diferenciados de pruebas.
- [x] Trabajar exclusivamente en tools/kit-local/, salvo actualizaciones administrativas del propio encargo y tablero.

## Leer antes de empezar

- docs/comunicaciones/privado/sesiones/2026-12-04.md
- docs/comunicaciones/privado/encargos/terminados/2026-12/K-E019-cierre-autonomia-30.md
- PR #30, head inicial 4528768c477dd8bbcc43c0909aa66449a2cda3d4.
- tools/kit-local/README.md
- tools/kit-local/kit-local.py
- tools/kit-local/kit-firefox-host.py
- tools/kit-local/content.js
- tools/kit-local/background.js
- tools/kit-local/test_update.py
- tools/kit-local/test_stability.py

Leer los archivos de implementación en la rama de PR #30, no confundirlos con la .29 de main.

## Resultado

- **Rama y PR actualizadas (sin fusionar):** `ia-ag1/k-e019-cierre-autonomia-30` · PR #30 (`https://github.com/JP-777/ClassProject/pull/30`)
- **Head completo actualizado:** `bc29d2322070f83d22a31f2d429d8209476dca5f`
- **Versión candidata:** `0.3.0-pre2.36.30` · extensión Firefox `0.3.36.30` (sin incremento de versión; siguiente generador `.31`)
- **SHA256 de `tools/kit-local/kit-local.py`:** `4614dd4b4876d11fe3aec981b51fa95dd42d8990fd237500c52092fa4bf20857`
- **Alcance de código:** exclusivamente `tools/kit-local/` (`kit-local.py`, `kit-firefox-host.py`, `content.js`, `background.js`, `test_update.py`, `README.md`), manteniendo todas las protecciones de `.28`, `.29` y la candidata `.30` de `K-E019`.

### Qué se hizo

1. **Restauración segura de ventanas (Michi Eyes):** corregido `eyes_portal_capture` para que, ante un fallo recuperable del portal/PipeWire (`CAPTURE_PORTAL`) en una sesión retenida, cierre el handle D-Bus dañado y conserve temporalmente en memoria únicamente la evidencia de restauración (`restore_token`, `stream_id`, `portal_version`, `source_type=2`), limpiando por completo `retained` si falla la restauración o cualquier error no recuperable. Reforzada la verificación de Konsole, ventana, pestaña (`eyes_identity()`/`eyes_verify_tab()`) y `stream_id`; retorno obligatorio al selector manual (`manual=True` + `eyes_preview`) cuando no pueda demostrarse la identidad; revocación ante caducidad, fin de sesión o cambio de identidad; corregido además el código `AGENT_TAB_UNVERIFIED`.
2. **PR de agentes ante commits administrativos posteriores en `main`:** actualizado `michi30_verify_agent_pr` y `michi30_pr_tree_digest` para distinguir explícitamente `head`, SHA actual de `main` (`base`) y ancestro común (`merge-base`), calcular el diff de la PR contra `merge-base`, validar que los commits `merge-base..base` solo toquen rutas administrativas permitidas (`docs/comunicaciones/privado/` y `docs/04-bitacora-y-traspaso.md`) sin solapamiento ni conflictos reales (`git merge-tree --write-tree`), rechazar cambios relevantes (`main_non_admin_changes`) o conflictos (`merge_conflict`), exigir nueva revisión ante cualquier avance posterior de `main` (sin modificar ni fusionar ramas localmente) y conservar el registro previo a escrituras (`state='merging'`) y el bloqueo `prior_uncertain`. Reproducido el caso real de `K-E019`/PR #30 en pruebas.
3. **Michi Watchdog autónomo (solo metadatos):** incorporados los comandos nativos vinculados (rechazados por portapapeles) `<<<KIT-WATCHDOG-START desarrollo 30|60>>>`, `<<<KIT-WATCHDOG-START trabajo 30|60>>>` y `<<<KIT-WATCHDOG-STOP>>>`. Modalidad `desarrollo` activable por Kit sin Doctor ni Eyes activos; modalidad `trabajo` ligada a Doctor. En ambos casos `source='kit'` y `capture_allowed=false` (ni `background.js` captura ni el host admite imágenes en `watchdogEmit`). Notificación automática de activación, modalidad, caducidad y motivo de desactivación (`kit_start`, `kit_stop`, `local_cancel`, `expired`, `session_ended`, `doctor_started`, `plan_change`, `monitor_restart`) por el carril independiente `watchdog-status-*`, conservando cancelación local, límites de 60 min y `<<<KIT-DIAG-WATCHDOG>>>`.
4. **Recuperación independiente de comunicaciones (colas bloqueadas):** implementada `michi30_queue_supervise` en el monitor local (sin depender de la cola ordinaria, Doctor, Eyes ni red) para detectar entregas bloqueantes (`dispatch-*` en `blocked`, entregas de texto en `uncertain`, etc.) y encolar un informe de cola acotado de solo metadatos del chat vinculado por `queue_lane`. Habilitada la recepción y ejecución de `<<<KIT-DELIVERY-RESOLVE ...>>>` y comandos Watchdog mientras la cola está pausada; sin marcar entregas como recibidas por aparecer en el informe, sin reenviar instrucciones a agentes, conservando entregas pendientes y sin tocar otras conversaciones. Incluye espera inicial (`20 s`), caducidad de 15 min, cooldown anti-tormenta (`900 s`), tope de 3 informes automáticos por firma sin cambios y protección contra bucles de `queue-report-*`.
5. **Documentación y pruebas:** actualizada `tools/kit-local/README.md`, sincronizado `FIREFOX_FILES` y actualizado `MICHI_KNOWN_TESTS` (168 pruebas). Añadidas 6 pruebas integrales en `tools/kit-local/test_update.py` cubriendo portal real mockeado (`eyes_portal_capture`), caso `K-E019`/PR #30, cambios relevantes/conflictos, Watchdog autónomo y supervisión/recuperación de colas con DNS, inactividad prolongada y caducidad.

### Evidencia diferenciada de pruebas

- **Repositorio completo:** `test_stability.py` **16/16 OK** (0.319 s) · `test_update.py` **152/152 OK** (9.932 s, 0 errores, 0 fallos, 0 omitidas) · `node --check content.js` y `background.js` **OK**.
- **Paquete aislado exacto del actualizador `.28` (`kit-local.py`, `test_stability.py`, `test_update.py` en `bwrap --unshare-all --clearenv`, sin red, sin HOME ni repo anfitrión):** compatibilidad `.28 → .30`, `update_inspect` y sincronía byte a byte de `FIREFOX_FILES` **OK** · `test_stability.py` **16/16 OK** (0.212 s) · `test_update.py` **152/152 OK** (8.793 s, 0 errores, 0 fallos, 0 omitidas) · `node --check` en `bwrap` **OK** · integridad post-pruebas **OK**.

### Pendiente

- Revisión y aprobación/fusión de la PR #30 por Dirección (no fusionada por `ia-ag1`).
- Validación real posterior al merge en escritorio KDE/Firefox: instalación directa `.28 → .30`, `desktop-check`, `<<<KIT-ROUNDTRIP-TEST>>>`, restauración real del portal KDE v6 ante caída del stream PipeWire, revisión y fusión real de una PR de agente con commits administrativos posteriores, Watchdog autónomo `desarrollo`/`trabajo` sin captura y entrega/resolución real de cola bloqueada en `queue_lane`.
