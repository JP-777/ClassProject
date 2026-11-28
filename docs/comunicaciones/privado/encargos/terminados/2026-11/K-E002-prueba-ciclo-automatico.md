---
id: K-E002
titulo: Prueba del ciclo automático
para: ia-ag1
de: Kit
estado: terminado
prioridad: alta
contexto: nuevo
creado: 2026-11-28
terminado: 2026-11-28
enlaces: docs/comunicaciones/privado/sesiones/2026-11-28.md; C-E003
---

## Qué hay que hacer

Validar el ciclo automático de asignación y recepción de resultados de Kit Local, según el primer trabajo del plan de sesión.

Escribe tus notas de contexto iniciales en `docs/comunicaciones/privado/notas/ia-ag1.md`, con un máximo de 60 líneas. Incluye:

- Tu nombre y rol.
- Tu herramienta y versión, obtenida con `agy --version`.
- Tu carpeta de trabajo.
- Las carpetas asignadas a tu rol.
- Cómo sabes cuál es tu nombre de instancia.

No realices llamadas a APIs de IA de pago, no generes clases y no modifiques código.

Marca el encargo en curso y publica su inicio según el protocolo habitual. Al terminar, llena Resultado, actualiza el tablero, mueve el encargo a terminados y publica el cierre con el mensaje exacto `encargo: K-E002 terminado`.

## Criterio de aceptación

- [x] Las notas contienen todos los datos solicitados y no exceden 60 líneas.
- [x] No se modifica código ni se realizan llamadas a APIs de IA de pago.
- [x] Se completa el procedimiento normal de inicio y cierre del encargo.
- [x] El resultado se publica en un único commit de cierre cuyo autor es ia-ag1 <ia-ag1@classproject.invalid>.
- [x] El commit de cierre tiene el mensaje `encargo: K-E002 terminado` y solo afecta las notas, el tablero y el archivo del encargo, incluido su traslado a terminados.
- [x] El commit de cierre queda publicado en main.

## Leer antes de empezar

- `docs/comunicaciones/README.md`
- `docs/02-roles-y-equipo.md` (sección IA y contenido).
- `docs/comunicaciones/privado/sesiones/2026-11-28.md` (primer trabajo).

## Resultado

- **Qué se hizo:** Se validó el ciclo de inicio y cierre de encargos en `main`. Se publicaron las notas de contexto iniciales en `docs/comunicaciones/privado/notas/ia-ag1.md` (35 líneas) con nombre de instancia (`ia-ag1`), rol (`IA y contenido`), herramienta y versión (`agy --version` → `1.5.19`), carpeta de trabajo (`~/ClassProject/agentes/ia-ag1`), carpetas asignadas al rol (`services/motor/`, `tools/`, `content/`) y cómo se determina el nombre de instancia (`basename "$PWD"`). No se modificó código ni se hicieron llamadas a APIs de IA de pago.
- **Rama / PR:** No aplica (solo cambios en `docs/comunicaciones/` directo en `main`). Commit de inicio: `a4edfaf`. Commit de cierre: `encargo: K-E002 terminado`.
- **Pendiente:** Nada pendiente para `K-E002`. Queda listo para recibir el siguiente encargo en el tablero.
