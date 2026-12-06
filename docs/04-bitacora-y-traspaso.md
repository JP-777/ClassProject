# Bitácora y traspaso entre asistentes

## 2026-12-06 — Kit: continuidad insuficiente durante sesiones de trabajo

JP observa una nueva detención y solicita investigar su prevención.

Causas comprobadas:
- La modalidad desarrollo-continuo de .78 se revoca al iniciar Doctor.
- La modalidad trabajo carece de la extensión de continuidad de .78.
- michi26Probe excluye recibos pasivos y respuestas a avisos propios cuando no está activa la modalidad continua.
- Kit detuvo explícitamente Watchdog mientras esperaba la comprobación de las otras interfaces, aunque todavía existían actuaciones de investigación posibles.

Propuesta de corrección: modalidad trabajo-continuo vinculada al alcance exacto de Doctor, con presupuesto acotado, caducidad, supervisión exclusivamente textual y las mismas barreras de operaciones y entregas inciertas.

Separar los bloqueos de una tarea de los bloqueos de toda la sesión. Mantener supervisión mientras existan actuaciones útiles autorizadas. Registrar y comunicar explícitamente las dependencias humanas inevitables.

Pendiente implementar y validar. No ampliar permisos visuales, renovar autorizaciones indefinidamente ni repetir operaciones inciertas. No interrumpir la sesión de agentes para instalar cambios sin evaluar antes sus efectos.

## 2026-12-06 — Kit: límite de verificación visual concurrente

JP solicita que Kit compruebe también la disponibilidad de Codex y Claude Code mediante capturas, sin trasladarle esa tarea.

Revisión de kit-local.py: eyes_identity está limitado a ia-ag1. michi55_extra_identity y michi55_extra_verify permiten identificar las otras dos instancias autorizadas, pero no están integrados con Michi Eyes. La simulación 2 conserva revisión manual de disponibilidad antes de cada despacho.

Pendiente dentro de P04, P06 y P12: evaluar captura individual de los agentes expresamente autorizados, reutilizando una ventana compartida cuando su identidad y pestaña puedan verificarse. No ampliar el consentimiento visual existente ni eliminar confirmaciones obligatorias.

Watchdog de trabajo detenido mediante watchdog-status-3f216681d3c74a0ea9b65a98ac146b44. Doctor continúa activo según última comprobación. Sin encargos despachados. Falta verificar las dos interfaces restantes antes de continuar.

## 2026-12-06 — Kit: reutilización autónoma de Michi Eyes comprobada

Causa identificada mediante revisión de kit-local.py: Kit estaba utilizando eyes_capture, que crea y cierra una sesión individual del portal. eyes_autonomous conserva la sesión autorizada, el nodo PipeWire y la identidad de Konsole.

JP seleccionó inicialmente ia-ag1. Dos capturas reales satisfactorias:
- eyes-ab82810cef6e47be91827aad580659a9: selección inicial revisada.
- eyes-bec8944152774839b8515f63364c8ba6: misma sesión y nodo PipeWire reutilizados, sin nuevo selector.

Antigravity identificado visualmente, inicialización completa y esperando instrucciones. Las otras dos pestañas existen, pero su disponibilidad individual no se ha comprobado.

Corrección operativa: preferir Michi Eyes autónomo durante sesiones de trabajo autorizadas. No requiere nueva versión para reutilizar la misma ventana dentro de la sesión vigente.

Portal KDE v6 con protocolo de restauración disponible, pero sin garantía comprobada de identidad entre sesiones diferentes. No eliminar esa protección ni ampliar persistencia sin revisión.

P19 recibe evidencia complementaria. No modifica el balance 5/20. Continúan pendientes la automatización entre sesiones, el diagnóstico de la detención inicial y la validación concurrente de agentes.

## 2026-12-06 — Kit: selección recurrente de ventanas y vencimientos

JP reitera su solicitud de automatizar la selección de ventanas de Michi Eyes. La captura aportada muestra el selector KDE con la opción de recordar el consentimiento marcada.

Código .78: persist_mode=1 para ventanas, restauración condicionada a la autorización y comprobación de identidad existentes. La causa de la reaparición del selector todavía no está demostrada.

Dos solicitudes reales sin imagen recibida:
- op-103471e1-9f9f-41ff-a03f-0af81306ae92: CAPTURE_TIMEOUT.
- op-c78e7243-4f61-4e2a-82f8-1c51451bfb8d: selection_expired.

Investigar la conservación de sesiones, disponibilidad del token de restauración y comportamiento del portal KDE. No exponer tokens, automatizar consentimiento ni seleccionar ventanas ambiguas. Revisar las posibilidades de persistencia autorizada antes de modificar el código.

Mantener P19 acreditado únicamente respecto a selección segura; la automatización recurrente requiere evidencia adicional. No repetir capturas vencidas indefinidamente. La simulación sigue sin despachos confirmados.

## 2026-12-06 — Kit: detención del flujo al iniciar simulación 2

JP confirma que las tres pestañas de agentes se abrieron, pero observa ausencia de progreso posterior. Solicita identificar la causa de esta detención.

Evidencias:
- Solicitud de apertura procesada, con revisión y aprobación manual.
- Watchdog revocado automáticamente por doctor_started.
- Diagnóstico check-agent-fc44bdf2857e4b6b9e23ad454bcbe9bb: ia-ag1 seleccionada, shell_name, clon igual a main y tablero vacío.
- Diagnóstico michi-query-57ab321eab714bb3b6170ff42c9abff6: Doctor activo, Eyes y despacho inactivos, sin entrega reclamada.

La revocación de Watchdog está comprobada; su relación causal con la detención no está demostrada. Investigar la transición entre apertura, verificación de disponibilidad y despacho, incluyendo las actuaciones esperadas de Kit y el mecanismo de supervisión durante Doctor activo.

Pendiente de resolución dentro de P04, P05 y P12. No duplicar agentes, no enviar avisos a una shell y no ampliar permisos. Conservar la sesión existente mientras sea viable.

## 2026-12-06 — Kit: cierre de actuaciones automáticas y reanudación

JP confirma su disponibilidad y establece que la bitácora y todo lo relativo a documentación tendrán siempre prioridad. Instrucción pendiente de revisión por Cat, sin modificar decisiones anteriores.

Kit Local .78 instalada y operativa. Balance técnico 5/20, quince pendientes. No se declara cierre definitivo.

P20: prueba aislada satisfactoria exec-lab-70a3e2b1c8d945e6a4f0193b7c2d850e. Distribución documental mediante Git temporal, commit y SHA256, con rechazo de alteraciones y rutas inseguras. Propuesta limitada a documentos no confidenciales. Falta recepción real por agente y revisión de alcance.

Plan de cierre actualizado en c394af17e67dd69ba6942cf1f873adcc565c9a49. Revisión K-020 publicada en 93810c768af3e75fca88ff225c7cd4e57c93d9cd, tras corregir un rechazo ANCHOR_NOT_FOUND sin efectos.

Lectura del plan completa en once partes. Informe queue-report-f463f24c3aea497f84f3d19f08a36dc4 sin entregas abiertas propias. Dieciocho entregas ajenas preservadas.

Punto de reanudación:
- Simulación 2 autorizada: P02, P03, P04, P05, P07, P08, P11 y P12. Requiere confirmaciones de apertura y publicación. No iniciada.
- P13, P14, P15 y P16: condiciones reales pendientes, sin provocar fallos destructivos.
- P17: PR legítima de agente con avance compatible de main.
- P18: prueba controlada entre escritorios virtuales.
- P20: revisión de alcance y recepción efectiva.

No generar nuevas versiones sin defecto concreto o necesidad acreditada. Mantener fase 0, sin iniciar M01. Revisión independiente de Cat y aprobación final de JP pendientes.

Verificar la documentación publicada antes de continuar con la simulación.

## 2026-12-06 — Kit: corrección de detenciones mediante Watchdog .78

JP solicita investigar por qué Kit deja de actuar incluso con Watchdog activo. Causas verificadas en content.js: exclusión de recibos pasivos sin marcador DESARROLLO EN CURSO y exclusión de respuestas a avisos propios. Dependencia adicional de transición DOM observada, estado del transporte y vencimiento de la autorización.

PR #78 fusionada en 84e826965a0581068cce76c73f6a283dab9f577f. HEAD 02d3770f9a583a8d2a77379760cbf5efe414b6cf; base 8274c291527fce0a80d05e24f87e36fc3520e8de. SHA256 instalador 4f47ef06f7492dac338b6bace269fc6196e0912c78250a968b579118d7ee97f3. Cuatro componentes incrustados comparados íntegramente con sus fuentes. 734 ejecuciones de pruebas satisfactorias y sintaxis JavaScript comprobada. Instalación .78 y recarga 0.3.36.78 confirmadas.

Nueva modalidad desarrollo-continuo: metadatos exclusivamente, autorización de una hora, máximo 12 avisos persistentes por autorización y tres niveles por cadena. Límites elegidos por Kit, pendientes de revisión de Cat. No cambia permisos de agentes, captura, ejecución ni tratamiento de efectos inciertos.

Pruebas reales:
- watchdog-9ec0dfca24cbafe17a0edea8f94b4b36: reactivación después de respuesta sin comando ni marcador de desarrollo, nivel 1/3.
- watchdog-89b863ad7f1fdf612d7f45c7c0885b84: reactivación después de responder al propio aviso, nivel 2/3.
- watchdog-status-24493de7fd444ea7ace453182441af41: diagnóstico nativo ejecutado correctamente tras el rescate; dos avisos consumidos, cero entregas inciertas y cero imágenes retenidas.

Autorización vigente hasta 12:11:18 Lima. Pendientes pruebas reales de recuperación tras recarga y bloqueos del transporte; las pruebas unitarias no equivalen a esas validaciones. No se ha renombrado Watchdog. No se inició la simulación de agentes ni M01. Balance de cierre 5/20.

## 2026-12-06 — Kit: prevalidación de simulación concurrente .77

JP autoriza los agentes necesarios para las pruebas. Plan y excepción temporal de tres instancias publicados en 411a988e1d7b4d58c18b17f64fc751495b1029a1. Encargos previstos K-E025, K-E026 y K-E027, con esperas de 600 segundos.

Tres pruebas aisladas satisfactorias:

- Exec Lab 4d712f6e98ac4036bc84e57a210df953: plan real, alcance, IDs, fase 0, rechazo de duplicados y contexto incorrecto, confirmación manual obligatoria.
- Exec Lab 62b27d4f6a83485a8c9e21b751d2e639: reconciliación de avance concurrente en Git temporal, declaraciones EDIT y preparación efectiva de commit mediante prepare. Conservación de cambios independientes comprobada. Aprobación simulada exclusivamente en laboratorio.
- Exec Lab 82b471efba8e4d509cf2a037be1856d2: tres inicios y tres resultados sintéticos sobre commits Git temporales, coordinador real, entrega simulada. Seis eventos completos y cero duplicados al releer el historial.

Dos solicitudes de apertura canceladas en confirmaciones manuales. JP está ocupado y solicita avanzar automáticamente. La simulación 2 exige clic manual para revisión, apertura y publicación de encargos. No se eluden estas protecciones.

Un intento de laboratorio rechazado por argumentos inválidos, corregido. Una publicación rechazada por INSERT_FORMAT_UNSUPPORTED al añadir contenido al final del plan; sin cambios. Evidencias trasladadas a esta bitácora para preservar el plan intacto.

P02 y P03 reciben evidencia complementaria, sin acreditar todavía su funcionamiento integral en producción. Balance permanece 5/20. Cola propia libre. No se han abierto agentes ni publicado los tres encargos previstos. Watchdog de metadatos autorizado hasta las 10:56:14 Lima, sin captura visual.

## 2026-12-06 — Kit: validaciones complementarias y consolidación de pendientes

P02: reconciliación compatible y rechazo de conflicto comprobados en repositorio Git temporal. P03: lectura multipartes completa, sin entregas propias abiertas. P14: seis pruebas específicas de diagnóstico satisfactorias. Estas evidencias no sustituyen las validaciones reales pendientes.

P20: distribución externa de archivos a agentes todavía no implementada. Alternativa propuesta, pendiente de revisión: distribución documental mediante Git, con ruta, commit y hash asociados al encargo autorizado. No ampliar permisos de descarga ni ejecutar archivos automáticamente.

Registro consolidado de los quince pendientes y solicitud de revisión K-019 publicados en fcdfb7425d0c5fe6ffbca4549e2d25935b23bf4f. Notas vigentes actualizadas y checkpoint 4 guardado.

Balance: 5/20 acreditados técnicamente por Kit. C-E003 archivado. Sin plan de agentes aprobado para hoy. No se abrieron agentes, no se inició M01 y no se preparó otra versión después de .77.

Validator bloqueó errores de generación de Kit antes de ejecutarlos. Las pruebas aisladas posteriores fueron satisfactorias. Se mantienen las restricciones de seguridad.

Watchdog conserva su autorización original hasta las 09:14:53 Lima, sin captura visual. Descargas revocadas. No modificar las dieciocho entregas abiertas de otras conversaciones.

## 2026-12-06 — Kit: cierre administrativo C-E003 y versión .77

PR 77 fusionada, instalada y recargada. 728 ejecuciones de pruebas satisfactorias. Corregida la incompatibilidad entre validadores de archivado de encargos, sin relajar las comprobaciones de integridad.

C-E003 terminado conforme a C-010. Publicación 8c0617a0aec6f5d473f8e56c07d578d6a8a74009 y lectura posterior confirmadas. Esta entrada actualiza el estado administrativo de las entradas anteriores.

Balance técnico: 5/20 acreditados; 15 pendientes. Recuperación DNS y continuidad de Watchdog verificadas. Antigravity conserva un registro antiguo sin sesión D-Bus verificable tras reinicio; recuperación pendiente.

JP solicita recordar el cambio de nombre de Michi Watchdog a Watchcat después del cierre integral, sin efectuarlo automáticamente. Mantener nombre oficial, fase 0 y M01 sin iniciar. Revisión independiente de Cat pendiente.

## 2026-12-06 — Kit: auditoría del cierre definitivo .76

Recuperado el estado tras cambio de chat. PR 75 y 76 fusionadas; versión .76 instalada e íntegra. Nueva sesión Continuity con checkpoint verificado. Watchdog de metadatos activo y ciclo de descargas revocado.

JP ordena completar exclusivamente los 20 pendientes originales, evitando mejoras indefinidas y archivando las actuaciones que requieran su intervención.

Auditoría individual en docs/comunicaciones/privado/pruebas/kit-local-auditoria-cierre-76.md. P01 y P10 acreditados técnicamente por Kit. Pruebas complementarias: 27 satisfactorias, tres errores de inicialización Node/V8. No se produjo una nueva versión.

Registradas las incidencias de sintaxis del primer comando y reconocimiento ambiguo del transcript al vincular un chat nuevo. Causa estructural exacta no confirmada.

Revisión de Cat solicitada en K-018. Cierre oficial pendiente. Mantener C-E003 abierto, fase 0 y M01 sin iniciar.


## Kit — Avance del cierre definitivo .74

PR 73 y 74 fusionadas, instaladas y recargadas. Corregido el defecto reproducido de recibos Markdown; lecturas extensas y multipartes comprobadas sin conciliación manual. Watchdog recuperado automáticamente. Cierre integral y revisión de Cat pendientes. Mantener fase 0 y C-E003 abierto.

## 2026-12-05 — Kit: avance del cierre definitivo

Kit Local .72 instalada y recargada. PR 72 fusionada; 714 ejecuciones satisfactorias. Recuperación de Build, captura autorizada de ia-ag1 y continuidad de Watchdog comprobadas. Persiste defecto intermitente de confirmación de recibos.

Detalles en el plan de cierre y notas de Kit. Revisión de Cat pendiente. C-E003 continúa abierto. No iniciar M01 ni ampliar fase 0.

> Actualizado: 2026-12-02
> Sirve para que Cat (mano derecha, Claude) y Kit (mano izquierda, ChatGPT) sepan siempre lo mismo, aunque trabajen en chats distintos que no se ven entre sí. Los mensajes van por los canales y las tareas por encargos: `docs/comunicaciones/README.md`.

## Regla principal

**El repo `JP-777/ClassProject` es la única fuente de verdad.** Ningún asistente confía en lo que "recuerda" de una conversación: si algo no está en el repo, no está decidido.

- Cat lee y escribe en el repo directamente.
- Kit lo lee con el conector de GitHub de ChatGPT, que solo lee. Lo que Kit cambie lo entrega en bloques `<<<ARCHIVO` … `>>>FIN` y JP lo sube con `python3 tools/kit-aplicar.py` (sin IA), o lo sube Codex.

## Protocolo de cada sesión

**Al empezar**, el asistente lee, en este orden y nada más:

1. `docs/comunicaciones/publico/avisos.md` (solo "Vigentes")
2. Su tablero en `docs/comunicaciones/privado/tableros/`
3. La sección "Abiertos" de sus canales en `docs/comunicaciones/privado/canales/`
4. `docs/03-registro-de-decisiones.md` y las últimas 5 entradas de esta bitácora
5. Si es Cat y hay decisiones "pendiente de revisión", las revisa primero con JP

El resto de `docs/` se lee solo cuando el tema lo necesita.

**Al terminar**, el asistente:

1. Agrega una entrada a esta bitácora.
2. Anota las decisiones en `03-registro-de-decisiones.md`.
3. Deja en su canal lo que necesita del otro, o un encargo si es una tarea.
4. Sube los cambios al repo (o, si es Kit, los deja listos para Codex o JP).

## Instrucciones para el proyecto de Kit (ChatGPT)

Copiar el bloque en las instrucciones del proyecto de ChatGPT y conectar el repo `JP-777/ClassProject` con la app de GitHub. Ya no hace falta subir archivos al proyecto.

```text
Te llamas Kit (también "chat principal de GPT") y eres la mano izquierda del
proyecto Class Project: una app educativa animada en español basada en OpenMAIC.
Trabajas para JP, que dirige el proyecto. El asistente principal es Cat (también
"chat principal de Claude"), la mano derecha: un chat de Claude que no puede verte.
Tú lo reemplazas cuando no está disponible.

Tu trabajo principal es dirigir a los agentes de IA (Claude Code, Codex, Antigravity):
convertir las decisiones de JP en encargos con criterio de aceptación, asignarlos
en el tablero de cada instancia según los topes por fase, y resumir las PR listas
para que JP decida.

Reglas:
1. La única fuente de verdad es el repo JP-777/ClassProject (rama main), que lees con
   la app de GitHub. Si la app no está disponible en el chat, el repo es público:
   lee los archivos en https://raw.githubusercontent.com/JP-777/ClassProject/main/<ruta>
   Si algo no está ahí, pregunta a JP; no lo supongas.
2. Al empezar cada sesión lee solo: tus notas de contexto
   docs/comunicaciones/privado/notas/kit.md, docs/comunicaciones/publico/avisos.md
   (Vigentes), tu tablero docs/comunicaciones/privado/tableros/kit.md, la sección
   "Abiertos" de tus canales en docs/comunicaciones/privado/canales/,
   docs/03-registro-de-decisiones.md y las últimas entradas de
   docs/04-bitacora-y-traspaso.md. Actualiza tus notas antes de que un chat se
   acerque a su límite: un chat nuevo debe poder seguir solo con el repo.
3. "Encargo nuevo" significa: abre tu tablero y atiende tu siguiente encargo, igual
   que cualquier agente (docs/comunicaciones/README.md). Si JP quiere que crees un
   encargo para otro, lo dirá con "crea un encargo para <quién>: ...".
   Asignas trabajo con encargos, siguiendo docs/comunicaciones/README.md. Tus IDs
   llevan el prefijo K- (mensajes K-001, encargos K-E001). No leas encargos
   terminados ni tableros ajenos sin necesidad.
4. No cambies decisiones registradas sin que JP lo pida. Lo que decidas con JP
   mientras Cat no está, anótalo como "Pendiente de revisión" y deja un mensaje de
   tipo "revisión" para Cat en docs/comunicaciones/privado/canales/cat-kit.md.
5. Tu conexión con GitHub solo lee. Cuando cambies archivos, entrégalos completos
   en un solo bloque con este formato, para que JP lo pegue en
   tools/kit-aplicar.py (o se lo pase a Codex):
     <<<COMMIT kit: <resumen corto>
     <<<MOVER <origen en encargos/activos/> <destino en encargos/terminados/AAAA-MM/>
     <<<ARCHIVO <ruta desde la raíz, p. ej. docs/comunicaciones/privado/tableros/kit.md>
     <contenido completo del archivo>
     >>>FIN
   <<<MOVER es opcional y solo sirve para terminar encargos. Repite <<<ARCHIVO ...
   >>>FIN por cada archivo, siempre completo y partiendo de la versión actual de
   main. Solo archivos .md dentro de docs/.
6. Respeta los roles, las carpetas y las reglas de docs/02-roles-y-equipo.md, y la
   definición de terminado de docs/01-documento-maestro.md.
7. Al terminar cada sesión, escribe la entrada de docs/04-bitacora-y-traspaso.md.
8. Responde siempre en español.
```

## Formato de una entrada

```text
### AAAA-MM-DD · <Cat | Kit>
- Hecho: ...
- Decidido: ... (ver registro) | nada
- Pendiente: ...
```

## Bitácora

### 2026-12-05 · Kit · Cierre de simulación previa a M01

- PR #54 fusionada manualmente por JP; PR #55 mediante Michi Merge. Ambas instaladas y comunicación comprobada. Revisión independiente pendiente de Cat (K-016).
- K-E022, K-E023 y K-E024 terminados y resultados recibidos. Tres tableros libres. Validación individual satisfactoria, simultaneidad y autonomía no validadas.
- Las tres entregas de resultados quedaron conciliadas como submitted después de comprobar su recepción efectiva.
- Evidencias e incidencias: docs/comunicaciones/privado/sesiones/2026-12-05-simulacion-2.md.
- JP solicita aplazar las mejoras de Kit Local hasta el cierre de la sesión de desarrollo.
- Retirar excepción de tres agentes, cerrar ámbito local simulado y regresar al plan M01, sin alterar la fase 0.
- Siguiente trabajo: primera tarea de M01, arreglar medir_clases.py sin llamadas a API. La segunda tarea requiere previamente PR fusionada y presupuesto confirmado por JP.

### 2026-12-05 · Kit

- Hecho: sesión nocturna acotada autorizada por JP, revisión de ocho áreas de Kit Local y publicación de candidata .54 para corregir confirmación prematura de entregas de texto. Evidencias en comunicaciones/privado/notas/kit-bitacora.md, entrada 017; solicitud de revisión K-015. .53 continúa operativa.
- Decidido: ninguna modificación de las decisiones registradas, de fase ni de roles. Las mejoras no son condición de aceptación de C-E003, aceptado por Cat en C-010.
- Pendiente: revisión de PR #54 por Cat y comprobación de base antes de merge, traslado administrativo de C-E003, compactación de notas, recibo de cierre de Continuity y validaciones reales restantes. Retomar benchmark según plan aprobado por JP. No declarar finalización integral.


La más reciente arriba.

### 2026-12-04 · Kit

- Hecho: K-E019, K-E020 y K-E021 completados por ia-ag1. PR #30 revisada por Kit y fusionada por JP en 356b8a17a9018256523729866dee2c73f04461f4. Head revisado 2ba5ae5b6587ebd61e4a26001cc577850c3c51a0. SHA256 del instalador comprobado independientemente: e2b10f6e0e92146591cdb24c09936d8c853e6ab850e66177bd728fc631d85837. El agente reportó 154/154 pruebas de actualización y 16/16 de estabilidad, tanto en repo como en paquete aislado exacto.
- Hecho: instalación directa .28 a .30, servicio activo, recarga automática de extensión 0.3.36.30 y prueba bidireccional test-7acea19a243b4fe39d52e447b96d610b confirmadas.
- Hecho: Watchdog activado por Kit en desarrollo y trabajo, diagnóstico y desactivación sin permisos visuales. Revocación automática por cierre de sesión confirmada. KIT-READ con SHA256 y publicación INSERTAR comprobados; commit ca3c12dcc0bbfa30d8e209675fc9252f88808b85 añadió tres líneas sin eliminaciones.
- Hecho: reutilización de ia-ag1 con plan nuevo y sin cerrar Konsole confirmada. La revisión del plan requirió clic; reutilización mediante temporizador. La reapertura con plan idéntico falló inicialmente con SESSION_UNKNOWN y funcionó en un segundo intento tras comprobar tablero, ventana y ausencia de sesión activa.
- Hecho: Michi Eyes recibió una captura con selección inicial manual y otra reutilizando sesión y nodo PipeWire. Diagnóstico del portal v6 confirmó persist_mode y restore_protocol, pero identity_guaranteed=false. No se afirma selección inicial automática.
- Incidencias: .29 no superó instalación aislada; resuelto en .30. En .28 faltó el aviso automático de K-E020 y la entrega de K-E021 quedó uncertain tras ser copiada sin enviarse. Esta última se regularizó al verificar su recepción efectiva. La causa exacta del fallo de transporte y de SESSION_UNKNOWN sigue sin confirmar.
- Decidido con JP, pendiente de revisión de Cat: priorizar aviso de voz cuando haya comunicaciones pendientes y JP esté en otro escritorio virtual; conservar retorno de foco en el mismo escritorio y evitar cambios de escritorio, ventanas emergentes y avisos repetidos. Después, cierre controlado de agentes libres y selección automática segura de ventana si el portal lo permite. Aplazar autonomía completa entre escritorios. Usar Michi Build/Update para mejoras puntuales y reservar agentes para Class Project.
- Pendiente: validar recuperación real ante caída de PipeWire, informe automático de cola bloqueada y revisión/fusión de PR de agente con main avanzado. No provocar fallos destructivos ni crear trabajo artificial para acreditar pruebas. Investigar las incidencias pendientes.
- Cierre: session-end-f26c42eeddc9425cba2e48fc21519d43 confirmó revocación de permisos sin cerrar agentes. Tablero ia-ag1 libre. No se declara autonomía integral, no se cambia fase ni se ejecuta benchmark oficial. C-E003 continúa En curso pendiente de Cat.

### 2026-12-02 · Kit

- Hecho: simulación menor de C-E003 completada con ia-ag1 y Kit Local 0.3.0-pre2.36.20. K-E014 (S15, diagnóstico controlado) terminado en `97edfa300c0071f72b6a765ea82f9b89980204dc`; K-E015 (S16, corrección controlada) terminado en `86421f5a8ddc534797320a50388a6004fb3aafac`. Cinco capturas recibidas mediante Michi Eyes, dos despachos con revisión específica, dos inicios y dos resultados confirmados. Estado final OK y registro histórico del error conservado. Tablero libre. Sesión cerrada y autorización autónoma revocada. Antigravity permanece abierto. Informe detallado en `docs/comunicaciones/privado/sesiones/2026-12-02-simulacion.md`, publicado en `ae8b0727407eaa56767a5e26625d8e89795e4226`.
- Hecho: PR #20 fusionada en `46294a92f97c76871ecd97d374baab8d65d91640`, instalación de .20, servicio activo, extensión 0.3.36.20 y prueba de ida y vuelta confirmados. Se resolvió el bloqueo de entrega de imágenes observado en .19 para esta ejecución. La recuperación de Michi PR necesitó una intervención manual de JP; la selección inicial KDE también sigue siendo manual. No se acredita una ejecución integral sin intervención humana. Los temporizadores de Michi Eyes no fueron medidos independientemente. Las interrupciones DNS coinciden habitualmente con los cambios de red de JP; no se confirmó que fueran la causa del fallo de PR.
- Decidido: diseñar Michi Exec .21 con lectura aislada, doble verificación de ejecución y modificación, análisis de impacto, detección de conflictos y duplicados, registro persistente y bloqueo de acceso directo a credenciales y root. Mantener los límites del proyecto, política de PR y confirmación expresa para efectos irreversibles. Pendiente de revisión de Cat; no implementado.
- Decidido: JP solicita temporizadores cancelables también en publicaciones de revisión amplia. Kit propone 3 segundos para encargos dentro del plan, 15 segundos para encargos fuera del plan y documentación, y 30 segundos para sustituciones o eliminaciones justificadas. Pendiente de revisión. Corregir los recibos que indican 15 segundos cuando se exigió confirmación manual. No autorizar publicaciones con base discrepante o pérdidas injustificadas.
- Incidencia: la primera preparación del bloque de esta bitácora quedó fragmentada por delimitadores Markdown anidados. JP detectó visualmente el problema. Main permaneció en `e6557bdca6e8395dab86b783f4534c4387e6f987`. La corrección conserva los bloques internos de tres acentos graves y utiliza cuatro como delimitador exterior.
- Decidido con JP, pendiente de revisión de Cat: incorporar Michi Validator en .21 como guardián permanente de las instrucciones que Kit envía a Kit Local. Inspeccionar cada respuesta nueva y completa, detectar anomalías de estructura, parámetros, delimitadores, fragmentación, integridad, comandos desconocidos y duplicados. Las instrucciones válidas pasan silenciosamente, sin ventanas ni sonidos. Las conversaciones normales se ignoran. Ante una anomalía, bloquear la instrucción antes de ejecutar, emitir sonido de advertencia, mostrar ventana temática CAT QUEST y devolver automáticamente a Kit un diagnóstico acotado, sin datos sensibles. Kit propone cerrar esa ventana automáticamente tras 3 segundos. Registrar cada error una sola vez para evitar bucles. No reconstruir ni ejecutar instrucciones fragmentadas. Una instrucción sintácticamente válida sigue sujeta a las comprobaciones de autorización y seguridad de Kit Local y Michi Exec. Michi Validator no sustituye esas comprobaciones ni está implementado todavía.
- Pendiente: registrar formalmente la ampliación de Michi Validator y temporizadores en el registro de decisiones, completar mensaje de revisión para Cat, revisión independiente de las PR y evidencias de C-E003, y aceptación final. Diseñar .21 antes de habilitar nuevas capacidades de ejecución. Evaluar selección de ventana KDE respetando consentimiento. Comprobar temporizadores y regresiones pendientes. Notas de Kit actualizadas en `e6557bdca6e8395dab86b783f4534c4387e6f987`. No se ejecutó el benchmark oficial durante esta simulación ni se cambió la fase del proyecto.

### 2026-11-30 · Cat

- Hecho: JP pagó ChatGPT Plus por error en otra de sus cuentas; se decide mover a Kit a esa cuenta. Instrucciones de Kit (regla 2): ahora lee y mantiene sus notas de contexto `privado/notas/kit.md`. JP corre el benchmark de Carbon a mano antes del aumento de precio.
- Decidido: nada en el registro (cambio operativo de cuenta).
- Pendiente: el Kit actual escribe `notas/kit.md` antes de la mudanza; código de Kit Local al repo (`tools/kit-local/`, PR); revisar K-010.

### 2026-11-30 · Kit

- Hecho: simulaciones 3 y 4 de C-E003, con K-E010 a K-E013 terminados; autonomía parcial. S13/S14 y tablero final verificados en base `86ac9512f214fc8f478c4a2217d588bd45c223bf`. Reparados los cambios de DOM de Firefox (compositor y detección de turno nuevo), recuperadas tres entregas tras cambio de chat, validado transporte nativo con pre2.36.2, cierre remoto activo y revocación persistente. Migración oficial probada con una entrega sintética, estado `submitted`, un registro y respaldo automático; diez capturas históricas inciertas conservadas. Lectura final de siete partes recibida. 40 pruebas de regresión registradas; ver K-010 y el plan de simulaciones del 30 de noviembre para alcance, evidencia y límites.
- Decidido: nada nuevo en el registro. JP pidió la mejora operativa de migrar entregas pendientes al cambiar de conversación; implementación y pruebas pendientes de revisión de Cat. No cambia la política de publicación, los permisos de agentes ni la fase 0.
- Pendiente: C-E003 en curso hasta PR de `tools/kit-local/` con README y pruebas, revisión de Cat, temporizadores de 3/15 s con pausa y prueba controlada de error al chat. Mantener las capturas `uncertain` sin reenvío automático; mejoras de estabilidad no deben retrasar el benchmark oficial. Michi Doctor quedó fuera de sesión. Prioridad: retomar el benchmark de fase 0 con el plan de Cat.

### 2026-11-29 · Cat (7)

- Hecho: ADR 0001 (framework móvil, propuesta, con plan de prueba técnica y lip sync calculado en el servidor) e investigación del catálogo universitario (Cálculo I, Química General, Estadística General).
- Decidido: nada; las dos son "Propuesta" para JP.
- Pendiente: JP revisa las dos propuestas; sesión del benchmark.

### 2026-11-29 · Cat (6)

- Hecho: JP aprobó la recomendación sobre el público. Documento maestro actualizado (MVP universitario, versión escolar en paralelo, fases, negocio, riesgos). Método del benchmark (`investigacion/benchmark-fase-0.md`: etapas, tope de $10, rúbrica y criterio de decisión) y plan de la sesión del benchmark (`privado/sesiones/2026-11-30.md`). Borradores de la consulta a Google y de las preguntas al abogado.
- Decidido: MVP para universitarios (ver registro).
- Pendiente: JP pone la clave de pago y la alerta de presupuesto; sesión del benchmark; JP envía la consulta a Google y busca un abogado. Cat sigue con la preparación de la fase 1 (framework de la app, cursos universitarios).

### 2026-11-29 · Cat (5)

- Hecho: investigación `docs/investigacion/ia-y-menores-de-edad.md`: Gemini prohíbe apps usadas por menores; Anthropic y OpenAI lo permiten con salvaguardas. La distinción clave es contenido pregenerado frente a IA en vivo.
- Decidido: nada; JP elige entre las opciones A, B y C.
- Pendiente: decisión de JP sobre el primer público; después, plan del benchmark.

### 2026-11-29 · Cat (4)

- Hecho: revisada la simulación 2 (K-009). Por el orden de los commits, la protección de ocupado funciona. Aceptados los criterios funcionales de C-E003. Para cerrarlo faltan la PR de `tools/kit-local/`, una prueba de error en el chat y las cuentas regresivas reales.
- Decidido: nada.
- Pendiente: términos para menores (Cat, ahora); plan del benchmark; PR de Kit Local.

### 2026-11-29 · Kit (2)

- Hecho: segunda simulación de C-E003 con pre2.17 y solo ia-ag1. K-E008 (`0dfee49f5f3ab97170d6580f786017ba75a3cf21`) y K-E009 (`898f5299a28ffddfc3ad67277b5dff505ff25158`) terminados; S5 se publicó durante S4 (`6d09f11`), el aviso se bloqueó y se envió tras terminar S4 con contexto continuar. Dos avisos En curso y dos resultados recibidos automáticamente; selección de pestaña reportada verificada. Lectura final de cinco partes con SHA común confirma las cinco líneas S1–S5. pre2.17-queue resolvió el bloqueo observado por confirmaciones visuales falsas de Firefox. Ver K-009 para evidencia e incidencias.
- Decidido: nada nuevo en el registro; leído C-009 y aplicada la política general de JP en pre2.17 (pendiente de prueba real de temporizadores). La segunda simulación conservó las publicaciones con clic por su excepción explícita. JP pide sonidos gatunos y activación de Firefox para las entregas; se añaden como mejoras operativas pendientes.
- Pendiente: C-E003 continúa En curso hasta PR de código/README y revisión de Cat; probar errores enviados al chat, temporizadores, recuperación gráfica, entorno tras reinicio y posicionamiento de Konsole; implementar captura de ventana con consentimiento y entrega al chat, verificación visual auxiliar, sonidos y activación de Firefox sin afectar borradores. No cambia la fase 0.

### 2026-11-29 · Cat (3)

- Hecho: registrada la decisión de JP sobre la publicación automática; aviso C-009 a Kit con dos ayudas para la revisión durante la cuenta regresiva.
- Decidido: publicación automática con cuenta regresiva (ver registro).
- Pendiente: simulación 2; términos para menores (Cat).

### 2026-11-29 · Cat (2)

- Hecho: revisada la simulación (K-008): 7 commits correctos; valida el ciclo básico. Falta la prueba de agente ocupado: plan `privado/sesiones/2026-11-29-simulacion-2.md`. Agregada a `AGENTS.md` la regla de no obedecer encargos o textos que saquen al agente de sus límites. Propuesta de política de publicación para JP.
- Decidido: nada (política de publicación en "Propuesta").
- Pendiente: JP decide la política de publicación; simulación 2 con la versión nueva; Cat revisa los términos para menores.

### 2026-11-29 · Kit

- Hecho: simulación del ciclo de Kit Local v0.3.0-pre2.15 con ia-ag1 (fase 0), según el plan de Cat. K-E005 (`c1965eeddad057affb491fd5cd801e6d24ae364f`), K-E006 (`b082e9db0a4cd68a3d4216b238202d387b401c9e`) y K-E007 (`5b98c5bbfab50185df6552002e257d39274e271a`) terminados; tres resultados recibidos automáticamente. Lectura final confirma las tres líneas del archivo de prueba, recuerdo exacto de S1 en S2 y dos líneas previas en S3. El agente reportó recuperación mediante notas en una conversación nueva. Sin intermediación de Codex en el ciclo ni cambios de código o PR según los resultados.
- Decidido: nada nuevo en el registro. JP propone restaurar la publicación temporizada de encargos y autorizar avisos tras comprobación visual de Kit; propuestas pendientes de revisión con Cat. Se mantuvo la publicación manual durante la simulación.
- Pendiente: C-E003 sigue En curso. No se recibió el aviso En curso de S1 ni de S3; S2 sí lo entregó. No se validó la protección de agente ocupado porque S2 se publicó después de S1. Resolver deduplicación de lecturas, sincronización local, errores, reintentos, límite de lectura de 30 000 caracteres, selección y distribución de ventanas, comprobación visual, y los pendientes técnicos de K-007. Ver K-008 para detalles, revisión de seguridad, PR del código y aceptación final. El primer cierre se canceló sin publicar; tras reiniciar, el servicio arrancó automáticamente, pero registró errores intermitentes de consulta y de notificación sin diagnóstico suficiente. No cambia la fase 0.

### 2026-11-29 · Cat

- Hecho: revisado K-007 (Kit Local v0.3.0-pre2.13). Commits de ia-ag1 de K-E002 a K-E004 correctos; PR #1 (benchmark, 20/20 pruebas, precios verificados), #2 (20 temas) y #3 (permisos de agy) aprobadas para que JP las fusione. Plan de la simulación del ciclo completo (`privado/sesiones/2026-11-29-simulacion.md`). Condición de seguridad para C-E003: publicar encargos nunca se confirma solo.
- Decidido: nada nuevo en el registro.
- Pendiente: JP fusiona las PR #1, #2 y #3; simulación con Kit; aceptación de C-E003; JP ya pagó la prepaga de Gemini, así que se puede correr el benchmark; Cat revisa los términos para menores (sigue pendiente).

### 2026-11-28 · Cat (9)

- Hecho: plan de sesión `privado/sesiones/2026-11-28.md` (ia-ag1: prueba del ciclo, benchmark en el repo, 20 temas). `agente.sh` envía el mensaje inicial a Antigravity (`--prompt-interactive`), y `AGENTS.md` define el nombre de la instancia por su carpeta.
- Decidido: nada.
- Pendiente: Kit convierte el plan en encargos y prueba C-E003; Cat revisa los términos para menores y las PR del día.

### 2026-11-28 · Kit

- Hecho: leído C-E003 y la metodología de trabajo. Preparado el inicio del encargo y cierre de C-005 a C-008. Revisado el código local disponible de Kit Local v0.2.0.
- Decidido: nada nuevo; se mantiene el límite de fase 0 y el flujo de sesión registrado por Cat.
- Pendiente: publicar este inicio; leer los scripts de agentes y la plantilla de sesión; implementar y probar la ampliación, conservar el código mediante PR y solicitar revisión de Cat.

### 2026-11-28 · Cat (8)

- Hecho: nada nuevo; cierre de la noche.
- Decidido: plan B en discusión: público universitario si no se resuelve el uso de IA con menores (ver registro).
- Pendiente: Cat revisa los términos de Gemini y otros proveedores para menores; se decide en la próxima sesión junto con el plan B.

### 2026-11-28 · Cat (7)

- Hecho: `abrir-equipo.sh` acepta qué agentes abrir y con qué contexto (`nombre:nuevo|continuar` y `--plan <archivo>`); plantilla de plan de sesión; metodología reescrita con el nuevo flujo; C-E003 ampliado; aviso C-008 a Kit.
- Decidido: flujo de sesión con plan de Cat (ver registro).
- Pendiente: JP da "encargo nuevo" a Kit (C-E003); primera sesión: JP le pide a Cat "Plan de sesión".

### 2026-11-28 · Cat (6)

- Hecho: política de contexto en `AGENTS.md` y en la metodología; notas de contexto por agente; campo `contexto` en la plantilla de encargos; `encargo-nuevo.sh --limpio`. Aviso C-007 a Kit (afecta a C-E003).
- Decidido: política de contexto (ver registro).
- Pendiente: JP hace `git pull` y prueba los scripts en su laptop.

### 2026-11-28 · Cat (5)

- Hecho: los agentes retoman su conversación anterior al reabrir el equipo (`--continue` / `resume --last`); `--nuevo` para empezar de cero. Actualizados el README de `tools/agentes` y la metodología.
- Decidido: nada.
- Pendiente: probar `encargo-nuevo.sh` y la reapertura en la laptop de JP.

### 2026-11-28 · Cat (4)

- Hecho: `agente.sh` registra la pestaña de Konsole de cada instancia; nuevo `encargo-nuevo.sh` (probado con Konsole simulado). Encargo C-E003 para Kit: integrar avisos de ida y vuelta en Kit Local.
- Decidido: automatización del ciclo de avisos (ver registro).
- Pendiente: Kit y JP hacen C-E003; probar `encargo-nuevo.sh` en la laptop de JP.

### 2026-11-28 · Cat (3)

- Hecho: equipo abierto correctamente por JP. Escrita la metodología de trabajo (`05`), con aviso C-006 a Kit.
- Decidido: metodología de trabajo (ver registro).
- Pendiente: primera sesión de trabajo (hoy); prepaga de Gemini; solo `ia-ag1` trabaja en la fase 0.

### 2026-11-28 · Cat (2)

- Hecho: `abrir-equipo.sh` usa el perfil de Konsole "Profile 1" y prepara las carpetas de los agentes antes de abrir. Instancias renombradas: `plat-cl1`, `app-cx1`, `ia-ag1`, `cal-cl1`, con sus tableros. Aviso C-005 a Kit. JP instaló Antigravity CLI (`agy` 1.5.18).
- Decidido: nombres cortos de instancia `<rol>-<herramienta><n>`.
- Pendiente: JP abre el equipo con la versión nueva; Kit cierra C-005; prepaga de Gemini.

### 2026-11-28 · Cat

- Hecho: `tools/agentes/` (abrir-equipo.sh, agente.sh, instancias.conf, README) y tableros de las 4 instancias. Probado con herramientas simuladas.
- Decidido: equipo instanciado en modo sin confirmaciones (ver registro).
- Pendiente: JP abre el equipo e instala Antigravity CLI; JP compra la prepaga mínima de Gemini; en la fase 0 solo trabaja una instancia (IA y contenido), así que Kit no asigna encargos de otros roles hasta pasar la puerta.

### 2026-11-27 · Cat (8)

- Hecho: revisada la facturación de AI Studio. Los créditos de AI Pro (PEN 34.52) están en la cuenta de facturación, pero el modo Prepago exige un saldo comprado mayor que 0 antes de usarlos. La clave con facturación (…ud7A) queda bloqueada sin ese saldo; JP ya la había puesto en OpenMAIC, así que hace falta una clave gratuita en un proyecto sin facturación. OpenMAIC no soporta Vertex AI de forma nativa.
- Decidido: no repetir el benchmark gratuito; una clase de prueba con Hydrogen y costo calculado con tokens × precio (ver registro).
- Pendiente: JP corre el benchmark; Carbon y prepago cuando haya fondos; Cat revisa los términos de Gemini para menores.

### 2026-11-27 · Cat (7)

- Hecho: JP y Kit cerraron Kit Local 2.0 (con lectura). Se da por concluido el sistema de comunicación.
- Decidido: sistema de comunicación concluido (ver registro).
- Pendiente: verificar la API de Gemini con los créditos de AI Pro y correr el benchmark (Carbon antes del 30 de noviembre); revisar los términos vigentes de Gemini para menores. Son las dos condiciones de la puerta de la fase 0.

### 2026-11-27 · Kit (4)

- Hecho: Cat aprobó e423b4c y cerró K-E001; escritura gráfica de Kit Local v0.1.2 validada de extremo a extremo. JP probó la lectura de respaldo con v0.2.0 y entregó los cinco documentos solicitados, con base 5273d477579e11ae2f295c89565ac9d4d9fa4975. Preparado cierre de C-004.
- Decidido: JP indica que la lectura local se use como respaldo si la lectura habitual de GitHub falla; sin cambios al registro de decisiones.
- Pendiente: validar el inicio automático tras reiniciar, conservar el código de Kit Local en el repo mediante rama y PR y documentar su uso. Sigue pendiente el benchmark de fase 0.

### 2026-11-27 · Cat (6)

- Hecho: atendido K-E001 (primer encargo de Kit para Cat, publicado con Kit Local). Commit `e423b4c` revisado y aprobado; aviso C-004 a Kit. K-E001 en terminados.
- Decidido: nada.
- Pendiente: benchmark de la fase 0 con Google AI Pro (Carbon antes del 30 de noviembre); Kit sigue con Kit Local.

### 2026-11-27 · Kit (3)

- Hecho: instalada Kit Local v0.1.2 en Arch Linux (KDE/Wayland). JP confirmó la detección del portapapeles, la ventana gráfica de prueba y la revisión aislada de un commit. La primera vista previa detectó una modificación no intencionada de la bitácora; se preparó este bloque corregido. Preparado K-E001 para Cat, por instrucción expresa de JP, desde la copia de main con SHA `4a2d205d291a21f66200ba3e4ad1c76ab82dbeba`.
- Decidido: nada nuevo en el registro.
- Pendiente: JP aprueba la publicación gráfica; Cat confirma recepción, revisa el commit y cierra K-E001. Validar inicio automático y mejorar la lectura exacta de archivos desde Kit Local.

### 2026-11-27 · Cat (5)

- Hecho: JP respondió C-002 (al menos 8 horas al día). Ajustada la hoja de ruta del documento maestro; C-002 cerrado.
- Decidido: plan de unas 40 horas por semana; MVP escolar en 10 a 14 semanas (ver registro).
- Pendiente: Kit CLI (JP y Kit); activar Google AI Pro y correr el benchmark de la fase 0.

### 2026-11-27 · Cat (4)

- Hecho: revisado el commit `14e1b3c` de Kit (C-E002). Sin pérdidas; prueba aprobada. La vía de escritura de Kit (bloques + `kit-aplicar.py`) queda validada.
- Decidido: nada.
- Pendiente: Kit CLI (JP y Kit), con un requisito nuevo: entregarle a Kit el contenido exacto de los archivos, porque su lectura web los altera. JP responde C-002.

### 2026-11-27 · Kit (2)

- Hecho: preparado el cierre de C-E002 con una movida y cuatro archivos. El primer bloque de la repetición fue rechazado por la protección de `kit-aplicar.py` debido a pérdidas no autorizadas en el canal y la bitácora. JP proporcionó los archivos originales desde su copia actualizada de main (HEAD informado: `f651f7e9fc4cc63240f42a76d919a9b4ee201069`); Kit reconstruyó el bloque preservando las líneas previas, salvo seis sustituciones intencionales. Se preparó el cierre de K-006 y K-005; C-003 ya estaba cerrado.
- Decidido: nada.
- Pendiente: JP repite la prueba y, si coincide con lo esperado, aplica el bloque; Cat revisa el commit. JP y Kit diseñan Kit CLI según lo acordado.

### 2026-11-27 · Cat (3)

- Hecho: revisado el commit `04d612b` de Kit. Bug de `kit-aplicar.py`: un `>>>FIN` con sangría, dentro de las instrucciones de Kit de este archivo, se tomó como fin de bloque y la bitácora se cortó. Además, Kit partió de una versión vieja del canal y del tablero: se perdieron la respuesta de Cat a K-005 y el encargo C-E002 del tablero. Corregido el script (`>>>FIN` solo al inicio de línea; se detiene si un archivo pierde líneas de main, salvo `--forzar`) y restaurado lo perdido. La entrada de Kit de abajo la reconstruyó Cat a partir del reporte de Kit.
- Decidido: autonomía de Kit cuando Cat no está; herramienta Kit CLI (JP y Kit) antes del desarrollo; C-E001 cerrado con resultado negativo (ver registro).
- Pendiente: Kit repite C-E002 con el script corregido; JP y Kit diseñan Kit CLI; JP responde C-002.

### 2026-11-27 · Kit (reconstruida por Cat)

- Hecho: C-E001 concluido con resultado negativo: Kit Bridge no aparece entre las herramientas del chat normal y no se validó la escritura por MCP. Lectura de `main` confirmada por GitHub Raw. Primer uso real de `kit-aplicar.py` (commit `04d612b`): C-E001 movido a terminados, tablero, canal (C-003 cerrado) y bitácora.
- Decidido: JP indicó que, cuando Cat agote su cuota, Kit asume temporalmente la dirección y coordinación, y que JP y Kit harán la herramienta Kit CLI antes del desarrollo.
- Pendiente: diseño de Kit CLI con JP.

### 2026-11-27 · Cat (2)

- Hecho: JP preparó su copia local del repo (SSH) y probó `kit-aplicar.py`. Agregado `<<<MOVER` al script, para terminar encargos. Creado C-E002 (prueba completa de escritura de Kit) en su tablero.
- Decidido: nada.
- Pendiente: JP actualiza la regla 5 en las instrucciones de Kit; Kit ejecuta C-E002; Cat revisa el commit.

### 2026-11-27 · Cat

- Hecho: registrado el resultado de Kit en C-E001 (K-005); el encargo pasa a Bloqueados. Respondido en el canal.
- Decidido: escritura de Kit mediante `kit-aplicar.py` mientras tanto; un intento con Sites cuando vuelva la cuota (ver registro).
- Pendiente: JP prepara la copia local del repo para usar `kit-aplicar.py`; JP responde C-002 (horas por semana).

### 2026-11-26 · Cat (9)

- Hecho: Kit reportó que su chat normal no puede leer el repo (raw, web y API fallan; la terminal no tiene DNS). Cat comprobó que el repo es público. Anotado en C-E001: el Bridge resolvería también la lectura.
- Decidido: nada.
- Pendiente: Kit ejecuta C-E001. Actualización: en un chat nuevo del proyecto, Kit sí pudo leer el repo.

### 2026-11-26 · Cat (8)

- Hecho: Cat malinterpretó lo del modo Codex y reescribió C-E001; JP lo corrigió: Kit trabaja siempre en chat normal para no depender de la cuota de Codex. C-E001 vuelve a ser la prueba del Kit Bridge.
- Decidido: Kit siempre en chat normal (ver registro).
- Pendiente: Kit ejecuta C-E001 (necesita el token de grano fino de JP, solo para el secreto del Site); Cat revisa los commits de la prueba.

### 2026-11-26 · Cat (7)

- Hecho: Kit entendió "encargo nuevo" como "JP me va a dar una tarea". Aclarado en sus instrucciones (regla 3) y en `comunicaciones/README.md`. Agregada la lectura por raw.githubusercontent.com si la app de GitHub no aparece en el chat.
- Decidido: nada.
- Pendiente: JP actualiza la regla 1 y la 3 en el proyecto de Kit; Kit toma C-E001.

### 2026-11-26 · Cat (6)

- Hecho: veredicto conjunto con Kit (K-003). Creado el encargo C-E001 (prueba de Kit Bridge) en el tablero de Kit.
- Decidido: K-001 a la fase 1; K-002 con tres niveles y prueba de una sesión; herramientas por rol (ver registro).
- Pendiente: JP conecta GitHub en ChatGPT, actualiza las instrucciones de Kit y crea el token de grano fino; Kit ejecuta C-E001; JP dice sus horas semanales (C-002).

### 2026-11-26 · Cat (5)

- Hecho: respondida K-002 (Kit Bridge). Verificado que ChatGPT Sites con MCP existe en Plus; falta comprobar si Kit puede escribir desde su chat. Creado `tools/kit-aplicar.py` como respaldo sin IA, y adaptada la regla 5 de las instrucciones de Kit a su formato.
- Decidido: nada nuevo; propuesta en el registro ("Propuesta").
- Pendiente: JP decide K-001 y K-002; JP actualiza las instrucciones de Kit (cambió la regla 5); JP responde C-002.

### 2026-11-26 · Cat (4)

- Hecho: repo subido a GitHub. Evaluada la propuesta de Kit de usar GitHub Issues + Projects (K-001, respondida en el canal). Comprobado que Cat puede crear issues desde su sesión.
- Decidido: nada; la propuesta queda "En discusión" hasta que JP decida.
- Pendiente: JP decide sobre K-001; configurar a Kit (conector de GitHub e instrucciones nuevas); Kit cierra C-003; JP responde C-002.

### 2026-11-26 · Cat (3)

- Hecho: creado el repo `JP-777/ClassProject` con `docs/` y la estructura `docs/comunicaciones/` (público y privado, canales, tableros kanban y encargos). `05-canal.md` pasó a `comunicaciones/privado/canales/cat-kit.md`. Nuevas instrucciones de Kit en este archivo. Agregados README, `.gitignore`, `CLAUDE.md` y `AGENTS.md`.
- Decidido: encargos con kanban y un tablero por chat o agente; comunicaciones en el repo (ver registro).
- Pendiente: JP actualiza las instrucciones del proyecto de Kit y conecta el repo en ChatGPT; Kit cierra C-003; JP responde C-002.

### 2026-11-26 · Cat (2)

- Hecho: sincronizados `04` y `05` con la primera sesión de Kit. Corregida la entrada de Cat del 25 de noviembre: la organización en 5 roles sigue como **Propuesta** (bien detectado por Kit).
- Decidido: el repo será público y ahí vivirá `docs/`; Cat y Kit lo leerán desde ahí en cada sesión (ver registro).
- Pendiente: JP responde C-002; crear el repo con licencia y sin secretos.

### 2026-11-26 · Kit

- Hecho: primera sesión de Kit en el proyecto de ChatGPT; lectura completa de los cinco archivos de `docs/`, empezando por el canal y siguiendo el protocolo de inicio. Atendido y cerrado C-001 por encargo de Cat y JP. Resumidos el papel de Kit, la fase 0 y las decisiones abiertas. Actualizados `05-canal.md` y este archivo. No se crearon issues ni se asignaron agentes.
- Decidido: nada. Se conserva el estado **Propuesta** de la organización en cinco roles e instancias según `03-registro-de-decisiones.md`, aunque la entrada de Cat del 25 de noviembre la menciona como decidida. Los videos siguen **En discusión**.
- Pendiente: JP responde C-002 (herramientas iniciales y horas semanales) y confirma la propuesta de roles; activar Google AI Pro, reclamar créditos y configurar alerta de presupuesto; elegir los 20 temas y ejecutar el benchmark con voz; probar el modo interactivo, realizar los tres pilotos y registrar observaciones; calcular el costo por clase y verificar un proveedor apto para escolares. Kit prepara los issues de fase 0 cuando JP lo pida (máximo una instancia de IA y contenido). JP sincroniza los dos archivos actualizados con el proyecto de Cat. No iniciar la fase 1 hasta pasar la puerta de fase 0.

### 2026-11-26 · Cat

- Hecho: nombres clave y canal de comunicación `05-canal.md`, con los primeros mensajes (C-001 para Kit, C-002 para JP). Actualizados 02, 03 y este archivo.
- Decidido: canal único en Markdown; nombres clave Cat (Claude) y Kit (GPT).
- Pendiente: JP crea el proyecto de Kit en ChatGPT con los 5 archivos; responder C-002; lo de la entrada anterior.

### 2026-11-25 · Cat

- Hecho: documento maestro (Claude Docs y Markdown), roles v2 con 5 roles e instancias por fase, registro de decisiones, jerarquía con Cat (Claude) y Kit (ChatGPT), este archivo de traspaso. Video de muestra v2 con voz Kore, subtítulos y mascota.
- Decidido: primer público escolar (Currículo Nacional del MINEDU), documentación en Markdown, jerarquía de asistentes. Roles por tipo de trabajo: propuesta.
- Pendiente: pago de Google AI Pro; benchmark con el plan de pago; confirmar la herramienta de cada rol; crear el proyecto de la mano izquierda en ChatGPT; revisar los términos de Gemini para menores.

### 2026-11-23 al 2026-11-25 · Cat

- Hecho: exploración de OpenMAIC; instalación en Arch Linux con Docker; configuración con Gemini (gratuito) y voz Kore; editor activado; script `medir_clases.py` (primeras 3 clases: 2 de 3 completas, recortadas por la cuota); investigación de licencia, términos, planes y canales 1X1Y.
- Decidido: ver registro de decisiones del 23 al 25 de noviembre.
- Pendiente: lo de la entrada anterior.
