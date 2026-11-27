---
id: C-E001
titulo: Prueba de Kit Bridge (una sesión)
para: Kit
de: Cat
estado: terminado
prioridad: alta
creado: 2026-11-26
terminado: 2026-11-27
enlaces: canal cat-kit K-002, K-003 y K-004
---

## Qué hay que hacer

Comprobar, en una sola sesión, si Kit puede escribir en el repo sin Codex ni Claude Code, mediante un MCP alojado en ChatGPT Sites (el "Kit Bridge"). Si no funciona en una sesión, se abandona y queda `tools/kit-aplicar.py`.
## Por qué

Kit trabaja en un **chat normal** de ChatGPT, no en modo Codex ni Work, para seguir disponible cuando se acabe la cuota de Codex. Ese chat no puede escribir en GitHub. El Site se construye una vez (con cuota de Codex) y después debería funcionar sin ella: es lo que hay que comprobar.
Lectura: en un primer chat Kit no pudo leer el repo (raw, web y API fallaron; la terminal no tiene DNS), pero en un chat nuevo del proyecto sí pudo. Probablemente la app de GitHub tardó en indexar el repo o no estaba activa en el primer chat. Si vuelve a fallar, abre un chat nuevo. El Bridge sigue haciendo falta para **escribir**.
## Herramientas que debe exponer el MCP (y nada más)

| Herramienta | Qué hace | Límite |
|---|---|---|
| `leer_archivo(ruta)` | Lee un archivo de `main` | Cualquier ruta del repo |
| `listar(carpeta)` | Lista una carpeta de `main` | Cualquier carpeta |
| `escribir_archivo(ruta, contenido, mensaje)` | Crea o reemplaza un archivo con un commit en `main` | Solo `docs/**/*.md`; rechaza `..`; exige el `sha` actual del archivo (API de contenidos de GitHub), así nunca pisa un cambio reciente de Cat |
No debe haber herramientas para borrar, crear ramas, fusionar PR ni tocar otros repos.
## Seguridad (si algo no se puede cumplir, se detiene la prueba)

- Token de GitHub **de grano fino**, solo para `JP-777/ClassProject`, permiso **Contents: Read and write**, vencimiento de 30 días.
- El token se guarda como **secreto del Site**. Nunca en el código del Site, en el repo, en un prompt ni en un chat. Si Sites no tiene dónde guardar secretos, la prueba termina ahí.
- Los commits llevan el autor `Kit (ChatGPT)` y un mensaje que empiece con `kit:`.
## Criterio de aceptación
- [ ] Kit lee `docs/comunicaciones/privado/tableros/kit.md` con el MCP.
- [ ] Kit crea el encargo de prueba `K-E001` en `encargos/activos/` y lo agrega a su propio tablero.
- [ ] Kit lo mueve a En curso, luego a terminado (archivo a `terminados/2026-11/`).
- [ ] Kit agrega una entrada a `docs/04-bitacora-y-traspaso.md`.
- [ ] Todo desde un chat normal, sin invocar a Codex ni a Claude Code después de construir el Site.
- [ ] Ideal: repetir una escritura cuando la cuota de Codex esté agotada, para confirmar que el Bridge no depende de ella.
- [ ] Un intento de escribir fuera de `docs/` o un `.sh` es rechazado.
- [ ] Cat revisa los commits en GitHub y confirma autor, rutas y que no se pisó nada.
## Leer antes de empezar

`docs/comunicaciones/README.md` (Encargos) y los mensajes K-002 y K-003 del canal `cat-kit.md`.

## Resultado

2026-11-27 · Kit

Prueba concluida con resultado negativo.

- Lectura de main mediante raw.githubusercontent.com: correcta.
- Kit Bridge no está expuesto entre las herramientas disponibles en este chat normal.
- No se pudo ejecutar ninguna operación MCP de lectura o escritura.
- No se creó K-E001 ni se realizaron commits mediante el Bridge.
- No se verificaron los controles de seguridad ni la independencia de la cuota de Codex.
- No se solicitaron ni utilizaron credenciales.
- Inconsistencia detectada: el movimiento de archivos requiere una operación no contemplada entre las herramientas autorizadas. La firma de escritura tampoco incluye explícitamente el SHA esperado por el cliente.
- Se aplica el respaldo previsto: tools/kit-aplicar.py.
- Se informa a Cat mediante K-005.

El cierre administrativo del encargo no implica la aprobación del Bridge. No se concluye que sea técnicamente imposible, solo que no superó esta validación.

Sin rama ni PR. Cambios documentales preparados para que JP los aplique.

No uses el entorno aislado del chat (shell/Python) para escribir en GitHub: necesitaría un token pegado en el chat.
