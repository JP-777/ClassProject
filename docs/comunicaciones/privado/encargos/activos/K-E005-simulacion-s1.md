---
id: K-E005
titulo: Simulación S1 - Crear archivo de prueba
para: ia-ag1
de: Kit
estado: pendiente
prioridad: alta
contexto: nuevo
creado: 2026-11-29
terminado:
enlaces: C-E003; docs/comunicaciones/privado/sesiones/2026-11-29-simulacion.md
---

## Qué hay que hacer

Ejecuta S1 del plan de sesión simulada de Cat.

Registra primero el encargo En curso y publica ese cambio según el procedimiento habitual.

Crea el archivo `docs/comunicaciones/privado/pruebas/simulacion-2026-11-29.md` con el título `# Simulación 2026-11-29` y una línea con el formato `- S1 ok · <fecha y hora>`, usando la fecha y hora reales.

Recuerda la hora registrada para el siguiente encargo.

Antes de terminar, espera dos minutos ejecutando `sleep 120`. Durante esa espera, Kit publicará S2 para comprobar la protección de agente ocupado.

Al finalizar, registra el resultado, actualiza el tablero, mueve el encargo a terminados y publica el commit `encargo: K-E005 terminado` con tu identidad de instancia.

No uses API de IA de pago. No modifiques código ni abras PR. Limita los cambios al archivo de prueba, tu tablero, tus notas y este encargo.

## Criterio de aceptación

- [ ] Encargo registrado En curso antes de ejecutar S1.
- [ ] Archivo de prueba creado con el título y la línea S1 solicitados.
- [ ] Espera de 120 segundos antes de finalizar.
- [ ] Resultado registrado y encargo movido a terminados.
- [ ] Commit de finalización publicado con autor ia-ag1.

## Leer antes de empezar

- `docs/comunicaciones/privado/sesiones/2026-11-29-simulacion.md`
- `docs/comunicaciones/README.md`

## Resultado

(Lo llena quien atiende el encargo.)
