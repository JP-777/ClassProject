---
id: K-E021
titulo: Kit Local · Corrección residual de seguridad .30
para: ia-ag1
de: Kit
estado: terminado
prioridad: alta
contexto: continuar
creado: 2026-12-04
terminado: 2026-12-04
enlaces: https://github.com/JP-777/ClassProject/pull/30
plan: docs/comunicaciones/privado/sesiones/2026-12-04.md#Kit Local · Corrección residual de seguridad .30
---

## Qué hay que hacer

Corregir exclusivamente los defectos residuales identificados por Kit tras revisar K-E020 y el head bc29d2322070f83d22a31f2d429d8209476dca5f de PR #30: separar la base informada por GitHub de la base actual verificada de main y del ancestro común, y evitar aceptar restauraciones de ventanas basadas únicamente en identificadores de stream cuya estabilidad entre sesiones no esté garantizada. Mantener las protecciones, añadir regresiones representativas del caso real, repetir las pruebas completas y aisladas del actualizador .28 y actualizar la misma PR #30 sin fusionarla ni incrementar la versión.

## Criterio de aceptación

### PR de agentes

- [x] Corregir la llamada a michi_pr_validate desde michi30_verify_agent_pr, que todavía exige igualdad entre p.base.sha y main actual.
- [x] Reproducir la respuesta real consultada por Kit: base.sha 61a600ee0686b45ab0cc43ef9ab09d068a02bf72, head bc29d2322070f83d22a31f2d429d8209476dca5f y main bd45e7845bdba390ee4ad2b4249c3c8587233f02.
- [x] Separar base informada, ancestro común y main actual verificado.
- [x] Comprobar las relaciones de ascendencia y rechazar bases ajenas al historial permitido.
- [x] Mantener las validaciones estrictas del flujo Michi Build existente.
- [x] Conservar comprobaciones de alcance, archivos, hashes, conflictos, checks y cambios administrativos.
- [x] Vincular la revisión a main actual y al contenido exacto revisado.
- [x] Verificar nuevamente las referencias antes de escribir.
- [x] Verificar padres y árbol resultante de la fusión.
- [x] Documentar los límites de atomicidad de GitHub. Una comprobación posterior no garantiza ausencia de carreras concurrentes.
- [x] No repetir escrituras inciertas.

### Michi Eyes

- [x] No aceptar id de stream o mapping_id como prueba suficiente de identidad persistente entre sesiones distintas.
- [x] Mantener la reutilización autorizada de la misma sesión y nodo PipeWire.
- [x] Conservar tokens solamente dentro de su autorización vigente.
- [x] Ante restauración no verificable, exigir selector manual y nueva revisión visual antes de entregar imágenes.
- [x] Probar colisión de identificadores entre sesiones distintas.
- [x] Probar caducidad y revocación durante la recuperación.
- [x] Comprobar que los diálogos de retorno al selector no se bloquean entre sí.
- [x] No ampliar permisos ni automatizar clics en el selector de KDE.

### Validación

- [x] Mantener todas las mejoras de K-E019 y K-E020 que no formen parte de las correcciones indicadas.
- [x] Ejecutar nuevamente todas las pruebas de actualización y estabilidad en el repositorio.
- [x] Ejecutarlas en el paquete aislado exacto del actualizador .28, sin red, HOME ni repositorio anfitrión.
- [x] Verificar FIREFOX_FILES, sintaxis JavaScript y compatibilidad directa .28 a .30.
- [x] Actualizar README con garantías, límites y validaciones reales pendientes.
- [x] Actualizar exclusivamente la rama ia-ag1/k-e019-cierre-autonomia-30 y la PR #30.
- [x] Mantener versión 0.3.0-pre2.36.30 y extensión 0.3.36.30.
- [x] Entregar head completo, SHA256 del instalador y resultados diferenciados de pruebas.
- [x] No fusionar ni instalar.
- [x] Limitar cambios de código a tools/kit-local/.

## Leer antes de empezar

- docs/comunicaciones/privado/sesiones/2026-12-04.md
- docs/comunicaciones/privado/encargos/terminados/2026-12/K-E020-correcciones-finales-30.md
- PR #30, head bc29d2322070f83d22a31f2d429d8209476dca5f.
- tools/kit-local/kit-local.py
- tools/kit-local/test_update.py
- tools/kit-local/test_stability.py
- tools/kit-local/README.md

Continuar desde el contexto de K-E020. No releer archivos ajenos al alcance ni introducir funcionalidades adicionales.

## Resultado

- **Rama y PR actualizadas (sin fusionar):** `ia-ag1/k-e019-cierre-autonomia-30` · PR #30 (`https://github.com/JP-777/ClassProject/pull/30`)
- **Head completo actualizado:** `2ba5ae5b6587ebd61e4a26001cc577850c3c51a0`
- **Versión candidata:** `0.3.0-pre2.36.30` · extensión Firefox `0.3.36.30` (sin incremento de versión)
- **SHA256 de `tools/kit-local/kit-local.py`:** `e2b10f6e0e92146591cdb24c09936d8c853e6ab850e66177bd728fc631d85837`
- **Alcance de código:** exclusivamente `tools/kit-local/` (`kit-local.py`, `test_update.py`, `README.md`), conservando intactas todas las mejoras de `K-E019` y `K-E020`.

### Qué se hizo

1. **PR de agentes (`michi30_verify_agent_pr`, `michi30_agent_pr_review`, `michi30_agent_pr_merge`):**
   - Sustituida la llamada a `michi_pr_validate` en `michi30_verify_agent_pr` por `michi30_validate_agent_pr_meta`, conservando intactas las validaciones estrictas de `michi_pr_validate` en el flujo existente de Michi Build.
   - Separadas explícitamente **base informada por GitHub (`p.base.sha`)**, **ancestro común (`merge-base`)** y **`main` actual verificado (`base`)**. Verificadas las relaciones de ascendencia `merge-base <= reported_base <= main` y `merge-base <= head`, rechazando bases ajenas al historial permitido con `base_outside_history`.
   - Calculado el árbol resultante esperado con `git merge-tree --write-tree base head`, vinculado dentro de `Tree-SHA256` y persistido en `michi30_agent_pr` junto a `reported_base` y `merge_base`. Tras la fusión en GitHub, verificados tanto los padres `[base, head]` (`parents_changed`) como el árbol resultante `merged^{tree} == expected_tree` (`tree_mismatch`), manteniendo `state='merging'` y bloqueando reintentos inciertos (`prior_uncertain`).
   - Reproducido el caso real de PR #30 (`base.sha` en el ancestro común mientras `main` ya avanzó administrativamente) con un merge commit real de Git, además de rechazo de `base.sha` ajena y `tree_mismatch`.
   - Documentados en `tools/kit-local/README.md` los límites de atomicidad de GitHub (`PUT /merge` fija `sha=head`, no `main`; una comprobación posterior no garantiza ausencia de carreras concurrentes).
2. **Michi Eyes (`michi30_window_stream`, `michi30_verify_restored_stream`, `michi30_can_restore_eyes`, `eyes_autonomous`):**
   - `michi30_window_stream` declara `identity_guaranteed=False` en streams ScreenCast estándar; `michi30_verify_restored_stream` y `michi30_can_restore_eyes` ya no aceptan `id` o `mapping_id` solos como prueba de identidad persistente entre sesiones distintas (`RESTORE_UNVERIFIABLE`).
   - Conservada la reutilización autorizada de la misma sesión y nodo PipeWire (`reused`) y la preservación temporal en memoria del token solo dentro de la autorización vigente.
   - Corregido el deadlock de `dialog.lock` en `eyes_autonomous()` liberando el candado antes de invocar `timed_dialog(..., manual=True)` y `eyes_preview(...)` (ambos decorados con `@gui_guard`).
   - Añadidas regresiones para colisión de `mapping_id` entre sesiones distintas, reutilización de la misma sesión, caducidad/revocación durante recuperación y retorno al selector con `@gui_guard` real sin bloqueo mutuo.
3. **Documentación y lista de pruebas:** actualizada `tools/kit-local/README.md` y `MICHI_KNOWN_TESTS` (170 pruebas).

### Evidencia diferenciada de pruebas

- **Repositorio completo:** `test_stability.py` **16/16 OK** (0.188 s) · `test_update.py` **154/154 OK** (10.493 s, 0 errores, 0 fallos, 0 omitidas) · `node --check content.js` y `background.js` **OK**.
- **Paquete aislado exacto del actualizador `.28` (`kit-local.py`, `test_stability.py`, `test_update.py` en `bwrap --unshare-all --clearenv`, sin red, sin `HOME` ni repo anfitrión):** compatibilidad `.28 → .30`, `update_inspect` y sincronía byte a byte de `FIREFOX_FILES` **OK** · `test_stability.py` **16/16 OK** (0.179 s) · `test_update.py` **154/154 OK** (9.515 s, 0 errores, 0 fallos, 0 omitidas) · `node --check` en `bwrap` **OK** · integridad post-pruebas **OK**.

### Pendiente

- Revisión y aprobación/fusión de la PR #30 por Dirección (no fusionada ni instalada por `ia-ag1`).
- Validación real posterior en KDE/Firefox: instalación directa `.28 → .30`, `desktop-check`, `<<<KIT-ROUNDTRIP-TEST>>>`, comportamiento real de Michi Eyes (reutilización de misma sesión y retorno manual al selector sin deadlock), revisión y fusión real de PR de agente con `base.sha != main`, Watchdog autónomo y recuperación independiente de colas.
