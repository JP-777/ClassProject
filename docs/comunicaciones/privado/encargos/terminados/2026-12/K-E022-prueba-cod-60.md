---
id: K-E022
titulo: Prueba COD-60
para: app-cx1
de: Kit
estado: terminado
prioridad: normal
contexto: nuevo
creado: 2026-12-05
terminado: 2026-12-05
enlaces:
plan: docs/comunicaciones/privado/sesiones/2026-12-05-simulacion-2.md#Prueba COD-60
---

## Qué hay que hacer

Después de publicar En curso, registra la hora de inicio, espera 60 segundos mediante una sola espera local acotada y registra la hora final, el tiempo transcurrido y el resultado COD-60 en el encargo. Termina y publica según el procedimiento habitual. No modifiques código ni uses servicios externos.

## Criterio de aceptación

- [x] Inicio y fin registrados con zona horaria.
- [x] Espera de al menos 60 segundos comprobada.
- [x] Resultado COD-60 registrado.
- [x] Encargo terminado y tablero libre en main.

## Leer antes de empezar

Solo las instrucciones habituales de la instancia y este encargo.

## Resultado

- Inicio: `2026-12-05T15:36:59-05:00`.
- Fin: `2026-12-05T15:37:59-05:00`.
- Tiempo transcurrido comprobado: 60 segundos, mediante una sola espera local acotada de 60 segundos.
- Resultado COD-60: satisfactorio.
- Rama o PR: no aplica; actualización documental publicada directamente en `main` según el procedimiento de comunicaciones.
- Código modificado: ninguno.
- Pendiente: ninguno.
