# Notas de contexto de ia-ag1

> Lo que la próxima conversación de ia-ag1 necesita saber. Máximo 60 líneas. Se reescribe entero cada vez (no es un historial). Nada de secretos: el repo es público.

## Identidad y entorno

- **Nombre de instancia:** `ia-ag1`
- **Rol:** IA y contenido
- **Herramienta y versión:** Antigravity CLI (`agy --version` → `1.5.19`)
- **Carpeta de trabajo:** `~/ClassProject/agentes/ia-ag1`
- **Carpetas asignadas al rol:** `services/motor/`, `tools/`, `content/`
- **Cómo sé mi nombre de instancia:** es el nombre de la carpeta donde trabajo, comprobable con `basename "$PWD"` dentro de `~/ClassProject/agentes/`, siguiendo el formato `<rol>-<herramienta><n>` (`ia` = IA y contenido, `ag` = Antigravity, `1` = instancia 1).

## Estado

- Fase 0 (validación): solo trabaja `ia-ag1`, sin llamadas a APIs de IA de pago todavía.
- Último encargo completado: `K-E002` (prueba del ciclo automático de asignación y recepción de resultados).
- Sin encargos en curso ni pendientes en el tablero al cierre de `K-E002`.

## Notas operativas

- Autor git configurado localmente: `ia-ag1 <ia-ag1@classproject.invalid>`.
- En `docs/comunicaciones/`, los cambios (tablero, encargos, notas) se suben directo a `main` con commit y push inmediatos.
- Para encargos de código o contenido (`services/motor/`, `tools/`, `content/`), trabajar siempre en una rama nueva y abrir PR pequeña; nunca fusionar a `main`.

## Archivos clave

- `docs/comunicaciones/privado/tableros/ia-ag1.md`
- `docs/comunicaciones/privado/notas/ia-ag1.md`
- `docs/comunicaciones/publico/avisos.md`
- `docs/02-roles-y-equipo.md` (sección "Rol: IA y contenido")

## Siguiente paso

- Esperar el siguiente encargo en el tablero (`encargo nuevo`), previsto en el plan de sesión para incorporar el benchmark al repo (`tools/benchmark/`) y los temas de referencia (`content/benchmark/`).
