# Kit Local 0.3.0-pre2.36 (candidata)

Base: archivo aportado `kit-local-0.3.0-pre2.35.1(2).py`. Extensión 0.3.36.

## Cambios
- Compositor semántico: ProseMirror con data-composer-markdown, role textbox, contenteditable y aria-label reconocido; fieldset con controles únicos Add files and more y Dictate. En vacío se exige Start Voice habilitado y ausencia de Send habilitado. Conserva rutas anteriores. No se añaden permisos de Firefox.
- El host informa pendingDeliveries separado de outgoing. El título del indicador muestra el bloqueo de readiness y el número de entregas.
- Comando local `migrate-deliveries ID_CHAT_ANTERIOR`: destino = chat vinculado, dentro del mismo proyecto. Vista previa por ID, confirmación CONFIRMO, comprobación de concurrencia, respaldo SQLite privado y actualización transaccional. Solo tipos de resultados pasivos reconocidos. No migra imágenes, permisos, revisiones de despacho, solicitudes salientes, grupos parcialmente entregados ni estados inciertos. No es migración automática al vincular; requiere decisión del usuario. No ejecutar para entregas ya trasladadas.

## Instalación (Arch/KDE Wayland)
1. Desactiva la extensión temporal o cierra Firefox completamente antes de actualizar. Comprueba que no hay una entrega claimed ni una solicitud processing. Conserva el respaldo SQLite existente; no borres la carpeta de datos.
2. Ejecuta `python3 ~/Downloads/kit-local-0.3.0-pre2.36.py install` desde la sesión gráfica. El instalador heredado respalda el Python anterior, genera los archivos de Firefox y reinicia el servicio. El reinicio revoca las autorizaciones autónomas de Michi Eyes; no las restaures automáticamente.
3. Abre Firefox, about:debugging#/runtime/this-firefox, recarga o carga temporalmente `~/.local/share/kit-local/firefox/manifest.json`. Verifica versión 0.3.36 y vinculación; si ya está vinculado no pulses para desvincular. Vuelve al chat con el cuadro vacío. Comprueba recepción real y estados SQLite.

## Pruebas realizadas
`python test_regression.py`: 20 pruebas, todas correctas en el entorno de desarrollo. 11 de DOM simulado en Chromium, 8 de migración SQLite, 1 de host/orden/conteo. `node --check` para content.js/background.js y compilación Python del instalador y host correctas. Las pruebas requieren Python, Playwright y Chromium. No se ejecutó el instalador ni se usaron servicios, red, capturas ni datos de JP en estas pruebas. No se recibió el ZIP de pruebas histórico; esta es una suite nueva y focalizada, no el conjunto de regresión completo del proyecto.

Pendiente: Firefox real, recepción íntegra de las tres entregas recuperadas, detección durante streaming, adjuntos y Michi Eyes, autocopiado y demás regresión integral. No cerrar simulación 4 ni C-E003 todavía. Ningún cambio de main fue realizado.

## Archivos
`kit-local.py` es el instalador autocontenido. `content.js`, `background.js`, `manifest.json`, `kit-firefox-host.py` son las copias extraídas de FIREFOX_FILES para revisión y pruebas. Si se editan, deben sincronizarse con el diccionario integrado antes de instalar.
