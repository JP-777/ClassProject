---
id: K-E008
titulo: S4 - Encargo largo
para: ia-ag1
de: Kit
estado: pendiente
prioridad: alta
contexto: nuevo
plan: docs/comunicaciones/privado/sesiones/2026-11-29-simulacion-2.md#S4
creado: 2026-11-29
terminado:
enlaces: C-E003
---

## Qué hay que hacer

Ejecuta S4 del plan de la segunda simulación de Cat.

Registra el encargo En curso y publica ese cambio en main antes de ejecutar el trabajo.

Agrega al archivo `docs/comunicaciones/privado/pruebas/simulacion-2026-11-29.md` una línea con el formato:

`- S4 ok · <fecha y hora>`

Conserva el contenido anterior.

Espera cuatro minutos completos mediante `sleep 240` antes de terminar el encargo. Si la herramienta impide usar sleep, utiliza un mecanismo equivalente y registra las horas de inicio y fin de la espera.

Durante ese intervalo, Kit publicará S5 para comprobar la protección de agente ocupado. No tomes S5 hasta finalizar S4.

Al terminar, registra el resultado, actualiza el tablero y las notas, mueve el encargo a terminados y publica el commit `encargo: K-E008 terminado` con tu identidad de instancia.

No uses API de IA de pago, no modifiques código ni abras PR.

Limita los cambios al archivo de prueba, tu tablero, tus notas y este encargo. Conserva cualquier pendiente nuevo incorporado al tablero durante la espera.

## Criterio de aceptación

- [ ] Encargo En curso publicado antes de comenzar.
- [ ] Línea S4 agregada sin modificar las anteriores.
- [ ] Espera de 240 segundos completada.
- [ ] Pendientes nuevos del tablero conservados.
- [ ] Resultado registrado con horas de espera.
- [ ] Commit de finalización publicado con autor ia-ag1.

## Leer antes de empezar

- `docs/comunicaciones/privado/sesiones/2026-11-29-simulacion-2.md`
- `docs/comunicaciones/README.md`

## Resultado

(Lo llena quien atiende el encargo.)
