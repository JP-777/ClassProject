---
id: K-E020
titulo: Kit Local · Correcciones finales de autonomía .30
para: ia-ag1
de: Kit
estado: pendiente
prioridad: alta
contexto: nuevo
creado: 2026-12-04
terminado:
enlaces: https://github.com/JP-777/ClassProject/pull/30
plan: docs/comunicaciones/privado/sesiones/2026-12-04.md#Kit Local · Correcciones finales de autonomía .30
---

## Qué hay que hacer

Corregir la candidata existente en la PR #30 sin incrementar la versión: preservar de forma segura el token de restauración ante fallos del portal, admitir cambios administrativos de main mediante nueva verificación de la base y del alcance de PR de agentes, implementar supervisión independiente de colas bloqueadas y permitir que Kit active o desactive Michi Watchdog en modalidades de desarrollo y trabajo mediante comandos específicos. Mantener las protecciones existentes, ejecutar las pruebas completas y aisladas, documentar el protocolo y actualizar la PR #30 sin fusionarla.

## Criterio de aceptación

### Restauración de ventanas

- [ ] Corregir la pérdida del restore_token y stream_id cuando eyes_portal_capture limpia retained tras un fallo.
- [ ] Conservar temporalmente la evidencia necesaria para restaurar únicamente mientras exista autorización vigente.
- [ ] Verificar identidad de Konsole, pestaña, ventana y fuente autorizada.
- [ ] Volver al selector manual cuando no pueda demostrarse la identidad.
- [ ] Probar recuperación del portal, caducidad, revocación, cambio de identidad y restauración no verificable.
- [ ] No ampliar permisos ni persistir tokens fuera de su ámbito autorizado.

### PR de agentes

- [ ] Corregir la incompatibilidad entre la base actual de main y el head de una PR cuando existen commits administrativos posteriores.
- [ ] Reproducir el caso real de K-E019, cuyo commit de finalización es posterior a la creación de PR #30.
- [ ] Distinguir ancestro común, head de la PR y SHA actual de main.
- [ ] Verificar cambios administrativos, alcance, diff, hashes, conflictos y checks de GitHub.
- [ ] Exigir nueva revisión ante cambios relevantes.
- [ ] No modificar ni fusionar ramas automáticamente para eludir validaciones.
- [ ] Mantener registro previo a escrituras y bloqueo de resultados inciertos.

### Michi Watchdog autónomo

- [ ] Implementar comandos nativos vinculados KIT-WATCHDOG-START y KIT-WATCHDOG-STOP.
- [ ] Documentar sintaxis exacta y modalidades desarrollo y trabajo.
- [ ] Permitir activación de supervisión de metadatos por Kit sin exigir Doctor o Eyes activos en modalidad desarrollo.
- [ ] No conceder permisos de captura mediante la activación de Watchdog.
- [ ] Informar activación, modalidad, caducidad y motivo de desactivación.
- [ ] Mantener cancelación local, límites temporales y revocación.
- [ ] Conservar el diagnóstico existente y las protecciones de Watchdog.

### Recuperación independiente de comunicaciones

- [ ] Reproducir una entrega dispatch bloqueada que impide entregar avisos de inicio y finalización.
- [ ] Reproducir una entrega de texto recibida en ChatGPT que queda uncertain.
- [ ] Detectar automáticamente estos bloqueos sin depender de la cola ordinaria ni de permisos visuales.
- [ ] Entregar un informe de cola acotado por un canal independiente, limitado al chat vinculado.
- [ ] Permitir la recepción y ejecución de resoluciones válidas mientras la cola esté pausada.
- [ ] No marcar entregas como recibidas basándose únicamente en su presencia en el informe.
- [ ] No reenviar automáticamente instrucciones a agentes.
- [ ] Conservar las entregas pendientes y no modificar otras conversaciones.
- [ ] Evitar tormentas de avisos, informes duplicados y bucles de recuperación.
- [ ] Probar inactividad prolongada, interrupción DNS, recuperación de conexión y caducidad de informes.

### Validación y entrega

- [ ] Mantener todas las funcionalidades y protecciones de .28, .29 y la candidata .30 de K-E019.
- [ ] Ejecutar todas las pruebas en el repositorio completo.
- [ ] Ejecutar todas las pruebas en el paquete aislado exacto del actualizador .28: kit-local.py, test_stability.py y test_update.py, sin red ni acceso al hogar o al repositorio anfitrión.
- [ ] No omitir pruebas para conseguir resultados favorables.
- [ ] Verificar compatibilidad directa .28 a .30, sincronía FIREFOX_FILES e integridad del paquete.
- [ ] Documentar protocolo, límites, permisos y pruebas reales pendientes.
- [ ] Actualizar la rama existente ia-ag1/k-e019-cierre-autonomia-30 y la PR #30, sin fusionarla.
- [ ] Mantener versión 0.3.0-pre2.36.30 y extensión 0.3.36.30.
- [ ] Entregar head completo actualizado, SHA256 del instalador y resultados diferenciados de pruebas.
- [ ] Trabajar exclusivamente en tools/kit-local/, salvo actualizaciones administrativas del propio encargo y tablero.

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

(Lo llena ia-ag1.)
