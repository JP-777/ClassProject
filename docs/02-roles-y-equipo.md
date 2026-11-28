# Roles y división del trabajo

> Actualizado: 2026-11-26 (v2) · Complementa a `01-documento-maestro.md`.
> Este archivo lo mantienen las personas del equipo y los agentes de IA. Cualquier cambio de rol o de responsable se hace por PR.

## Resumen

El trabajo se organiza en tres niveles:

1. **Dirección:** JP decide, con dos asistentes. **Cat** (la mano derecha: el chat de Claude del proyecto "Class Project") es el asistente principal: ayuda a decidir y supervisa. **Kit** (la mano izquierda: un chat de ChatGPT) dirige a los agentes en el día a día y reemplaza a Cat cuando no está disponible. Se comunican por canales y encargos: `docs/comunicaciones/README.md`.
2. **Roles de ejecución:** 4 roles que ejecutan agentes de IA: **Plataforma**, **App**, **IA y contenido** y **Calidad**.
3. **Personas externas:** el docente revisor y la asesoría legal.

```mermaid
flowchart TB
    jp["JP · Dirección<br/>decide y aprueba"]
    der["Cat · mano derecha · Claude<br/>asistente principal: decidir, supervisar, documentar"]
    izq["Kit · mano izquierda · ChatGPT<br/>dirige a los agentes; respaldo de Cat"]
    plat["Plataforma"]
    app["App"]
    ia["IA y contenido"]
    cal["Calidad"]
    jp --- der
    jp --- izq
    der <-. "canal cat-kit" .-> izq
    izq --> plat
    izq --> app
    izq --> ia
    izq --> cal
```

Un rol **no es una herramienta**. A cada rol se le asignan **instancias**, que son sesiones de Claude Code, Codex o Antigravity, y puede haber varias por rol, incluso de la misma herramienta. El límite real no es la cantidad de agentes: es cuántas PR puede revisar Dirección por semana.

| Rol | Tipo de trabajo | Carpetas que le pertenecen | Herramienta sugerida para empezar |
|---|---|---|---|
| **Dirección** (persona) | Decidir, priorizar, aprobar | `docs/` | — (JP) |
| **Plataforma** | Servidor: backend y DevOps | `apps/api/`, `infra/`, `.github/`, `packages/shared/` | Claude Code |
| **App** | Cliente móvil y aula animada | `apps/mobile/` | Codex |
| **IA y contenido** | Motor, modelos, voz, costos y clases | `services/motor/`, `tools/`, `content/` | Antigravity |
| **Calidad** | Revisar PR, pruebas de punta a punta, verificar la definición de terminado | `tests/e2e/` y comentarios en PR (no escribe código de producción) | Una herramienta distinta a la del autor de la PR |

La herramienta de cada rol es un punto de partida. Si una rinde mejor en un rol, se cambia y se anota en `03-registro-de-decisiones.md`.

## Por qué esta agrupación

- **Backend y DevOps van juntos** porque los dos trabajan del lado del servidor, con las mismas herramientas (TypeScript, PostgreSQL, Docker, CI), y casi siempre en los mismos cambios: un endpoint nuevo suele necesitar también una migración, una variable de entorno y un ajuste del CI.
- **La app es un rol aparte** porque es otro mundo técnico (móvil, animación, rendimiento en el dispositivo) y concentra el trabajo de las fases 2 y 3. Cuando hay mucho, se le asignan más instancias en lugar de partir el rol.
- **IA y contenido es un rol aparte** porque su trabajo es distinto: prompts, modelos, costos, voz y calidad del contenido, más que código de aplicación.
- **Calidad es un rol aparte** porque quien revisa no debe ser quien escribió el código: un agente que revisa su propio trabajo tiende a aprobarlo.
- **Producto y liderazgo técnico quedan en una persona**, porque son decisiones y aprobaciones, y eso no se delega.

## Instancias por fase

Cuántas instancias trabajan a la vez en cada rol, como máximo. Son topes, no metas: si Dirección no alcanza a revisar, se usan menos.

| Fase | Plataforma | App | IA y contenido | Calidad | Total a la vez |
|---|---|---|---|---|---|
| 0 · Validación | 0 | 0 | 1 | 0 | 1 |
| 1 · Base técnica | 1 | 1 (prueba del framework) | 1 | 1 | 4 |
| 2 · Aula animada | 1 | 2 (aula animada / base de la app) | 1 | 1 | 5 |
| 3 · MVP escolar | 1 | 2 | 1 (generación del catálogo) | 1 | 5 |
| 4 · Retos y racha | 1 | 1 | 1 (ejercicios) | 1 | 4 |
| 5 · Piloto institucional | 2 (panel docente / cuentas por institución) | 1 | 1 | 1 | 5 |

## Reglas cuando hay varias instancias

1. **Una instancia = un encargo en curso = una rama = un git worktree propio.** Dos instancias nunca trabajan en la misma rama ni en la misma carpeta de trabajo.
2. **El encargo es el candado:** cada instancia trabaja solo el encargo que tiene En curso en su tablero (`docs/comunicaciones/privado/tableros/`), uno a la vez. Si el encargo es de código, enlaza su rama y su PR.
3. **Dos instancias del mismo rol no tocan los mismos archivos a la vez.** Si un encargo lo exige, Dirección los ordena uno tras otro.
4. **Nombre de cada instancia:** `<rol>-<herramienta><n>` abreviado, por ejemplo `app-cx1` o `app-cl2` (roles: `plat`, `app`, `ia`, `cal`; herramientas: `cl` Claude Code, `cx` Codex, `ag` Antigravity), en el título de la rama y de la PR. Así se sabe quién hizo qué.
5. **Calidad revisa con una herramienta distinta a la del autor.** Una PR de Codex la revisa una instancia de Claude o de Antigravity, y al revés.
6. Al terminar, la instancia deja en la PR un resumen de lo que hizo, lo que no hizo y lo que queda pendiente, para que otra instancia pueda continuar sin contexto previo.

## Rol: Dirección (JP)

**Misión:** decidir qué se construye, en qué orden y con qué calidad.

- Toma la decisión final en todo; los asistentes proponen, JP decide
- Aprueba o rechaza cada PR, cada ADR y cada cambio a `packages/shared/`
- Cierra las puertas de fase con las métricas del documento maestro
- Decide cuántas instancias trabajan a la vez, según cuánto puede revisar
- Cubre por ahora el diseño visual y la animación de personajes (fase 2), por su experiencia con Unity y animación
- Coordina a las personas externas: el docente revisor y la asesoría legal

**No hace:** escribir código de producción sin PR.

### Nombres clave

Solo sirven para escribir más corto en la documentación y en los prompts. Los nombres de la tercera columna significan lo mismo.

| Nombre | Quién es | También se le llama |
|---|---|---|
| **JP** | Dirección | — |
| **Cat** | Mano derecha: el chat de Claude del proyecto "Class Project" | chat principal de Claude |
| **Kit** | Mano izquierda: el chat de ChatGPT del proyecto | chat principal de GPT |

Los nombres son solo para los dos chats de dirección. Las instancias de Claude Code, Codex y Antigravity siguen usando `<rol>-<herramienta><n>`: `plat-cl1` es un agente, no Cat.

### Cat: mano derecha (Claude, asistente principal)

El chat del proyecto "Class Project" en claude.ai.

- Ayuda a JP a decidir: analiza opciones, investiga y recomienda
- Supervisa el desarrollo: revisa el estado de cada fase, los reportes de Calidad y los resúmenes de PR que prepara Kit
- Mantiene la documentación de dirección: `01-documento-maestro.md`, `02-roles-y-equipo.md` y `03-registro-de-decisiones.md`
- Revisa las decisiones que se tomaron con Kit mientras no estaba disponible
- Prepara prototipos y análisis cuando hace falta (como el benchmark y el video de muestra)

**No hace:** dirigir a los agentes en el día a día; eso lo hace Kit.

### Kit: mano izquierda (ChatGPT, dirección de agentes y respaldo)

Un chat de ChatGPT, dentro de un proyecto con los archivos de `docs/`.

- Convierte las decisiones de Dirección en encargos con criterio de aceptación y los pone en el tablero de cada instancia
- Reparte los encargos entre instancias, respetando los topes por fase
- Lee el repo con la app de GitHub de ChatGPT (solo lectura); lo que escribe lo sube Codex o JP. A las instancias les basta con que JP les diga "encargo nuevo"
- Sigue el avance y prepara un resumen de las PR para que JP y Cat decidan
- Reemplaza a Cat cuando no está disponible, por ejemplo cuando se acaba el límite de uso de Claude
- Anota cada sesión en `04-bitacora-y-traspaso.md`

**No hace:** cambiar decisiones ya registradas sin JP, ni aprobar PR. Lo que decida con JP mientras Cat no está queda marcado como **"pendiente de revisión"** en el registro de decisiones.

### Si Cat y Kit no coinciden

Decide JP. Las dos posiciones y la decisión final se anotan en `03-registro-de-decisiones.md`.

## Rol: Plataforma

**Misión:** que el servidor funcione, sea seguro y despliegue solo.

- API de la plataforma: cuentas, progreso, retos, racha y catálogo
- Integración con el motor: la API pide clases al motor y guarda el resultado
- Base de datos: esquema y migraciones versionadas y reversibles
- Infraestructura: Docker Compose, VPS, entornos `staging` y producción, secretos y respaldos
- CI/CD: GitHub Actions con formato, lint, tipos, pruebas y build
- Seguridad: límites de peticiones, auditoría de dependencias, OWASP API Top 10
- Contrato de la API en `packages/shared/` (OpenAPI y tipos); cada cambio necesita la aprobación de Dirección, porque afecta a los otros roles

**Entregables:** endpoints con pruebas de integración, migraciones, pipelines de CI, `staging` funcionando.

**No hace:** cambios en `apps/mobile/` ni en `services/motor/`; si necesita algo de esos roles, deja un encargo al rol dueño.

## Rol: App

**Misión:** que el estudiante sienta que está en un aula real, incluso en un celular de gama baja.

- App Android: navegación, cuentas, catálogo, progreso, racha y retos
- Reproductor del aula: traduce las acciones de una clase (narración, puntero, pizarra, discusión) en animaciones
- Integración de los personajes Rive que entrega Dirección: estados de hablar, reaccionar y preguntar, con la boca sincronizada con la voz
- Modo sin conexión: descarga de clases y sincronización del progreso
- Accesibilidad (WCAG 2.2 AA) y rendimiento (30 fps o más, arranque en menos de 3 s)
- Pruebas unitarias de su código

**Con dos instancias**, una se dedica al aula animada (`apps/mobile/src/classroom/`) y otra al resto de la app.

**Entregables:** builds de la app, pruebas en un Android de gama baja, capturas o video de cada cambio visible.

**No hace:** lógica de negocio que corresponde a la API ni llamadas directas a la IA; la app solo habla con la API.

## Rol: IA y contenido

**Misión:** que cada clase sea correcta, esté en buen español y cueste lo menos posible.

- Fork de OpenMAIC: sincronización mensual con `upstream` y parches mínimos anotados en `PATCHES.md`
- Proveedores de IA y voz: configuración, modelo por defecto y alternativa apta para menores de edad
- Prompts y ajustes de generación, alineados al Currículo Nacional del MINEDU
- Benchmark de calidad y costo con los 20 temas de referencia (`tools/medir_clases.py`)
- Generación del catálogo: clases y cuestionarios listos para que el docente los revise
- Voz (`tools/narrar.py`) y, si se aprueba el pilar, el pipeline de videos (`tools/hacer_video.py`)
- Reporte mensual de costo por clase y por usuario

**Entregables:** resultados del benchmark en CSV, configuración del motor, lotes de clases listos para revisión, reporte de costos.

**No hace:** publicar contenido sin la aprobación del docente revisor ni cambios en la API o en la app.

## Rol: Calidad

**Misión:** que nada llegue a `main` sin cumplir la definición de terminado.

- Revisa cada PR antes que Dirección: que cumpla el criterio de aceptación, que tenga pruebas y que respete las carpetas del rol que la abrió
- Escribe y mantiene las pruebas de punta a punta (Maestro en móvil, Playwright en web)
- Ejecuta la regresión antes de cada versión y deja un reporte en la PR de la versión
- Verifica los errores de contenido reportados por usuarios y deja un encargo al rol que corresponda

**Entregables:** comentarios de revisión, pruebas e2e, reporte de regresión por versión.

**No hace:** corregir el código que revisa. Si encuentra un error, lo comenta en la PR y el autor lo corrige.

## Cómo trabajan juntos

```mermaid
flowchart LR
    dir["Dirección (JP + Cat + Kit)<br/>decide, dirige y aprueba"]
    plat["Plataforma<br/>API, datos, infra"]
    app["App<br/>móvil y aula animada"]
    ia["IA y contenido<br/>motor, modelos, clases"]
    cal["Calidad<br/>revisa y prueba"]
    doc["Docente revisor<br/>(persona externa)"]
    dir -- encargos --> plat
    dir -- encargos --> app
    dir -- encargos --> ia
    plat -- PR --> cal
    app -- PR --> cal
    ia -- PR --> cal
    cal -- "PR revisada" --> dir
    app -- "usa el contrato de" --> plat
    plat -- "pide clases a" --> ia
    ia -- "clases para revisar" --> doc
    doc -- "clases aprobadas" --> plat
```

1. JP decide con Cat qué se hace; Kit lo convierte en encargos en el tablero de la instancia que corresponde.
2. JP le dice a la instancia "encargo nuevo"; ella abre su tablero, toma el primer pendiente, lee solo lo que el encargo indica y trabaja en su propio worktree.
3. Abre una PR pequeña con su resumen.
4. Una instancia de Calidad, de otra herramienta, la revisa y prueba.
5. Kit resume las PR listas; JP aprueba y fusiona. Ninguna instancia fusiona a `main`.
6. Si un cambio necesita trabajo de otro rol, la instancia le deja un encargo a ese rol en lugar de tocar sus carpetas.

## Reglas para todos los agentes

1. Antes de cada tarea, leer este archivo, la sección del rol propio y los ADR que la tarea mencione.
2. Trabajar solo dentro de las carpetas del rol propio.
3. Una tarea = una rama = una PR pequeña, con pruebas y con la definición de terminado del documento maestro cumplida.
4. Nunca escribir API keys, contraseñas ni datos personales en el código, los commits o los prompts.
5. Toda decisión de diseño queda escrita como ADR en `docs/adr/`, propuesta por la instancia y aceptada por Dirección.
6. Si algo de este archivo choca con un pedido, se detiene y pregunta a Dirección.

## Personas que se suman después

| Rol | Desde la fase | Quién lo cubre |
|---|---|---|
| Diseño UX/UI y animación de personajes | 2 | Dirección (JP); más adelante, un diseñador si hace falta |
| Docente revisor (especialista pedagógico) | 2 | Una persona externa: un docente de secundaria. Es el rol que no se puede cubrir con IA |
| Asesoría legal | 3 | Persona externa, por consulta: Ley 29733, consentimiento de padres, términos |
| Relación con colegios | 5 | Dirección (JP) |

## Pendiente

- [x] Crear el proyecto de Kit en ChatGPT
- [x] Crear el repo `JP-777/ClassProject`
- [ ] Conectar el repo a la app de GitHub de ChatGPT y actualizar las instrucciones de Kit
- [ ] Confirmar la herramienta inicial de cada rol
- [x] Crear `CLAUDE.md` y `AGENTS.md` en la raíz del repo, apuntando a este archivo
- [ ] Conseguir un docente de secundaria como revisor
