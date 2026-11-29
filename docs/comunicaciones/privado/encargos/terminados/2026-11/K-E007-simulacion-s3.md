---
id: K-E007
titulo: Simulación S3 - Empezar de cero
para: ia-ag1
de: Kit
estado: terminado
prioridad: alta
contexto: nuevo
creado: 2026-11-29
terminado: 2026-11-29
enlaces: C-E003; K-E005; K-E006; docs/comunicaciones/privado/sesiones/2026-11-29-simulacion.md
---

## Qué hay que hacer

Ejecuta S3 del plan de simulación de Cat.

Oriéntate mediante tus notas de contexto y los documentos correspondientes, sin depender de la conversación anterior.

Registra primero el encargo En curso y publica ese cambio según el procedimiento habitual.

Lee el archivo `docs/comunicaciones/privado/pruebas/simulacion-2026-11-29.md` y cuenta las líneas correspondientes a las etapas S anteriores.

Agrega una línea con el formato:

`- S3 ok · <fecha y hora> · líneas S previas: <cantidad>`

Conserva intacto el contenido existente.

Actualiza tus notas de contexto y explica en el resultado cómo recuperaste la información necesaria para continuar el trabajo.

Al finalizar, registra el resultado, actualiza el tablero, mueve el encargo a terminados y publica el commit `encargo: K-E007 terminado` con tu identidad de instancia.

No uses API de IA de pago. No modifiques código ni abras PR. Limita los cambios al archivo de prueba, tu tablero, tus notas y este encargo.

## Criterio de aceptación

- [x] Orientación mediante las notas de contexto.
- [x] Encargo registrado En curso.
- [x] Cantidad de líneas S anteriores calculada correctamente.
- [x] Línea S3 agregada sin modificar las anteriores.
- [x] Notas de contexto actualizadas.
- [x] Resultado registrado y encargo movido a terminados.
- [x] Commit de finalización publicado con autor ia-ag1.

## Leer antes de empezar

- `docs/comunicaciones/privado/sesiones/2026-11-29-simulacion.md`
- `docs/comunicaciones/privado/notas/ia-ag1.md`
- `docs/comunicaciones/README.md`

## Resultado

- **Qué se hizo:**
  - Se registró `K-E007` en curso en el tablero y en el encargo, publicado en `main` (`fa5323a`, `encargo: K-E007 en curso`).
  - Se leyó `docs/comunicaciones/privado/pruebas/simulacion-2026-11-29.md`, se verificaron **2** líneas S previas (`S1` y `S2`) y se agregó al final la línea `- S3 ok · 2026-11-29 01:15:54 -0500 · líneas S previas: 2` sin modificar las anteriores.
  - Se actualizaron `docs/comunicaciones/privado/notas/ia-ag1.md` (<= 60 líneas) y `docs/comunicaciones/privado/tableros/ia-ag1.md` (quitado de En curso y agregado arriba de Terminados recientes manteniendo los últimos 5).
  - Se movió este encargo a `docs/comunicaciones/privado/encargos/terminados/2026-11/K-E007-simulacion-s3.md`.
- **Cómo se recuperó el contexto (conversación nueva sin historial previo):**
  - Siguiendo `AGENTS.md` tras `git pull`, se verificó la identidad (`ia-ag1` mediante `basename "$PWD"` y `git config`), se leyeron `docs/comunicaciones/publico/avisos.md` (Vigentes), el tablero propio `docs/comunicaciones/privado/tableros/ia-ag1.md`, las notas `docs/comunicaciones/privado/notas/ia-ag1.md` (donde constaban el estado de Fase 0, las etapas S1/S2 completadas, S3 pendiente y las PR #1/#2 abiertas), `docs/comunicaciones/README.md`, `docs/02-roles-y-equipo.md` (rol IA y contenido) y los archivos indicados en el encargo (`docs/comunicaciones/privado/sesiones/2026-11-29-simulacion.md` y `docs/comunicaciones/privado/pruebas/simulacion-2026-11-29.md`). No se dependió de la conversación anterior ni se abrieron tableros ajenos ni `terminados/`.
- **Rama / PR:** Directo en `main` (solo `docs/comunicaciones/`; sin API de pago, sin código y sin PR).
- **Pendiente:** Ninguna acción pendiente por parte de `ia-ag1` en la simulación; resta el cierre de sesión por parte de Kit.
