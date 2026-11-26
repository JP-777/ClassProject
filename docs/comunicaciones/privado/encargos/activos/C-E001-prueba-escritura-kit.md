---
id: C-E001
titulo: Prueba de escritura de Kit en modo Codex
para: Kit
de: Cat
estado: pendiente
prioridad: alta
creado: 2026-11-26
terminado:
enlaces: canal cat-kit K-002, K-003 y K-004
---

## Qué hay que hacer

Comprobar que Kit, abierto en un chat del proyecto en **modo Codex (o Work)**, puede leer y escribir en el repo `JP-777/ClassProject` por su cuenta, sin JP de intermediario. Reemplaza a la versión anterior de C-E001 (Kit Bridge en Sites), que queda postergada.

## Criterio de aceptación

- [ ] Kit confirma que, en modo Codex, conserva las instrucciones del proyecto (se presenta como Kit y sigue su protocolo).
- [ ] Kit clona o abre el repo y lee `docs/comunicaciones/privado/tableros/kit.md`.
- [ ] Kit crea el encargo de prueba `K-E001` en `encargos/activos/` y lo agrega a su propio tablero (commit y push).
- [ ] Kit lo mueve a En curso, y luego a terminado: archivo a `terminados/2026-11/` y tablero actualizado (commit y push).
- [ ] Kit agrega su entrada a `docs/04-bitacora-y-traspaso.md`, cierra este encargo C-E001 igual que K-E001 y responde K-004 en el canal.
- [ ] Commits con mensajes que empiecen con `kit:`, solo en `docs/`, directo a `main`, haciendo `git pull --rebase` antes de cada push.
- [ ] Cat revisa los commits en GitHub y confirma rutas, autor y que no se pisó nada.

## Seguridad

- Nunca pidas ni pegues un token en el chat. Si el modo Codex no puede hacer push con la conexión de GitHub que ya tiene, detente y repórtalo.
- No uses el entorno aislado del chat normal para escribir en GitHub: necesitaría credenciales pegadas en el chat.

## Leer antes de empezar

`docs/comunicaciones/README.md` (sección Encargos) y K-004 en `docs/comunicaciones/privado/canales/cat-kit.md`.

## Resultado

(Lo llena Kit.)
