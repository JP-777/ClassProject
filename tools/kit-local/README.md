# Kit Local 0.3.0-pre2.36.5

Puente local de ClassProject para KDE/Wayland y Firefox. Extensión 0.3.36.5.

## Instalación y uso

1. Desde la sesión gráfica, cerrar Firefox o desactivar la extensión temporal. Comprobar que no hay entregas `claimed`, solicitudes `processing` ni publicaciones inciertas. Conservar las bases y los respaldos de `~/.local/share/kit-local/`.
2. Ejecutar `python3 tools/kit-local/kit-local.py install` desde el repositorio, o el instalador descargado de esta versión. El instalador respalda el Python anterior, extrae los componentes Firefox y reinicia el servicio de usuario. No requiere root. El reinicio revoca autorizaciones autónomas; no restaurarlas automáticamente.
3. En Firefox, abrir `about:debugging#/runtime/this-firefox`, recargar o cargar temporalmente `~/.local/share/kit-local/firefox/manifest.json`. Verificar versión 0.3.36.5 y vinculación. Si ya está vinculado no pulsar el botón para desvincular. Dejar el chat con editor vacío.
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

La versión .5 superó 16/16 pruebas aisladas en la laptop y pruebas reales de instalación, transporte, retorno entre pestañas, fallo de publicación con Doctor inactivo y publicación válida. La clasificación de un timeout real todavía no fue reproducida. C-E003 permanece abierto a revisión de Cat. Ver `docs/kit-local-validacion.md`.

## Archivos y cambios

`kit-local.py` es el instalador autocontenido. `content.js`, `background.js`, `manifest.json`, `kit-firefox-host.py` son copias exactas de `FIREFOX_FILES` para revisión y pruebas. Mantenerlas sincronizadas. Código por rama y PR; Kit Local solo publica bloques documentales autorizados dentro de `docs/`. No reenviar capturas históricas inciertas ni sobrescribir una cola real con un respaldo antiguo.
