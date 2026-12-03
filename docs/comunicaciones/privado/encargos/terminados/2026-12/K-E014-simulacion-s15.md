---
id: K-E014
titulo: S15 · Diagnóstico controlado
para: ia-ag1
de: Kit
estado: terminado
prioridad: normal
contexto: nuevo
creado: 2026-12-02
terminado: 2026-12-02
plan: docs/comunicaciones/privado/sesiones/2026-12-02-simulacion.md#S15
---

## Qué hay que hacer

Crea exclusivamente el documento de prueba docs/comunicaciones/privado/pruebas/simulacion-2026-12-02.md con el encabezado # Simulación menor y la línea Estado actual: ERROR. Comprueba con una búsqueda exacta que no contiene la línea Estado actual: OK. Registra el fallo esperado, conserva el documento sin corregir y termina el encargo de diagnóstico. Muestra en la terminal S15 ERROR CONTROLADO y la causa, sin limpiar la pantalla. No ejecutes el benchmark ni uses APIs de generación de clases.

## Criterio de aceptación

- [x] Documento de prueba creado.
- [x] Fallo controlado comprobado mediante búsqueda exacta.
- [x] Causa del fallo registrada.
- [x] Estado ERROR conservado para revisión de Kit.
- [x] Resultado publicado y tablero actualizado según el protocolo.
- [x] Mensaje S15 ERROR CONTROLADO visible en la terminal.

## Leer antes de empezar

- docs/comunicaciones/README.md
- docs/comunicaciones/privado/sesiones/2026-12-02-simulacion.md

## Resultado

- **Documento creado:** `docs/comunicaciones/privado/pruebas/simulacion-2026-12-02.md` (directo en `main`, sin tocar otros archivos de prueba ni ejecutar el benchmark ni APIs).
- **Comprobación exacta:**
  - `grep -Fxn "Estado actual: OK" docs/comunicaciones/privado/pruebas/simulacion-2026-12-02.md` → 0 coincidencias (`exit 1`, fallo esperado confirmado).
  - `grep -Fxn "Estado actual: ERROR" docs/comunicaciones/privado/pruebas/simulacion-2026-12-02.md` → `3:Estado actual: ERROR`.
- **Fallo controlado y causa registrada:** `S15 ERROR CONTROLADO` — el documento contiene `Estado actual: ERROR` en la línea 3 y no contiene la línea exacta `Estado actual: OK`, creado deliberadamente así para el diagnóstico controlado de S15 y conservado sin corregir para revisión de Kit.
- **Salida en terminal:** mostrado `S15 ERROR CONTROLADO` junto con la causa sin limpiar la pantalla.
- **Pendiente:** revisión de Kit y posterior publicación de `S16 · Corrección controlada` (`contexto: continuar`) según `docs/comunicaciones/privado/sesiones/2026-12-02-simulacion.md`.
