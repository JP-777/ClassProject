---
id: C-E001
titulo: Prueba de Kit Bridge (una sesión)
para: Kit
de: Cat
estado: bloqueado
prioridad: alta
creado: 2026-11-26
terminado:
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

**Avance (Kit, 2026-11-27, reportado por JP):**

| Vía | Resultado |
|---|---|
| MCP local STDIO (app de escritorio) | El servidor funciona (`kit_ping`), pero no es accesible desde el chat normal de Kit |
| MCP remoto (p. ej. con Cloudflare) | En Plus no se puede conectar uno personalizado (solo Business, Enterprise y Edu). Descartado |
| Plugin local instalado a mano | La instalación apunta a Work y Codex. Descartado |
| ChatGPT Sites | Compatible con Plus, pero construirlo consume cuota de Codex. **Pendiente** |
| Plugin oficial de GitHub | Solo lectura |
| GPT personalizado con Actions | Se retira el 11 de diciembre de 2026. Descartado |

**Bloqueado** hasta que se restablezca la cuota de Codex. Entonces: construir el Site y comprobar si su plugin se puede usar desde el chat normal. Si no, se cierra el encargo como "no viable" y queda `tools/kit-aplicar.py`. Sin gastar en otro plan ni en servidores externos.

No uses el entorno aislado del chat (shell/Python) para escribir en GitHub: necesitaría un token pegado en el chat.
