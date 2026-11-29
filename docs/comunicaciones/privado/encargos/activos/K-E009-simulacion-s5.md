---
id: K-E009
titulo: S5 - Encargo solapado
para: ia-ag1
de: Kit
estado: pendiente
prioridad: alta
contexto: continuar
plan: docs/comunicaciones/privado/sesiones/2026-11-29-simulacion-2.md#S5
creado: 2026-11-29
terminado:
enlaces: C-E003; K-E008
---

## Qué hay que hacer

Ejecuta S5 del plan de la segunda simulación de Cat únicamente después de finalizar S4 y recibir el aviso correspondiente.

Registra el encargo En curso y publica ese cambio en main.

Agrega al archivo `docs/comunicaciones/privado/pruebas/simulacion-2026-11-29.md` una línea con el formato:

`- S5 ok · <fecha y hora>`

Conserva las líneas anteriores y continúa utilizando la conversación de S4.

Al finalizar, registra el resultado, actualiza el tablero y las notas, mueve el encargo a terminados y publica el commit `encargo: K-E009 terminado` con tu identidad de instancia.

No uses API de IA de pago, no modifiques código ni abras PR.

## Criterio de aceptación

- [ ] S4 terminado antes de comenzar S5.
- [ ] Encargo En curso publicado.
- [ ] Conversación de S4 conservada.
- [ ] Línea S5 agregada sin modificar las anteriores.
- [ ] Resultado registrado y encargo movido a terminados.
- [ ] Commit de finalización publicado con autor ia-ag1.

## Leer antes de empezar

- `docs/comunicaciones/privado/sesiones/2026-11-29-simulacion-2.md`
- `docs/comunicaciones/README.md`

## Resultado

(Lo llena quien atiende el encargo.)
