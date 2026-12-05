# Hoja de ruta por módulos

> Cat, 2026-12-05. Propuesta; la aprueba JP.
> Divide todo el desarrollo, desde hoy hasta el final, en **módulos**. **Un módulo = una sesión de trabajo** (un día de unas 8 horas). Las fases, sus puertas y el alcance vienen de `01-documento-maestro.md`; los topes de agentes por fase, de `02-roles-y-equipo.md`.

## Para qué sirve

Que cada sesión empiece sabiendo qué tiene que salir y termine sabiendo si salió. Sin hoja de ruta, el trabajo se alarga solo: es lo que pasó con Kit Local del 1 al 5 de diciembre (48 versiones y la fase 0 parada).

## Reglas contra atascos y bucles

1. **El plan de sesión sale del módulo.** Cuando JP dice "Plan de sesión", Cat toma el siguiente módulo de esta hoja y lo detalla en `privado/sesiones/AAAA-MM-DD.md`. Lo que no está en el módulo no se hace en esa sesión.
2. **Cada módulo tiene una salida**: una condición comprobable que dice si terminó. Al cierre, Cat la revisa: **cumplida** o **no cumplida**, sin "casi".
3. **Un solo rescate.** Si la salida no se cumple, el módulo se repite una vez como "rescate" (por ejemplo, M02-R), solo con lo que faltó. Si el rescate tampoco la cumple, **se para**: Cat y JP replantean (partir el módulo, recortar alcance o cambiar el enfoque) antes de seguir. Nunca hay un tercer intento igual.
4. **Las herramientas tienen sus propios módulos** (H1, H2…), como mucho uno entre fase y fase. Durante un módulo de producto, Kit Local solo se toca si un fallo **bloquea** la sesión; las mejoras esperan al siguiente módulo H, en una sola PR revisada por Cat.
5. **Tope de gasto por módulo.** Los módulos que llaman a la IA tienen un tope en dólares. Si se alcanza, se detiene y se avisa; no se sigue "solo un poco más".
6. **Las puertas no se saltan.** El último módulo de cada fase es su cierre: Cat revisa la puerta y JP decide si se pasa. Si no se cumple, se agregan como mucho dos módulos de rescate; si tampoco, se replantea la fase.
7. **Cada fase tiene un módulo de colchón** para imprevistos. Si no se usa, la fase termina antes.
8. **Los cambios a esta hoja los aprueba JP.** Cat la actualiza al cerrar cada fase, con lo aprendido; los módulos de las fases 4 a 6 se detallan cuando les toque.

## Trabajo en simultáneo

Desde la fase 1 trabajan varios agentes a la vez, uno por rol (máximo según `02-roles-y-equipo.md`). En cada módulo, cada agente tiene su propio entregable; los entregables de un mismo módulo no dependen entre sí, para que nadie espere a otro. Las PR se fusionan al cierre del módulo o en la pausa de la mañana o de la tarde.

Kit Local hoy solo dirige a `ia-ag1`; el módulo **H1** lo prepara para varios agentes antes de la fase 1. Mientras JP no esté (por ejemplo, si se queda dormido), los agentes siguen con su siguiente encargo, pero ninguna PR entra a `main` sin que JP la vea.

Agentes: **plat** = `plat-cl1` (Plataforma), **app** = `app-cx1` (App), **ia** = `ia-ag1` (IA y contenido), **cal** = `cal-cl1` (Calidad).

## Resumen

| Fase | Módulos | Sesiones (con colchón) | Semanas aprox. |
|---|---|---|---|
| 0 · Validación | M01–M05 | 5 | 1 |
| Herramientas | H1 | 1 | — |
| 1 · Base técnica | M06–M12 | 7 | 1.5 |
| 2 · Aula animada | M13–M27 | 15 | 3 |
| 3 · MVP universitario | M28–M39 | 12, más la beta | 2.5, más 2 de beta |
| 4 · Retos y racha | M40–M45 | 6 | 1.5 |
| 5 · Piloto institucional | M46–M53 | 8, más el piloto | 2, más 6 de piloto |
| 6 · Escolares, oficios y videos | M54–M60 | 7 (provisional) | 1.5 |

Hasta el MVP (fases 0 a 3) son **40 sesiones**: unas 8 semanas a 5 sesiones por semana, más la beta. Encaja en las 10 a 14 semanas del documento maestro, con margen para rescates. Algunas esperas no dependen de nosotros (revisión del contenido, pilotos, Google Play, la beta, la universidad); mientras tanto se avanza con el siguiente módulo que no dependa de ellas.

## Fase 0 · Validación

Un solo agente (`ia-ag1`). Puerta: **costo por clase conocido y proveedor de IA definido**.

| Módulo | Objetivo | Trabajo | Salida | Tope |
|---|---|---|---|---|
| **M01** | Script confiable y Flash medido | ia: arreglar `medir_clases.py` (cancelar al agotar el tiempo, costo de toda clase, precio por fecha, voz incluida, pausa); medir **Flash**: 1 clase de prueba y, si cuesta menos de $1.50, las otras 4 | PR del script fusionada; 5 filas de Flash en el CSV con costo | Lo que fije JP |
| **M02** | Hydrogen medido e interactivo probado | ia: Hydrogen, 1 clase de prueba y, si pasa, las otras 4; una clase con modo interactivo (simulación o minijuego) en el modelo más barato; `resumen-etapa1.md` | 5 filas de Hydrogen, 1 interactiva y el resumen | Lo que fije JP |
| **M03** | Calidad evaluada y modelo elegido | JP evalúa las clases con la rúbrica; Cat aplica la regla de decisión; JP hace los 3 pilotos en casa | Rúbrica llena y modelo para la etapa 2 elegido | — |
| **M04** | Etapa 2 | ia: los temas de la etapa 2 en el modelo elegido (cuántos, según el presupuesto); temario de Cálculo I con sumillas públicas | Filas de la etapa 2 en el CSV; `content/cursos/calculo-1/temario.md` | Lo que fije JP |
| **M05** | Cierre de la fase 0 | Cat: costo por clase, ADR 0002 (proveedor y modelo de IA), decisión del catálogo y de ADR 0001 con JP; revisión de la puerta | Puerta f0 cumplida y decisiones registradas | — |

## H1 · Kit Local para varios agentes

Entre la fase 0 y la 1. Kit, con revisión de Cat.

| Módulo | Objetivo | Trabajo | Salida |
|---|---|---|---|
| **H1** | Dirigir hasta 4 agentes a la vez | Kit: quitar `ia-ag1` fijo (45 lugares) y leer el equipo de `instancias.conf` y del plan; verificar identidad, tablero, pestaña y captura **por agente**; las fusiones e instalaciones piden clic; juntar en la misma PR las mejoras pendientes que JP apruebe | Ensayo con 2 agentes reales (encargos de prueba sin código): cada aviso llega al agente exacto, cada resultado vuelve a Kit; PR revisada por Cat y fusionada |

## Fase 1 · Base técnica

Hasta 4 agentes. Puerta: **framework elegido, CI en verde y staging funcionando**.

| Módulo | plat | app | ia | cal | Salida |
|---|---|---|---|---|---|
| **M06** | Monorepo (`apps/mobile`, `apps/api`, `services/motor`, `packages/shared`) y protección de `main` | — | Temario de Química General | Convenciones de pruebas y plantilla de PR | Monorepo en `main` con protección activa |
| **M07** | Fork de OpenMAIC en `services/motor` con remoto `upstream` y `PATCHES.md`; Docker Compose local | Prueba del framework, día 1: React Native con 2 personajes Rive de muestra | Temario de Estadística General | CI: lint y pruebas en cada PR | Motor corre desde el monorepo; CI en verde |
| **M08** | API mínima: estado del servicio; ADR de autenticación | Prueba en React Native, día 2: medir fps y memoria | Visemas para el lip sync: cómo sacarlos de la voz (ADR 0001) | Pruebas de la API | API responde `/health` en CI |
| **M09** | Autenticación con el servicio elegido | Prueba en Flutter: misma escena | Prototipo de visemas sobre una clase del benchmark | Pruebas de autenticación | Login de prueba funciona en local |
| **M10** | Lista de clases del motor por la API | Medición de ambos en un Android de gama baja; informe | — | Revisión del informe | JP y Cat deciden ADR 0001 (framework) |
| **M11** | Staging en un VPS con Docker Compose y despliegue desde `main` (JP contrata el VPS antes) | Base de la app en el framework elegido | — | Pruebas de humo contra staging | Staging accesible y desplegando solo |
| **M12** | Colchón y cierre de la fase 1 | | | | Puerta f1 cumplida |

## Fase 2 · Aula animada

Hasta 5 agentes (app ×2). Puerta: **30 fps en gama baja y aula aprobada por los pilotos**. Antes de M13, JP decide quién diseña la mascota y los personajes (él, un ilustrador o generados y retocados).

| Módulo | Objetivo | Trabajo principal | Salida |
|---|---|---|---|
| **M13** | Guía de estilo | Paleta, tipografía, íconos; Cat y JP deciden; app la pasa a tokens de diseño | `docs/diseno/guia-de-estilo.md` y tokens en `packages/shared` |
| **M14** | Mascota y elenco | Bocetos del profesor y de 2 o 3 compañeros; JP elige | Diseños aprobados |
| **M15** | Profesor en Rive (1) | Estados reposo y hablar, con boca por visemas | Profesor habla una narración real en la app |
| **M16** | Profesor en Rive (2) y compañeros | Reaccionar y preguntar; compañeros con reposo y reacción | Los cuatro estados del profesor y los compañeros en la app |
| **M17** | Visemas en el motor | ia y plat: el motor guarda los visemas al generar la voz, con RMS como respaldo | Clase generada trae visemas; la app los usa |
| **M18** | Escenario | Aula, pizarra, pupitres y transiciones | Escena completa a 30 fps en gama baja |
| **M19** | Reproductor (1): formato | Modelo de una clase de OpenMAIC en `packages/shared` y carga desde la API | La app carga una clase real desde staging |
| **M20** | Reproductor (2): voz | Narración, audio y subtítulos sincronizados | Una escena se reproduce entera con voz y subtítulos |
| **M21** | Reproductor (3): pizarra | Puntero y dibujo en la pizarra | Diapositivas y pizarra de una clase real |
| **M22** | Reproductor (4): compañeros | Discusión: los compañeros preguntan y reaccionan | Escena de discusión reproducida |
| **M23** | Controles | Pausa, velocidad, avanzar y retroceder | Clase completa navegable |
| **M24** | Rendimiento | Perfilar y optimizar en gama baja | 30 fps sostenidos en la clase completa |
| **M25** | Pilotos | JP prueba con los 3 pilotos; cal registra observaciones | Lista de cambios priorizada |
| **M26** | Correcciones | Los cambios de la lista | Pilotos aprueban el aula |
| **M27** | Colchón y cierre de la fase 2 | | Puerta f2 cumplida |

## Fase 3 · MVP universitario

Hasta 5 agentes. Puerta: **60 % completa su primera clase en la beta**. En paralelo, JP consigue el revisor del contenido y abre la cuenta de Google Play.

| Módulo | Objetivo | Trabajo principal | Salida |
|---|---|---|---|
| **M28** | Cuentas | Registro, inicio de sesión y verificación de mayoría de edad | Una cuenta nueva entra a la app |
| **M29** | Progreso y catálogo | Progreso guardado en la API; pantalla de catálogo | El progreso sobrevive a reinstalar la app |
| **M30** | Cálculo I | ia: generar sus 12 a 15 clases; app: pantalla de curso | Clases en el panel, listas para revisar |
| **M31** | Química General | ia: generar sus clases; app: cuestionario al final de cada clase | Clases generadas; cuestionario funciona |
| **M32** | Estadística General | ia: generar sus clases; app: descarga sin conexión | Clases generadas; una clase se ve sin internet |
| **M33** | Revisión del contenido | Revisor y JP revisan; ia corrige; plat: audio e imágenes en almacenamiento y CDN | Al menos un curso completo aprobado y publicado |
| **M34** | Observabilidad | Sentry, métricas y botón de reportar error | Un error de prueba aparece en Sentry |
| **M35** | Legal | Política de privacidad y términos (borrador de Cat, revisión del abogado), consentimiento en la app | Textos publicados y aceptados al registrarse |
| **M36** | QA integral | cal: recorrido completo en varios teléfonos; todos corrigen | Sin fallos graves abiertos |
| **M37** | Google Play | Ficha, capturas, prueba cerrada configurada | Build aprobado en la prueba cerrada |
| **M38** | Lanzamiento de la beta | 20 a 30 universitarios invitados; seguimiento diario | Beta corriendo y métricas llegando |
| **M39** | Colchón y cierre de la fase 3 | Tras unas 2 semanas de beta | Puerta f3 medida |

## Fase 4 · Retos y racha

Hasta 4 agentes. Puerta: **15 % de usuarios activos con racha de 7 días**. Se detalla al cerrar la fase 3.

| Módulo | Objetivo |
|---|---|
| **M40** | Generador de ejercicios cortos a partir de cada clase |
| **M41** | Revisión de ejercicios y pantalla de retos diarios |
| **M42** | Racha, puntos y niveles |
| **M43** | Recordatorios (notificaciones) |
| **M44** | Repaso espaciado de lo que el usuario falla |
| **M45** | Colchón y cierre de la fase 4 |

## Fase 5 · Piloto institucional

Hasta 5 agentes. Puerta: **70 % de los docentes publica al menos 3 clases**. Se detalla al cerrar la fase 4.

| Módulo | Objetivo |
|---|---|
| **M46** | Panel docente simplificado y en español |
| **M47** | Cuentas por institución |
| **M48** | Reportes por alumno |
| **M49** | Licencia por número de cuentas |
| **M50** | Revisión legal de datos personales |
| **M51** | Propuesta y acuerdo piloto con una universidad o instituto |
| **M52** | Arranque del piloto y seguimiento (unas 6 semanas, en paralelo con la fase 6) |
| **M53** | Colchón y cierre de la fase 5 |

## Fase 6 · Escolares, oficios y videos (provisional)

Depende del MVP y de la respuesta sobre menores. Se replantea al cerrar la fase 5.

| Módulo | Objetivo |
|---|---|
| **M54** | Catálogo escolar según el Currículo Nacional |
| **M55** | Consentimiento de los padres y proveedor de IA que permita menores |
| **M56** | Acuerdo piloto con un colegio particular |
| **M57** | Catálogo de oficios, con advertencias de seguridad |
| **M58** | Prototipo de video dentro de una clase |
| **M59** | Videos en la app, si el pilar se aprueba |
| **M60** | Colchón y cierre |

## Fuera de los módulos (JP, en paralelo)

- Consulta a Google sobre contenido pregenerado para menores y consulta a un abogado (Ley 29733).
- Conseguir el revisor del contenido universitario y los pilotos.
- Contratar el VPS (antes de M11) y abrir la cuenta de Google Play (antes de M37).
