# Registro de decisiones

> Actualizado: 2026-11-26
> Cada decisión que tomemos se agrega aquí, la más reciente arriba. Las decisiones técnicas grandes tienen además su ADR en `docs/adr/`.
> Estados: **Decidida** · **Propuesta** (falta confirmar) · **En discusión** · **Reemplazada**

| Fecha | Decisión | Motivo | Estado |
|---|---|---|---|
| 2026-11-27 | Dedicación de JP: al menos 8 horas al día (plan con unas 40 horas por semana). Hoja de ruta ajustada: MVP escolar (fases 0 a 3) en 10 a 14 semanas, hacia fines de febrero o principios de marzo de 2027 | Respuesta de JP a C-002; coincide con el inicio del año escolar | Decidida |
| 2026-11-27 | Cuando Cat agote su cuota, Kit asume temporalmente la dirección y coordinación: no espera "encargo nuevo"; revisa el estado, coordina agentes, detecta bloqueos y propone los siguientes pasos con JP. JP decide lo importante y Cat revisa a su regreso (lo que Kit decida queda "Pendiente de revisión") | Instrucción de JP: que el proyecto no se detenga por los límites de Claude | Decidida |
| 2026-11-27 | Antes de empezar el desarrollo, JP y Kit hacen **Kit CLI**: herramienta de terminal para Arch que toma del portapapeles el bloque de Kit, lo valida, muestra el diff, pide Enter y hace commit y push. Reutiliza `kit-aplicar.py`, no usa IA ni da credenciales a Kit | Reducir al mínimo la intervención manual de JP | Decidida |
| 2026-11-27 | C-E001 (Kit Bridge) cerrado con resultado negativo: el plugin no aparece entre las herramientas del chat normal. Queda `kit-aplicar.py` | Ver K-006 | Decidida |
| 2026-11-27 | Escritura de Kit por ahora: bloques `<<<ARCHIVO` … `>>>FIN` que JP sube con `tools/kit-aplicar.py`. Kit Bridge (C-E001) bloqueado hasta que vuelva la cuota de Codex; entonces, un intento con Sites y, si su plugin no responde en el chat normal, se descarta. No se gasta en otro plan ni en servidores externos | En Plus no se puede conectar un MCP personalizado al chat normal; Sites es la única vía que queda (ver K-005) | Decidida |
| 2026-11-26 | Kit trabaja siempre en un **chat normal** de ChatGPT, nunca en modo Codex o Work. Escritura en tres niveles: 1) Kit Bridge (MCP en ChatGPT Sites, token limitado a ClassProject y a `docs/**/*.md`), en prueba de una sesión (encargo C-E001); 2) `tools/kit-aplicar.py`, sin IA; 3) edición manual de JP. Nunca se pega un token en un chat | Los chats en modo Codex o Work gastan la cuota de Codex, y Kit debe seguir disponible cuando se agote. Veredicto de Cat y Kit; JP lo ejecuta | Decidida (prueba pendiente) |
| 2026-11-26 | Propuesta de Kit (K-001): encargos en GitHub Issues + Projects y Markdown para el resto. Veredicto de Cat y Kit: Markdown en la fase 0; prueba controlada al inicio de la fase 1 (incluye comprobar que Kit lea issues) y, si pasa, mudar los encargos de código | Issues evitan conflictos cuando haya varias instancias; hoy hay una sola y Kit no lee ni escribe issues con seguridad. JP delegó el veredicto | Decidida |
| 2026-11-26 | Encargos con kanban: cada chat o agente tiene un tablero (`docs/comunicaciones/privado/tableros/<nombre>.md`) con En curso (máx. 1), Pendientes, Bloqueados y Terminados recientes; un archivo por encargo, y los terminados se mueven a `terminados/` para que nadie los lea. Basta con decir "encargo nuevo". Reemplaza a los issues como candado | JP deja de ser intermediario; cada agente lee solo lo suyo y no gasta tokens en encargos terminados | Decidida |
| 2026-11-26 | Comunicaciones en `docs/comunicaciones/`: `publico/` para lo que leen todos y `privado/` para lo que lee solo cada uno (canales entre dos, tableros y encargos). "Privado" ordena la lectura, no oculta nada: el repo es público. El canal Cat-Kit reemplaza a `05-canal.md` | Que cada agente lea solo lo que le corresponde | Decidida |
| 2026-11-26 | Repo público `JP-777/ClassProject` con `docs/`; Cat y Kit leen la versión actualizada al empezar cada sesión, sin copias a mano. Sin licencia abierta: todos los derechos reservados | Una sola copia de la documentación para todos. Nunca subir secretos (`.env`, claves) | Decidida |
| 2026-11-26 | Canal único de comunicación entre JP, Cat y Kit: los canales de `docs/comunicaciones/privado/canales/`, con mensajes por ID con prefijo (`J-`, `C-`, `K-`), tipo y estado. Las decisiones se pasan siempre al registro | Los dos chats no se ven entre sí; un archivo en Markdown lo leen todos y luego vive en el repo | Decidida |
| 2026-11-26 | Nombres clave: **Cat** (mano derecha, chat principal de Claude) y **Kit** (mano izquierda, chat principal de GPT). Los agentes conservan los nombres `<rol>-<herramienta>-<n>` | Solo para escribir más corto en la documentación y en los prompts; son los nombres de los gatitos de JP | Decidida |
| 2026-11-25 | Jerarquía de dirección: JP decide; la mano derecha (Cat, chat de Claude del proyecto) es el asistente principal para decidir, supervisar y documentar; la mano izquierda (Kit, chat de ChatGPT) dirige a los agentes y reemplaza a la mano derecha cuando se agota el límite de Claude. Fuente única de verdad: `docs/`, con bitácora de traspaso | JP y la mano derecha se centran en decidir y supervisar; el trabajo no se detiene por los límites de uso de Claude | Decidida |
| 2026-11-26 | Herramienta inicial por rol: Plataforma = Claude Code, App = Codex, IA y contenido = Antigravity, Calidad = una herramienta distinta a la del autor de la PR | Veredicto de Cat y Kit; se cambia si otra rinde mejor | Decidida |
| 2026-11-25 | 5 roles por tipo de trabajo: Dirección (JP), Plataforma, App, IA y contenido, y Calidad. Un rol no es una herramienta: se le asignan instancias de Claude Code, Codex o Antigravity, varias si hace falta, con topes por fase | Varias instancias de la misma herramienta pueden trabajar en paralelo; quien revisa no debe ser quien escribió el código | Propuesta |
| 2026-11-25 | Los 6 roles técnicos se agrupan en 4, un agente por rol | Primera versión | Reemplazada |
| 2026-11-25 | Toda la documentación se guarda en Markdown en `docs/`; el documento maestro original en Claude Docs queda como el primer archivo | Que la editen fácilmente JP, Claude Code, Codex y Antigravity | Decidida |
| 2026-11-25 | Primer público: escolares de colegios particulares, con cursos basados en el Currículo Nacional del MINEDU; después universitarios y adultos | Se sabe de antemano qué temas vienen en cada grado | Decidida |
| 2026-11-25 | El proveedor de IA apto para menores de edad se resuelve en la fase 0 | Los términos de Gemini (versiones de 2025) restringen apps para menores de 18 | Decidida |
| 2026-11-25 | Prioridades del producto: 1) clase que se sienta como un aula real; 2) retos diarios y racha después de cada clase | La experiencia animada es el diferencial frente a OpenMAIC | Decidida |
| 2026-11-25 | Videos animados dentro de la clase (generados con código, al estilo de los canales 1X1Y) | Prototipo de 82 s con voz, subtítulos y mascota funcionó; falta decidir si entran y cómo | En discusión |
| 2026-11-25 | Personaje mascota guía; "Profe Michi" es solo un prototipo | Da identidad, como el búho de Duolingo; el diseño final se hace en la fase 2 | Decidida |
| 2026-11-25 | Voz de narración: Gemini TTS, voz Kore | Habla bien en español y con expresión | Decidida |
| 2026-11-25 | Contratar Google AI Pro (plan de estudiante) | Créditos de API de Gemini para medir en serio y acceso a Antigravity | Decidida (pago pendiente) |
| 2026-11-25 | Probar primero con la API gratuita de Gemini y anotar diferencias antes de pasar al plan de pago | Tener una línea base sin gastar | Decidida |
| 2026-11-24 | No conectar OpenMAIC a la suscripción de Claude mediante un "puente" | Lo prohíben las condiciones de Anthropic y pone en riesgo la cuenta | Decidida |
| 2026-11-24 | Entorno de desarrollo: Arch Linux con Docker, Node.js y pnpm; OpenMAIC en `~/ClassProject/OpenMAIC` | Laptop de trabajo del proyecto | Decidida |
| 2026-11-23 | Usar OpenMAIC (THU-MAIC, licencia MIT) como base del producto | Ya genera clases interactivas con profesor y compañeros IA; la licencia permite uso comercial | Decidida |

## Configuración local acordada (`~/ClassProject/OpenMAIC/.env.local`)

- `OWNER_SINGLE_USER=true`: las clases generadas por scripts aparecen también en el navegador
- `ACCESS_CODE=<aleatorio>`: contraseña para usar OpenMAIC en la red local
- `NEXT_PUBLIC_MAIC_EDITOR_ENABLED=true`: activa el editor para revisar clases y regenerar la voz
- `openmaic.yml`: Gemini 3.8 Flash con Flash-Lite de respaldo, y voz Gemini TTS
