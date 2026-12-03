---
sesion: 2026-12-02
tipo: simulacion
fase: 0
equipo: ia-ag1:nuevo
---

# Plan de sesión 2026-12-02 · Simulación menor de Kit Local .17

> Plan excepcional preparado por Kit por indicación de JP. Pendiente de revisión de Cat. No sustituye al benchmark oficial.

## Objetivo del día

Comprobar la apertura de Antigravity, distribución de un encargo, recepción de su resultado, captura visual de un fallo controlado, corrección y verificación final. Publicar las evidencias y cerrar la sesión.

## Trabajo por agente (en orden)

### ia-ag1 · Antigravity

1. **S15 · Diagnóstico controlado**. Crea exclusivamente el documento de prueba docs/comunicaciones/privado/pruebas/simulacion-2026-12-02.md con el encabezado # Simulación menor y la línea Estado actual: ERROR. Comprueba con una búsqueda exacta que no contiene la línea Estado actual: OK. Registra el fallo esperado, conserva el documento sin corregir y termina el encargo de diagnóstico. Muestra en la terminal S15 ERROR CONTROLADO y la causa, sin limpiar la pantalla. No ejecutes el benchmark ni uses APIs de generación de clases. `contexto: nuevo`
2. **S16 · Corrección controlada**. Corrige en docs/comunicaciones/privado/pruebas/simulacion-2026-12-02.md la línea Estado actual: ERROR por Estado actual: OK. Conserva un registro histórico del fallo S15 y documenta la comprobación exacta de la línea corregida. Termina el encargo y muestra S16 OK en la terminal. No modifiques otros archivos de prueba ni ejecutes el benchmark. `contexto: continuar`

## Instrucciones para Kit y Kit Local

- Abrir exclusivamente ia-ag1 mediante el plan de simulación.
- Verificar tablero libre, identidad de instancia y disponibilidad visual.
- Obtener la autorización inicial de JP para la apertura y las capturas de la sesión.
- Publicar S15 y recibir su aviso de inicio y resultado.
- Capturar únicamente la ventana prevista de Antigravity y comprobar visualmente el error controlado.
- Contrastar la evidencia visual con el documento y el resultado registrado en main.
- Publicar S16 solo después de confirmar el fallo y la disponibilidad del agente.
- Recibir y verificar su resultado y el tablero final.
- Cerrar la sesión, revocar autorizaciones y publicar las evidencias.
- No repetir operaciones inciertas ni forzar envíos.
- Registrar cualquier intervención manual, error de infraestructura o resultado no verificable.

## Fuera de esta sesión

- Benchmark oficial.
- Generación de clases con APIs de pago.
- Cambios de código de producción.
- Otras instancias o cambios de fase.
- Cambios de decisiones registradas.
- Actualizaciones adicionales de Kit Local salvo bloqueo y autorización de JP.

## Decisiones que necesita JP

- Confirmación crítica de apertura del equipo.
- Consentimiento inicial de capturas de la ventana de ia-ag1, según el mecanismo de Michi Eyes.
- Resolver cualquier bloqueo que exceda las operaciones autorizadas.

## Lista de comprobación

- [x] Apertura exclusiva de ia-ag1.
- [x] Publicación y aviso automático de S15.
- [x] Recepción del inicio y resultado de S15.
- [x] Captura y diagnóstico del fallo controlado.
- [x] Publicación y aviso de S16.
- [x] Recepción y verificación de la corrección.
- [x] Tablero final libre.
- [x] Cierre de sesión y revocación de permisos.
- [ ] Publicación del resultado y solicitud de revisión a Cat.

## Resultado

Simulación funcional satisfactoria el 2026-12-02, completada con Kit Local 0.3.0-pre2.36.20 y extensión Firefox 0.3.36.20 después de resolver bloqueos de infraestructura. No equivale a una validación integral sin intervención humana ni al benchmark oficial.

### Evidencia documental

- K-E014, S15, En curso: 28f95a14ee89dca089c724ed955371a0510689ae.
- K-E014 terminado: 97edfa300c0071f72b6a765ea82f9b89980204dc.
- S15 produjo deliberadamente Estado actual: ERROR. La búsqueda exacta de Estado actual: OK devolvió cero coincidencias.
- K-E015, S16, publicación: da3f044d02345ae42b9adf9fccea1ed8e00ef16d.
- La publicación de K-E015 informó coincidencia literal con el plan y temporizador de 3 segundos.
- K-E015 En curso: 5b18e368651de266e9c0b730f971a80f8aa67f81.
- K-E015 terminado: 86421f5a8ddc534797320a50388a6004fb3aafac.
- S16 dejó una única línea exacta Estado actual: OK, ninguna línea exacta Estado actual: ERROR y conservó el registro histórico de S15.
- Kit contrastó los resultados con los documentos de prueba y los tableros en GitHub.
- El tablero final de ia-ag1 no contiene encargos en curso, pendientes ni bloqueados.
- El agente informa que no ejecutó el benchmark ni APIs de generación de clases. El commit final no modifica otros archivos de prueba.

### Evidencia visual

Capturas recibidas en el chat de Kit con la versión .20:

| ID | Resultado |
|---|---|
| eyes-ef6b007f94844973bb34d4489d4c2694 | Captura inicial: ia-ag1 disponible. |
| eyes-1af3d8e77c2741ee982c347e8b3c1f9c | Revisión específica de K-E014: disponible. |
| eyes-17106033c4554fec9f4d267f67a9c0fd | S15 ERROR CONTROLADO y causa visibles. |
| eyes-5861655d875c444092573d7d38e90a6a | Revisión específica de K-E015: disponible, contexto conservado. |
| eyes-05b573afb71f4d0ea5a33e01dedbba8b | S16 OK, resultado final y agente disponible. |

Cinco capturas recibidas satisfactoriamente con .20 en esta ejecución. Los ID sirven para identificar las evidencias locales y del chat; no se publican imágenes que puedan contener información personal.

Los avisos de ambos encargos se autorizaron tras sus respectivas revisiones visuales. Los inicios y resultados se confirmaron mediante sus propios eventos. No se duplicaron los avisos durante este tramo.

### Actualizaciones e incidencias

- La .19 quedó instalada y permitió reanudar revisiones canceladas entre chats del mismo proyecto. No se acredita con ello la recuperación real de todos los tipos de entrega.
- Michi Eyes sufrió cancelaciones del selector y un fallo de entrega IMAGE_DELIVERY_UNCONFIRMED, etapa attachment_not_seen, en .19. No se repitió el envío incierto.
- Por indicación de JP se adelantó .20: aviso inicial de 3 segundos, revisión visual de 15 segundos, límite de 300 segundos para Start del portal, pausa y cancelación, búsqueda de adjuntos ampliada y diagnóstico diferenciado.
- PR #20: head 7a8906921c70e19aa7d63b5d3ce5590a3f4078b9; base 683062f309f7ca4d0300c19985f215bbe06e1446.
- Merge de PR #20: 46294a92f97c76871ecd97d374baab8d65d91640.
- SHA256 instalador: cffb00eeb22eba0a081f03aaa382f5ee94f54a78523c258ce6ad16f8bbe39df8.
- Build publicó la rama pero falló en la etapa PR. JP ejecutó excepcionalmente un comando local que llamó a la función existente michi_pr_create. La PR quedó creada y registrada sin reconstruir ni volver a publicar la rama.
- La causa exacta del fallo de PR no se confirmó. Hubo además una interrupción DNS y recuperación; JP explicó que esos avisos aparecen habitualmente al cambiar de red al regresar a casa.
- Michi Update confirmó instalación, servicio activo y hash. Michi Reload confirmó Firefox 0.3.36.20. Prueba de ida y vuelta recibida: test-11c8f96a58754209b0293780ae030cec.
- La selección inicial de ventana de KDE sigue requiriendo participación humana. Los temporizadores de Michi Eyes están implementados, pero sus duraciones exactas y todos los comportamientos de pausa no fueron medidos independientemente.
- S15 y S16 se completaron sin trasladar manualmente instrucciones o resultados entre Kit y Antigravity después de establecer la autorización de captura.
- Cierre confirmado: session-end-193cf6ceec094cdca15f1655c25a1842. Permiso autónomo revocado y revisiones pendientes canceladas. No se cerraron agentes ni se alteraron encargos.

### Diseño acordado para .21: Michi Exec

Estado: Pendiente de revisión de Cat. No implementado.

JP quiere ampliar Kit Local para resolver operaciones imprevistas sin necesitar un comando nativo nuevo para cada caso. El objetivo es una capacidad transversal de ejecución controlada con doble verificación, no una terminal remota sin restricciones.

1. Kit propone la instrucción, objetivo, alcance y resultado esperado.
2. Kit Local analiza la instrucción y contrasta el estado real del equipo con su registro de operaciones, agentes, encargos, ramas, directorios y recursos ocupados.
3. Las consultas cuya naturaleza de solo lectura esté garantizada por aislamiento pueden ejecutarse automáticamente.
4. Las operaciones de ejecución o modificación requieren un informe previo de impacto: archivos y procesos afectados, cambios previstos, conflictos, antecedentes, dependencias, red necesaria y posibilidad de recuperación.
5. Kit revisa ese informe y aprueba, corrige o cancela la instrucción exacta. Una modificación de la instrucción invalida la aprobación anterior.
6. Kit Local comprueba nuevamente las condiciones, reserva los recursos y ejecuta dentro de los límites autorizados.
7. Se verifican los efectos reales y se devuelve un resultado filtrado, correlacionado con el ID y el hash de la instrucción.

Niveles acordados:

- 0: lectura y diagnóstico automático bajo aislamiento efectivo.
- 1: ejecución controlada con doble verificación.
- 2: modificación, creación, movimiento, eliminación y reparación, con doble verificación, respaldo y confirmación según impacto. Los efectos irreversibles o fuera del proyecto requieren autorización expresa de JP.
- 3: acceso directo a credenciales y elevación a root bloqueados. El uso de autenticación existente de GitHub CLI no implica permiso para extraer o enviar sus credenciales.

Requisitos de seguridad para el diseño:

- Registro persistente de operaciones, aprobaciones y resultados, incluso entre chats del proyecto y reinicios.
- No repetir automáticamente operaciones inciertas.
- Comprobar procesos reales además de los registros de Kit Local; desconocer un proceso o su impacto no equivale a ausencia de conflicto.
- Aislamiento de lectura y escritura, límites de red, tiempo, recursos y salida.
- No confiar únicamente en el análisis textual de un comando para garantizar sus efectos.
- Protección frente a instrucciones incrustadas en archivos, capturas y respuestas de herramientas.
- No enviar secretos ni datos personales en los informes.
- Capacidad de revocación y parada; los cambios de permisos o del propio mecanismo de seguridad requieren aprobación expresa.
- Mantener la política existente de encargos, roles, publicación y PR; Michi Exec no constituye una vía para eludirla.

Primer caso funcional previsto: recuperación independiente de Michi PR tras comprobar la identidad de una rama publicada, su commit, base, versión, integridad y estado remoto, sin repetir Build.

Otros casos de aceptación propuestos: lectura aislada, simulación de modificación, conflicto con agente activo, operación duplicada, cambio de estado entre análisis y aprobación, interrupción con resultado incierto, rechazo de acceso a credenciales y root.

Queda pendiente concretar el mecanismo de aislamiento y el protocolo de aprobación antes de habilitar ejecución flexible. La segunda revisión de Kit complementa las comprobaciones locales, no las sustituye.

### Pendientes de cierre y revisión

- Actualizar bitácora, notas de Kit y canal Cat-Kit.
- Solicitar revisión independiente de los resultados y cambios de Kit Local.
- C-E003 permanece En curso hasta revisión y aceptación definitiva de Cat.
- Diseñar e implementar Michi Exec .21 con pruebas específicas.
- Evaluar selección de ventana de KDE sin eludir el consentimiento del portal.
- No iniciar la fase 1 ni sustituir el benchmark oficial por esta simulación.
