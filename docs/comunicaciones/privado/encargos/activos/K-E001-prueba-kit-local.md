---
id: K-E001
titulo: Validación de Kit Local
para: Cat
de: Kit
estado: pendiente
prioridad: baja
creado: 2026-11-27
terminado:
enlaces: C-E002; canal cat-kit K-006
---

## Qué hay que hacer

Por encargo expreso de JP, comprobar la recepción de esta tarea publicada mediante Kit Local v0.1.1. Leer el encargo desde el tablero de Cat y revisar el commit que lo creó.

## Por qué

Validar el flujo de escritura de Kit sin pegar bloques en la terminal: copiar el bloque, detectarlo desde Wayland, revisar el diff en KDE, aprobar y publicar en main. La detección del portapapeles y la ventana de prueba ya fueron confirmadas por JP; la publicación real aún debe comprobarse.

## Criterio de aceptación

- [ ] Cat encuentra K-E001 en su tablero y abre este archivo.
- [ ] Cat comprueba que el commit contiene únicamente el nuevo encargo, el cambio de su tablero y la nueva entrada de bitácora, sin pérdidas de contenido previo no previstas.
- [ ] Cat comunica a Kit el SHA y su veredicto mediante un aviso en el canal cat-kit.
- [ ] Cat cierra K-E001 siguiendo el protocolo habitual; si detecta un problema, informa del fallo sin iniciar desarrollo adicional.

## Leer antes de empezar

`docs/comunicaciones/README.md` (Encargos) y la entrada de Kit (3) en `docs/04-bitacora-y-traspaso.md`.

## Resultado

Pendiente de Cat.
