# Kit Local 0.3.0-pre2.36.53

Puente local de ClassProject para KDE/Wayland y Firefox. Extensión 0.3.36.53.

## Instalación y uso

1. Desde la sesión gráfica, cerrar Firefox o desactivar la extensión temporal. Comprobar que no hay entregas `claimed`, solicitudes `processing` ni publicaciones inciertas. Conservar las bases y los respaldos de `~/.local/share/kit-local/`.
2. Ejecutar `python3 tools/kit-local/kit-local.py install` desde el repositorio, o el instalador descargado de esta versión. El instalador respalda el Python anterior, extrae los componentes Firefox y reinicia el servicio de usuario. No requiere root. El reinicio revoca autorizaciones autónomas; no restaurarlas automáticamente.
3. En Firefox, abrir `about:debugging#/runtime/this-firefox`, recargar o cargar temporalmente `~/.local/share/kit-local/firefox/manifest.json`. Verificar versión 0.3.36.53 y vinculación. Si ya está vinculado no pulsar el botón para desvincular. Dejar el chat con editor vacío.
4. Ejecutar `python3 ~/.local/share/kit-local/kit-local.py desktop-check`. Probar comunicación con `<<<KIT-ROUNDTRIP-TEST>>>` en el chat vinculado.

El compositor semántico reconoce el ProseMirror/fieldset compatible y conserva rutas anteriores. La detección de un turno nuevo, estabilidad del bloque, foco real y ausencia de borrador son obligatorios. No se amplían permisos de Firefox. El indicador del host distingue entregas pendientes y solicitudes salientes.

## Estabilidad

- El fetch inicial para preparar una publicación tiene timeout de 45 s. `GIT_TIMEOUT` identifica la etapa sin exponer stderr, argumentos ni credenciales.
- Una publicación nativa fallida genera un resultado estable por solicitud, incluso con Michi Doctor inactivo, solo para el chat solicitante. Los diagnósticos ordinarios siguen limitados a la sesión autorizada.
- Si un push queda incierto, comprobar main y el historial antes de reintentar. Nunca repetir automáticamente un push incierto. El recibo de publicación se verifica en remoto antes de confirmar.
- KDE es auxiliar; un fallo de `notify-send` no invalida una publicación nativa confirmada.
- `migrate-deliveries ID_CHAT_ANTERIOR`: vista previa y confirmación CONFIRMO. Solo entregas pasivas pendientes del mismo proyecto, con respaldo SQLite privado y cambio transaccional. No transfiere imágenes, autorizaciones, solicitudes salientes, grupos parciales ni entregas inciertas. No se ejecuta automáticamente al vincular.

## Pruebas

Desde `tools/kit-local/`: `python3 test_stability.py` ejecuta 16 pruebas aisladas de publicación, timeout, cola, reinicio, migración y restauración. `python3 test_regression.py` conserva la suite focalizada previa (20 pruebas, requiere Playwright y Chromium). `node --check content.js` y `node --check background.js` comprueban sintaxis. La suite histórica de 40 pruebas no se ha recuperado íntegramente; no afirmar cobertura integral ni que se ejecutó la suite DOM sin resultados reales.

La versión .5 (base) superó 16/16 pruebas aisladas en la laptop y pruebas reales de instalación, transporte, retorno entre pestañas, fallo de publicación con Doctor inactivo y publicación válida. La clasificación de un timeout real todavía no fue reproducida. C-E003 permanece abierto a revisión de Cat. Ver `docs/kit-local-validacion.md`.

## Archivos y cambios

`kit-local.py` es el instalador autocontenido. `content.js`, `background.js`, `manifest.json`, `kit-firefox-host.py` son copias exactas de `FIREFOX_FILES` para revisión y pruebas. Mantenerlas sincronizadas. Código por rama y PR; Kit Local solo publica bloques documentales autorizados dentro de `docs/`. No reenviar capturas históricas inciertas ni sobrescribir una cola real con un respaldo antiguo.

## Michi Update (candidata, actualización semiautomática)

El chat vinculado puede proponer un paquete mediante un bloque `<<<KIT-UPDATE VERSION COMMIT SHA256>>>`. VERSION debe ser una pre2.36 posterior, COMMIT de 40 hex debe estar comprobado en el historial de main de ClassProject y SHA256 de 64 hex debe corresponder al instalador. Se recuperan únicamente `tools/kit-local/kit-local.py`, `test_stability.py` y `test_update.py` de ese commit. No se aceptan URL, rutas, shell, comandos arbitrarios ni paquetes fuera de main. La propuesta nativa prepara archivos privados, verifica sintaxis e integridad y envía un recibo; no ejecuta código.

Revisar la PR y, en Konsole, ejecutar `python3 ~/.local/share/kit-local/kit-local.py update-install SHA256`. Desactivar Firefox antes de confirmar. Se vuelven a verificar el commit, los hashes y que no haya operaciones activas ni publicación incierta. La confirmación `PROBAR VERSION` permite ejecutar las pruebas del commit (no es un sandbox; requieren confianza en el código revisado); la confirmación `INSTALAR VERSION` permite respaldar y sustituir el instalador. Comprueba servicio activo y hash; si falla, intenta reinstalar el respaldo de código sin restaurar SQLite. Recargar manualmente la extensión temporal y probar el chat; el servicio activo no garantiza el funcionamiento del DOM de Firefox. No se instala un paquete por una orden remota ni se modifica Git.

`python3 test_update.py` ejecuta las pruebas de Michi Update sobre datos temporales. El rechazo de base obsoleta se clasifica como `BASE_MISMATCH`. Validación real de la candidata y revisión de Cat pendientes.

## Avisos de operaciones nativas (.7)

Se emite una frase de estado fija y una ventana informativa independiente con tema CAT QUEST y botón OK de 3 s por resultado nativo nuevo. El audio y la ventana no autorizan ni modifican operaciones. Identificadores persistentes evitan duplicación; una caída durante el aviso puede perderlo sin perder el recibo. Se registra recuperación solo para la misma publicación (cambia únicamente la base) o la misma propuesta de actualización. Los errores con otra solicitud no se consideran resueltos. Kore conserva sus ajustes y límites; si falla se intenta voz local. La ventana puede depender del compositor; las 33 pruebas focalizadas no demuestran sonido ni ventanas reales. Revisión de Cat pendiente.

## Avisos temáticos (.8)

Reutilizan el diálogo CAT QUEST, los GIF/sonidos personalizados y la voz existente. Botón OK con cuenta de 3 s, pausa y reanudación; sin efecto sobre autorizaciones. Proceso local separado, evento fijo y tiempo máximo de 120 s (incluida la voz); no se añade comando remoto. El proceso conserva la voz si la ventana se cierra antes de acabar la narración. Si falla el tema se intenta voz y notificación KDE, sin cambiar el resultado de la operación. 39 pruebas focalizadas previstas; la prueba visual y sonora real queda pendiente.

## Michi Update gráfico y piloto Michi Download (.9)

`update-install-gui` local selecciona un único paquete posterior preparado para el chat o acepta su SHA256. Las dos aprobaciones son clics manuales, sin temporizador; el comando de terminal anterior sigue disponible. No ejecuta código antes de la aprobación. `download-arm` local autoriza una sola descarga en el chat vinculado durante diez minutos. Solo el generador de la siguiente versión o un TXT de prueba, con nombre exacto y SHA256, en respuesta semántica nueva. El control del adjunto debe ser inequívoco; no se ejecuta el archivo, no se sobrescribe ni se repite el clic. El host verifica el archivo regular en ~/Downloads, o informa que la descarga no está confirmada. Firefox puede bloquear el clic o pedir confirmación. Piloto pendiente de prueba DOM real.

## Integración de Michi y cola (.10)

Tras una descarga verificada del generador de la siguiente versión y la entrega de su recibo, se abre Michi Build en una unidad transitoria de systemd de usuario. Revalida el SHA256 antes de ejecutar el generador, exige consentimiento manual y conserva la revisión de PR. Los TXT nunca ejecutan código. Tras preparar una actualización desde main y entregar el recibo se abre Michi Update gráfico en otra unidad de usuario (separada del servicio que reiniciará). Ambos requieren clics explícitos; no se repite una apertura incierta. Si falla, queda el acceso local manual.

KIT-DELIVERY-STATUS muestra un informe temático de tres segundos y encola metadatos del chat vinculado: IDs, estados y tipo, sin contenido ni otros destinos. Kit puede emitir una única resolución nativa por identificador de informe, entrega y acción (submitted, cancelled, retry). La instantánea caduca en 15 minutos; se rechazan cambios de estado, otro chat y reintentos de imágenes. Cancelar o marcar recibida no elimina los bytes de una captura. La vía aislada de informes/resoluciones no desbloquea entregas ordinarias ni actúa mientras haya una entrega en tránsito. El gestor manual anterior queda en `delivery-manage`.

El marcador nativo KIT-DOWNLOAD-ARM solo abre la ventana de consentimiento local para una descarga; el clic de JP sigue siendo obligatorio. Pendiente de revisión Cat y de validación real KDE/Firefox/systemd.

## Michi Build, PR, Merge y Update (.11)

Permiso de descarga de un archivo: 30 min, limitado al chat y al nombre/SHA exactos. Michi Build conserva la apertura automática y ejecuta el generador y las pruebas con bubblewrap, sin red, HOME real, credenciales ni acceso a la sesión gráfica; requiere bwrap operativo y detiene si no está disponible. Entradas del generador: --source, --bundle, --out. Los temporizadores son cancelables: generar/probar 3 s, revisar diff antes de crear rama 15 s, publicar rama 3 s, crear PR 3 s. gh debe estar instalado y autenticado en GitHub. Solo PR de la siguiente versión y repo fijo. El recibo registra head, base y SHA256. Para una PR revisada por Kit: `<<<KIT-MERGE NUM HEAD BASE SHA256>>>` (solo nativo); vuelve a comprobar head, base, cambios limitados y protecciones; espera 15 s. No fuerza merge ni repite una escritura ambigua. GitHub fija head, no la base atómicamente; si los padres difieren, se detiene la instalación y se requiere revisión. La fusión verificada prepara Update, con 3 s para probar en aislamiento y 3 s para instalar; las propuestas independientes conservan aprobación manual. Instalación real ejecuta código revisado con los permisos del usuario y mantiene respaldo y rollback. Recarga Firefox todavía manual si la extensión temporal lo requiere. Pruebas reales de bwrap, gh, temporizadores y DOM pendientes.

## Corrección y Michi Diagnostics (.12)

Corrige la prueba que confundía el HOME aislado con el real. Los fallos Build incluyen etapa, tipo de error, código de salida y resultados de pruebas reconocidas (sin texto libre ni credenciales). KIT-OP-STATUS amplía consultas de solo lectura al chat vinculado: solicitudes, descargas, asistentes, PR, diagnósticos y disponibilidad de dependencias. No admite comandos arbitrarios, rutas ni registros brutos. No reintenta escrituras ambiguas. Las pruebas reales del flujo y la revisión independiente siguen pendientes.

## Michi Diagnostics y Merge (.13)

Consultas nativas de solo lectura y alcance fijo: `KIT-DIAG-MERGE` (PR local/remota y padres), `KIT-DIAG-FLOW` (asistentes), `KIT-DIAG-DOWNLOAD` (descargas y permiso), `KIT-DIAG-UPDATE` (paquetes), `KIT-DIAG-TEST` (fallo controlado sin escritura). Se conservan KIT-OP-STATUS y el diagnóstico Build. Nunca se aceptan comandos de shell, rutas libres ni registros brutos. Fallos Merge/Update/apertura incluyen etapa, motivo reconocido, categoría, códigos y, cuando hay salida de pruebas, identificadores permitidos. La consulta de PR no modifica el registro de revisión ni autoriza instalación. Merge usa repositorio HTTPS fijo y SHA exacto sin depender de FETCH_HEAD; espera de forma acotada si una entrega está en tránsito, comprueba nuevamente y mantiene el rechazo de operaciones incompatibles y de reintentos ambiguos. El diagnóstico no sustituye revisión ni confirmación de instalación.

## Validación integral (.14)

Versión de prueba del ciclo Download → Build → PR → Merge → Update. Conserva la lógica de ejecución y las protecciones de .13. Añade regresiones simuladas de fusión confirmada, autorización vinculada al commit y rechazo de reintento tras respuesta ambigua de GitHub. Las pruebas simuladas no certifican la fusión ni instalación reales.

## Michi Recovery y Reload (.15)

Ciclo de descargas desde chat vinculado: KIT-DOWNLOAD-CYCLE-START y KIT-DOWNLOAD-CYCLE-STOP. Máximo tres intentos del siguiente generador, 30 minutos sin renovar ciclo activo, revocación al instalar o cancelar, desvincular o finalizar sesión. La recuperación KIT-RECOVER-DOWNLOAD recibe ID de intento y SHA256 real: solo archivos registrados y fallidos o Build detenido antes de publicar; conserva evidencia sin sobrescribir. KIT-DIAG-DOWNLOAD amplía hashes y estado del ciclo. Michi Reload pide una recarga única tras instalación verificada y recibo entregado, y confirma versión del manifiesto y script de chat mediante KIT-DIAG-RELOAD. No habilita depuración remota ni refresca el chat. La primera instalación desde .14 requiere recarga manual; la prueba real de autorrecarga es .15 → .16. Si no se confirma, no se repite automáticamente.


## Validación de Michi Reload (.16)

Candidata de verificación integral: conserva las protecciones y pruebas de .15, actualiza la versión y limita la descarga al siguiente generador (.17). La recarga automática debe confirmarse en Firefox real; las pruebas simuladas no acreditan su ejecución.


## Precisión de diagnóstico (.17)

Los fallos del asistente exterior durante execution declaran execution_started=true. write_started=false solo si existe evidencia inequívoca del mismo Build antes de publicación; null significa escritura no determinada. En particular, no se infiere que un fallo de actualización haya escrito archivos. Los fallos de regresión correlacionados usan test_failed; no se autoriza reintento por el diagnóstico. Se conservan las protecciones de .16.


## Revisión de sesión y Michi Eyes (.18)

Los recibos de control eyes-stop con UUID válido se distinguen de los identificadores de captura; los identificadores históricos desconocidos siguen protegidos. Las imágenes reales conservan protección de integridad, consentimiento y no reenvío. Los diagnósticos de imagen incluyen una etapa de vocabulario fijo, sin contenido del DOM ni de la captura, también en una prueba aislada fuera de sesión; la causa del fallo real de transporte debe comprobarse con una captura nueva. El separador tipográfico entre título y descripción del plan no forma parte del trabajo literal. Un plan localmente aprobado con el mismo SHA256 permite apertura temporizada o reanudación de la pestaña existente, solo sin duplicados ni avisos previos y con nueva revisión visual. La primera aprobación de un plan o un plan cambiado sigue siendo manual. La ventana de revisión de captura usa el tema CAT QUEST. No se modifica la protección de pérdida de líneas.


## Recuperación de proyecto (.19)

La identidad de proyecto es el identificador exacto de la URL canónica /g/ de ChatGPT. Los chats independientes no comparten recuperación. El registro local dedicado a ClassProject permite consultar y apartar el siguiente generador registrado de otro chat del mismo proyecto, con SHA256 actual, último intento global, protecciones de Build y renombrado sin sobrescritura. No se trasladan ciclos, permisos ni instalaciones, ni se leen archivos arbitrarios. Las revisiones canceladas de un encargo pendiente que coincide literalmente con el plan aprobado pueden migrar al chat actual del mismo proyecto cuando el recibo anterior está resuelto y no existe aviso previo; se conserva el registro anterior y se requiere una captura y autorización nuevas. Las entregas históricas y las imágenes no se reenvían. No se modifica la política de publicación, merge ni actualización.


## Michi Eyes (.20)

El aviso previo a la selección de ventana en una sesión aprobada usa tres segundos cancelables. KDE conserva la selección manual; Start permite 300 segundos y distingue tiempo agotado, cancelación y rechazo/otro fallo del portal. La primera revisión de la ventana en sesión usa 15 segundos de vista visible y enfocada, pausa al interactuar o perder foco, descarta al ocultar, permite reanudar y mantiene la validación posterior de identidad, sesión y destino. Captura de pantalla completa y pruebas conservan confirmación manual. No se guardan tokens ni se automatiza el selector del portal. El compositor admite el formulario contenedor inequívoco, no el historial, y reconoce miniaturas remotas únicamente en tarjetas con control explícito de retirada. El adjunto se intenta una sola vez; el diagnóstico distingue el estado del selector o pegado sin emitir contenido privado. Se amplía la espera de evidencia a 30 segundos. La corrección del transporte debe validarse en Firefox real. No se amplían permisos ni se modifica la política de envío o publicación.


## Michi Validator y Michi Exec (.21)

El transcript semántico de la conversación vinculada clasifica las instrucciones nuevas y completas antes de pasar al host. Las anomalías se devuelven con códigos acotados y una única ventana CAT QUEST de advertencia por respuesta; los bloques válidos no producen un aviso del validador. Si el transcript no permite comprobar el cuerpo, se conserva el bloqueo; no se reconstruye Markdown fragmentado. Se mantiene la cola, el foco, la protección del borrador y la política de no repetir operaciones inciertas.

La base completa es obligatoria. Antes de preparar un commit, se comparan los documentos con los bytes de la base congelada. Las nuevas entradas históricas se permiten en el límite de la entrada más reciente. Los cambios en archivos existentes fuera del plan literal requieren declaración incluso para inserciones; los documentos nuevos conservan su flujo habitual. Para cambios de líneas existentes no cubiertos por una regla determinista, declarar tras BASE una directiva por cada diferencia exacta: `<<<EDIT docs/ruta.md inicio fin SHA256_antes SHA256_despues>>>`. Los intervalos son offsets de líneas base cero, fin exclusivo; hashes sobre bytes UTF-8 incluidos los saltos de línea. Una pérdida no declarada se rechaza, con rangos y hashes acotados. Las declaraciones no sustituyen la política de autorización ni las barreras de integridad. Los cambios no aditivos declarados y verificados del canal, bitácora o registro de decisiones se resaltan como HISTORIAL PROTEGIDO con 30 s cancelables; los demás cambios declarados admisibles también tienen 30 s; documentación ordinaria 15 s y encargo literal de plan 3 s. Se conserva la excepción expresa de simulación 2. El recibo distingue temporizador configurado, clic, modo manual, fallback y pausa/reanudación. No se autoriza una escritura solo por recibir un diagnóstico.

Michi Exec inicial tiene operaciones tipadas, no shell remoto. `<<<KIT-EXEC-STATUS>>>` consulta el registro propio. `<<<KIT-EXEC-PLAN PR-RECOVER HEAD>>>` devuelve un preflight de solo lectura de un Build registrado de la siguiente versión, con rama, padre, base, digest, rutas y PR existente. `<<<KIT-EXEC-APPLY TOKEN>>>` consume una autorización de revisión de diez minutos, vuelve a verificar, muestra aprobación local cancelable y crea o registra únicamente la PR de esa rama. Se bloquea si la base, head, instalador, alcance o estado cambian, si hay operaciones incompatibles, tablero ocupado o un proceso del usuario en el directorio reservado de Kit Local. El preflight informa presencia de procesos en los clones conocidos sin leer argumentos ni entorno; no deduce que un proceso vivo esté ocupado por su mera presencia. Se registra el intento antes de POST; un resultado incierto no se repite automáticamente. No hay merge, instalación, ejecución arbitraria, acceso directo a credenciales o root por este comando. La creación original de Build conserva su propia revisión y se registra. El aislamiento bwrap existente sigue siendo obligatorio para generación y pruebas. La .20 no puede ejecutar los nuevos comandos para recuperar su propia primera actualización a .21. No se afirma cobertura de comandos arbitrarios ni detección universal de procesos ajenos. Validar Firefox/KDE real, pausas y recuperación de PR antes del cierre.


## Michi Session y diagnóstico de portal (.22)

Un plan nuevo usa revisión de 30 s y confirmación de apertura de 3 s; un plan idéntico ya aprobado conserva la confirmación de 3 s. La excepción manual de simulación 2 se conserva. Las ventanas temporizadas exigen foco, permiten pausa, reanudación y cancelación. Se comprueban nuevamente main, texto del plan, equipo, tablero y chat entre revisión y apertura; los errores nativos de sesión se informan al chat vinculado incluso fuera de Doctor. Un lanzamiento incierto no debe repetirse a ciegas. El recibo de sesión distingue la aprobación efectiva de cada ventana.

`<<<KIT-DIAG-PORTAL>>>` consulta únicamente propiedades públicas ScreenCast: versión, soporte de ventanas y disponibilidad del protocolo de restauración. No solicita permisos, no guarda tokens, no abre una sesión de captura ni toma imágenes. El protocolo de restauración no certifica por sí solo la identidad de una ventana nueva; la selección inicial de ia-ag1 sigue siendo manual y la captura autorizada se reutiliza dentro de la sesión como antes. No se automatizan clics en KDE ni se retienen autorizaciones entre sesiones.

Para probar la recuperación real de PR de la .22 con la .21 instalada, cancelar la ventana Michi PR después de que Build publique la rama y registre su identidad; solicitar EXEC-STATUS y luego el preflight de recuperación de ese head. No fusionar ni instalar durante la comprobación. La candidata no modifica la política de PR ni el registro de la .21.


## Michi Exec y selección de sesión (.23)

Exec conserva la autorización de un solo uso y los controles anteriores. Tras consumirla, registra completed únicamente al verificar la PR y emitir un recibo independiente del token; uncertain indica que no se confirmó el resultado y prohíbe repetir a ciegas. Los registros consumed históricos no se reinterpretan. Los diagnósticos muestran categorías fijas de solicitudes, nunca su carga, y legacy cuando no existe registro. La selección de pestaña usa propietario D-Bus único, activa la ventana antes de pedir el cambio y comprueba la identidad antes y después; no repite el setter tras un fallo. Se mantiene la selección inicial manual del portal y no se instala una extensión permanente.

Prueba real de recuperación de rama sin PR pendiente: cancelar el diálogo de Michi PR de la próxima construcción y comprobar el preflight create antes de ejecutar. No fusionar durante la prueba.


## Michi PR (.24)

La fase PR de Build admite hasta 60 s de espera por una entrega en tránsito antes de cada preflight; los demás bloqueos conservan su precedencia y el cambio de chat detiene la espera. No cancela ni resuelve entregas, no relaja el control transaccional ni repite escrituras. Si la espera falla conserva la rama para recuperación explícita. El recibo Build conserva la categoría fija del bloqueo cuando vence la espera o se detecta incompatibilidad. Pruebas reales de recibos Exec .23 y concurrencia pendientes.


## Michi Eyes (.25)

Las capturas autónomas identifican selección inicial revisada o reutilización de la misma sesión y nodo PipeWire, sin publicar identificadores privados. Una sesión retenida incompleta o cambiada se rechaza antes de entregar imágenes; se revoca el permiso según el flujo existente. No certifica el título de la ventana desde el portal, ni guarda permisos entre sesiones ni automatiza la selección inicial. La validación real de los recibos queda pendiente.


## Michi Watchdog y sesión de desarrollo/diagnóstico (.26)

Candidata pendiente de validación real y revisión de Cat. En el menú contextual de la extensión, en el único chat vinculado y enfocado, JP puede iniciar una sesión de desarrollo/diagnóstico de hasta 60 min con umbral de 30 o 60 s, y autorizar la captura de esa pestaña. Si Doctor tiene sesión de trabajo activa, se vincula a esa sesión exacta. No abre agentes, no cambia el plan, no concede permiso de publicación, instalación, merge ni ejecución. Finalizar mediante el menú o el fin de sesión ordinario; cambio de vínculo y reinicio del monitor revocan. El reinicio de Firefox pierde la autorización en memoria; si queda la sesión anterior, finalizarla y autorizar una nueva desde el menú. Nunca restaurar automáticamente. La revocación impide nuevas capturas y entregas pendientes; una entrega ya reclamada puede estar en tránsito y no debe repetirse.

MutationObserver registra la evidencia de generación del turno nuevo en el documento, sin ejecutar nada ni aceptar historial. Se mantiene el preflight semántico, el foco, el editor vacío, la identidad del cuerpo y la comprobación de estabilidad. Si no se observó generación inequívoca, no se ejecuta el bloque. No afirmar que todos los cambios de DOM estén cubiertos.

Watchdog comprueba estado registrado de solicitudes, descargas, asistentes, revisiones, entregas, diálogo local y tablero de fase 0 leído recientemente. Una operación activa reinicia el contador; un estado desconocido aplaza el aviso. Una cola pausada sin actividad puede recibir el aviso por la vía aislada, sin desbloquearla. El aviso no certifica ausencia de todos los procesos del sistema ni que el comando anterior no se ejecutó. Persiste un único aviso por turno y chat, no responde a sus propios diagnósticos. No reintenta imágenes ni modifica entregas inciertas. Solo captura JPEG de la pestaña exacta (activeTab mediante gesto de JP; Firefox compatible) con comprobaciones antes/después; si no puede verificar la captura, envía texto. Sin permiso de todas las URLs. Si la entrega de imagen falla, conservar evidencia y revisar manualmente. No hay captura automática de pantalla completa. No se captura un borrador ni otro chat. El menú “Solicitar informe de cola” es la vía local independiente del autocopiado, incluso fuera de sesión, sin resolver estados automáticamente.

Pruebas focalizadas incluidas en test_update.py: falta validar transporte, captura real, detección de respuestas rápidas y arranque/cierre de sesión en Firefox/KDE. La simulación y las pruebas previas no se sustituyen por esta candidata.


## .27: estado Watchdog y recuperación

El distintivo muestra WD mientras coincidan la autorización nativa y la sesión local del navegador, WD… durante espera y WD! en incidencias; el tooltip conserva el estado operativo. No se restaura una autorización perdida al recargar Firefox. El cierre de sesión revoca en la misma transacción los avisos Watchdog pendientes y sus permisos de imagen, conserva bytes e historial, y no resuelve envíos inciertos o en tránsito. `<<<KIT-DIAG-WATCHDOG>>>` consulta el estado y los permisos de imagen del chat vinculado sin revelar identificadores ni contenido. Puede circular por el carril de diagnóstico si la cola ordinaria está pausada.

Las pruebas focalizadas usan SQLite temporal y el mismo transporte nativo del menú de recuperación, verifican aislamiento de otros chats, revocación, y las funciones de distintivo y menú con Node. No simulan consentimiento ni certifican el clic real de Firefox, la apariencia real del distintivo o la revisión independiente.


## .28: diagnóstico y recuperación de PR

Michi PR/Exec conserva los preflight completos, la revisión, la identidad de rama y base, los bloqueos, el token de un solo uso y el registro previo al POST. Los preflight de lectura esperan una entrega reclamada hasta el límite existente y pueden repetir **una sola vez** el snapshot completo ante fallo transitorio de lectura reconocido o entrega reclamada; comprueban otra vez el vínculo, agentes y estado. Los cambios de identidad y demás bloqueos no se reintentan. Nunca se reintenta automáticamente el POST, merge ni instalación. El diagnóstico identifica etapa, categoría fija, código HTTP o de retorno acotado y estado local de intento, sin texto bruto, credenciales ni contenido de chats. Un token incierto no se reutiliza. Las pruebas son simuladas, no certifican la causa exacta de los fallos .27 ni la creación real de una PR con .28 hasta el próximo Build.


## .29: inserciones documentales verificables

Permite a Kit insertar texto nuevo en documentos Markdown extensos existentes sin reescribir el archivo completo en el chat ni recurrir a intervenciones manuales. `<<<KIT-READ>>>` incluye ahora `SHA256: <64hex>` con el hash exacto del archivo completo en `main` (incluso cuando se solicita un rango `#L1-L40`), para preparar la inserción sobre la base verificada.

### Sintaxis

Dentro de un bloque `<<<COMMIT kit: ...` con `<<<BASE <sha40>` obligatorio:

```text
<<<COMMIT kit: mensaje del commit
<<<BASE <sha40_de_main>
<<<INSERTAR docs/ruta/archivo.md <sha256_original_64hex> <ANTES|DESPUES>
<<<ANCLA
<una o más líneas exactas contiguas del documento original>
>>>FIN-ANCLA
<<<CONTENIDO
<una o más líneas nuevas a insertar>
>>>FIN
```

Puede combinarse en el mismo commit con `<<<ARCHIVO` y `<<<MOVER` para rutas distintas; nunca sobre la misma ruta ni mezclado con `<<<EDIT` sobre la ruta insertada.

### Validaciones, límites y flujo de publicación

- **Base y archivo original:** comprueba `BASE == main` actual y el `SHA256` exacto de los bytes UTF-8 del blob en ese commit.
- **Rutas permitidas:** únicamente archivos regulares `.md` dentro de `docs/` (sin `.`, `..`, `.git` ni enlaces simbólicos). No amplía permisos de Firefox ni habilita ejecución arbitraria.
- **Ancla inequívoca:** entre 1 y 50 líneas (máximo 16 KiB) con al menos una línea no vacía; debe coincidir exactamente una vez en el documento original.
- **Límites y formato:** máximo 20 inserciones por bloque; archivo original y reconstruido <= 512 KiB y <= 6000 líneas; UTF-8 estricto con saltos LF, único `\n` final, sin `\r`, `\x00` ni líneas `>>>FIN`.
- **No duplicados y preservación íntegra:** rechaza rutas repetidas, contenido exacto ya presente en el documento y cualquier discrepancia. Reconstruye internamente el archivo completo en memoria, verifica que todas las líneas originales permanecen intactas y que todos los hunks son estrictamente aditivos, entrega el archivo reconstruido al flujo existente de `Michi Validator` y `kit-aplicar.py`, y vuelve a comprobar byte a byte el archivo escrito en el commit temporal.
- **Revisión y temporizadores:** conserva el diff completo en la ventana de confirmación y las políticas vigentes: 15 s para inserciones históricas implícitas en el límite superior (`docs/04-bitacora-y-traspaso.md`, `docs/03-registro-de-decisiones.md`, canales), 30 s con advertencia `HISTORIAL PROTEGIDO` para inserciones no implícitas en archivos protegidos, 30 s para cambios verificados en otros documentos existentes, 3 s para encargo literal de plan aprobado y modo manual en Simulación 2.

### Recuperación ante rechazos

Los rechazos detienen la preparación antes de iniciar `push` y devuelven un código acotado sin exponer contenido privado:

- `BASE_MISMATCH` / `INVALID_BASE`: volver a leer `main` con `<<<KIT-READ>>>` y regenerar el bloque con el `BASE` y `SHA256` actuales.
- `INSERT_HASH_MISMATCH`: el archivo cambió o el hash no corresponde al archivo completo en `main`; releer con `<<<KIT-READ>>>` y usar el `SHA256:` devuelto.
- `ANCHOR_NOT_FOUND` / `AMBIGUOUS_ANCHOR`: ampliar o corregir las líneas de `<<<ANCLA` usando líneas exactas contiguas hasta lograr una única coincidencia.
- `DUPLICATE_INSERTION` / `DUPLICATE_TARGET`: comprobar `main` para confirmar si la entrada ya fue publicada y evitar repetir rutas en el mismo bloque.
- `INVALID_ROUTE` / `INSERT_MISSING_FILE`: usar una ruta Markdown autorizada existente en `docs/`; para archivos nuevos usar `<<<ARCHIVO`.
- `INSERT_FORMAT_UNSUPPORTED` / `CONTENT_LIMIT`: revisar saltos de línea finales (sin líneas vacías sobrantes al insertar al final del archivo) o el límite de tamaño/líneas.

Las pruebas automatizadas de `.29` en `test_update.py` validan documentos extensos, anclas ambiguas, rutas prohibidas, duplicados, reconstrucción e integración offline con repositorios Git temporales, `kit-aplicar.py` y Node; no certifican la interacción DOM real en Firefox/KDE hasta la revisión y prueba real posterior al merge.


## .30: cierre de autonomía y compatibilidad directa desde .28

Candidata instalable directamente desde `.28` (`0.3.0-pre2.36.30`, extensión `0.3.36.30`, siguiente generador `.31`). Conserva íntegramente las inserciones documentales verificables de `.29` y todas las barreras y pruebas de `.28` y `.29`.

### Compatibilidad del paquete aislado (.28 → .30)

- El actualizador `.28` extrae únicamente tres archivos (`kit-local.py`, `test_stability.py`, `test_update.py`) en un directorio temporal aislado con `bubblewrap` sin red, sin `HOME` ni repositorio anfitrión. En `.29`, las 9 pruebas de `Michi29Inserts` fallaban en ese paquete por leer `../kit-aplicar.py` y los archivos Firefox sueltos del árbol del repo.
- En `.30`, `Michi29Inserts` utiliza el motor real `tools/kit-aplicar.py` y verifica sincronía byte a byte de los 4 archivos Firefox cuando corre en el repositorio completo; cuando corre en el paquete aislado de 3 archivos, materializa una réplica exacta del contrato de `kit-aplicar.py` en el directorio temporal y verifica `FIREFOX_FILES` embebido mediante `update_inspect`, `compile` y `node --check`, sin omitir pruebas ni reducir cobertura.
- `reload_handshake` en `kit-firefox-host.py` admite saltos estrictamente posteriores (p. ej. `0.3.36.28 → 0.3.36.30`) manteniendo la garantía de un solo uso y rechazando reinstalaciones o retrocesos. La recarga automática de la extensión tras instalar desde `.28` debe verificarse en Firefox real (si la extensión no se recarga automáticamente, recargar manualmente en `about:debugging`).

### Reutilización segura de agente libre (`ia-ag1`)

- En sesiones ordinarias (`<<<KIT-SESSION>>>`), cuando `ia-ag1` ya está abierta y libre y existe un plan de hoy nuevo o ampliado, Kit Local permite reutilizar la instancia existente sin cerrar Konsole ni abrir duplicados.
- Verificaciones obligatorias antes y durante la aprobación: fase 0 inequívoca, equipo exacto (`{'ia-ag1'}`), tablero sin encargos `En curso`, contexto válido (`nuevo`/`continuar`), identidad D-Bus única (`eyes_identity()`) y propietario perteneciente al proceso `konsole`.
- Flujo de confirmación: revisión del plan (30 s cancelables, foco obligatorio) → re-verificación de `main`, plan, tablero e identidad → confirmación de reutilización (3 s cancelables, foco obligatorio) → re-verificación final.
- **Revocación previa obligatoria:** al activar el nuevo plan se revocan atómicamente todas las autorizaciones del plan anterior (`AUTO_EYES` y token de restauración en memoria, `eyes_auto_lease`/`eyes_auto_meta`, Watchdog, `dispatch_review` previos, `download_cycle`/`download_arm`). Conflictos de equipo, tableros ocupados, identidades inválidas o cambios concurrentes detienen con `SESSION_CONFLICT`, `SESSION_BUSY` o `SESSION_CHANGED`. Simulación 1 y 2 conservan sus restricciones anteriores.

### Michi Eyes: reutilización de sesión y retorno seguro al selector

- Para sesiones de captura de ventana (`source_type=2`) en portales `org.freedesktop.portal.ScreenCast` v4+, `SelectSources` utiliza `persist_mode=1` (ámbito de aplicación, nunca persistencia permanente `2`, nunca escritorio completo `1`).
- **Reutilización autorizada:** mientras la misma sesión D-Bus y el mismo nodo PipeWire sigan vivos (`michi25_portal_evidence == 'reused'`), Michi Eyes continúa reutilizándolos sin reabrir el selector ni repetir `eyes_preview`, comprobando `eyes_identity()` y `eyes_verify_tab()`.
- **Preservación temporal del token y límite de identidad entre sesiones:** si la sesión PipeWire retenida falla (`CAPTURE_PORTAL`), `eyes_portal_capture` cierra el handle dañado y conserva temporalmente en memoria únicamente la evidencia del portal (`restore_token`, `stream_id`, `portal_version`, `source_type=2`, `identity_guaranteed`) mientras exista autorización vigente (nunca en SQLite, disco, logs ni mensajes). Sin embargo, en `org.freedesktop.portal.ScreenCast`, `id` y `mapping_id` **no garantizan identidad persistente de ventana entre sesiones distintas** (pueden colisionar entre ventanas diferentes, `identity_guaranteed=false`), por lo que **no se aceptan como prueba suficiente** para entregar imágenes automáticamente tras una caída de sesión.
- **Retorno obligatorio al selector (sin deadlock de diálogos):** ante cualquier restauración cuya identidad persistente no pueda demostrarse, Michi Eyes revoca atómicamente el token y leases (`eyes_auto_close`), libera `dialog.lock` antes de mostrar el diálogo manual (`timed_dialog(..., manual=True)` bajo `@gui_guard`) para evitar bloqueos mutuos, exige selección manual de `ia-ag1 — Konsole` y nueva revisión visual obligatoria (`eyes_preview`) antes de entregar imágenes. Si caducó la autorización, fue revocada o cambió la identidad de Konsole, revoca y detiene sin abrir el selector ni entregar imágenes. Nunca se simulan clics ni se amplían permisos.

### PR de agentes: registro, revisión explícita y fusión controlada

Comandos nativos exclusivos del chat vinculado (rechazados por portapapeles):

- `<<<KIT-AGENT-PR-REVIEW NUM HEAD BASE>>>`: consulta GitHub y Git local de solo lectura; separa explícitamente tres referencias:
  1. **`BASE` (`main` actual verificado):** debe coincidir con `refs/heads/main` remoto y local.
  2. **`base.sha` informada por GitHub en `/pulls/{num}`:** puede permanecer en el commit de creación de la PR (p. ej. `61a600ee...`) mientras `main` ya avanzó administrativamente (p. ej. `bd45e784...`). Se comprueba criptográficamente que `merge-base <= base.sha <= BASE` y `merge-base <= HEAD`; cualquier `base.sha` ajena al historial permitido o anterior al ancestro común se rechaza con `base_outside_history`. El flujo estricto de Michi Build (`michi_pr_validate`) conserva intacta su exigencia `base.sha == base`.
  3. **Ancestro común (`merge-base`):** calculado con `git merge-base BASE HEAD`.
  - Si `main` recibió commits posteriores a `merge-base`, verifica que todos toquen exclusivamente rutas administrativas (`docs/comunicaciones/privado/` y `docs/04-bitacora-y-traspaso.md`) sin solapamiento con la PR, calcula el diff de la PR contra `merge-base` y comprueba conflictos y árbol resultante esperado en memoria (`git merge-tree --write-tree BASE HEAD`). Cualquier cambio relevante en `main` se rechaza con `main_non_admin_changes`, y cualquier conflicto con `merge_conflict`.
  - Verifica rama de agente permitida en fase vigente (`ia-ag1/<slug>`), `head`, `ls-remote`, alcance estricto por rol (`services/motor/`, `tools/`, `content/` para `ia`; nunca `docs/`, `..`, `.git`, symlinks ni submódulos), integridad/sincronía de `FIREFOX_FILES` si toca `tools/kit-local/`, reglas de GitHub (`mergeable=true`, `mergeable_state=clean`) y check-runs/statuses (`checks_failed` / `checks_pending`).
  - Calcula `Tree-SHA256` vinculando los blobs de la PR, `merge-base`, `BASE`, el resumen de cambios administrativos y el árbol esperado tras fusión; registra `state='reviewed'` en `michi30_agent_pr` **sin modificar ni fusionar ninguna rama** y devuelve la firma exacta para fusión.
- `<<<KIT-AGENT-PR-MERGE NUM HEAD BASE TREE_SHA256>>>`: exige registro previo exacto en `state='reviewed'` (bloquea `pr_not_reviewed` y cualquier cambio posterior de `head`, `BASE`, `merge-base`, árbol esperado o `Tree-SHA256`), realiza doble verificación antes y después de confirmación cancelable de 15 s con foco obligatorio, marca `state='merging'` antes del único `PUT /pulls/{num}/merge`, verifica remotamente `merged`, ancestro de `main`, padres exactos `[BASE, HEAD]` (`parents_changed`) y árbol resultante `merged^{tree} == expected_tree` (`tree_mismatch`), y jamás repite una escritura cuyo resultado quedó incierto (`prior_uncertain`).
- **Límite de atomicidad de la API de GitHub:** `PUT /pulls/{num}/merge` fija `sha=HEAD`, pero GitHub no ofrece fijación atómica de la punta de `main`. Las verificaciones previas reducen la ventana y la comprobación posterior de padres y árbol detecta anomalías, pero **una comprobación posterior no garantiza ausencia de carreras concurrentes**; ante cualquier discrepancia o resultado incierto, se detiene sin reintentar y exige revisión manual.
- Estado de PR de agentes expuesto en solo lectura mediante `<<<KIT-OP-STATUS>>>` y `<<<KIT-DIAG-MERGE>>>`.

### Michi Watchdog autónomo (solo metadatos)

Comandos nativos exclusivos del chat vinculado (rechazados por portapapeles; admitidos incluso con la cola ordinaria en pausa):

```text
<<<KIT-WATCHDOG-START desarrollo 30>>>
<<<KIT-WATCHDOG-START desarrollo 60>>>
<<<KIT-WATCHDOG-START trabajo 30>>>
<<<KIT-WATCHDOG-START trabajo 60>>>
<<<KIT-WATCHDOG-STOP>>>
```

- **Modalidad `desarrollo` (`development`):** permite a Kit activar supervisión de metadatos con umbral de `30 s` o `60 s` (caducidad máxima de `60 min`, sin renovación automática mientras haya una sesión activa) **sin exigir Michi Doctor ni Michi Eyes activos**. Se rechaza si hay una sesión Doctor activa (`doctor_active`, en cuyo caso debe usarse `trabajo`).
- **Modalidad `trabajo` (`work`):** exige una sesión Doctor activa (`doctor_required` si no existe) y queda vinculada a su `scope` exacto; se revoca automáticamente al finalizar la sesión o cambiar de plan.
- **Sin permisos de captura visual:** la activación por Kit fija `source='kit'` y `capture_allowed=false`. Ni la extensión de Firefox llama a `captureVisibleTab` ni el host nativo admite imágenes en `watchdogEmit` bajo estas sesiones; cualquier captura visual sigue requiriendo consentimiento local independiente (Michi Eyes o menú contextual local de Firefox).
- **Notificaciones automáticas y cancelación local:** toda activación, rechazo o desactivación informa por el carril independiente (`watchdog-status-*`) el estado, modalidad, caducidad y motivo exacto (`kit_start`, `kit_stop`, `local_cancel`, `expired`, `session_ended`, `doctor_started`, `plan_change`, `monitor_restart`). JP puede cancelar localmente en cualquier momento desde el menú contextual de la extensión (`Finalizar sesión desarrollo/diagnóstico`); cambio de vínculo, reinicio del monitor y fin de sesión revocan atómicamente conservando evidencia y sin alterar entregas inciertas o en tránsito.
- `<<<KIT-DIAG-WATCHDOG>>>` conserva todos los campos previos y expone además `mode`, `seconds`, `source`, `capture_allowed`, `expires_at`, `remaining_seconds` y `last_event`.

### Recuperación independiente de comunicaciones (supervisión de colas bloqueadas)

- **Detección automática fuera de la cola ordinaria:** `michi30_queue_supervise()` supervisa periódicamente en el monitor local (sin depender de la cola ordinaria, sin exigir Doctor ni Eyes, sin permisos visuales y sin requerir red/GitHub) las entregas bloqueantes (`blocked` o `uncertain` no auxiliares, p. ej. un aviso `dispatch-*` bloqueado que retiene avisos `started-*`/finalización, o una entrega de texto recibida en ChatGPT que quedó `uncertain`).
- **Canal independiente limitado al chat vinculado:** tras un margen inicial acotado (`20 s`, para permitir reconciliación ordinaria si Firefox tiene foco), encola un informe de cola acotado (`queue-report-*`, solo metadatos del chat vinculado: IDs, estados, tipo texto/imagen, conteo de entregas pendientes conservadas, estado sanitario de consulta remota si hubo interrupción/recuperación DNS, y conteo de otros chats sin URLs ni contenido) que circula por `queue_lane` mientras la cola ordinaria permanece pausada.
- **Resoluciones mientras la cola está pausada:** la extensión admite la recepción y envío nativo de `<<<KIT-DELIVERY-RESOLVE <report_id> <job_id> <submitted|cancelled|retry> >>>`, `<<<KIT-DELIVERY-STATUS>>>`, `<<<KIT-DIAG-WATCHDOG>>>`, `<<<KIT-WATCHDOG-START ...>>>` y `<<<KIT-WATCHDOG-STOP>>>` aun con la cola pausada.
- **Garantías de seguridad y anti-tormenta:** aparecer en el informe nunca marca una entrega como `submitted`; nunca se reenvían instrucciones a agentes automáticamente; las entregas pendientes (`started-*`, finalizaciones, `poll-recovered-*`) se conservan intactas; jamás se modifican otras conversaciones; los informes caducan a los 15 minutos y no se duplican mientras haya uno pendiente o vigente; ante caducidad en inactividad prolongada se aplica cooldown de 15 min y tope de 3 informes automáticos por misma firma de bloqueo; un fallo del propio `queue-report-*` nunca dispara bucles de recuperación.

### Diagnóstico, supervisión fuera de sesión, espera acotada y recuperación de un solo uso

- **Supervisión fuera de Doctor y Eyes:** `flow_tick()` supervisa flujos autorizados aunque Doctor y Eyes estén inactivos, sin conceder permisos de captura. Informa automáticamente una sola vez por evento: bloqueos sostenidos por barrera concreta (`flow-blocked-*` tras 15 s), expiraciones de flujos `pending` (> 900 s, `flow-expired-*`) y aperturas `launched` sin arranque confirmado (> 45 s, `flow-stalled-*`, `write_started=null`, no recuperable a ciegas).
- **Barreras concretas:** los diagnósticos identifican la barrera exacta (`delivery_claimed`, `outgoing_active`, `doctor_active`, `eyes_active`, `dispatch_active`, `gui_busy`, `publication_uncertain`, `install_lock_busy`, `flow_lock_busy`, `package_missing`, `package_tampered`, `binding_changed`, `flow_expired`, `launch_stalled`, `checks_failed`, `checks_pending`, `pr_not_reviewed`, `role_scope_denied`, `agent_not_allowed`, `main_non_admin_changes`, `merge_conflict`, `prior_uncertain`, `restore_unverifiable`, etc.) en lugar de limitarse a `reason: unknown`.
- **Espera acotada ante entregas en tránsito:** durante comprobaciones previas de lectura (`flow_execute`, `update_idle`, `michi30_agent_pr_review`, `michi30_agent_pr_merge`, `michi30_recover_flow`), si la única barrera es `delivery_claimed` (p. ej. un recibo de diagnóstico en tránsito), espera de manera acotada hasta 12 s y re-verifica todas las barreras y el chat vinculado; cualquier otra barrera detiene inmediatamente sin alterar entregas.
- **Recuperación explícita de un solo uso:** `<<<KIT-RECOVER-FLOW <flow_id> <recovery_id_32hex> >>>` (solo transporte nativo vinculado). Solo se emite `recovery_id` cuando un intento se detuvo inequívocamente antes de pruebas y escrituras (`tests_started=false`, `write_started=false`, etapa en `preflight`/`package`/`test_approval`/`launch_blocked` y motivo concreto conocido). Consume el token atómicamente (`recovered=1`), reprograma una única apertura del asistente conservando todas las pruebas y confirmaciones locales, y rechaza reintentos duplicados (`recovery_already_used`) o intentos posteriores a pruebas/escrituras o de resultado incierto (`attempt_not_recoverable`).

### Validación real pendiente tras revisión y fusión

Las pruebas automatizadas (en repositorio completo y en paquete aislado de 3 archivos con `bubblewrap`) no sustituyen la validación real en escritorio KDE/Firefox:
1. Revisar y fusionar la PR #30 (sin fusionar desde el agente).
2. Instalar `.30` directamente desde `.28` mediante `update-install` / `update-install-gui` y comprobar `desktop-check`, versión `0.3.36.30` en Firefox y `<<<KIT-ROUNDTRIP-TEST>>>`.
3. Verificar en KDE/Firefox real: reutilización de `ia-ag1` libre con un plan nuevo, recuperación real de `persist_mode=1` / `restore_token` ante cierre del stream PipeWire en portal KDE v6 (y retorno al selector si no es verificable), revisión y fusión real de una PR de agente con commits administrativos posteriores en `main`, activación/desactivación de Watchdog en modalidades `desarrollo`/`trabajo` sin captura visual y entrega/resolución real de un informe de cola automático en `queue_lane`.


## .31: Michi Voice entre escritorios virtuales

Con comunicaciones pendientes en el chat vinculado, la extensión pide una comprobación acotada a KWin. Solo si una única ventana normal de Firefox está comprobablemente en otro escritorio virtual, el monitor solicita la frase fija «Kit Local tiene comunicaciones pendientes. Cambia a su escritorio cuando puedas», usando la voz y volumen existentes (sin abrir diálogos). No transmite títulos, capturas ni identificadores de escritorios. Una entrega/episodio no repite el aviso mientras siga fuera; existe además un intervalo mínimo global de 120 s. Sin trabajo pendiente, ante pantalla bloqueada o identidad ambigua no se fuerza el foco ni se anuncia un escritorio no comprobado. La entrega conserva la comprobación de foco real y de editor. Dentro del mismo escritorio se conservan los umbrales de inactividad de 15/30 s; KWin verifica nuevamente escritorio y actividad antes de activar la única ventana Firefox, sin cambiar de escritorio ni mover ventanas. Si hay varias ventanas Firefox o la API no es verificable, el usuario debe volver al chat. La prueba de JavaScript usa objetos simulados, no certifica la respuesta real de KWin/DBus ni la reproducción audible. Validar en KDE real con dos escritorios, sin comunicaciones pendientes, con entrega pendiente, retorno al mismo escritorio, pantalla bloqueada, varias ventanas y voz desactivada. No se implementa autonomía completa entre escritorios, cierre de agentes ni selección automática KDE en esta versión.

Revision de foco de .31: el retorno pasivo verifica editor vacio y trabajo exacto, rechaza imagenes/cola pausada; se conserva el retorno del mismo escritorio para un bloque DOM nuevo verificado. El host y monitor comprueban modo, alcance, trabajo pendiente y bloqueo de dialogos. KWin comprueba escritorio y actividad en el mismo script que activa la ventana, y no activa desde una ventana especial o a pantalla completa. El fallback Konsole sigue limitado a la identidad registrada. Ante cambios o incertidumbre no se fuerza el foco. Pruebas KDE reales pendientes.


### .31: revisión controlada de una candidata publicada

Michi Revision automatiza el caso de una PR ya abierta de la siguiente versión registrada por Michi Build. Con un ciclo de descarga vigente, `KIT-REVISION-PREPARE NUM HEAD BASE SHA256_INSTALADOR SHA256_GENERADOR` valida PR, registro, base, HEAD y alcance, solicita revisión local cancelable de 15 s y aparta únicamente el generador anterior verificado y finalizado sin sobrescribirlo. El comando no modifica Git. Luego `KIT-DOWNLOAD` usa el nombre habitual y SHA256 exacto del generador aprobado; la descarga consume un intento del mismo ciclo. El generador recibe como `--source` y `--bundle` la candidata revisada (misma versión siguiente), no main. Mantiene el contrato `--out`, los ocho archivos existentes, el aislamiento bubblewrap y la revisión de diff; pruebas completas y paquete aislado de tres archivos, sintaxis Node. Se publica solo un commit de avance directo, nunca force-push sobre una rama existente. Verifica bytes del commit, HEAD, base, alcance, ciclo, chat y registro antes de publicar. Guarda intención antes del único push; registra el nuevo HEAD en la PR local tras verificar GitHub y conserva el registro anterior como superseded. Requiere otro KIT-MERGE con el nuevo HEAD y SHA256. `KIT-REVISION-STATUS` consulta hasta ocho intentos del chat; `KIT-REVISION-RECONCILE SHA256_GENERADOR` registra únicamente una escritura ya confirmada del HEAD exacto con intención previa, nunca repite un push. Un plan vencido, cancelado, revocado o con base cambiada no autoriza escritura. La cadena se limita a 20 commits lineales, cada uno dentro del alcance. No habilita scripts arbitrarios, shell remoto, credenciales en sandbox, lectura de HOME, red ni acceso a la sesión gráfica. El siguiente Build entrega además conteos de pruebas informados por las suites y verifica bytes después de probar. La ejecución real de la nueva revisión queda pendiente de prueba tras instalar .31.


## .32 — Michi Focus (candidata)

Corrige la omisión de la propiedad escribible `workspace.activeWindow` cuando KWin no ofrece `activateWindow` como método. Conserva los controles de identidad única, mismo escritorio y actividad, ventana normal, ausencia de pantalla completa, autorización, editor e inactividad; no cambia de escritorio. El resultado D-Bus incluye una categoría acotada de activación, diferenciando foco observado, solicitud no confirmada, rechazo del guard y error. `KIT-DIAG-FOCUS` consulta configuración, conteos de cola del chat vinculado y último resultado de activación (no historial de ventanas, credenciales ni comandos). El diagnóstico usa la cola ordinaria: no soluciona por sí solo una cola pausada. La ausencia de registro no demuestra que no haya habido comunicaciones. Conserva los tiempos y permisos de .31; no habilita ejecución general ni restaura autorizaciones. Requiere pruebas reales de KWin y validación de Michi Revision; las pruebas simuladas no demuestran que el foco haya cambiado en la laptop.


## .33 — Michi Exec Lab (candidata)

`KIT-EXEC-LAB COMMIT NONCE ARGUMENTOS_BASE64URL`: argv JSON (1–24 argumentos, sin NUL, hasta 3072 bytes decodificados), SHA exacto de main y nonce de 32 caracteres hexadecimales. Exclusivo del transporte nativo y chat vinculado; registra el nonce antes del diálogo local cancelable de 15 s, sin repetirlo después de fallo, reinicio o cambio de chat. Refresca únicamente ClassProject main con el mecanismo existente, exige el commit exacto y prepara un archivo tar acotado sin enlaces ni rutas ascendentes. Ejecuta el argv dentro de bubblewrap, sin red, HOME real, sesión gráfica, credenciales Git ni bind de escritura al host. Copia temporal de proyecto y /tmp en tmpfs acotados; límites de tiempo, CPU, memoria virtual y tamaño de archivo, más un servicio de usuario transitorio con límites agregados de memoria, tareas y CPU. No hay ejecución alternativa si systemd o bubblewrap rechazan la operación. Devuelve código de salida y hasta 8192 bytes, marcados como datos, nunca comandos para ejecutar. No modifica main ni el árbol de trabajo real: aplicar reparaciones persistentes sigue requiriendo Build/PR/Update. Si falta aislamiento, no se ejecuta fuera de él. No es una shell remota del host, ni ofrece acceso a dependencias no instaladas, red o comandos de administración. `KIT-DIAG-LOCAL` aporta estado del servicio, Wayland/D-Bus, dependencias, cola y registros de laboratorio del chat actual, sin rutas, entorno bruto ni credenciales. Ambos usan la cola ordinaria. Pendiente prueba real de los límites y ejecución en KDE; las pruebas unitarias no prueban que bubblewrap funcione en la laptop.


## .34 — Michi Exec Local (candidata)

`KIT-DIAG-LOCAL` añade integridad y permisos de los cuatro componentes instalados del puente, y estado de PipeWire, PipeWire Pulse y WirePlumber. Solo devuelve categorías; no lee contenido de archivos ajenos ni expone logs brutos. `KIT-LOCAL-FIX-MODE COMPONENTE NONCE` admite únicamente native-host, manifest, content o background. Verifica vínculo y exclusiones de operaciones, reserva el nonce una sola vez, compara los bytes con los incorporados al instalador y solo corrige el modo fijo de instalación si es incorrecto, tras diálogo cancelable de 15 s. Abre directorios y archivo con O_NOFOLLOW y verifica propietario, tipo y enlace único. No restaura contenido alterado, no crea componentes faltantes, no ejecuta shell del host, no reinicia servicios, no cambia entregas ni Git. Un archivo sano produce no_change sin escritura. Las solicitudes interrumpidas no se repiten. Las reparaciones persistentes de código siguen el flujo Build/PR/Update. Pendiente validación real de los nuevos diagnósticos y de los límites del laboratorio; no se provocará corrupción de producción para probar la reparación.


## .35 — Continuidad Watchdog (candidata)

Desde .35, una actualización gráfica revisada y registrada por Michi Merge puede suspender una autorización Watchdog de desarrollo emitida por Kit, exclusivamente de metadatos, después de detener el monitor. El monitor nuevo acepta un traspaso una sola vez si coincide el SHA256 instalado, versión, vínculo, arranque, autorización y vencimiento. Revoca siempre las autorizaciones activas y los avisos antiguos. Solo reanuda después de instalación y recarga verificadas y recibos entregados, con identidad de lease nueva y vencimiento original. Límite de transición 600 s; cancelación, desvinculación, nueva autorización, fin de sesión, expiración, rollback o reinicio adicional impiden reanudación. No conserva autorizaciones visuales ni modalidad trabajo. .34 no prepara el marcador, por lo que la actualización inicial a .35 aún requiere reactivar Watchdog; la prueba real será .35 a una versión posterior compatible.


## .36 — Carril de metadatos independiente (candidata)

Los recibos de texto con identificador exacto queue-report (32 hex), queue-resolution (64 hex) o michi-query (32 hex), sin imagen asociada, no bloquean el orden normal si quedan uncertain o blocked. No se cambian sus estados, contenido ni evidencia; no se reintentan automáticamente. Los nuevos diagnósticos de solo lectura pueden circular por el carril independiente aunque una entrega ordinaria bloquee la cola. Una entrega claimed sigue bloqueando globalmente; las entregas ordinarias inciertas conservan la barrera, orden, revisión explícita y aislamiento entre chats. Se alinea la comprobación pasiva de foco y supervisión de cola; no se amplía la autorización visual. Se conserva el mecanismo de traspaso Watchdog de .35, pendiente de prueba real .35 a .36.


## .37 — Diagnóstico y arranque acotado de audio (candidata)

KIT-DIAG-LOCAL añade conectividad del núcleo PipeWire y servidor Pulse mediante pw-cli info 0 y pactl info, exclusivamente si el servicio correspondiente está activo. Devuelve solo categorías; descarta salidas. No demuestra que un flujo de captura concreto funcione. KIT-AUDIO-START SERVICIO NONCE admite únicamente pipewire, pipewire-pulse o wireplumber. Transporte nativo vinculado, nonce de un solo uso, guardas de Doctor/Eyes/dispatch/entregas y flujo, confirmación cancelable de 15 s, relectura de estado y LoadState=loaded. Solo solicita start de una unidad inactiva o fallida, con job-mode=fail; nunca restart, stop, reset-failed, root o cambio de configuración. systemd puede iniciar dependencias. Un servicio activo produce no_change. Verifica is-active después; timeout o resultado dudoso se conserva como unconfirmed, sin reintento automático. No autoriza captura ni repara por sí solo un flujo roto de Eyes. No se provocará una caída real para probarlo.


## .38 — Reintento acotado del flujo PipeWire de Eyes (candidata)

Si una captura de ventana retenida no inicia GStreamer o no entrega una muestra, se permite un único reintento con nuevo descriptor remoto y pipeline en la misma sesión y nodo del portal. Solo si es el objeto de la autorización Eyes vigente, coinciden identidad de Konsole y pestaña verificada y se vuelve a comprobar antes y después. No se reintentan errores D-Bus, primeras capturas, captura de pantalla ni restauraciones entre sesiones. No se abre selector ni se reinicia servicio por el reintento. Si falla, se conserva la ruta previa de restauración verificable o selección manual, sin entregar imagen tras revocación. El recibo de captura distingue reintento exitoso. Las pruebas simuladas no certifican recuperación en KDE real.


## .39 — Michi Exec Diagnostics (candidata)

KIT-EXEC-DIAG admite hasta cuatro claves distintas separadas por comas, exclusivamente mediante transporte nativo vinculado. Catálogo: unit:kit-local, unit:pipewire, unit:pipewire-pulse, unit:wireplumber, unit:xdg-desktop-portal, unit:xdg-desktop-portal-kde, unit:plasma-kwin_wayland; pkg:firefox, pkg:kwin, pkg:plasma-workspace, pkg:pipewire, pkg:pipewire-pulse, pkg:wireplumber, pkg:xdg-desktop-portal, pkg:xdg-desktop-portal-kde, pkg:gst-plugin-pipewire, pkg:python, pkg:python-dbus, pkg:python-gobject, pkg:gstreamer, pkg:bubblewrap, pkg:systemd, pkg:git, pkg:github-cli, pkg:nodejs, pkg:konsole; disk:kit. Las consultas son de solo lectura: propiedades systemd acotadas, versión de paquete con formato estricto o statvfs del directorio Kit. Comandos y argumentos fijos, rutas de ejecutables fijas de Arch, timeout por comando 4 s, sin shell, journal, rutas elegidas por Kit ni salida libre. Verifica vínculo antes de cada consulta y del recibo; devuelve categorías y valores estructurados, no stderr. No cambia servicios, Git, entregas ni permisos. No es ejecución general de comandos del host.

Revisión de .39: las consultas de unidad devuelven unconfirmed si LoadState o ActiveState faltan, son desconocidos o una propiedad admitida está duplicada. Los campos opcionales ausentes conservan unknown. No se interpreta una consulta incompleta como estado verificado.


## .40 — Michi Recovery (candidata)

`KIT-PR-RECOVERY-STATUS` muestra hasta 20 candidatas locales pendientes de la siguiente versión registradas por Build, limitadas a otros chats del mismo proyecto canónico, y ocho intentos propios. No devuelve URLs, contenido, entregas ni autorizaciones de otros chats. El informe no certifica estado remoto. `KIT-PR-RECOVER NUM HEAD BASE SHA256 NONCE` exige identidad exacta y nonce hexadecimal de 32 caracteres, transporte nativo, vinculación nueva con identidad de época y el mismo proyecto; chats independientes no se consideran equivalentes.

La recuperación requiere estado `review` de PR y `registered` de Build, ausencia de escritura o revisión pendiente y de operaciones incompatibles, verificación de repositorio, rama, HEAD, base actual de main, cadena lineal de cambios confinados, tablero/procesos, hash del instalador y componentes integrados. Se muestra aprobación local cancelable de 30 s con foco requerido; se repiten verificaciones y se comprueba la época de vínculo antes de una transacción SQLite. Se conserva el propietario anterior en la auditoría y se reasignan solo los dos registros de candidata. Recibo y transición son atómicos; nonce utilizado, cancelado o fallido no se repite. Un intento interrumpido pendiente bloquea otro intento del mismo HEAD. No se migran mensajes, imágenes, historial de revisión, tokens, permisos de descarga, Watchdog ni autorizaciones de otro chat. No crea PR, no hace push, merge ni instalación; se requiere revisión independiente nueva y `KIT-MERGE` separado con sus barreras existentes. No permite recuperar una fusión o actualización ya iniciada/ambigua. Pruebas temporales no demuestran todavía recuperación real entre chats.


## .41 — Conciliación de Michi Recovery

`KIT-PR-RECOVERY-STATUS` añade `pending_reconciliation`, metadatos acotados de reservas pendientes correspondientes a candidatas locales recuperables de la siguiente versión del mismo proyecto. No muestra URLs ni contenido de otros chats, no garantiza estado remoto y no autoriza escrituras. `KIT-PR-RECOVERY-RECONCILE NONCE` acepta solo un nonce hexadecimal exacto de 32 caracteres. No modifica una recuperación completada, fallida o cancelada ni una candidata ya fusionada, revisada de nuevo o de otro proyecto.

La conciliación toma el mismo bloqueo de flujo que Recovery, comprueba que la reserva pendiente es única y que PR/Build conservan el propietario, estado e identidad originales, sin recibo de transferencia completada ni otra operación incompatible. Verifica el remoto y la candidata mediante las comprobaciones existentes antes y después de una nueva confirmación cancelable de 30 s con foco requerido. Revalida época de vínculo y evidencia local dentro de una transacción; marca exclusivamente el intento histórico como `interrupted` y añade auditoría y recibo atómicos. No reasigna candidata, no modifica entregas anteriores, no cancela operaciones ajenas, no recupera permisos, no escribe Git ni ejecuta un reintento. Una recuperación posterior exige un nonce y autorización nuevos. Si la conciliación se interrumpe, la transacción permanece intacta o completa, sin reserva adicional. Los casos ambiguos se rechazan. Pruebas con SQLite temporal no sustituyen la validación real entre chats.


## .42 — Evidencia de sesión y entrega de texto

Los fallos de Michi Session añaden una etapa acotada (guard, refresh, plan, team, review, recheck, resume, identity, activate, script, launch, select o receipt) y la categoría de excepción existente, sin texto crudo, argumentos, URLs ni datos del plan. Los códigos previos, autorización y controles de apertura/reutilización permanecen intactos. No se reintenta una sesión incierta. La etapa es orientativa: no certifica ausencia de efectos ni identifica por sí sola la causa de SESSION_UNKNOWN.

La entrega de texto espera hasta 50 observaciones separadas por 120 ms (antes 25) de un botón único, habilitado, estable durante dos observaciones consecutivas. Comprueba chat, editor, foco, contenido exacto, adjuntos, ocupación y ausencia del marcador antes y después de la espera. No cambia foco, no reinserta texto, no usa otros botones ni pulsa Enviar más de una vez. Si falla antes del clic, anota PRECLICK y una categoría acotada; una excepción a partir del clic queda como POSTCLICK y resultado incierto. Se conserva el borrador y no se repite automáticamente. No cambia el envío de imágenes ni la conciliación existente. Las pruebas con DOM simulado no demuestran que las incidencias reales estén resueltas.


## .43 — Michi Continuity: índice temporal de sesión

Primera etapa, no traspaso automático. `KIT-CONTINUITY-START` (solo conversación de proyecto vinculada, confirmación cancelable de 15 s) abre un único índice de sesión, sin importar historial previo. `KIT-CONTINUITY-STATUS` informa estado, ID propio, conteos y desbordamiento; otro chat solo recibe held_other_chat. No inicia otra sesión ni cambia vínculo. Las solicitudes y recibos nuevos del propietario se indexan automáticamente por identificador y estado mediante triggers SQLite; el límite de 2048 señala overflow sin interrumpir operaciones ni eliminar evidencias previas. No copia payload, texto libre, imágenes, credenciales, tokens, notas brutas ni historial de otros chats; los registros operativos originales permanecen intactos. Reinicios y desvinculación no eliminan el índice. No se activa por defecto.

Para cierre, documentar resultados en `docs/comunicaciones/privado/notas/kit-bitacora.md` con una línea única `Continuity-Session: ID` y publicar; resolver operaciones pendientes o inciertas, finalizar permisos de trabajo si corresponde, y emitir `KIT-CONTINUITY-END ID MAIN_SHA`. Verifica main y marcador antes y después de confirmación cancelable de 15 s, bloqueos, propietario y época. Elimina únicamente las filas del índice y sesión de forma atómica; conserva trabajos, solicitudes, recibos y auditorías originales. No se afirma borrado forense del archivo SQLite. No se cierra por agotar chat ni por reinicio. El registro conversacional, checkpoints, recuperación del índice desde otro chat, detección de límite y apertura/vinculación automática quedan para versiones posteriores. No se resuelve todavía el fallo de vinculación real de .42.


## .44 — Michi Continuity: checkpoint temporal y lectura de contexto

Mantiene la sesión .43 durante la actualización. `KIT-CONTINUITY-CHECKPOINT {"objective":"...","next":"...","notes":"..."}` (JSON en una línea, tres campos exactos, propietario de sesión activa) sustituye un único checkpoint local. Objetivo y siguiente paso obligatorios; límites UTF-8 1024/2048/4096 bytes y 8192 bytes de JSON. No incluir secretos, bloques ejecutables, transcripciones completas ni datos ajenos. Rechaza claves duplicadas y algunos patrones reconocibles de secretos, sin prometer detección universal. Repetición idéntica conserva revisión y hash. El estado añade identidad del checkpoint para su recuperación.

`KIT-CONTINUITY-RESTORE SESSION SHA256` recupera notas explícitas y metadatos actuales de eventos (hasta 32 recientes y 32 abiertos, conteos y omisiones). Valida identidad, hash, ámbito y cola del destino. Otro chat del mismo proyecto requiere confirmación local cancelable de 30 s con foco y revalidación de época y propietario. No reasigna sesión, no crea chat, no ejecuta historial ni traslada permisos. El resultado es JSON de datos con ángulos escapados, una única entrega acotada. No copia cuerpos de recibos, imágenes, payloads históricos, URLs ni tokens. Los estados operativos no prueban efectos externos; contrastar main y recibos originales.

Solo una entrega de contexto pendiente; al confirmar submitted o cancelled se retira su cuerpo de la cola local conservando estado e ID. No se reenvían entregas inciertas ni se eliminan antes de resolverlas. El cierre documentado de .43 bloquea entregas de contexto sin resolver y elimina el checkpoint en la misma transacción que el índice. Esto no elimina mensajes ya enviados a ChatGPT ni garantiza borrado forense de SQLite. La captura automática de mensajes, detección del límite, nueva vinculación y supervisión de progreso siguen pendientes. No altera autorizaciones existentes ni resuelve la incidencia intermitente de reconocimiento de comandos.


## .45 — Continuity: diagnóstico y supervisión acotada

RESTORE distingue códigos de ámbito, integridad, vinculación, contexto no resuelto, entrega en tránsito, pendiente y no resuelta. Los avisos auxiliares de texto con identificadores exactos poll-error, poll-recovered, michi-query, queue-report y queue-resolution no bloquean la lectura si quedaron blocked/uncertain. No se modifican sus estados; las imágenes, entregas ordinarias y pendientes, contextos no resueltos y claimed siguen bloqueando. STATUS del propietario indica restore_gate (barrera de cola/contexto, no garantía de éxito).

`KIT-CONTINUITY-WATCH` arma un aviso textual de una sola vez para el checkpoint actual del propietario: 180 s sin actividad local observable, vigencia de 30 min, máximo tres activaciones por sesión y una por revisión. No renueva ni traslada permisos. Se aplaza mientras haya trabajo registrado, entregas pendientes, incertidumbre, flujo activo, ciclo de descarga vigente o bloqueo de seguridad. Cambios de vinculación/checkpoint, desbordamiento, reinicio, fin de sesión o caducidad revocan la vigilancia; no borra el checkpoint ni altera operaciones. No observa generación del asistente, límite de contexto ni actividad externa. No abre chats ni ejecuta instrucciones; un aviso no prueba que exista un fallo.


## .46 — Continuity: observación y preparación de traspaso

STATUS del propietario incluye metadatos recientes del navegador: estado semántico acotado, turnos visibles (máximo 2048) y antigüedad. No son un contador de tokens ni una prueba del límite de contexto. El sondeo de la pestaña vinculada única y enfocada no conserva texto, identificadores de mensajes ni modifica el autocopiado. Una observación anterior a la vinculación o con más de 90 s se considera desconocida.

`KIT-CONTINUITY-PREPARE SESSION SHA256 preventive|context-reported` prepara metadatos de traspaso explícito para el propietario, ligados a checkpoint, revisión, época y nonce con vigencia de 15 min. context-reported es una declaración, no una verificación del límite. Rechaza incertidumbre, desbordamiento, entregas originales pendientes, flujo activo y ciclo de descarga vigente. No cambia vínculo ni propietario, no abre chats, no ejecuta historial y no concede permisos. Repetir los mismos parámetros dentro de vigencia conserva nonce y caducidad. Cambiar checkpoint o vínculo invalida el plan; reinicio, fin de sesión y cierre documentado retiran los metadatos de preparación. La detección inequívoca de agotamiento, diagnóstico causal del fallo de reconocimiento y traspaso automático siguen pendientes.


## .47 — Continuity: apertura y transferencia verificadas

`KIT-CONTINUITY-OPEN SESSION NONCE` usa un plan PREPARE vigente del propietario. Solo una apertura por nonce, máximo 240 s y dentro de su caducidad. Bloquea operaciones o entregas inciertas, leases activos y desbordamiento. No reintenta una apertura ambigua ni usa APIs privadas. Firefox necesita pestaña original única, enfocada, libre, y un enlace visible exacto al proyecto `/g/ID/project`. Abre otra pestaña en la misma ventana; conserva la original. Solo en el proyecto exacto y con editor vacío envía una marca de inicio única; no envía checkpoint a la página de creación. Exige conversación canónica nueva del mismo proyecto, una única primera vuelta semántica completa y marca exacta en el mensaje de usuario. Si no se cumplen las condiciones, conserva propietario y vínculo originales y emite diagnóstico; puede quedar una pestaña nueva. No se cierra ninguna pestaña.

El monitor revalida el plan, la época, checkpoint y colas antes de cambiar vínculo y propietario atómicamente, crea nueva época, retira permisos temporales, conserva registros originales e introduce una entrega de contexto temporal en el nuevo chat. Se mantiene el mismo índice de sesión. No se ejecutan bloques históricos ni se traslada autorización. STATUS informa `opening` con estado y código. Reinicio o fin de sesión revoca aperturas pendientes. Un fallo no autoriza reintentos con el mismo nonce. El límite de contexto sigue desconocido; no se usa para eludir límites de uso. La compatibilidad con la interfaz real y el traspaso efectivo requieren prueba real.


## .48 — Continuity: diagnóstico y corrección de apertura

Sustituye la dependencia de un enlace visible exacto en .47 por una derivación acotada de `/g/ID/project` desde la URL canónica de la conversación vinculada. Se mantiene la verificación independiente de la página de proyecto, editor vacío, foco real, ausencia de vueltas previas, marca única y destino nuevo del mismo proyecto. No se envía contexto antes de verificar el destino. No se usan APIs privadas ni se eluden límites. La ruta derivada requiere validación real de interfaz.

Los fallos de origen y de destino inicial se distinguen mediante códigos fijos, sin capturar texto ni borradores. El plan ya asociado a una apertura aparece `in_use` o `consumed` y no ofrece nonce reutilizable. Una nueva preparación explícita, solo tras resolver todas las barreras y sin apertura activa, genera otro nonce incluso con el mismo checkpoint. No hay reintento automático ni cierre de pestañas.


## .49 — Michi Composer: diagnóstico estructural

Preparar con el motivo `composer-probe` y utilizar la apertura normal con el nuevo nonce. Abre una sola pestaña del mismo proyecto, observa dos recuentos estructurales iguales y devuelve únicamente campos numéricos acotados. No introduce texto, pulsa Enviar ni transfiere el vínculo; el host rechaza resultados VERIFIED para esta modalidad y el monitor bloquea la transferencia incluso ante un candidato inválido. Se consume el plan, la sesión original sigue activa y puede quedar abierta una pestaña de diagnóstico. No se leen valores de editores, texto, HTML, atributos arbitrarios ni URLs en la evidencia. El resultado no prueba que un editor sea seguro para escribir. El diagnóstico real es requisito previo para modificar selectores.


## .50 — Michi Composer: reconocimiento inicial

Añade una alternativa limitada a la ruta inicial del proyecto y a un editor contenteditable único con data-composer-markdown, role textbox y fieldset visible. Exige controles de adjuntos y dictado/voz o envío inequívocos; en reposo, adjuntos, dictado y voz habilitados y ningún envío habilitado. Se comprueba el mismo fieldset durante el bootstrap y se exige un único envío visible y habilitado dentro de él. No cambia los selectores de las conversaciones normales. La ausencia de un control reconocido detiene el intento, sin reintento automático; puede quedar un borrador de bootstrap. Validación real pendiente.

## .51 — Michi Continuity: formato y diagnóstico del protocolo

El recibo de transferencia recuerda el formato exacto de la consulta inicial de estado en un bloque de código independiente. Michi Validator distingue la omisión de ambos delimitadores únicamente para la consulta de estado aislada (MISSING_DELIMITERS); un bloque válido junto con esa consulta incompleta se considera ambiguo. No se amplía la gramática de ejecución, no se corrige ni ejecuta texto ordinario y se conservan las guardas de turno nuevo completo, foco, estabilidad, vinculación y deduplicación. No se añade un disparador de traspaso, ni se detecta el agotamiento del contexto. La observación real del diagnóstico y la causa de otros fallos intermitentes siguen pendientes.

## .52 — Michi Continuity: supervisión con evidencia reciente

La supervisión explícita WATCH conserva su presupuesto de tres activaciones por sesión, una por revisión, un aviso y 30 min de vigencia. Exige muestras de la época actual posteriores al armado y de antigüedad máxima de 45 s, respuesta completa observada y armada sin bloque válido, compositor disponible y ausencia de trabajo local. Reinicia la cuenta al perder esas condiciones, cambiar recuento de turnos o actividad registrada. No se activa por defecto. Las observaciones muestreadas no garantizan ausencia continua de generación. El aviso pide revisar el objetivo, no ejecutar o repetir una operación. El diagnóstico diferencia `unarmed_block` (bloque válido visible sin armado, posiblemente ya procesado), `invalid_block` y `not_ready`; no rearma turnos ni reenvía instrucciones. No certifica agotamiento ni identifica la causa de todos los fallos intermitentes. La validación real queda pendiente.

## .53 — Michi Close: diagnóstico inicial, sin cierre

`KIT-CHECK-AGENT` añade categorías de diagnóstico para ia-ag1 en fase 0: tablero (incluye bloqueados), identidad de sesión, proceso Konsole del propietario D-Bus, disponibilidad declarada de un método de PID en primer plano y guardas operativas. Usa el refresco existente de la caché Git; no modifica el worktree del agente, no lee el contexto de la conversación ni devuelve PIDs o datos crudos adicionales. La introspección no ejecuta métodos descubiertos. Tablero vacío e identidad verificada no prueban que el agente esté inactivo o que haya guardado contexto y trabajo local. Los tres campos permanecen unknown y close_eligible es siempre false. No se añade una orden de cierre, no se envía texto, no se selecciona una ventana ni se termina ningún proceso. La validación real queda pendiente.

## .54 — Transporte de texto: confirmación completa

La entrega ordinaria de texto solo se confirma después del clic si el DOM muestra exactamente una coincidencia del marcador y exactamente una coincidencia del mensaje completo normalizado, además del compositor vacío existente. Antes, una coincidencia por prefijo podía confirmar una entrega con contenido parcial. Si falta confirmación completa o hay duplicados, conserva el estado incierto y la prohibición de reenvío automático. No se cambia la inserción, el número de clics, la espera, el ámbito de chat ni las reglas para imágenes. No demuestra la causa de las incidencias históricas de texto copiado sin enviar, ni resuelve borradores existentes. Validación real pendiente; pruebas de regresión para texto parcial, duplicados y ausencia de evidencia.

## .55 — Simulación acotada de recepción de tres agentes (candidata)

No cambia phase0(), los roles, los permisos de PR ni Michi Eyes. Solo admite el equipo app-cx1, plat-cl1 e ia-ag1 con contexto nuevo en el plan de hoy `-simulacion-2.md`, con `tipo: simulacion`, `excepcion: recepcion-tres-agentes`, y metadato `encargos: app-cx1=K-E... plat-cl1=K-E... ia-ag1=K-E...` con tres IDs distintos. Requiere aviso vigente exacto: `- JP autoriza exclusivamente la simulación de recepción de tres agentes del AAAA-MM-DD; no cambia la fase 0.`. La apertura y publicaciones conservan las confirmaciones manuales de simulación 2, y el envío exige sesión activa y plan aprobado exacto, encargo asignado y coincidencia literal de su contenido con el plan. La selección de las dos pestañas adicionales verifica registro, herramienta, dueño D-Bus, proceso Konsole y pertenencia única de la sesión a una ventana; no les concede capturas autónomas. La recepción histórica se limita a los tres IDs durante esa sesión. No repetir envíos inciertos ni relajar el control de main: publicar cada encargo por separado y revisar cualquier cambio concurrente. Tras el cierre o cambio de día, no se autorizan agentes extra. No prueba KDE ni concurrencia real hasta ejecutar la simulación. Revisar la candidata antes de fusionarla.

## .56 — Diálogos acotados y reconciliación previa de base

Los diálogos propios vencen sin aprobar tras 120 segundos (o plazo mayor acotado por la cuenta original). Una pausa, falta de foco o revisión manual no puede bloquear indefinidamente. Fallo de interfaz cancela; no se convierte en aprobación implícita ni en una espera manual de una hora. Los permisos manuales siguen siendo manuales. El fallback de otros tipos de diálogo queda limitado a 120 segundos.

Antes de preparar un único encargo nuevo, si main avanzó, se permite reconciliar solo cuando el SHA original es ancestro del actual, todos los archivos afectados y de autoridad conservan exactamente sus entradas Git, el plan sigue aprobado y el encargo coincide literalmente con él. Sin movimientos, inserciones, publicación incierta previa ni cambios de autoridad. Se conservan el digest original, la validación completa, una nueva revisión de diff y el rechazo estricto de cambios posteriores a la revisión. No elimina todos los conflictos concurrentes. No certifica P01/P02 en KDE real ni corrige aún las entregas inciertas.

## .57 — Recepción semántica y preflight estructural

El reconocimiento de recibos usa las identidades semánticas de usuario del transcript cuando existe. Una identidad ambigua, marcador duplicado o cuerpo incompleto no confirma ni autoriza reenvío. La reconciliación usa la misma comprobación. Se conserva la equivalencia de texto previa y no se leen respuestas del asistente como recibos. El preflight rechaza rutas de destino duplicadas y declaraciones EDIT duplicadas o sin archivo. La validación nativa sigue siendo obligatoria; no se corrigen ni ejecutan bloques ambiguos. No certifica la causa de los incidentes reales ni la recuperación de bloques no observados.

## .58 — Diagnóstico acotado de recibos

El timeout posterior al clic registra únicamente modo de transcript, conteos categóricos de marcador y coincidencia completa, y estado del editor. El informe de cola expone exclusivamente diagnósticos de formato cerrado del chat vinculado, nunca notas arbitrarias ni texto de mensajes. No cambia las condiciones de entrega confirmada, no reenvía ni amplía permisos. P03 sigue pendiente hasta obtener y resolver evidencia real.

## .59 — Reconstrucción estricta del recibo semántico

La coincidencia completa permite reconstruir nodos de texto y separadores de bloque/BR, excluyendo solo botones nativos de expansión de texto reconocidos. Identidad inequívoca, igualdad completa normalizada y rechazo de duplicados permanecen. Contenido parcial, extra, controles desconocidos y cambios de caracteres siguen inciertos. Sin reenvío ni cambio de permisos. La hipótesis de renderizado requiere validación real.

## .60 — Diagnóstico acotado de discrepancias de recibo

Solo en informes op-status, agrega longitudes normalizadas, prefijo y sufijo comunes y categorías de caracteres, nunca el texto ni valores de caracteres. No cambia la confirmación ni el envío.

## .61 — Control final de expansión

Confirma solo si el texto completo coincide tras retirar un único botón final de expansión identificado por rol y etiqueta exacta. Los demás sufijos conservan la incertidumbre. En op-status se añade una categoría fija del control, sin texto.

## .62 — Diagnóstico del proceso en primer plano

Consulta únicamente el método fijo foregroundProcessId de la sesión ia-ag1 ya identificada, si la introspección declara una firma entera de salida sin entradas. Verifica identidad, dos muestras del PID, propietario y tiempo de inicio del proceso. Solo informa una categoría fija por nombre de proceso: shell_name, agy_name, other o unknown. No prueba identidad del ejecutable, actividad de IA, inactividad, contexto guardado ni disponibilidad. No lee argumentos, entorno ni contenido de terminal, no selecciona pestañas, no señala procesos y no habilita cierre. La selección del portal sigue siendo manual. Validación real y revisión independiente pendientes.

## .63 — Barrera de interfaz de ia-ag1

Bloquea una shell detectada y la identidad no verificable antes de seleccionar o enviar un aviso, y repite la comprobación antes de reservar el despacho. El despacho con revisión visual automatizada requiere además agy_name; otras categorías conservan solo la vía manual existente con identidad verificada. El nombre no certifica disponibilidad y no sustituye ninguna confirmación visual. La reutilización de ia-ag1 con plan nuevo rechaza shell mediante SESSION_AGENT_SHELL, sin abrir duplicados. No se ejecuta recuperación de interfaz, no se envían comandos a la shell, no se cambia fase, ni se modifica el permiso de agentes adicionales. Si se consume una revisión antes de detectar un bloqueo, se necesita una nueva revisión por el mecanismo existente. Validación KDE real pendiente.

## .64 — Diagnóstico de recibos de lectura

Amplía exclusivamente la comparación local de longitudes, prefijo/sufijo común, categorías de caracteres y control final de expansión a identificadores read- de 32 hexadecimales, además de op-status. Solo ante un recibo semántico único con prefijo presente y coincidencia completa ausente. No transmite texto, cambia la confirmación, reenvía ni concede permisos. Conserva el esquema de metadatos limitado y su lista de admisión. Pendiente reproducir el fallo real para localizar la discrepancia.

## .65 — Diagnóstico de clon de ia-ag1

KIT-CHECK-AGENT añade categorías de estado del clon fijo y relación de HEAD con el main ya verificado, únicamente en fase 0 con tablero vacío y vínculo vigente. Usa Git local de solo lectura, sin fetch, bloqueo opcional, fsmonitor ni salida cruda. Repite identidad de HEAD y rama; la limpieza es solo una instantánea. No certifica trabajo guardado, ramas ajenas, contexto, ausencia de procesos ni disponibilidad. No autoriza arranque, cierre, escritura en terminal ni despacho; esos criterios permanecen intactos. Validación KDE real pendiente.

## .66 — Ascendencia en caché verificada

Si la relación local con main es desconocida, consulta solo la caché fija agents.git ya refrescada. Exige main exacto antes y después, objeto commit presente, historial no superficial y ascendencia positiva; deshabilita reemplazos, grafts y fetch perezoso. No importa objetos ni modifica el clon, no deduce divergencia por ausencia de datos, no autoriza arranque ni cierre. Prueba real de Git en repositorio temporal y diagnóstico KDE pendiente.

## .67 — Recibos de lectura acotados

Los identificadores read de 32 hex mantienen la entrega única si el texto no supera 3600 unidades UTF-16. Lecturas mayores emplean el protocolo multiparte existente con fragmentos de hasta 1800 puntos de código, preferencia por saltos de línea y numeración, base y grupo conservados. Cada mensaje queda por debajo del rango de truncamiento observado en .66. La comparación diagnóstica admite también IDs de partes de lectura. No cambia la confirmación completa, la cola ordenada ni los reintentos de entregas inciertas; los demás tipos de entrega conservan sus límites. No procesar operaciones hasta recibir todas las partes. Validación real pendiente; no se afirma haber identificado la causa exacta del DOM.

## .68 — Diagnóstico de shell candidata

KIT-CHECK-AGENT añade una categoría acotada de metadatos solo para ia-ag1 con identidad y clon compatibles, tablero vacío y protecciones despejadas. Comprueba dos muestras del proceso en primer plano, ejecutable bash fijo, grupo de terminal, estado S, directorio del clon y ausencia de hijos e hilos adicionales en ambas muestras. No lee texto de terminal, argumentos ni entorno. Una shell_candidate_snapshot no demuestra prompt vacío, ausencia de trabajo concurrente ni contexto guardado; no autoriza entrada, arranque o cierre. Otros resultados identifican barreras, sin transmitir PID ni rutas. Validación real pendiente.

## .69 — Descendientes de shell

Separa hilos adicionales, hijos presentes y descendientes con nombre agy mediante recorrido acotado (24 descendientes, cuatro niveles, máximo 32 hilos por proceso), propietario, relación padre e inicio. Requiere dos muestras coincidentes, sin exponer identificadores ni leer argumentos, entorno o terminal. Nombre agy no prueba ejecutable, disponibilidad ni ausencia de trabajo. Error, límite o cambio: desconocido. No inicia, cierra ni envía instrucciones. Validación real pendiente.

## .70 — Supervisión de metadatos sin foco

Solo la autorización Kit de desarrollo sin captura permite observar un turno nuevo del chat exacto sin foco. Se verifica URL única, turno, autorización y estado nuevamente antes de registrar un aviso textual. Los recibos pasivos únicamente generan aviso si la respuesta contiene DESARROLLO EN CURSO; se mantienen exclusiones de avisos propios y deduplicación del host. No activa ventanas, no captura, no envía al chat directamente, no cambia las barreras de entrega ni de operaciones. Validación real pendiente.

## .71 — Resultado explícito de Eyes

La solicitud nativa KIT-EYES-CAPTURE registra un resultado textual acotado, vinculado a la solicitud y al chat original, en la misma transacción que su terminación. Distingue cancelación de selección, descarte de vista previa, captura en cola manual o automática, fallos conocidos del portal e identidad y fallo genérico. No contiene imagen, datos de ventana ni errores sin filtrar. No confirma entrega de la captura, no cambia permisos, no repite solicitudes. Validación real pendiente.

## .72 — Resultado de selección manual de Eyes

Distingue rechazo o cierre manual, vencimiento sin aprobar y fallo del diálogo inicial. Solo una aprobación manual positiva permite abrir el selector del portal. Conserva el límite de 120 segundos, permisos visuales, estados de aprobación de otras operaciones y ausencia de reintentos automáticos. Validación real pendiente.

## .73 — Transporte literal de lecturas

Las entregas read válidas, simples o por partes, se envían con una valla Markdown más larga que las secuencias del delimitador en el contenido. El payload persistido no cambia. Se exige marcador único y comparación completa normalizada con el original o su envoltura determinista; no se eliminan acentos graves del texto ni se aceptan prefijos. El editor se verifica contra el texto exacto a enviar. No se cambian permisos, reintentos, imágenes ni otros recibos. Validación real pendiente.

## .74 — Delimitador literal de lecturas

La prueba real de .73 confirmó el recibo mínimo con acentos graves, pero una lectura extensa con virgulillas quedó incierta. Se utiliza exclusivamente una valla de acentos graves estrictamente más larga que cualquier secuencia interna. No se amplían las equivalencias de recibos, no se modifica el payload persistido ni se autorizan reintentos. Validación real pendiente.

## .75 — Coincidencia de ejecutable local AGY

Diagnóstico acotado de descendientes de la shell verificada de ia-ag1. Solo un candidato agy puede obtener shell_descendant_agy_executable_match si coincide con el ejecutable resuelto por PATH del monitor, sesión y terminal de la shell, y carpeta fija del agente. Dos muestras conservan huella de metadatos de ejecutable sin divulgarla. No acredita procedencia del proveedor, identidad de conversación, disponibilidad, contexto guardado ni autorización de despacho o cierre. Si falta referencia o hay ambigüedad conserva diagnóstico por nombre. Sin leer argumentos, entorno o terminal, ni ejecutar el agente. Validación real pendiente.

## .76 — Motivo acotado de referencia AGY

El diagnóstico real de .75 conservó la categoría por nombre. .76 distingue la primera barrera de coincidencia mediante categorías fijas: sesión, terminal, referencia PATH, carpeta, ejecutable, metadatos o multiplicidad. Mantiene dos muestras estables y el mismo criterio de coincidencia positiva; no transmite rutas, PID, argumentos ni contenido. No altera despacho, cierre ni disponibilidad. Validación real pendiente.

### .77 — Michi Validator: archivo de encargos

El preflight de Firefox admite un MOVER de activos a terminados con ARCHIVO del destino del mismo nombre, en un único bloque. Conserva el rechazo de duplicados, escritura al origen movido, inserciones en ambos extremos, rutas inválidas y movimientos a otro nombre. La validación Python compara el nuevo contenido del destino contra el origen de main; los cambios requieren EDIT exactos declarados para la ruta de destino. Se mantienen las comprobaciones de origen existente, destino ausente, base, diff y revisión antes de publicar. No se alteran autorizaciones, permisos, temporizadores ni límites de fase. Pruebas de regresión positivas y negativas; comprobación real pendiente tras instalar la candidata.

### .78 — Michi Watchdog: continuidad explícita y acotada (candidata)

`<<<KIT-WATCHDOG-START desarrollo-continuo 30>>>` (o 60) activa una modalidad nueva, exclusivamente metadatos en desarrollo, dentro de la misma autorización cancelable de una hora. El modo anterior conserva su comportamiento. El host persiste la intención de continuidad en la autorización, no depende de que el asistente escriba DESARROLLO EN CURSO. Observa el último turno completo inequívoco, incluido el baseline tras recarga, sin autorizar autocopiado histórico. Tras un aviso propio permite hasta dos recordatorios adicionales, únicamente si el aviso padre fue confirmado como entregado en el mismo chat y lease; máximo 12 avisos de continuidad por autorización, contador persistente. Mantiene deduplicación por turno, exclusiones de operaciones activas, tablero, foco para entrega, ausencia de captura, revocaciones, vencimiento original y prohibición de repetir efectos inciertos. `KIT-WATCHDOG-STOP` termina la supervisión cuando se completa el trabajo o hay un bloqueo real. Los avisos indican presupuesto y profundidad. No recupera una cola reclamada, un diálogo pendiente ni una página inaccesible, ni concede autorización de agentes. No renombra el componente. Pruebas de regresión y validación real pendientes de la candidata.
