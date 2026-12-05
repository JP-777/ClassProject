# Bitácora de Kit

Bitácora del asistente Kit, independiente del historial operativo de Kit Local.
Creada el 2026-12-04 por acuerdo con JP.

## Propósito

Preservar continuidad entre conversaciones, decisiones de implementación, evidencias, errores, aprendizajes y pendientes. Servirá también como fuente para el informe técnico final de todas las funciones de Kit Local.

Actualizar durante la sesión y antes de perder contexto. Distinguir pruebas automatizadas de pruebas reales. No confundir publicación, instalación y validación. No almacenar secretos.

## Entrada 001 — 2026-12-04 — Kit Local .31 a .36

### Contexto

JP solicita reducir intervenciones manuales, incluida la ejecución de comandos de desarrollo, diagnóstico y reparación. Las mejoras pequeñas de Kit Local se desarrollan mediante Michi Build, reservando agentes para Class Project.

La implementación incremental de Exec todavía no satisface toda la capacidad solicitada. Revisión de Cat pendiente. Fase 0 sin cambios, sin benchmark oficial. C-E003 pendiente de aceptación final.

### .31 — Voz y escritorio

PR #31.
Head: a326f8ddeae6f414ebf210d57f209dfd66a4931a.
Merge: b16075f6f9e44a20003f9b77b13a61993d406ab1.
SHA256: a11a020338a5f6f7b850cfe350ef8cc59b9c316ea689c0e0f4ec83237be8c7fb.
Pruebas: 16+164 por paquete; 360 ejecuciones aprobadas.

La autorización de merge estaba registrada en el chat anterior. JP fusionó manualmente la PR y aprobó la actualización gráfica. Instalación y recarga confirmadas. Ida y vuelta test-735e71a7861547ac97dd8ee0b4d54e20.

Michi Voice: JP confirmó escuchar el aviso desde otro escritorio virtual. Prueba test-78d98745375f404ba49d7d659c6562b8. Aviso sin diálogo; no se cambia deliberadamente de escritorio.

Pendientes: ausencia de pendientes, pantalla bloqueada, ventanas múltiples y voz desactivada.

El retorno de foco en el mismo escritorio falló repetidamente. La presencia de recibos no demuestra recuperación de foco.

### .32 — Recuperación del foco

PR #32.
Head: 51a30e75b0ae64deb809daf8e7a3cca7c2de4b58.
Merge: 45a2fb18377fb0866dfa7e41abfc7bbbf44d347f.
SHA256: 30b973c492e4459db7b5bdc23d848461f90fd9fccc54b6b173a1e64c4983c710.
Pruebas: 360 ejecuciones aprobadas.

Se recuperó la alternativa workspace.activeWindow cuando activateWindow no está disponible. Se añadió comprobación explícita del resultado de activación y KIT-DIAG-FOCUS.

Prueba real michi-query-9f49dd243212498fa7d7b6b2ca504460: desktop=same, outcome=focused, age_seconds=21.

Descarga, Build, PR, merge, instalación y recarga sin intervención manual.

Pendiente: diagnóstico de rechazos previos a activación y carrera entre comprobación de inactividad y activación de KWin.

### .33 — Michi Exec Lab

PR #33.
Head: 304ddf4d4bd598068318479e6bf2c9ea1764fb7c.
Merge: 93b4aef0164eaacfda071b3b1bbf919953a428ed.
SHA256: bd77e1b872a361074a23245df2fef077f16b644163c7206c99b8f7a9f2f53640.
Pruebas: 16+169 por paquete; 370 ejecuciones aprobadas.

Ejecución de argv JSON codificado base64url, commit exacto y nonce no reutilizable. Transporte nativo, consentimiento cancelable, instantánea de main de solo lectura, trabajo temporal, aislamiento bubblewrap sin red ni directorio personal real, límites de procesos, memoria y tiempo.

Pruebas reales:
- exec-lab-108ec38d3bfb40e8b600580a6d668a9f: retorno 0, proyecto y HOME aislados.
- exec-lab-93d19a8ef66f40a29c86cf14153e6ea2: retorno 0, escritura y borrado temporal, solo interfaz lo, sin metadatos Git ni sesión gráfica del host visible.

KIT-DIAG-LOCAL comprobó dependencias, servicio y guardas.

No equivale a ejecución general sobre el host. Pendientes: límites efectivos, interrupción, truncamiento y tamaño de salida temporal. No provocar agotamiento de recursos sobre producción.

### .34 — Michi Exec Local

PR #34.
Head: 69f8cffd0e0e6e376f7b4c27da42b2b72ca3bd4c.
Merge: ab8c97bdf825244459c42c4ea236f1d21cd75a2b.
SHA256: 92b97e32bb6b15d9cf6729aae361e89d15b47bdf872a4d1b70a292324b58fddb.
Pruebas: 16+173 por paquete; 378 ejecuciones aprobadas.

Auditoría de integridad y permisos de native-host, manifest, content y background. Estado de PipeWire, PipeWire Pulse y WirePlumber.

Reparación tipada de permisos: exige bytes esperados, propietario, archivo regular y enlace único. No sigue enlaces simbólicos, restaura contenido ni reinicia servicios.

Prueba real michi-query-16dac49380a241c69e3cd8fcaaab5f96: cuatro componentes correctos, tres servicios activos y cola vacía.

Prueba real local-fix-71e9c4a82d364fb5b8a01f6c932e7d45: no_change, antes y después ok. Reparación efectiva probada en archivos temporales mediante pruebas automatizadas. No se provocó corrupción de producción.

Servicios activos no demuestran recuperación de un flujo de audio fallido. Persiste la necesidad de ampliar capacidades locales controladas.

### .35 — Continuidad Watchdog

PR #35.
Head: eb218f7fd5bb825f1a75cdadde749c8f31bb631f.
Merge: fc0646afab48e9bed93cd537c38594e74ab7ecc5.
SHA256: 1319babdff51214808542d7dba3166f7917c29c4789e432c2a26c18111c1ed08.
Pruebas: 16+178 por paquete; 388 ejecuciones aprobadas.

Traspaso suspendido de autorización Watchdog de desarrollo emitida por Kit, exclusivamente metadatos. Conserva vencimiento original, exige hash instalado, recarga confirmada, nueva identidad de lease y recibos entregados. No recupera capturas ni modalidad trabajo.

El salto .34 a .35 carecía del mecanismo de preparación en .34.

Autorización de referencia:
watchdog-status-df7480b6bbd8464e86000ab5b923f21d.
Vencimiento 2026-12-04T19:11:08-05:00, intervalo 30 s, sin captura visual.

### .36 — Carril independiente

PR #36.
Head: bfa4035231331241be0fedd7d8fe5b1c150d502a.
Merge: c528a845ed69de6c60e55d42113c76e9aaab3cf6.
SHA256: 2d20142743018053a971a280b535283d28ebf618fa18a3914060ebdd3e9f7c88.
Pruebas: 16+184 por paquete; 400 ejecuciones aprobadas.

Los recibos de metadatos con identificadores exactos queue-report, queue-resolution y michi-query, sin imagen, dejan de bloquear la cola ordinaria cuando están retenidos. No se modifica su estado ni se reintentan. Los diagnósticos de solo lectura disponen del carril independiente. Se conserva el bloqueo global claimed y el de entregas ordinarias inciertas.

Prueba real de continuidad Watchdog superada:
- Suspensión: watchdog-status-55d1fdc90f148eb15b07848f2dcc17c7.
- Recarga: reload-confirmed-2d20142743018053a971a280b535283d28ebf618fa18a3914060ebdd3e9f7c88.
- Reanudación: watchdog-resumed-2d20142743018053a971a280b535283d28ebf618fa18a3914060ebdd3e9f7c88.
- Vencimiento idéntico: 19:11:08.
- Sin captura visual, nueva autorización ni intervención manual.

Auditoría real michi-query-fda81c65a0c247e1a4c33d7e17f01b69: .36 instalada, servicio activo, componentes correctos, dependencias presentes, audio activo y cola vacía. Ida y vuelta confirmada.

Carril independiente bajo bloqueo real aún pendiente de validación.

### Errores y aprendizajes

- La autorización de un chat anterior no se transfiere al vincular otro chat.
- Un informe de cola bloqueado impidió comunicaciones normales. Se canceló exclusivamente el informe redundante mediante resolución explícita, sin marcarlo recibido ni modificar otros chats. .36 aborda la causa.
- Los reinicios revocaban Watchdog. .35 incorporó continuidad acotada y .36 la validó realmente.
- No afirmar que Exec Lab equivale a disponer de comandos generales del host.
- No confundir servicios activos con funcionamiento de todos los flujos multimedia.
- No afirmar reparación real de un componente sano: no_change demuestra ausencia de escritura innecesaria.
- Revisar head, base, alcance, hash del instalador y componentes embebidos antes de cada merge.
- Desde .32 hasta .36 los ciclos de actualización transcurrieron sin intervención manual de JP según los recibos y el desarrollo observado.
- El primer intento de publicar esta bitácora y actualizar notas fue rechazado con INTENT_MISMATCH: op-2f5e391b-8967-4764-95af-5cdd37f4ca61. No hubo publicación.
- EDIT exige reproducir exactamente difflib.SequenceMatcher con splitlines(keepends=True) y autojunk=True. La inserción prevista en offset 2 correspondía al offset 1. Verificar hashes y rangos mediante ejecución de código, no estimarlos.
- Registrar evidencias durante la sesión, sin esperar al agotamiento del contexto.

### Pendientes

1. Confirmar publicación de bitácora y actualizar notas de Kit.
2. Validar carril de diagnóstico ante bloqueo real o prueba controlada que no altere entregas reales.
3. Diagnóstico y recuperación segura de fallos de audio y PipeWire.
4. Ampliar Michi Exec para diagnóstico y reparación controlados del entorno local, evitando una actualización por cada consulta.
5. Validar Michi Revision con una revisión de candidata real.
6. Recuperación verificable de operaciones entre chats sin transferir permisos indebidamente.
7. Resolver SESSION_UNKNOWN intermitente y entregas copiadas pero no enviadas.
8. Validar fusión de PR de agente con main avanzado.
9. Michi Close: cerrar únicamente ventanas verificadas de agentes libres, preservando contexto.
10. Selección automática segura de ventanas y descarga verificada de archivos para agentes.
11. Autonomía entre escritorios: aplazada según plan.
12. Informe técnico final de todas las funciones de Kit Local, con alcance, pruebas, limitaciones e intervenciones necesarias.

### Fuentes para recuperar historial anterior

- docs/comunicaciones/privado/sesiones/2026-12-04.md y sesiones anteriores.
- Historial de notas de Kit en main.
- docs/04-bitacora-y-traspaso.md.
- tools/kit-local/README.md y suites de pruebas.
- PR #30 a #36 y anteriores.
- Historial del commit ca3c12dcc0bbfa30d8e209675fc9252f88808b85 para evidencias .20 a .28.

Completar la reconstrucción histórica anterior a .31 desde el repositorio antes del informe final. No declarar autonomía integral ni sesión finalizada.

## Entrada 002 — 2026-12-04 — Kit Local .37 a .39 y cambio de conversación

### Recuperación del contexto

El chat anterior alcanzó su límite. JP vinculó una conversación nueva. La bitácora y las notas de main permitieron recuperar el trabajo. No se dispone de la transcripción íntegra del chat anterior.

Watchdog expiró a las 19:11:08, sin captura visual. No se transfirieron autorizaciones anteriores.

Ida y vuelta del nuevo chat: test-e855bba92b8f41fdbdf6aa478872b26a.

### .37 — Michi Audio

PR #37 fusionada.
Head: b850fc6484488ca264cfbac0adce20c2c15d05cc.
Merge: 647ed2b40cfb5897f37a469671fda5fa9568cc03.

Arranque controlado de servicios de audio inactivos, con catálogo fijo, comprobaciones y protección contra repetición. No se acredita recuperación real de un servicio caído.

### .38 — Recuperación PipeWire

PR #38 fusionada.
Head: 6c0ccb9067bde39b3c3de9daed5c6052f859c07b.
Merge: e06433b8dc49a8858c0e6c6b4a0c25f1c2accaa0.

Reintento único de pipeline en la misma sesión y nodo autorizados, con comprobaciones de identidad y revocación.

Instalación confirmada mediante michi-query-efef8c2e5d7f4f2c8a723bb658bc1fd3. Servicio, componentes, dependencias y conectividad de audio sanos. No se acredita todavía recuperación real de una captura fallida.

### .39 — Michi Exec Diagnostics

PR #39.
Head: 8aaf10ee1c22150c839c905aaf9690ac2b9bfa59.
Base: e06433b8dc49a8858c0e6c6b4a0c25f1c2accaa0.
Merge: 6917c2b45f117db1d94b2f4053e1b2a58dc1ac2b.
SHA256: 57adb8bbb5be9fbdce15500b9e573ab5331a68c694d430a2d8014d306866748d.

Michi Revision publicó una corrección real de la candidata en el chat anterior. Se verificaron el HEAD remoto, el diff y el SHA256 del instalador independientemente. No se repitieron independientemente las suites completas durante esta revisión.

El cambio de conversación impidió recuperar el registro local de la PR. JP realizó la fusión manual y aprobó la instalación gráfica.

Instalación y recarga confirmadas mediante update-installed y reload-confirmed con el SHA256 anterior.

Ida y vuelta posterior: test-8c0c290f62344fd2aa119ba5537a3b6d.

Prueba real de Exec Diagnostics: michi-query-d7757c0c7430426ca47104fe6239d33c. Cuatro consultas correctas: servicio Kit Local, PipeWire, versión Firefox y espacio disponible. Catálogo fijo de solo lectura; no constituye ejecución general de comandos.

### Incidencias y aprendizajes

- Los registros de Merge, Revision y Exec están ligados al chat original. Las consultas de Merge y Revision del chat nuevo devolvieron registros vacíos.
- El aislamiento funciona, pero falta un mecanismo seguro de recuperación de candidatas entre conversaciones con nueva autorización.
- La entrega revision-status-4dc7eb4a7f2645c3b49171ba8f78033d llegó al chat, aunque fue clasificada uncertain.
- El carril independiente entregó queue-report-8a73cb7c2b294c108aea8dddfa11b16f pese al bloqueo ordinario. La resolución explícita fue rechazada por informe vencido, inexistente o estado modificado.
- La consulta posterior queue-report-b79f6f7836594d428d8fbd5155795a99 confirmó cola actual sin entregas abiertas. No se modificaron las 15 entregas de otros chats. No se confirmó la causa de la recuperación.
- Michi Validator rechazó una lectura con delimitador incorrecto mediante INVALID_PARAMETERS. El cierre correcto es END-KIT-READ encerrado entre tres signos angulares a cada lado, orientados como los demás comandos.
- Exec Diagnostics detectó inicialmente 869175296 bytes disponibles. JP liberó espacio personalmente.
- Consulta michi-query-7c25fbf1caac4dc398738d167680f052: 31136464896 bytes disponibles, Kit Local activo y versión .39. Kit no eliminó archivos.

### Siguiente prioridad: .40

Diseñar Michi Recovery para recuperar candidatas de Kit Local verificables entre conversaciones, sin trasladar autorizaciones, repetir escrituras inciertas, modificar entregas ajenas ni acceder directamente a credenciales.

Requerir identidad exacta del candidato, comprobación de HEAD, base, SHA256, alcance, estado local y remoto y nueva autorización cancelable. Conservar historial y prevenir duplicados.

La recuperación deberá respetar las verificaciones de Merge y Update existentes. Probar primero mediante bases temporales y casos controlados.

Continuar después con los pendientes de la entrada 001 que todavía no estén validados. No cambiar la fase 0, los encargos ni decisiones registradas. C-E003 sigue pendiente de aceptación final por Cat.

## Entrada 003 — 2026-12-04 — Michi Recovery .40

PR #40.
Head: 5ec18f50406424a68196fca01c5b765958f7d8a3.
Base: 92c6e5b256b0f745fddceda854f924d723830f24.
Merge: d03ec8e82db20c42012b98c19b429d912fdaf361.
SHA256: 894e1bf8cee2a4cd84ad755158d0db19b3c27870e25c8206e8afc4867e4dc0f1.

Michi Recovery implementa recuperación de candidatas registradas entre conversaciones del mismo proyecto. Verifica identidad, cadena de commits, SHA256, componentes integrados y estado remoto. Nueva confirmación cancelable de 30 segundos y época de vinculación. Transición atómica de registros y conservación de historial, entregas y autorizaciones anteriores.

Pruebas aisladas: 16 de estabilidad y 217 de actualización por cada uno de los dos entornos; 466 ejecuciones aprobadas. Sintaxis JavaScript verificada.

Revisión de Kit: identidad, alcance de seis archivos y hash del instalador comprobados independientemente en GitHub. No se repitieron las suites completas ni la comparación individual de todos los componentes integrados.

Ciclo completo sin intervención manual de JP: descarga, Build, publicación, PR, Merge, Update y Reload.

Ida y vuelta confirmada: test-f37b907d9fcf4f0c96026cf5159105d6.

Consulta real de Recovery: michi-query-b43bbeec9b4f4bdc989a8ed99d983fd0. Sin candidatas ni intentos pendientes. Consulta validada; recuperación efectiva todavía no probada.

Limitación identificada: una interrupción abrupta puede dejar una recuperación pendiente bloqueada. Siguiente mejora: conciliación controlada que compruebe el estado de la transacción y preserve las barreras contra repetición y traslado de permisos.

Validar Recovery con una candidata posterior real y cambio de conversación autorizado. No manipular registros históricos ni generar evidencias artificiales.

Mantener los demás pendientes de las entradas anteriores y la revisión de Cat. No cambiar fase ni encargos.

## Entrada 004 — 2026-12-04 — Michi Recovery .41

PR #41.
Head: b67132d1741ff8e1c2c17fa4274acab53b29dd8e.
Base: 768a993064d7b84558b37e598f720680657740f9.
Merge: b242054e9092d0d4052739259b28bf97fe8e3844.
SHA256: fbb910ed11f23c84208f2c1633708fa24e440f705d925cdbe44a3aa1fa37ef81.

Implementada conciliación de recuperaciones interrumpidas mediante KIT-PR-RECOVERY-RECONCILE. Verifica reserva, propietario original, identidad remota, ausencia de recibo de transferencia y operaciones incompatibles. Requiere confirmación cancelable de 30 segundos. Transición atómica a interrupted con auditoría separada. No modifica Git, no traslada candidatas y no repite operaciones.

Pruebas: 16 de estabilidad y 227 de actualización en cada uno de los dos entornos aislados. Total 486 ejecuciones aprobadas. Sintaxis JavaScript verificada.

Kit revisó el código publicado, las nuevas pruebas, los seis archivos modificados, el estado de la PR y calculó independientemente el SHA256 del instalador. No repitió las suites completas.

Ciclo completo de descarga, Build, PR, Merge, Update y Reload sin intervención manual de JP.

Ida y vuelta confirmada: test-4bb1ea4386f349b28527a70564d475c8.

Consulta real de Recovery: michi-query-4a89a14b41d14e2d8beea39eabb18884. Sin candidatas, intentos ni conciliaciones pendientes.

Conciliación probada en aislamiento, todavía no en una interrupción real. No provocar fallos destructivos ni manipular registros de producción para fabricar evidencia.

Siguiente prioridad .42: investigar incidencias de SESSION_UNKNOWN y entregas copiadas sin enviar. Usar la próxima candidata real para validar Recovery mediante un cambio autorizado de conversación antes de fusionarla.

Mantener fase 0, encargos existentes y decisiones pendientes de revisión por Cat.

## Entrada 005 — 2026-12-04 — Validación real de Michi Recovery y Kit Local .42

### Identidad de candidata

PR #42.
Head: 167cafb19a63b90e391bab5d5fbc73da8f801a59.
Base: c7bfd69afc48c43d12820553e5ef97ac859f9c6e.
Merge: 713712c22dad30d6744068aad60dd216ee4a5a16.
SHA256: d49464fffc2611b91dff3e3367f413c2c00e5ffd21b8ec532a4e649f81a71bb7.

Pruebas aisladas: 16 de estabilidad y 233 de actualización en cada uno de dos entornos. Total 498 ejecuciones aprobadas. Sintaxis JavaScript verificada.

Revisión independiente en ambas conversaciones: identidad de candidata, SHA256 del instalador, un commit y seis archivos dentro de tools/kit-local/. No se repitieron independientemente las suites completas ni la comprobación individual de todos los componentes embebidos.

### Validación real entre conversaciones

JP abrió y vinculó el chat Saludo inicial dentro del proyecto. El nuevo Kit recuperó contexto desde main.

Los primeros comandos de consulta no fueron procesados. JP recargó manualmente la extensión Firefox. Tras intentos adicionales funcionó la comunicación. Causa exacta desconocida.

Consulta: michi-query-1ac324fb8d764ce19e0702034b50f588.
Una candidata recuperable, sin intentos ni conciliaciones pendientes.

Nonce: 6fb942e1a83c4d709b25f1e846ac037d.
Recibo: recovery-completed-6fb942e1a83c4d709b25f1e846ac037d.

Recuperación real satisfactoria de PR #42. Identidad conservada y autorizaciones anteriores no trasladadas según recibo. Nueva revisión independiente y orden de merge separada.

Merge: michi-merge-167cafb19a63b90e391bab5d5fbc73da8f801a59.
Preparación: update-ready-d49464fffc2611b91dff3e3367f413c2c00e5ffd21b8ec532a4e649f81a71bb7.
Instalación: update-installed-d49464fffc2611b91dff3e3367f413c2c00e5ffd21b8ec532a4e649f81a71bb7.
Recarga: reload-confirmed-d49464fffc2611b91dff3e3367f413c2c00e5ffd21b8ec532a4e649f81a71bb7.
Ida y vuelta: test-95f140afd08f4c5294680d2796c87664.

Versión final instalada: 0.3.0-pre2.36.42. Extensión 0.3.36.42, servicio activo, hash verificado y permisos temporales revocados según informe trasladado por JP.

La conversación principal confirmó independientemente la fusión y main en GitHub. Los recibos locales de recuperación e instalación proceden del informe proporcionado por JP; no se inspeccionó directamente el historial completo del otro chat.

Resultado: Recovery entre conversaciones validado en condiciones reales. Resuelto el bloqueo operativo observado con PR #39. No se acredita conciliación de una recuperación realmente interrumpida.

La recuperación, fusión, instalación y recarga posteriores a la incidencia inicial no requirieron más intervención manual. La prueba completa no fue totalmente autónoma.

### Mejoras .42

Diagnóstico de SESSION_UNKNOWN por etapa y categoría acotada de error. Espera ampliada del botón de envío, estabilidad durante dos observaciones y comprobaciones de foco, contexto, borrador y ausencia de duplicados. Distinción entre fallos anteriores y posteriores al clic.

Pendiente validar ambas mejoras ante incidencias reales. No se conoce la causa original de los fallos.

### Acuerdo con JP: Michi Continuity — Pendiente de revisión por Cat

Objetivo: continuidad automática de una sesión activa cuando una conversación alcanza su límite, incluyendo apertura de otra conversación dentro del mismo proyecto, vinculación, entrega de contexto y recuperación segura del trabajo pendiente.

La unidad de conservación es la sesión activa, no la conversación. Una sesión puede abarcar varios chats.

Guardar temporalmente intercambios relevantes, instrucciones de JP, decisiones, comandos, identificadores, recibos, resultados, operaciones pendientes y objetivos. Usar registros nativos verificables y distinguir datos observados de afirmaciones no verificadas.

No conservar razonamiento privado, credenciales, imágenes innecesarias ni duplicados de paquetes. No recopilar conversaciones ajenas al ámbito autorizado.

Al finalizar la sesión y comprobar que sus resultados y decisiones están documentados en GitHub, eliminar el contexto temporal de Continuity. No eliminar registros operativos necesarios para auditoría, conciliación, protección contra duplicados o recuperación de operaciones inciertas. Una interrupción o reinicio no equivale a finalizar sesión.

GitHub main conserva autoridad sobre el proyecto. El contexto temporal no sustituye decisiones registradas ni constituye autorización para ejecutar comandos históricos.

El límite real de contexto no está expuesto de forma fiable a la extensión. Utilizar señales observables y umbrales preventivos, distinguiendo agotamiento de fallos transitorios, límites de uso y errores de red.

Traspaso condicionado a identidad inequívoca del mismo proyecto, comprobación de comunicación, ausencia de efectos incompatibles y renovación de autorizaciones. No repetir escrituras inciertas ni transferir automáticamente permisos antiguos.

Plan orientativo: .43 registro temporal de sesión; .44 checkpoints y recuperación; .45 detección y preparación de traspaso; .46 apertura y vinculación automática; .47 integración y validación real. Kit puede ajustar esta distribución según dependencias y evidencias.

Investigar prioritariamente la incidencia de reconocimiento de comandos durante vinculación nueva, pues afecta al criterio de aceptación de Continuity.

Mantener pendientes anteriores, fase 0, C-E003 en curso y revisión final de Cat. No declarar autonomía integral.

## Entrada 006 — 2026-12-04 — Michi Continuity .43

PR #43.
Head: 254df5bab48324fb116b1e431321b130cc7f04ff.
Base: 4253a01984d4fea14b829984dc4cec422b5b5b81.
Merge: 0e50648673c20fb68ab81a89fdfe5ec2ace2d607.
SHA256: 1ecf732638824a01b8700a14cf216c80572031ca6a37b694f1b7133bd139a1de.

Pruebas aisladas: 16 de estabilidad y 240 de actualización por cada entorno. Total 512 ejecuciones aprobadas. Sintaxis JavaScript verificada.

Revisión independiente favorable: seis archivos, un commit, identidad, hash y código nuevo verificados. No se repitieron independientemente las suites completas.

Ciclo de descarga, Build, Merge, Update y Reload satisfactorio. Instalación .43 y extensión 0.3.36.43 confirmadas.
Ida y vuelta: test-bf154a9732a142e28701e8eb851b2245.

Continuity .43 incorpora una sesión temporal única y un índice de hasta 2048 eventos de solicitudes y recibos nuevos del chat propietario. Conserva estados y señala desbordamiento. No copia texto libre, imágenes ni permisos. Cierre explícito sujeto a marcador único en bitácora de main, identidad exacta, ausencia de operaciones incompatibles y confirmación cancelable. Elimina exclusivamente el índice temporal.

Prueba real:
- Primer START no procesado; causa desconocida.
- Consulta michi-query-8158eb716a9644ecbed9676ba755223d confirmó estado inactivo antes del segundo START.
- Inicio confirmado: continuity-start-949f083a60e34bfeb75d9a40701ab8b7.
- Consulta michi-query-ab2405bb23304057a328f4eb073bb0c6: sesión activa, un recibo submitted y una solicitud processing, límite 2048, sin desbordamiento.

Identificador de sesión activa: 949f083a60e34bfeb75d9a40701ab8b7. Conservar durante las siguientes actualizaciones. No declarar finalizada.

Pendiente comprobar persistencia tras actualización, recuperación de contexto y eliminación al cierre documentado.

Incidencias:
- poll-recovered-9651851f526345e8a0e4049faf528148: dos fallos Git TimeoutExpired, consulta recuperada.
- Fallo intermitente de reconocimiento de START. JP tuvo que pedir continuar.
- Kit informó del resultado de STATUS sin emitir siguiente operación; el flujo quedó detenido hasta que JP regresó. No había aprobación pendiente.

Añadir al diseño de Continuity supervisión acotada de progreso de una sesión autorizada. Distinguir espera legítima, falta de instrucción, bloqueo, agotamiento de chat y operación incierta. Evitar avisos repetitivos y no generar automáticamente escrituras ni repetir comandos ambiguos. La supervisión no constituye autorización de ejecución.

Siguiente .44: checkpoint verificable del contexto activo y recuperación bajo demanda, manteniendo el índice .43 y su sesión. Investigar reconocimiento de comandos. Integrar cierre ordinario posteriormente.

Mantener fase 0, C-E003, decisiones registradas y revisión de Cat. No declarar autonomía integral.

## Entrada 007 — 2026-12-04 — Michi Continuity .44

PR #44.
Head: a92bc38591291f751ce05c7e241a65c09ef63fcf.
Base: 8e8c1906fc47ddcc21411270d9df0611f4ac7d34.
Merge: 55241bf38259aa6f6a0f0167f4de549581d45a53.
SHA256: 2e7921592c637697d1ad08c56a1d2484f9006c53103bb9ff9c044f558823f6b6.

Pruebas aisladas: 16 de estabilidad y 245 de actualización por entorno; 522 ejecuciones aprobadas. Sintaxis JavaScript verificada. Revisión independiente favorable de código, identidad, hash y alcance de seis archivos. No se repitieron independientemente las suites completas.

Descarga, Build, PR, Merge, Update y Reload completados. Instalación .44, servicio activo y extensión 0.3.36.44 confirmados. Ida y vuelta test-98bfd24bfac741b1a0872b4884f92d82.

Persistencia real confirmada mediante michi-query-252d343b319048e6b655d910de2a059d: misma sesión 949f083a60e34bfeb75d9a40701ab8b7, 19 eventos y sin desbordamiento.

Checkpoint explícito único, revisión y hash vinculados a sesión, límites de texto y validación de formato. Recuperación de notas y estados operativos sin trasladar permisos ni ejecutar historial. Lectura entre chats del mismo proyecto con nueva confirmación. La sesión conserva propietario. El cierre documentado elimina checkpoint e índice, sujeto a resolución de entregas pendientes. No garantiza borrado forense ni eliminación de mensajes enviados a ChatGPT.

Prueba real:
- Guardado continuity-checkpoint-5439eaa5907443929813c681570ce42c, revisión 1, SHA256 7e2d9198a72070222f63fbc466412bc5f39061adb4e86908506cca69525c4dcf.
- Dos intentos de recuperación detenidos con KitError: michi-query-9da9578dc4764dd6bc55365c2c66f94f y michi-query-559f662d0ba848e2b31376a2999f2844.
- Informe queue-report-ec0cd18d9ea048da97a89c28be0da581 identificó poll-error-9651851f526345e8a0e4049faf528148 como uncertain, pese a recuperación posterior de consulta Git.
- Kit emitió inicialmente una resolución con espacio sobrante antes del delimitador; Validator rechazó correctamente sin ejecutar. Se corrigió la gramática.
- Resolución queue-resolution-283d1bc512dda9ee5a8c3eb6709759f6aa7f71d5e34beadc01b18f34b998aa26: cancelled aplicado exclusivamente al aviso obsoleto. No acredita recepción. Otras 15 entregas de otros chats intactas.
- Recuperación exitosa continuity-context-05bbfaefe0a240b3befeea2095d44940: objetivo, siguiente paso, notas y hash exactos; 34 eventos indexados, 32 recientes incluidos, dos omitidos por límite, una solicitud abierta correspondiente a la propia lectura, sin desbordamiento.
- No hubo intervención manual durante la instalación ni resolución de esta incidencia.

Conclusión: persistencia, guardado y recuperación dentro del mismo chat validados en condiciones reales. Lectura entre chats, retirada del cuerpo local tras entrega y cierre real todavía pendientes de verificación.

Ajuste de implementación .45: corregir primero la barrera excesiva de recuperación ante avisos auxiliares obsoletos. Reutilizar criterios de pausa de cola sin eliminar estados ni permitir adelantar operaciones ordinarias, imágenes pendientes o entregas en tránsito. Incorporar códigos de diagnóstico específicos y pruebas de regresión. Después abordar supervisión acotada de progreso y señales de agotamiento, sin suponer acceso a contador de contexto ni ejecutar historial. Redistribuir versiones posteriores si es necesario.

Conservar sesión activa y pendientes anteriores. Mantener fase 0, C-E003 y revisión de Cat.

## Entrada 008 — 2026-12-04 — Michi Continuity .45

PR #45.
Head: d41be2e44924bfb62626e1bfc012d05cd1487fc9.
Base: 8e49e96df8c2e22db21a1946739b566e6e7d3fb8.
Merge: 5e4d1dcb651d32d5aab142280ff0a4983cd0536e.
SHA256: 7190d23cb497c06ca7e1520f94687d0806e1b94a3c514836dbdfb678d62c93c2.

Pruebas aisladas: 16 de estabilidad y 251 de actualización por entorno; 534 ejecuciones aprobadas. Sintaxis JavaScript verificada. Revisión independiente favorable de código, hash, identidad y seis archivos modificados. No se repitieron independientemente las suites completas.

Descarga, Build, PR, Merge, Update y Reload completados. Instalación .45, servicio activo y extensión 0.3.36.45 confirmados. Ida y vuelta test-bed906d43ff34a8ab82b43393eaf7a43.

Correcciones: recuperación permite ignorar exclusivamente avisos auxiliares de texto con identificadores exactos en estado uncertain o blocked. No cambia sus estados ni permite saltar imágenes, entregas ordinarias, pendientes o claimed. Diagnóstico mediante códigos acotados y restore_gate.

Supervisión: activación explícita vinculada a propietario, época y revisión de checkpoint. Umbral de 180 segundos sin actividad local observable, vigencia de 30 minutos, un aviso por revisión y máximo tres activaciones por sesión. Respeta operaciones activas, ciclo de descarga y bloqueo de flujo. No captura imágenes, activa ventanas ni ejecuta comandos. Revocación al reiniciar monitor o terminar sesión ordinaria; eliminación de metadatos al cierre documentado.

Prueba real:
- michi-query-83d9571590374eb084e706ec1f210a39: sesión original conservada, checkpoint revisión 1 con hash exacto, 51 eventos, restore_gate READY, sin desbordamiento.
- michi-query-71d7939da7f345c69a19734b973c0fd6: supervisión armada.
- Pausa intencional de Kit sin emitir nueva operación.
- continuity-idle-dfceae7db29348d2b8989acb65da6970: aviso automático tras umbral de inactividad. Reactivó el intercambio sin intervención de JP.
- michi-query-71aa5b1bb3f4492c85c073ec29fc8526: supervisión notified, count 1, 56 eventos, checkpoint conservado.
- continuity-context-30307e4cf2e640dfb90c1ac4c106eea6: recuperación correcta, 58 eventos indexados, 32 recientes incluidos, 26 omitidos por límite, sin desbordamiento.

Conclusión: supervisión de inactividad, persistencia y recuperación ordinaria validadas en condiciones reales. Excepción de cola validada en pruebas aisladas; no se reprodujo el bloqueo auxiliar bajo .45. No afirmar detección efectiva del agotamiento del chat. No se ha validado traspaso entre conversaciones ni cierre real.

Siguiente .46: señales observables de agotamiento y preparación segura de traspaso. Distinguir errores transitorios, límites de uso y contexto agotado. Investigar reconocimiento de instrucciones en chats recién vinculados. No asumir contador de contexto disponible. Preparar checkpoint actualizado antes del traspaso y evitar repetición de operaciones inciertas. Apertura y reasignación automática en fase posterior si resulta necesario.

Mantener sesión activa, fase 0, C-E003 y revisión de Cat. No declarar autonomía integral.

## Entrada 009 — 2026-12-04 — Michi Continuity .46

PR #46.
Head: 431a82be1ca71b9baeee2ceb7d102740a690158e.
Base: f44d5f81be17c0c79bb15396bfa64a2015661a1f.
Merge: db93222324125ea02a45eaf2a1bb8dc9d18bea13.
SHA256: 231f101d0eabf35cb3c5a65aa6f71b4cac81b0037aac2a81bfa8fc242aa0898c.

Pruebas aisladas: 16 de estabilidad y 257 de actualización por entorno; 546 ejecuciones aprobadas. Sintaxis JavaScript correcta. Revisión independiente favorable de código, hash, base y siete archivos modificados. No se repitieron independientemente las suites completas.

Descarga, Build, PR, Merge, Update y Reload completados. Servicio activo, extensión 0.3.36.46 confirmada. Ida y vuelta test-f84168adbf18405fbf9afeb5f6988003.

Observación semántica: almacena únicamente código de estado, número acotado de turnos visibles, época y antigüedad. Caducidad de observación de 90 segundos. No obtiene contador interno de contexto ni registra contenido de la conversación. El estado unarmed puede ser normal y no demuestra un fallo de reconocimiento.

Preparación del traspaso: KIT-CONTINUITY-PREPARE con sesión, hash del checkpoint y motivo preventive o context-reported. Plan vinculado a propietario, época y revisión, caduca en 900 segundos. Comprueba bloqueo de flujo, operaciones activas, solicitudes inciertas y entregas pendientes o inciertas del propietario, incluso avisos auxiliares. No cambia vínculo ni transfiere permisos. Invalida plan ante modificación de checkpoint o cambio de época. Limpieza al cierre de sesión.

Prueba real:
- michi-query-b88ad4874695433f9163dc7da8fb16e0: sesión original, checkpoint revisión 1, 75 eventos, browser unarmed, cuatro turnos visibles, contexto desconocido, restore_gate READY.
- continuity-checkpoint-72b712cafdf44e73aa74097159f768f8: checkpoint revisión 2, hash b3f2c2084d4a4cc46ad324f8b251df523c81172e51174d8b63dfc36b1538f544.
- michi-query-c10e9bb307cc4cfb8680ac4e56aaa5c1: preparación preventiva exitosa, nonce cd43b9e9de4546dc816cc7946f110e3d.
- michi-query-b44ecb02aad74b68bb8dc7d7580931d9: plan prepared, revisión 2 y hash exactos; browser armed, antigüedad cinco segundos, cuatro turnos visibles; 81 eventos, sin desbordamiento; sesión original conservada.

Conclusión: observación semántica y preparación del traspaso validadas realmente. No se ha demostrado detección inequívoca de agotamiento, ni resuelto causalmente el reconocimiento intermitente de comandos. No se ha abierto otro chat. No reutilizar plan caducado ni asumir que sigue vigente tras actualización.

Siguiente .47: apertura y vinculación segura de otra conversación del mismo proyecto. Investigar mecanismo verificable de creación en la interfaz real. Asociar identidad nueva, época y sesión original sin copiar permisos ni ejecutar historial. No cerrar conversación anterior hasta verificar recuperación. Si no se puede identificar inequívocamente el destino, detener el traspaso y conservar estado. No utilizar el mecanismo para eludir límites de uso. Prueba integral y cierre documentado posteriores.

Mantener fase 0, C-E003 en curso y revisión de Cat. Conservar pendientes anteriores.

## Entrada 010 — Michi Continuity .47

PR #47.
Head: 67160d989baac5852693e763567e2b34a9a47d48.
Base: a464b38c8440faa3d4d3b63ce7f95d61dd80f4ff.
Merge: 73685c85494b8e98e1c83357aa90d9b30683fa0d.
SHA256: 6b51a0434c30ce8404ca829b021f82370ba1edf2583b36407bc800cb8d44b625.

Pruebas aisladas: 16 de estabilidad y 265 de actualización por entorno; 562 ejecuciones aprobadas. Sintaxis JavaScript correcta. Revisión independiente de código, hash, base y siete archivos modificados. No se repitieron independientemente las suites completas.

Descarga, Build, PR, Merge, Update y Reload completados. Servicio activo y extensión 0.3.36.47 confirmados. Ida y vuelta test-b7011dd4e0f04a7fb8bd007326e6f265.

Implementación: apertura de intento único, plan vigente, claim persistente antes de acción de navegador, nueva pestaña de proyecto, marca inicial única, verificación de conversación nueva con turno semántico exacto, transferencia atómica de propietario y nueva época, entrega temporal de checkpoint y metadatos. No cierra pestañas ni retargetea operaciones históricas. No transfiere permisos temporales.

Prueba real:
- michi-query-1cac282cdcc549669cfa4fdaff198f82: sesión original conservada, checkpoint revisión 2, 98 eventos, sin desbordamiento.
- continuity-checkpoint-bb53feabb6d8453b846bd5ec2191cf0e: checkpoint revisión 3, hash dc1fe46150c760ead6aa43cd9f3b28fa22d94db65e8f0873d90a0ac5452f3436.
- michi-query-524cbc70b0e647fc9a46f52bbed8d7ad: plan preventivo preparado.
- KIT-CONTINUITY-OPEN solicitado una sola vez.
- michi-query-cba0d7be118f4a68ae76a9b70ee2fffa: apertura detenida PROJECT_LINK_UNKNOWN.
- michi-query-d14d00b2d5a34dd0a5c41e360e0a089e: opening stopped, 106 eventos, sesión original activa, checkpoint revisión 3 íntegro, restore_gate READY, sin desbordamiento.

Análisis: michi47Link exige un enlace visible cuya URL coincida exactamente con la ruta de proyecto derivada del chat vinculado. Esa comprobación no se satisfizo en la interfaz real. El código también puede retornar el mismo fallo cuando readyState no permite continuar; todavía no se ha distinguido esa posibilidad mediante diagnóstico específico. No afirmar que la ruta derivada haya sido validada en la interfaz real.

Resultado: bloqueo preventivo y conservación de sesión verificados. No se completó apertura, transferencia ni recuperación entre chats. No repetir intento anterior ni reutilizar nonce aunque el plan siga apareciendo preparado.

Siguiente .48: separar diagnóstico de disponibilidad del editor e identificación del enlace; obtener identidad de proyecto desde URL canónica vinculada y verificar ruta de destino. No depender exclusivamente de la presencia de un enlace visible exacto. Conservar comprobaciones de foco, borrador vacío, marca única, destino fresco y proyecto idéntico. Invalidar planes consumidos de manera explícita. Añadir pruebas de regresión y realizar nuevo intento controlado con plan nuevo.

Mantener fase 0, C-E003 en curso y revisión de Cat. No cerrar sesión ni declarar autonomía integral.

## Entrada 011 — 2026-12-05 — Michi Continuity .48

PR #48.
Head: 95fbedc52b7b0d38e6c471a84b5bb57e727e1cb7.
Base: f9758d034db9bde1b0db4379eab5233692d29a44.
Merge: dbb48b349d3ace8bd9846c0b06ceb5b29743250e.
SHA256: f9f38e1964a89f315c816130ef4534de179a2fb3e3e991944a1312bfc8e2a9ed.

Pruebas aisladas: 16 de estabilidad y 269 de actualización por entorno; 570 ejecuciones aprobadas. Sintaxis JavaScript verificada. Revisión independiente de código, hash, base y siete archivos modificados. No se repitieron independientemente las suites completas.

Descarga, Build, PR, Merge, Update y Reload completados. Servicio activo y extensión 0.3.36.48 confirmados. Ida y vuelta test-5bc383389188443db3635a0364069c24.

Correcciones: identificación de proyecto mediante URL canónica del chat vinculado sin exigir enlace visible; diagnósticos diferenciados de origen y página inicial; invalidación explícita de plan consumido. Conservación de verificaciones de foco, editor, adjuntos, borrador, identidad, marca única y transferencia atómica.

Prueba real:
- michi-query-46bc605fa3134f2c899463808a080a6e: sesión original conservada, 123 eventos, checkpoint revisión 3, plan anterior invalidado.
- continuity-checkpoint-227033ff67dc4a379881bca02fe2f909: revisión 4, hash a465393ba62ada155e0f183ca6b38977850b0819b844aef1451658d6d8c581ff.
- michi-query-c2fdcd4184f2429e95c88fb9e0b99b00: nuevo plan preventivo preparado.
- Un único intento de apertura.
- michi-query-11b4858ce1c34854b81cc0fdb015abaa: apertura detenida LANDING_EDITOR.
- michi-query-70b584b010d24b97be1a6bf2f70b6f15: opening stopped, handoff consumed, 131 eventos sin desbordamiento, sesión original activa, checkpoint íntegro y restore_gate READY.

Conclusión: superado bloqueo PROJECT_LINK_UNKNOWN; se alcanzó comprobación del compositor en página inicial del proyecto. Invalidación de plan consumido y conservación del vínculo original validadas realmente. No se ha completado creación de conversación, transferencia de sesión ni recuperación entre chats.

Análisis: LANDING_EDITOR significa que composer() no encontró un editor inequívoco o que editorDisabled() lo consideró deshabilitado. El diagnóstico actual no permite distinguir ausencia, ambigüedad, estructura incompatible o deshabilitación. No modificar selectores a ciegas.

Siguiente .49: diagnóstico acotado de solo lectura de la estructura del compositor de la página inicial del proyecto. Diferenciar candidatos, visibilidad, controles asociados, ambigüedad y deshabilitación. No registrar contenido de borradores, conversaciones, secretos ni datos de otros proyectos. No enviar mensajes ni cambiar vinculación durante diagnóstico. Utilizar evidencia real para diseñar corrección. No reutilizar nonce consumido.

Mantener sesión activa, fase 0, C-E003 en curso y revisión de Cat. No declarar autonomía integral.

## Entrada 012 — 2026-12-05 — Michi Composer .49

PR #49.
Head: d3de09a163ebf9b63273d959712a4b1759bb3e62.
Base: b205477a7b0de014c4f4f83cfc0836631010ca57.
Merge: 36768a99c44d6a79c4850e79620e94eb74e7869b.
SHA256: b8594b6c438b0e98cbfd1a47e64463374cb473665f53ecedc7cf9f5902a7eb0b.

Pruebas aisladas: 16 de estabilidad y 273 de actualización por entorno; 578 ejecuciones aprobadas. Sintaxis JavaScript verificada. Revisión independiente de cambios, hash, base y siete archivos modificados. No se repitieron independientemente las suites completas.

Descarga, Build, PR, Merge, Update y Reload completados. Servicio activo y extensión 0.3.36.49 confirmados. Ida y vuelta test-5da8ba7b70f54e02b62d3f99a5d7d6c7.

Nueva modalidad composer-probe: apertura controlada de página inicial del mismo proyecto, dos observaciones estructurales coincidentes, 20 indicadores numéricos acotados, sin envío de mensajes ni transferencia. Doble bloqueo de transferencia en host y monitor. No se recopila texto de editores, borradores ni capturas.

Prueba real:
- michi-query-3e1c68bdeb094d9cabf18e340fcfcc28: 148 eventos, checkpoint revisión 4 conservado, restore_gate READY.
- michi-query-dd736706ab5d4adf82d969696642f024: plan exclusivo composer-probe preparado.
- Un único intento.
- michi-query-b7bcb0ddc0414dfbb1c118190aeb3c90: diagnóstico real satisfactorio.
- Resultado: {"attach":1,"controls":0,"dictate":1,"disabled":0,"editors":1,"exact":0,"field":0,"field_root":0,"fieldsets":1,"layout_root":0,"markdown":1,"modern":0,"scoped":1,"selected":0,"selected_disabled":0,"send":0,"send_enabled":0,"textarea":0,"textbox":1,"voice":1}.
- michi-query-988aae131ea44c1abb79f09496572ff2: 154 eventos, opening stopped COMPOSER_DIAG, handoff consumed, checkpoint íntegro, restore_gate READY, sin desbordamiento.

Conclusión: Michi Composer validado en Firefox real. El compositor inicial contiene un editor visible único, no deshabilitado, con data-composer-markdown, role textbox, fieldset y controles de adjuntos, dictado y voz reconocibles. Los selectores existentes no lo identifican. No se conoce todavía qué atributo concreto impide coincidencia con fieldEditorSelector y modernSelector. No se ha observado el control de envío después de introducir texto.

Siguiente .50: reconocimiento estructural acotado a ruta inicial del proyecto. Exigir editor inequívoco, fieldset visible y controles asociados únicos. Conservar guardas de foco, identidad, ausencia de turnos, borrador y adjuntos, control único de envío y verificación de destino. No generalizar a editores arbitrarios. Revisar interacción con fieldRoot, controlsIn, modernIdle, hasAttachments y bootstrap. Comprobar regresiones de ambigüedad y controles deshabilitados. Realizar nuevo intento con nonce fresco.

El modo diagnóstico no cambió vínculo ni envió mensaje. Puede haber pestañas de prueba abiertas; no cerrarlas indiscriminadamente.

Mantener sesión activa, fase 0, C-E003 en curso y revisión de Cat. No declarar autonomía integral.

## Entrada 013 — 2026-12-05 — Michi Continuity .50

PR #50.
Head: 90fad552e6f8ed1a162a0c648a1228ff727491ee.
Merge: 850c99072ade1e24daa9bf40470c04591b3181db.
SHA256: c6b172a67f6f575cf9b454c13bc4dd853b5a2a4ed91acbe498e25cd4bcd1c484.

580 ejecuciones de prueba aprobadas según checkpoint recuperado. No se repitieron independientemente las suites completas en la conversación nueva. Fusión de PR y versión documental comprobadas mediante GitHub.

Instalación, recarga y comunicación confirmadas por contexto de continuidad. Recibos de actualización y prueba de ida y vuelta presentes en el índice recuperado.

Implementación: reconocimiento estructural del compositor inicial del proyecto, limitado a editor inequívoco, fieldset y controles asociados. Envío único controlado y conservación de guardas de transferencia.

Prueba real del tercer intento:
- Marca de inicio: 41a8c3d6f2c840139ff5a5f63cee20e4.
- La nueva conversación respondió correctamente Continuidad preparada.
- Contexto verificado: continuity-context-f4cd183e1538466d9b773f60f7ac78b1.
- Sesión conservada: 949f083a60e34bfeb75d9a40701ab8b7.
- Checkpoint revisión 5, SHA256 8a4d7869845210f861852a70723b3cae2b2796d84baf2a7f216b5d8022ab76b0.
- Contexto recibido con 177 eventos indexados, cero abiertos y sin desbordamiento.
- michi-query-a6b79f78f46149db9b7a723b8586807c: opening transferred, code VERIFIED, sesión active, restore_gate READY, handoff not_prepared.
- Consulta posterior: 115 recibos submitted, 63 solicitudes processed y una processing; total 179 eventos, sin desbordamiento.
- Lectura de main mediante GitHub y Kit Local confirmada desde la nueva conversación.

Conclusión: apertura, transferencia de propietario, continuidad de sesión y recuperación del checkpoint validadas realmente. No repetir el traspaso. No cerrar indiscriminadamente pestañas anteriores. No asumir permisos heredados ni ejecutar historial.

Incidencia de protocolo observada después del traspaso:
- Kit emitió la primera consulta de estado sin los delimitadores obligatorios.
- JP informó que no se ejecutó y solicitó corregir el formato.
- Kit emitió la consulta delimitada dentro de un bloque de código.
- La consulta corregida produjo el recibo michi-query-a6b79f78f46149db9b7a723b8586807c.
- Causa inmediata identificada: formato incorrecto de la emisión del asistente. No demuestra un fallo del parser con comandos válidos ni explica por sí sola las incidencias históricas de reconocimiento intermitente.

Siguiente .51:
- Mejorar el recordatorio del protocolo tras recuperar contexto, incluyendo formato exacto de la consulta inicial de solo lectura.
- Estudiar diagnóstico acotado de emisiones mal formadas y ausencia de reconocimiento de comandos válidos.
- Diferenciar error de emisión, reconocimiento, transporte y ejecución mediante evidencias.
- No ejecutar texto sin delimitadores, corregir órdenes automáticamente, ampliar permisos ni repetir operaciones inciertas.
- Añadir pruebas de regresión para mensajes ordinarios, comandos incompletos, bloques históricos y comandos válidos.
- Validar sin cambiar vinculación ni repetir el traspaso.

La detección inequívoca de agotamiento sigue pendiente: browser.context_limit unknown. El traspaso fue preventivo y no demuestra detección de un límite real. No confundir inactividad con agotamiento ni utilizar Continuity para eludir límites de uso.

Quedan pendientes el reconocimiento intermitente, la detección de agotamiento y el cierre documentado con eliminación del índice temporal y conservación de auditorías.

Mantener fase 0, C-E003 en curso, sesión activa y revisión de Cat. No declarar autonomía integral.

## Entrada 014 — 2026-12-05 — Michi Continuity .51 y continuidad operativa

PR #51.
Head: b59659d3035f8ab4a155c5aef3525bdea761b2a2.
Base: 65748184ae9166ae17062325d167d769491fc773.
Merge: 4b971a7dd9052facff32cda9d290f9cdaaf4c0c5.
SHA256: bc6fd762687b31ed7f54e4e8212324fd86cb61c344d41acc825857c409a4102c.

Pruebas aisladas: 16 de estabilidad y 276 de actualización por entorno; 584 ejecuciones aprobadas. Sintaxis JavaScript verificada. Revisión independiente de seis archivos modificados, head, base, SHA256 y sincronización exacta de cuatro componentes Firefox. No se repitieron independientemente las suites completas.

Descarga, Build, PR, Merge, Update y Reload completados. Servicio activo, hash y extensión 0.3.36.51 confirmados. Comunicación bidireccional: test-57e2cec11d954bebb77116f7a9443085.

Implementación: recordatorio explícito del formato de consulta inicial en futuros traspasos y clasificación MISSING_DELIMITERS para la consulta de estado aislada sin delimitadores. Conserva la gramática de ejecución y las guardas de Michi Validator.

Validación real:
- Kit emitió deliberadamente la consulta de estado sin delimitadores para comprobar el diagnóstico.
- validator-error-6d1876f4fddd6c534080b821b45069e27733e51a567da5fa9f25e3fbd98c487d: MISSING_DELIMITERS. Instrucción bloqueada, no ejecutada.
- Kit corrigió el formato y obtuvo michi-query-7665225b0639433896d3d58d3f7f7b36.
- Sesión activa 949f083a60e34bfeb75d9a40701ab8b7.
- Checkpoint revisión 5, SHA256 8a4d7869845210f861852a70723b3cae2b2796d84baf2a7f216b5d8022ab76b0.
- 129 recibos submitted, 69 solicitudes processed y una processing; total 199 eventos, sin desbordamiento.
- Opening transferred, VERIFIED; restore_gate READY; handoff not_prepared.
- Browser context_limit unknown. No se ha demostrado detección de agotamiento.
- No se cambió vínculo ni se repitió el traspaso.

Resultado: diagnóstico de omisión de delimitadores y persistencia de Continuity tras actualización validados realmente. El recordatorio incorporado al recibo de futuros traspasos dispone de prueba automatizada, pero no se ha repetido la apertura real para probarlo.

Incidencia adicional: después de confirmar la prueba de ida y vuelta de .51, Kit terminó su respuesta sin emitir la siguiente operación de validación que ya estaba pendiente. El trabajo quedó detenido hasta que JP volvió a intervenir. Causa inmediata: falta de continuación por parte del asistente. No demuestra un fallo de transporte ni del reconocimiento de comandos válidos.

JP solicita incorporar una regla principal de continuidad que sobreviva a cambios de conversación, avanzar autónomamente dentro del alcance autorizado y reservar el mensaje verde para cuando todo el trabajo esté terminado.

La regla queda incorporada al inicio de las notas de Kit y pendiente de revisión de Cat para su integración general. No concede permisos adicionales ni permite trabajar en segundo plano sin mecanismo autorizado.

Siguiente .52: estudiar las detenciones después de respuestas completas sin operación, diferenciar ausencia de bloque de fallos de reconocimiento, observar el progreso mediante metadatos acotados y considerar una supervisión limitada con avisos deduplicados. No asumir que una respuesta sin comando es un fallo. No reproducir instrucciones automáticamente, no rearmar historial y no interferir con una conversación terminada o una espera legítima.

Mantener sesión activa, fase 0, C-E003 en curso y revisión de Cat. Conservar pendientes históricos. No declarar autonomía integral.

## Entrada 015 — 2026-12-05 — Michi Continuity .52

PR #52.
Head: d027fe12225a758cbb331aad6bf5924f14e9f63d.
Base: 977ba1aacf15a3aa6c2e822ffd5c8178e0645ead.
Merge: acdf55fee27c5c9d4889b4ad0c1c66cf06d337d2.
SHA256: 89d587c2efdd9f0c4531a6ef782a799753e59ff348538f7bb16703624d327880.

Michi Build: 16 pruebas de estabilidad y 279 de actualización por entorno, 590 ejecuciones aprobadas. Sintaxis JavaScript verificada. Revisión independiente de seis archivos modificados, base, head, SHA256 del instalador y coincidencia exacta de los cuatro componentes Firefox integrados. No se repitieron independientemente las suites completas.

Descarga, Build, PR, Merge, Update y Reload completados. Servicio activo e integridad verificados. Extensión 0.3.36.52 confirmada. Comunicación bidireccional: test-3d599e8995f34b74a1036bc748dd11c5.

Implementación:
- Clasificación diagnóstica unarmed_block, invalid_block y not_ready.
- WATCH exige observaciones recientes de la vinculación actual, posteriores al armado, con antigüedad máxima de 45 segundos y respuesta completa armada sin bloque válido.
- Reinicio del contador por pérdida de condiciones, cambio de estado observado o actividad registrada.
- Conservación de límites, deduplicación y guardas existentes.
- Sin rearmado de historial, reproducción de instrucciones ni ampliación de permisos.

Validación real:
- michi-query-97dec558505b4c9cb520ed1c90987630: unarmed_block observado, 218 eventos, checkpoint revisión 5 conservado.
- continuity-checkpoint-4e506f07235a42d888fad6ad0a5d0ede: revisión 6, SHA256 e0fb5b0a213c32dfb27da8e3689be65a8323dff587da16ad85de1b34e2a12704.
- michi-query-92ef2aee64d149059fbc0318b8e0b3e5: supervisión textual armada.
- Kit emitió una respuesta completa sin operación como detención controlada.
- continuity-idle-8848fd18442f4bd58fb63768df1ce6bc: aviso automático por 180 segundos sin actividad operativa observable, acompañado de observaciones recientes del navegador.
- Kit retomó el objetivo y emitió la consulta de estado sin una nueva intervención manual de JP.
- michi-query-35772ea0ea764b24b84077e3cbd13344: WATCH notified, count 2, revision 6.
- Sesión activa 949f083a60e34bfeb75d9a40701ab8b7.
- 146 recibos submitted, 78 solicitudes processed y una processing; total 225 eventos.
- Sin desbordamiento; restore_gate READY; opening transferred VERIFIED; handoff not_prepared.
- Browser generating, context_limit unknown.
- No se cambió la vinculación ni se repitió el traspaso.

Conclusión: recuperación automática tras una detención controlada validada realmente. No equivale a supervisión universal ni demuestra que toda inactividad sea accidental. WATCH sigue siendo explícito, temporal y limitado a una notificación por activación. Conservar la tercera activación para una necesidad justificada.

Pendientes:
- Investigar señales inequívocas de agotamiento del contexto, exclusivamente mediante evidencia observable legítima.
- No inferir agotamiento del recuento de turnos visibles, inactividad, falta de compositor o errores genéricos.
- No confundir agotamiento de contexto con límites de uso ni utilizar Continuity para eludirlos.
- No declarar resueltos todos los fallos intermitentes de reconocimiento: unarmed_block no acredita que una operación no se haya ejecutado.
- Revisar pendientes históricos de los demás Michis y completar cierre documentado de Continuity.

Mantener fase 0, C-E003 en curso, sesión activa y revisión de Cat. Aplicar regla principal de continuidad operativa. Reservar mensaje verde para el cierre integral.

## Entrada 016 — 2026-12-05 — Revisión operativa y pruebas de Exec Lab

Versión instalada: 0.3.0-pre2.36.52.
Base de las pruebas: abe6696c80b974437ca81f41acfaca853aeb5c8c.

### Diagnósticos reales

- michi-query-3a0aed0f717a4dfd9e34a63842465573: servicio activo, cuatro componentes íntegros, siete dependencias disponibles, Wayland y D-Bus disponibles, tres servicios de audio activos y conectividad PipeWire/Pulse correcta.
- queue-report-230a4dae9978490083776fdde0d105c6: sin entregas abiertas en el chat vinculado; 15 entregas abiertas de otros chats, no modificadas.
- michi-query-b4d8998bab244acfb925ae7c24ed2848: Recovery sin candidatas, intentos ni conciliaciones pendientes.
- michi-query-a5d32d6dafb848fca3a03e792ac201a2: cuatro flujos recientes finalizados, sin intentos recuperables ni guardas activas.
- op-status-9799bab272524dbb95706d07bbdbb64b: PR #51 y #52 fusionadas, descargas verificadas y asistentes finalizados.

La ausencia de incidencias actuales no certifica la resolución causal de SESSION_UNKNOWN, entregas copiadas sin enviar, fallos intermitentes de reconocimiento o recuperaciones interrumpidas.

### Michi Exec Lab

Pruebas reales adicionales, mediante el laboratorio existente, sin modificar Git ni archivos del host.

1. exec-lab-3c8c78959e144eb2b07d09ae8b456f3f:
   - Retorno 0, finished.
   - RLIMIT_CPU: 15 segundos.
   - RLIMIT_AS: 1073741824 bytes.
   - RLIMIT_FSIZE: 8388608 bytes.
   - RLIMIT_NOFILE: 128.
   - Límites individuales efectivos coinciden con la configuración.

2. exec-lab-44ae8ef37e674e38b8198575d7b14a09:
   - Salida sintética de 9000 caracteres más salto de línea.
   - Retorno 0, finished, truncated true.
   - Truncamiento confirmado, consistente con el límite de 8192 bytes.

3. michi-query-4520854e97554f5790f925c3c814cb61:
   - Auditoría de las dos ejecuciones anteriores confirmada.
   - Servicio, componentes y audio correctos después de las pruebas.

4. exec-lab-2195f8e10dc540e69264363e2f7f8d14:
   - Proceso aislado con espera prevista de 35 segundos.
   - Salida LAB_START, ausencia de LAB_END, retorno 1, finished.
   - Interrupción antes de completar el comportamiento normal confirmada.
   - No hay duración medida ni motivo exacto de terminación en el recibo; no certificar todavía RuntimeMaxSec=30s como causa demostrada.
   - Límites agregados de cgroup no comprobados independientemente mediante estas pruebas.

### Agotamiento del contexto

Revisión de content.js, kit-firefox-host.py, kit-local.py y README de main: el código no contiene una señal verificable de agotamiento y declara context_limit unknown.

No implementar heurísticas que presenten inactividad, ausencia de compositor o número de turnos como certeza de agotamiento. No provocar agotamiento ni eludir límites de uso. La detección inequívoca queda pendiente de evidencia legítima de interfaz.

### Siguiente trabajo

- Revisar implementación y requisitos de Michi Close.
- Preservar identidad de ventana, estado libre y contexto del agente; rechazar casos ambiguos o activos.
- No provocar cierres de agentes reales para probar una candidata.
- Revisar pendientes históricos con evidencia disponible y separar implementación, prueba automatizada, validación real y limitaciones.
- No provocar caída de audio, corrupción de componentes ni escrituras inciertas para demostrar recuperación.
- Preparar informe técnico integral y revisión de Cat.
- Mantener sesión activa hasta completar el cierre documentado de Continuity.
- Mantener fase 0, C-E003 y regla principal de continuidad. Mensaje verde integral todavía no procede.

## 017 · 2026-12-05 · Sesión nocturna acotada, .53 operativa y candidata .54

JP autorizó directamente reanudar el trabajo con ocho objetivos concretos. No se asignaron agentes ni se modificó la fase del proyecto. Se mantuvo la revisión de Cat antes de fusionar nuevas mejoras.

### Resultados de las ocho áreas

1. Close: diagnóstico real check-agent-98c7a8366aaa4950b882f788a56fe809. Identidad verificada, tablero vacío, otra pestaña seleccionada. Inactividad, contexto guardado y trabajo local guardado desconocidos. No elegible para cierre. Ningún agente cerrado.
2. Eyes: portal-status-a572c83d302a467293cb7333a8f6ba7d. Portal v6 con selección de ventana y protocolo de restauración, pero sin garantía de identidad automática. Selección inicial manual; no se solicitaron permisos ni capturas.
3. Continuity: checkpoint rev7, SHA256 73b43f077029ab0346e83f187e06195a5abeba731cdc751bfd293a4071c1acf0. Intento de apertura detenido por LANDING_DRAFT, sin sustituir la vinculación original. No repetir traspaso. Estado posterior michi-query-1829e7dd4b42456f840f055a562c0728: 323 eventos, sin desbordamiento, restore_gate READY, límite real de contexto desconocido. Se solicita cierre documentado de esta sesión, sujeto al recibo nativo correspondiente.
4. Recovery: michi-query-6c12b8c0fda945a69c81d595489b7ecf. Sin candidatas ni conciliaciones interrumpidas. Validación real de interrupción pendiente.
5. Audio: michi-query-47969d73504f40daa4e4785a07618088. Tres servicios activos, conexiones PipeWire y Pulse accesibles. No se provocó caída ni se reinició un servicio sano.
6. Session: michi-query-855aab5bab404487ae6ff65a800ef42e. Última activación de foco guard_rejected en mismo escritorio. Sin evidencia causal de SESSION_UNKNOWN. No se abrieron agentes para reproducirlo.
7. Transporte: Watchdog recuperó comunicación tras inactividad (watchdog-ae94db98176f3d22f593ae9be37fbbc5). Diagnóstico posterior confirmó ausencia de intento de descarga .54 y de archivo local. Presentación posterior del archivo y solicitud de descarga verificadas. Se publicó candidata .54 para corregir la confirmación prematura de entregas de texto; no acredita resolver todos los fallos históricos.
8. Merge: michi-query-01ec36af98664b399767862872c263d2. Sin PR de agentes registradas; PR #53 consistente; PR #54 abierta y verificada. Falta prueba real de agente con main adelantado.

### Candidata .54

- PR #54, HEAD b4707741facf3e42eceb9d6b583ef91be8f72698.
- Base original aa6eb1bde4ae7d503feab733481069085141ec41.
- SHA256 instalador 2503859562590fcb35c21ab61e75e41d363845d160a4f3681ac3ac8a84f2369b, contrastado independientemente con el archivo de GitHub.
- Generador descargado: download-op-6931cfcd-5053-4488-a8cd-08ca63aec9a7.
- Build: 602 ejecuciones aprobadas (16 estabilidad y 285 actualización en cada uno de dos entornos); sintaxis JavaScript verificada.
- Seis archivos modificados, todos dentro de tools/kit-local/.
- Exige coincidencia única del marcador y del mensaje completo normalizado después del clic. Conserva estado incierto ante evidencia insuficiente, sin añadir clics ni reenvíos.
- Pendiente de revisión de Cat. No fusionada ni instalada. La publicación documental posterior cambia main: comprobar base nuevamente antes de cualquier merge.
- Permiso de descarga revocado: download-cycle-8500204de571449097b60146f5e1b93a.

### Incidencias y límites

- Exec Lab af5674c4ca86d707276469de2b09b6b5: retorno 1, salida truncada. Dos pruebas Node fallaron al inicializar memoria virtual; posible relación con RLIMIT_AS, no demostrada. No se relajó el aislamiento. No presentar ese laboratorio como suite aprobada.
- Kit afirmó prematuramente haber preparado y probado un generador; rectificó antes de la descarga posteriormente verificada. La evidencia válida de candidata y pruebas es la de Build, GitHub y recibos nativos.
- Cola actual despejada: queue-report-7c9d3d1229b64e1f88719658fcbea3b7. Conservar 15 entregas abiertas de otros chats.
- Flow: michi-query-b56492de657147e4aab91e3fc2c457e2. Todos los flujos recientes finalizados, sin intentos recuperables.
- C-E003 aceptado por Cat en C-010; traslado administrativo todavía pendiente.
- No declarar objetivo integral cumplido ni emitir aviso verde. No iniciar versiones adicionales automáticamente.

### Marcador de cierre documentado

Continuity-Session: 949f083a60e34bfeb75d9a40701ab8b7

El marcador documenta el fin del trabajo de esta sesión y permite solicitar la eliminación de su índice temporal conforme al protocolo existente. No constituye evidencia de eliminación efectiva. Conservar auditorías originales, historial de chat y registros de otras conversaciones.
