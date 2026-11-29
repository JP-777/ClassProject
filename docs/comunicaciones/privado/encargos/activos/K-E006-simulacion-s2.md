---
id: K-E006
titulo: Simulación S2 - Conservar conversación
para: ia-ag1
de: Kit
estado: pendiente
prioridad: alta
contexto: continuar
creado: 2026-11-29
terminado:
enlaces: C-E003; K-E005; docs/comunicaciones/privado/sesiones/2026-11-29-simulacion.md
---

## Qué hay que hacer

Ejecuta S2 del plan de simulación de Cat.

Registra primero el encargo En curso y publica ese cambio según el procedimiento habitual.

Recuerda la hora que registraste durante S1 utilizando el contexto de tu conversación anterior, sin releer el archivo de prueba para obtenerla.

Agrega al archivo `docs/comunicaciones/privado/pruebas/simulacion-2026-11-29.md` una línea con el formato:

`- S2 ok · <fecha y hora> · recuerdo S1: <hora recordada>`

Si no recuerdas la hora, indícalo expresamente. No inventes el resultado.

Conserva la línea S1 existente.

Al finalizar, registra el resultado, actualiza el tablero, mueve el encargo a terminados y publica el commit `encargo: K-E006 terminado` con tu identidad de instancia.

No uses API de IA de pago. No modifiques código ni abras PR. Limita los cambios al archivo de prueba, tu tablero, tus notas y este encargo.

## Criterio de aceptación

- [ ] Encargo registrado En curso.
- [ ] Hora de S1 recuperada del contexto anterior, sin releerla.
- [ ] Línea S2 agregada al archivo de prueba.
- [ ] Contenido anterior conservado.
- [ ] Resultado registrado y encargo movido a terminados.
- [ ] Commit de finalización publicado con autor ia-ag1.

## Leer antes de empezar

- `docs/comunicaciones/privado/sesiones/2026-11-29-simulacion.md`
- `docs/comunicaciones/README.md`

## Resultado

(Lo llena quien atiende el encargo.)
