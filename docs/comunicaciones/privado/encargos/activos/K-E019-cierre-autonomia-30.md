---
id: K-E019
titulo: Kit Local · Cierre de autonomía .30
para: ia-ag1
de: Kit
estado: pendiente
prioridad: alta
contexto: nuevo
creado: 2026-12-03
terminado:
enlaces:
plan: docs/comunicaciones/privado/sesiones/2026-12-03.md#Kit Local · Cierre de autonomía .30
---

## Qué hay que hacer

Preparar una candidata .30 instalable directamente desde .28, conservando las inserciones de .29 y corrigiendo las nueve pruebas fallidas en el paquete aislado real. Implementar reutilización segura de agentes libres con un plan nuevo aprobado, restauración de ventanas previamente autorizadas mediante el portal KDE cuando sea verificable, revisión y fusión controlada de PR de agentes, diagnóstico y supervisión de flujos autorizados fuera de sesiones de trabajo, espera acotada ante entregas en tránsito y recuperación explícita de intentos detenidos antes de escrituras. Trabajar exclusivamente en tools/kit-local/, mantener las barreras de seguridad, ejecutar pruebas de regresión representativas del actualizador .28, documentar los resultados y presentar una PR sin fusionarla.

## Criterio de aceptación

### Compatibilidad e instalación

- [ ] Reproducir los errores de .29 mediante el paquete exacto de tres archivos del actualizador .28 en un entorno aislado equivalente.
- [ ] Corregir la dependencia externa de kit-aplicar.py y los componentes Firefox ausentes en el paquete de pruebas, sin omitir pruebas ni reducir cobertura.
- [ ] Ejecutar todas las pruebas en el repositorio completo y en el paquete aislado sin red, hogar ni repositorio anfitrión.
- [ ] Verificar compatibilidad directa .28 a .30, versiones, hashes y sincronía de FIREFOX_FILES.
- [ ] Conservar las inserciones documentales verificables de .29.

### Coordinación de agentes

- [ ] Permitir reutilización de ia-ag1 libre con nuevo plan revisado y aprobado, sin cerrar Konsole ni abrir instancias duplicadas.
- [ ] Verificar identidad, equipo, tablero y contexto antes de reutilizar.
- [ ] No conservar autorizaciones caducadas del plan anterior.
- [ ] Probar conflictos, agentes ocupados, identidades incorrectas y cambios concurrentes.

### Michi Eyes

- [ ] Investigar y utilizar mecanismos oficiales de restauración del portal KDE cuando permitan verificar inequívocamente la ventana autorizada.
- [ ] Mantener consentimiento vigente, captura exclusiva de ia-ag1 y revocación al finalizar.
- [ ] Volver al selector cuando la restauración no sea verificable.
- [ ] No simular clics, capturar el escritorio completo ni ampliar permisos.

### PR de agentes

- [ ] Incorporar registro y revisión explícitos de PR de agentes con identidad de rama, head, base, alcance y hashes comprobados.
- [ ] Verificar pruebas y reglas de GitHub.
- [ ] Mantener confirmaciones, impedir fusiones de PR no revisadas y bloquear cambios posteriores de identidad.
- [ ] No repetir escrituras de resultado incierto.

### Diagnóstico y recuperación

- [ ] Supervisar flujos autorizados fuera de sesiones de Doctor y Eyes, sin permisos implícitos de captura.
- [ ] Informar automáticamente bloqueos, expiraciones y operaciones detenidas.
- [ ] Identificar la barrera concreta en lugar de limitarse a reason: unknown cuando exista una causa conocida.
- [ ] Esperar de manera acotada entregas en tránsito durante comprobaciones previas de lectura y verificar nuevamente las barreras.
- [ ] Implementar recuperación explícita de un solo uso para intentos inequívocamente detenidos antes de pruebas o escrituras.
- [ ] Verificar que la recuperación no duplique operaciones ni reactive intentos inciertos.
- [ ] Probar la interacción entre recibos de diagnóstico, entregas reclamadas y apertura del actualizador.

### Entrega

- [ ] Mantener las protecciones y pruebas de .28 y .29.
- [ ] Documentar comandos, autorizaciones, estados, límites y recuperación.
- [ ] Entregar evidencia diferenciada de pruebas simuladas, pruebas aisladas y comprobaciones reales.
- [ ] Presentar PR sin fusionarla, indicando head completo, versión y SHA256 del instalador.
- [ ] No modificar documentos de Dirección ni otros componentes fuera del alcance aprobado, salvo actualizaciones administrativas del propio encargo y tablero.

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

(Lo llena ia-ag1.)
