---
id: K-E023
titulo: Prueba CLA-120
para: plat-cl1
de: Kit
estado: terminado
prioridad: normal
contexto: nuevo
creado: 2026-12-05
terminado: 2026-12-05
enlaces:
plan: docs/comunicaciones/privado/sesiones/2026-12-05-simulacion-2.md#Prueba CLA-120
---

## Qué hay que hacer

Después de publicar En curso, registra la hora de inicio, espera 120 segundos mediante una sola espera local acotada y registra la hora final, el tiempo transcurrido y el resultado CLA-120 en el encargo. Termina y publica según el procedimiento habitual. No modifiques código ni uses servicios externos.

## Criterio de aceptación

- [x] Inicio y fin registrados con zona horaria.
- [x] Espera de al menos 120 segundos comprobada.
- [x] Resultado CLA-120 registrado.
- [x] Encargo terminado y tablero libre en main.

## Leer antes de empezar

Solo las instrucciones habituales de la instancia y este encargo.

## Resultado

- Inicio: 2026-12-05 13:51:18 -05 (UTC-05:00).
- Fin: 2026-12-05 13:53:18 -05 (UTC-05:00).
- Transcurrido: 120 s, medido con `date +%s` antes y después de una sola espera local (`sleep 120`, salida 0).
- **Resultado CLA-120: OK** (espera de al menos 120 s comprobada).
- Sin cambios de código, sin rama ni PR, sin servicios externos. Nada pendiente.
