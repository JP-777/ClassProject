# Documento maestro — App educativa basada en OpenMAIC

> Actualizado: 2026-11-25 · Autor: JP
> Versión en Markdown del documento maestro original (Claude Docs). Este es el archivo de referencia: cualquier cambio se hace aquí, por PR.

## Resumen ejecutivo

Vamos a construir un aula virtual animada en español, sobre el motor de código abierto OpenMAIC, para que cualquier persona aprenda un tema concreto sin las distracciones de YouTube. El lanzamiento va por etapas: primero **universitarios** de los primeros ciclos; en paralelo se prepara la versión para **escolares** de colegios particulares, con cursos del Currículo Nacional del MINEDU, que sale cuando esté resuelto el uso de IA con menores; después, adultos que aprenden un oficio.

- **Propuesta de valor:** una clase que se siente como un aula real (profesor y compañeros animados, pizarra, preguntas) y termina en un cuestionario, más retos diarios con racha para no perder el hábito.
- **Lo que aportamos sobre OpenMAIC:** la experiencia. OpenMAIC ya genera clases interactivas; nosotros le damos personajes animados, una interfaz simple al estilo Duolingo y contenido revisado por personas.
- **Estado actual:** OpenMAIC corre en la laptop de desarrollo (Arch Linux) y genera clases en español con voz de Gemini (Kore). El plan gratuito de Gemini no alcanza para medir en serio; falta activar Google AI Pro.
- **Decisión tomada (2026-11-29):** los términos de Gemini prohíben apps usadas por menores de 18, así que el MVP es para universitarios, con Gemini completo. Para escolares se pide a Google confirmación sobre el contenido pregenerado y, para IA en vivo, se usaría Anthropic u OpenAI con salvaguardas (ver `investigacion/ia-y-menores-de-edad.md`).

## Lo que ya sabemos

La base técnica funciona y legalmente se puede usar con fines comerciales; lo que limita hoy es el costo y las reglas del proveedor de IA. Hallazgos de la exploración del 23 al 25 de noviembre de 2026:

| Tema | Hallazgo | Qué implica |
|---|---|---|
| Motor | OpenMAIC 1.5 (Next.js, PostgreSQL, Docker) genera clases con profesor IA, compañeros IA, pizarra, cuestionarios y modo interactivo (simulaciones, minijuegos, 3D) | Ahorra meses de trabajo en la generación de clases |
| Personajes | Profesor y compañeros son retratos fijos con globo de texto y voz; no hay animación de personajes | Aquí está nuestro aporte principal |
| Licencia | MIT: uso comercial permitido, hay que conservar el aviso de copyright; el nombre y el logo no se pueden usar. Una pieza (`mathml2omml`) es LGPL-3.0 | Marca propia; aviso de licencias en la app |
| Términos de Gemini | Prohíben apps dirigidas a menores de 18 o que probablemente usen menores (revisado el 2026-11-29). Anthropic y OpenAI lo permiten con salvaguardas | MVP con universitarios; escolares en paralelo (`investigacion/ia-y-menores-de-edad.md`) |
| Plan gratuito | 5 peticiones por minuto en `gemini-3.8-flash`, 10 audios de voz por día y errores de alta demanda: 2 de 3 clases salieron, recortadas | Solo sirve para una demo |
| Consumo | Unos 26 mil tokens en una clase de 1 escena y 82 mil en 5 escenas: entre 15 y 25 mil tokens por escena, sin voz | Base para estimar costos |
| Voz | Gemini TTS (voz Kore) suena natural y expresiva en español; Brave en Linux no tiene voces nativas | Voz administrada en el servidor |
| Editor | Viene apagado; se activa con `NEXT_PUBLIC_MAIC_EDITOR_ENABLED=true` y permite regenerar la voz por diapositiva | El docente puede revisar y corregir |
| Video con código | Los canales 1X1Y usan Claude Code, Manim, Remotion y voz de ElevenLabs. Nuestro prototipo de 82 s con voz, subtítulos y mascota se renderizó en unos 45 s | Videos baratos y precisos, sin modelos de video |
| Google AI Pro (estudiante) | S/ 18.99 al mes; incluye 10 USD mensuales en créditos de Cloud para la API de Gemini y Antigravity con Gemini 4 Carbon y Claude Opus 5.5 | Saldo para pruebas y una herramienta más de desarrollo |

Herramientas creadas en la exploración: `medir_clases.py` (mide tiempo, tokens y reintentos por clase), `narrar.py` (voz con Gemini TTS) y `hacer_video_v2.py` (video sincronizado con la voz).

## Definición del producto

El MVP es una app Android para **universitarios de los primeros ciclos**, con clases en aula animada, cuestionario y racha diaria, sobre cursos generales revisados por nosotros. Todo lo demás llega después, por etapas.

### Públicos por etapa

| Etapa | Público | Usuario piloto | Por qué en ese orden |
|---|---|---|---|
| 1 | Universitarios de los primeros ciclos | Una estudiante universitaria cercana | Mayores de edad: se puede usar Gemini completo, con IA en vivo; tienen el problema de la distracción y cursos generales comunes a muchas carreras |
| 2 | Escolares de colegios particulares (en preparación desde el inicio) | Una escolar cercana, con un adulto que revisa | Los cursos siguen el Currículo Nacional del MINEDU. Sale cuando Google confirme el contenido pregenerado (o con otro proveedor para la IA en vivo) y con el consentimiento de los padres resuelto |
| 3 | Adultos que aprenden un oficio | Un técnico electricista que quiere aprender electrónica | Nicho poco atendido en español; exige advertencias de seguridad |

### Los tres pilares

1. **Clase en aula real (prioridad 1).** La interfaz, los gráficos y las animaciones tienen que hacer sentir que estás en un salón: profesor y compañeros como personajes animados que hablan, reaccionan y preguntan; pizarra que se dibuja; cuestionario al final. El contenido lo genera OpenMAIC y una persona lo revisa antes de publicarlo.
2. **Retos diarios y racha (prioridad 2).** Después de cada clase se desbloquean ejercicios cortos sacados de esa clase, disponibles cada día. Racha, puntos y niveles mantienen el hábito, y los temas que fallas vuelven a aparecer.
3. **Videos dentro de la clase (en discusión).** Videos animados generados con código que el profesor "pone" en clase, como en un colegio, y sobre los que luego pregunta. Opcionalmente, también como repaso.

### Personaje mascota

Un personaje guía recurrente da identidad a la app, como el búho de Duolingo. El prototipo "Profe Michi" (gato gris con lentes, que mueve la boca con la voz) probó la idea; el diseño final, su nombre y su elenco de compañeros se definen en la etapa de diseño.

### Alcance del MVP

**Entra:**

- App Android para universitarios (18 años o más, con verificación de edad al registrarse), en español
- Catálogo inicial de 2 o 3 cursos generales de los primeros ciclos universitarios, generados con OpenMAIC y revisados por nosotros
- Clase en aula animada con voz, subtítulos y cuestionario
- Racha diaria y retos básicos
- Cuentas de usuario y progreso guardado

**Queda fuera por ahora:**

- Escolares (se preparan en paralelo) y adultos que aprenden un oficio
- Generación libre de clases y conversación abierta con la IA
- Videos animados
- iOS y pagos dentro de la app

## Arquitectura técnica

OpenMAIC queda como motor en el servidor, casi sin modificar; encima construimos una API propia y una app móvil nueva. La app nunca guarda una API key ni habla directo con la IA.

```mermaid
flowchart TB
    app["App móvil para estudiantes<br/>Aula animada con Rive, retos y racha<br/>Clases descargables sin conexión"]
    panel["Panel docente (web)<br/>Crear, revisar y publicar clases"]
    subgraph servidor["Nuestro servidor (Docker)"]
        api["API de la plataforma<br/>Cuentas, progreso, retos, catálogo"]
        motor["Motor OpenMAIC (fork)<br/>Genera clases y voz, editor, mide tokens"]
        video["Videos (en discusión)<br/>Remotion o Manim + ffmpeg"]
    end
    pg[("PostgreSQL<br/>Usuarios, progreso, clases publicadas")]
    cdn["Almacenamiento y CDN<br/>Audio, imágenes y video"]
    ia["Proveedores de IA<br/>Gemini: texto y voz (cambiable)"]
    app --> api
    panel --> motor
    api --> motor
    api --> pg
    motor --> cdn
    motor --> ia
    style video stroke-dasharray: 5 4
```

El estudiante usa la app; el docente (o nosotros, al inicio) genera y revisa las clases en el panel web, que es el editor de OpenMAIC. La API guarda el progreso y pide clases al motor; el motor llama a la IA y deja audio e imágenes en el almacenamiento.

### Decisiones técnicas a evaluar

| Decisión | Opciones | Recomendación inicial | Cómo se decide |
|---|---|---|---|
| Framework de la app | React Native, Flutter, Unity | React Native con Rive: comparte TypeScript con OpenMAIC y permite reusar su visor de diapositivas | Prueba de una semana: aula con 2 personajes Rive en un Android de gama baja |
| Animación de personajes | Rive, Lottie, Unity | Rive: animaciones interactivas y ligeras, con runtime para React Native, Flutter y Unity | Rendimiento y tamaño en la misma prueba |
| API de la plataforma | Rutas dentro del motor, servicio propio | Servicio propio en TypeScript (Fastify o NestJS) para no mezclar nuestra lógica con el fork | Facilidad para sincronizar con OpenMAIC |
| Autenticación | Propia, Supabase Auth, Firebase Auth | Un servicio administrado para empezar | Costo y facilidad de integrar con PostgreSQL |
| IA para texto y voz | Gemini, Claude, OpenAI | Gemini en nivel de pago (Hydrogen para generar, Kore para la voz) | Benchmark de 20 temas: calidad, tiempo y costo |
| Hosting | VPS con Docker, nube administrada | VPS con Docker Compose, como ya corre en local | Costo mensual frente a la carga real |
| Videos | Remotion, Manim, exportación de OpenMAIC | Sin decidir hasta que el pilar se apruebe | Prototipo dentro de una clase |

## Hoja de ruta

JP le dedica al menos 8 horas al día; el plan asume unas **40 horas por semana**. A ese ritmo, el MVP universitario (fases 0 a 3) llega en unas **10 a 14 semanas**: si se empieza a fines de noviembre de 2026, entre **fines de febrero y principios de marzo de 2027**. Coincide con el inicio del primer semestre universitario en Perú (marzo y abril), cuando puede correr la beta.

Las horas no acortan todo por igual. Lo que no depende de JP sigue su propio calendario: la cuota de los agentes, el docente revisor, los pilotos, el calendario universitario y, para la versión escolar, la respuesta de Google y los colegios, que deciden sus compras antes de marzo. Ninguna fase empieza sin que la anterior pase su puerta; las duraciones son estimaciones y se corrigen al cerrar cada fase.

```mermaid
flowchart TB
    f0["0 · Validación — 1 a 2 semanas (fase actual)<br/>Benchmark de 20 temas, pilotos y proveedor de IA por público"]
    f1["1 · Base técnica — unas 2 semanas<br/>Repo, CI, fork del motor, API mínima y prueba del framework"]
    f2["2 · Aula animada — 4 a 5 semanas<br/>Estilo visual, personajes en Rive y reproductor de clases"]
    f3["3 · MVP universitario — 4 a 5 semanas<br/>Cuentas, 2 o 3 cursos de primeros ciclos, cuestionarios y beta"]
    f4["4 · Retos y racha — 2 a 3 semanas<br/>Ejercicios diarios de cada clase, racha, puntos y repaso"]
    f5["5 · Piloto institucional — unas 8 semanas<br/>Panel docente con una universidad o instituto, y licencia por cuentas"]
    f6["6 · Escolares, oficios y videos — por definir<br/>Versión escolar (si se resolvió lo de menores), oficios y videos"]
    f0 -- "Puerta: costo por clase conocido y proveedor de IA definido para el público del MVP" --> f1
    f1 -- "Puerta: framework elegido, CI en verde y staging funcionando" --> f2
    f2 -- "Puerta: 30 fps en gama baja y aula aprobada por los pilotos" --> f3
    f3 -- "Puerta: 60 % completa su primera clase en la beta" --> f4
    f4 -- "Puerta: 15 % de usuarios activos con racha de 7 días" --> f5
    f5 -- "Puerta: 70 % de los docentes publica al menos 3 clases" --> f6
    style f6 stroke-dasharray: 5 4
```

La fase 0 es la actual; la fase 6 queda punteada porque depende de cómo le vaya al MVP y de la respuesta sobre menores. La preparación escolar (consulta a Google, abogado, contenido del Currículo Nacional) avanza en paralelo desde ahora.

### Fase 0 · Validación

- [x] Activar Google AI Pro, reclamar los créditos y comprar la prepaga de Gemini
- [ ] Poner una alerta de presupuesto en Google Cloud
- [x] Elegir los 20 temas de referencia (16 escolares y 4 universitarios, `content/benchmark/`)
- [ ] Medir con `tools/benchmark/medir_clases.py` en Flash, Hydrogen y Carbon, con voz activada (método en `investigacion/benchmark-fase-0.md`)
- [ ] Probar el modo interactivo (simulaciones y minijuegos)
- [ ] Hacer los 3 pilotos en casa y anotar observaciones en el CSV
- [ ] Calcular el costo por clase y elegir el modelo por defecto
- [x] Revisar los términos de IA para menores y decidir el público del MVP (universitarios)

### Fase 1 · Base técnica

- [ ] Crear el monorepo con `apps/mobile`, `apps/api`, `services/motor` y `packages/shared`
- [ ] Hacer el fork de OpenMAIC con remoto `upstream` y `PATCHES.md`
- [ ] Configurar el CI y la protección de `main`
- [ ] Escribir `CLAUDE.md` y los primeros ADR
- [ ] Prueba técnica de una semana: un aula con 2 personajes Rive en React Native y en Flutter, medida en un Android de gama baja
- [ ] API mínima: estado del servicio, autenticación y lista de clases del motor
- [ ] Levantar `staging` en un VPS con Docker Compose

### Fase 2 · Aula animada

- [ ] Guía de estilo: paleta, tipografía, mascota y elenco de compañeros
- [ ] Personajes en Rive con estados de reposo, hablar (boca sincronizada con la voz), reaccionar y preguntar
- [ ] Escenario del aula: pizarra, pupitres y transiciones
- [ ] Reproductor que traduce las acciones de una clase de OpenMAIC (narración, puntero, pizarra, discusión) en animaciones
- [ ] Subtítulos, pausa y control de velocidad
- [ ] Prueba con los 3 pilotos

### Fase 3 · MVP universitario

- [ ] Registro, inicio de sesión y progreso guardado
- [ ] Catálogo de 2 o 3 cursos generales de primeros ciclos, generados y revisados en el panel docente
- [ ] Cuestionario al final de cada clase
- [ ] Descarga de clases para verlas sin conexión
- [ ] Sentry, métricas y botón para reportar errores
- [ ] Política de privacidad, términos de uso y verificación de mayoría de edad
- [ ] Beta cerrada en Google Play con 20 a 30 universitarios

### Fase 4 · Retos y racha

- [ ] Ejercicios cortos generados de cada clase y revisados
- [ ] Racha, puntos, niveles y recordatorios
- [ ] Repaso espaciado de los temas que el usuario falla

### Fase 5 · Piloto institucional

- [ ] Panel docente simplificado y en español
- [ ] Cuentas por institución y reportes por alumno
- [ ] Acuerdo piloto con una universidad, instituto o centro de estudios
- [ ] Revisión legal de datos personales

### Fase 6 · Escolares, oficios y videos

- [ ] Versión escolar: catálogo del Currículo Nacional, consentimiento de los padres, contenido pregenerado (si Google lo confirma) y, para IA en vivo, un proveedor que permita menores con salvaguardas
- [ ] Acuerdo piloto con un colegio particular
- [ ] Catálogo de oficios
- [ ] Videos dentro de la clase, si el pilar se aprueba

## Estándares de calidad de desarrollo

Ningún cambio llega a producción sin pasar por una pull request con pruebas, revisión y CI en verde, aunque lo haya escrito un agente de IA. Estas reglas valen desde el primer commit.

### Repositorio y flujo de trabajo

- **Monorepo con pnpm workspaces:** `apps/mobile` (app), `apps/api` (plataforma: cuentas, progreso, retos), `services/motor` (OpenMAIC) y `packages/shared` (tipos y utilidades comunes).
- **OpenMAIC como fork con parches mínimos:** remoto `upstream` al repo original, sincronización mensual y cada cambio propio anotado en `PATCHES.md`. Lo nuevo va en nuestros servicios, no dentro del motor.
- **Ramas:** `main` protegida y siempre desplegable; trabajo en ramas `feat/`, `fix/`, `chore/`; nada se empuja directo a `main`.
- **Commits:** formato Conventional Commits (`feat: racha diaria`), versiones SemVer y `CHANGELOG.md` generado desde los commits.

### Código

- TypeScript en modo `strict`, sin `any`; ESLint y Prettier (o Biome) obligatorios en CI.
- Código y nombres en inglés; todo texto visible en español a través de archivos de traducción, nunca escrito directo en componentes.
- Funciones pequeñas, lógica de negocio separada de la interfaz y sin duplicar lo que ya ofrece el motor.

### Pruebas

- **Unitarias (Vitest):** al menos 70 % de cobertura en la lógica de negocio (racha, puntos, progreso, permisos).
- **Integración:** cada endpoint de la API probado contra una base PostgreSQL de prueba.
- **De punta a punta:** flujos críticos automatizados (registro, tomar una clase, completar un reto) con Maestro en móvil y Playwright en web.
- **Contenido IA:** un conjunto fijo de 20 temas de referencia que se regenera al cambiar de modelo o de prompt, comparando tiempo, tokens y notas de calidad con `medir_clases.py`.

### Integración y despliegue continuos

- GitHub Actions en cada PR: formato, lint, tipos, pruebas y build. Si algo falla, no se fusiona.
- Tres entornos: local, `staging` (se despliega solo desde `main`) y producción (despliegue manual desde una etiqueta de versión).
- Migraciones de base de datos versionadas y reversibles.

### Seguridad

- Las API keys viven solo en el servidor; la app móvil nunca contiene una key.
- Archivos `.env` fuera de git; secretos en el gestor de secretos del CI y del servidor.
- Límite de peticiones por usuario y tope de gasto diario en el proveedor de IA.
- Dependabot y `pnpm audit` semanales; checklist de OWASP MASVS para la app y OWASP API Top 10 para la API.

### Privacidad

- Recoger solo los datos necesarios, con consentimiento explícito y política de privacidad publicada.
- Cumplir la Ley 29733 de Protección de Datos Personales; confirmar con un abogado las obligaciones de registro y las reglas para menores antes de la beta escolar.
- No enviar datos personales al proveedor de IA: los prompts llevan solo el tema y el contenido de la clase.

### Accesibilidad y rendimiento

- WCAG 2.2 nivel AA: contraste, tamaños de texto ajustables y subtítulos siempre disponibles.
- Pensar en un Android de gama baja (2 a 3 GB de RAM) y conexión móvil inestable: animaciones a 30 cuadros por segundo o más, arranque en menos de 3 s y clases descargables para verlas sin conexión.

### Observabilidad

- Errores con Sentry, logs estructurados en JSON y métricas de uso.
- Costo de IA por clase y por usuario (tokens y audio), leído de `/api/usage` del motor.

### Documentación y trabajo con agentes de IA

- Toda la documentación vive en `docs/` en Markdown. `README` por paquete, `CLAUDE.md` y `AGENTS.md` con las reglas del proyecto para Claude Code, Codex y Antigravity, y un registro de decisiones (ADR) en `docs/adr/`.
- Cada tarea de un agente termina en una PR pequeña que revisa una persona; los prompts no llevan secretos.

### Calidad del contenido

- Flujo obligatorio: generar con el motor, revisar en el editor, publicar. Nada generado llega a un estudiante sin revisión.
- Lista de revisión por clase: datos verificados (fechas, nombres, cifras), español natural, cuestionario con una sola respuesta correcta y advertencias de seguridad en temas de riesgo como la electricidad.
- Botón "reportar error" en cada clase, con respuesta en menos de 72 horas.

### Definición de terminado

Una tarea está terminada cuando:

- [ ] Tiene PR revisada y aprobada por una persona
- [ ] CI en verde: formato, lint, tipos, pruebas y build
- [ ] Pruebas nuevas cubren el cambio
- [ ] Textos visibles en los archivos de traducción
- [ ] Probada en un Android de gama baja si toca la app
- [ ] Documentación y `CHANGELOG.md` actualizados
- [ ] Desplegada y verificada en `staging`

## Modelo de negocio y costos

Lo que no gasta IA en cada uso (el catálogo ya generado) puede ser gratis con anuncios; lo que sí gasta (clases a pedido, conversar con el profesor IA) va detrás de una suscripción o de un contrato institucional. Los precios se fijan después de medir el costo real por clase.

| Segmento | Cómo paga | Qué recibe | Desde |
|---|---|---|---|
| Universitarios | Gratis con anuncios o suscripción | Catálogo revisado; con suscripción, clases a pedido y preguntas al profesor IA | MVP |
| Universidades e institutos | Licencia anual por paquete de cuentas | Cursos, panel docente y seguimiento de alumnos | Piloto institucional (fase 5) |
| Colegios particulares | Licencia anual por paquete de cuentas | Cursos del Currículo Nacional, panel docente y seguimiento de alumnos | Versión escolar (fase 6) |
| Familias de escolares | Suscripción mensual | Acceso del alumno fuera del colegio y reportes para los padres | Versión escolar (fase 6) |

Sin anuncios en clases para menores de edad.

### Costos que hay que medir

- **Generar una clase:** tokens de entrada y salida por el precio del modelo. Referencia de Gemini 4 Hydrogen: 1.50 USD por millón de tokens de entrada y 7.50 USD por millón de salida.
- **Voz:** audios de Gemini TTS por clase (una petición por línea de narración).
- **Conversación en vivo:** tokens por pregunta al profesor o a los compañeros IA.
- **Infraestructura:** servidor, base de datos, almacenamiento y transferencia de audio y video.
- **Video:** tiempo de render en CPU por minuto de video.

Costo por clase = tokens de entrada × precio de entrada + tokens de salida × precio de salida + costo de la voz. Con eso se calculan el precio mínimo de la suscripción y cuántas clases incluye. Hoy solo hay datos sin voz y del plan gratuito; la medición seria empieza con Google AI Pro.

## Riesgos y mitigaciones

Los dos riesgos que pueden frenar el proyecto son el costo de la IA y las reglas sobre menores; ambos se atacan en las primeras etapas, antes de escribir mucho código.

| Riesgo | Probabilidad | Impacto | Mitigación |
|---|---|---|---|
| El costo de IA por usuario supera lo que pagan | Media | Alto | Medir el costo por clase desde la etapa 0; catálogo pregenerado para lo gratuito; topes de uso por plan |
| Términos de la IA impiden atender a menores | Confirmada para Gemini | Alto | MVP con universitarios; para escolares, contenido pregenerado (pendiente de confirmación de Google) y otro proveedor con salvaguardas para la IA en vivo |
| Errores de contenido generado por IA | Alta | Alto | Revisión humana obligatoria, lista de revisión y botón de reporte |
| Cambios en OpenMAIC rompen nuestro fork | Media | Medio | Parches mínimos documentados y sincronización mensual con pruebas |
| Alcance demasiado grande para un equipo pequeño | Alta | Alto | MVP cerrado; cada etapa con criterio de salida antes de seguir |
| Animaciones lentas en celulares de gama baja | Media | Alto | Prueba técnica temprana en un Android de 2 a 3 GB de RAM |
| Conexión móvil inestable | Alta | Medio | Clases descargables y reintentos automáticos |
| Competencia con herramientas gratuitas (Google para educación, Khanmigo) | Alta | Medio | Diferenciarse en lo local: español natural, currículo peruano, aula animada y precio accesible |
| Poco tiempo de desarrollo por los estudios | Alta | Medio | Plan por etapas con duraciones holgadas y uso de agentes de IA con revisión |
| Obligaciones legales de datos personales | Media | Medio | Minimizar datos y consultar a un abogado antes de lanzar |

## Métricas de éxito

Cada fase avanza solo si cumple sus metas; las cifras son propuestas iniciales y se ajustan con los datos reales.

| Fase | Métrica | Meta propuesta |
|---|---|---|
| 0. Validación | Clases medidas con el plan de pago | 20 temas de referencia completos |
| 0. Validación | Pilotos en casa que terminan una clase sin distraerse | 3 de 3 |
| 2. Aula animada | Cuadros por segundo en un Android de gama baja | 30 o más |
| 3. MVP | Usuarios que completan una clase en su primera sesión | 60 % |
| 3. MVP | Retención al día 7 | 25 % |
| 3. MVP | Errores de contenido reportados por clase publicada | Menos de 1 |
| 4. Retos y racha | Usuarios activos con racha de 7 días o más | 15 % |
| 5. Piloto institucional | Docentes que crean y publican al menos 3 clases | 70 % de los participantes |
| Siempre | Costo de IA por usuario activo al mes | Menor al 30 % de lo que paga |

## Decisiones abiertas y próximos pasos

Lo urgente es activar el plan de pago y medir; las decisiones técnicas grandes se toman con pruebas cortas, no por intuición.

### Decisiones abiertas

- [ ] Framework de la app: React Native con Rive, Flutter con Rive o Unity (se decide con la prueba técnica de la fase 1)
- [ ] Proveedor para la IA en vivo de la versión escolar (Anthropic u OpenAI), si Google no habilita a menores
- [ ] Nombre de la app, marca y diseño final del personaje mascota
- [ ] Qué cursos universitarios entran en el catálogo inicial (y, para la versión escolar, qué cursos y grados del Currículo Nacional)
- [ ] Si los videos entran en el producto y en qué forma
- [ ] Precio de la suscripción y de la licencia institucional

### Próximos pasos

- [x] Activar Google AI Pro, reclamar los créditos y comprar la prepaga
- [ ] Correr el benchmark de la fase 0 (`investigacion/benchmark-fase-0.md`)
- [ ] Probar el modo interactivo de OpenMAIC con un tema de cada piloto
- [ ] Hacer los 3 pilotos en casa y anotar las observaciones en el CSV
- [x] Revisar los términos vigentes de Gemini y decidir el público del MVP
- [ ] Enviar la consulta a Google sobre contenido pregenerado para escolares y consultar a un abogado (`investigacion/ia-y-menores-de-edad.md`)
- [x] Crear el repositorio
- [ ] Estructura del monorepo y CI (fase 1)

## Fuentes

- [OpenMAIC (repositorio en GitHub)](https://github.com/THU-MAIC/OpenMAIC): código, README, licencia y configuración revisados al 25 de noviembre de 2026
- [Términos adicionales de la API de Gemini (versión archivada de noviembre de 2025)](https://ai.google.dev/gemini-api/terms-archive/terms_11_20_25)
- [Planes de Google AI](https://one.google.com/intl/en_ec/about/google-ai-plans/) y [créditos de Cloud en AI Studio](https://blog.google/innovation-and-ai/technology/developers-tools/google-cloud-credits-gdp-ai-studio/)
- [Comparativa de modelos Gemini 4 y precios de la API](https://smartscope.blog/en/blog/gemini-4-hydrogen-vs-argon-vs-carbon-differences-2026/)
- [1idea1video: método de los canales 1X1Y](https://1idea1video.com/)
- [Condiciones de Claude Code sobre credenciales de los planes](https://code.claude.com/docs/en/legal-and-compliance)
- [Facturación de la API de Claude frente a los planes](https://support.claude.com/en/articles/9876003)
- [Gen ARHGAP36 y el color naranja de los gatos (Current Biology, 2025)](https://pubmed.ncbi.nlm.nih.gov/40378840/)
