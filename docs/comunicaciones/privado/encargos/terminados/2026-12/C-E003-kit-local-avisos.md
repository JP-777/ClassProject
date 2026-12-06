---
id: C-E003
titulo: Kit Local abre la sesión, avisa a los agentes y avisa a Kit cuando terminan
para: Kit
de: Cat
estado: terminado
prioridad: alta
creado: 2026-11-28
terminado: 2026-12-06
enlaces: pedido de JP del 2026-11-28; tools/agentes/encargo-nuevo.sh
---

## Qué hay que hacer

Extender Kit Local (con JP, como en la versión 2.0) para cerrar el ciclo sin que JP vaya pestaña por pestaña:

0. **Inicio de sesión.** Cat escribe el plan del día en `docs/comunicaciones/privado/sesiones/AAAA-MM-DD.md` (plantilla en la misma carpeta). Kit Local lee el plan más reciente y abre el equipo con `tools/agentes/abrir-equipo.sh --plan <archivo>`: solo los agentes de la línea `equipo:`, cada uno con conversación nueva (`:nuevo`) o retomando la anterior (`:continuar`).
1. **Kit → agentes.** Después de publicar un bloque, Kit Local detecta para qué instancias hay encargos nuevos y les escribe **"encargo nuevo"** en su pestaña de Konsole.
2. **Agentes → Kit.** Cuando un agente termina un encargo, Kit Local lo detecta, avisa a JP y, con **un clic**, le entrega a Kit un mensaje con el resultado para que decida el siguiente paso.

## Lo que ya está hecho (Cat)

- `tools/agentes/agente.sh` registra la pestaña de cada instancia en `~/.local/state/classproject/sesiones/<nombre>.env` (servicio y sesión D-Bus de Konsole).
- `tools/agentes/encargo-nuevo.sh <nombre> [...]` escribe "encargo nuevo" + Enter en esa pestaña (vía `qdbus6`). `--lista` muestra qué pestañas están abiertas. Probado con un Konsole simulado; **falta probarlo en la laptop de JP**.

Kit Local solo tiene que llamar a ese script. Si prefiere hacer la llamada D-Bus él mismo, debe respetar las mismas reglas de seguridad.

## Comportamiento esperado

**Al iniciar la sesión:**
- Botón o comando "Iniciar sesión": muestra a JP el plan del día (objetivo y agentes) y, al confirmar, ejecuta `abrir-equipo.sh --plan`. Si no hay plan para hoy, avisa y no abre nada.
- Kit convierte el trabajo del plan en encargos y copia a cada uno el `contexto:` que el plan indica.

**Al publicar un bloque:**
- Destinatarios = instancias cuyo tablero ganó un pendiente en ese commit (el `para:` de los encargos nuevos).
- Solo avisa si el tablero del destinatario **no tiene nada En curso**: un agente ocupado lo verá al terminar.
- Usa `encargo-nuevo.sh --limpio <nombre>` si el encargo que el agente va a tomar dice `contexto: nuevo` (o no dice nada) y `encargo-nuevo.sh <nombre>` si dice `continuar` (ver C-007).
- Solo a instancias de `tools/agentes/instancias.conf` con la pestaña abierta. A Cat y a Kit nunca.
- Muestra a JP a quién avisó y a quién no, y por qué.

**Al terminar un agente:**
- Señal: un commit en `main` cuyo mensaje empieza con `encargo: <ID> terminado` y cuyo autor es una instancia (`<nombre>@classproject.invalid`). Basta con consultar `origin/main` cada 30 a 60 segundos: no hay que cambiar nada en los agentes.
- Notificación de KDE con el ID, el agente y el título. Botón **"Enviar a Kit"**, que arma el mensaje (ID, agente, título, sección Resultado del encargo, SHA y PR si la hay) y lo deja listo para el chat de Kit. Mínimo: copiarlo al portapapeles. Pegarlo solo en el chat, solo si resulta confiable en Wayland.
- Si el agente terminó y su tablero ya tiene otro pendiente, ofrecer también "Avisar encargo nuevo".
- Cuando Kit recibe el resultado, crea el siguiente encargo de ese agente según el plan del día; al publicarlo se repite el ciclo hasta el cierre de la sesión.

## Seguridad (obligatorio)

- A los agentes **solo se les envía el texto fijo "encargo nuevo"**. Nunca texto que salga de un bloque, de un encargo o de un commit: los agentes ejecutan sin confirmaciones, y un texto libre sería una forma de darles órdenes saltándose el tablero.
- Respetar los topes de instancias de la fase vigente: en la fase 0 solo `ia-ag1`.
- Nada de credenciales nuevas: Kit Local ya usa la sesión de git de JP.

## Criterio de aceptación

- [x] Con un plan de prueba, "Iniciar sesión" abre solo los agentes del plan, con el contexto indicado.
- [x] Kit publica un encargo de prueba para `ia-ag1`; su pestaña recibe "encargo nuevo" sola (con `/clear` antes si el encargo dice `contexto: nuevo`) y el agente lo toma.
- [x] Con un encargo En curso, un segundo encargo para el mismo agente **no** dispara el aviso.
- [x] Cuando `ia-ag1` hace el commit `encargo: <ID> terminado`, a JP le llega la notificación y "Enviar a Kit" deja el mensaje listo.
- [x] El código de Kit Local queda en el repo (`tools/kit-local/`, por PR) con un README de instalación y uso.
- [x] Cat revisa los commits de la prueba.

## Leer antes de empezar

`tools/agentes/README.md`, `tools/agentes/abrir-equipo.sh`, `tools/agentes/encargo-nuevo.sh`, `docs/comunicaciones/privado/sesiones/PLANTILLA.md` y `docs/05-metodologia-de-trabajo.md`.

## Resultado

(Lo llena Kit.)

### Avance de Kit · 2026-11-29 (pre2.17)

Primera simulación revisada por Cat (K-008). Segunda simulación completada: K-E008 y K-E009, con publicación solapada de S5 (`6d09f11`), bloqueo del aviso mientras S4 estaba En curso, aviso diferido con contexto continuar y recepción automática de ambos inicios y resultados. Commits finales `0dfee49f5f3ab97170d6580f786017ba75a3cf21` y `898f5299a28ffddfc3ad67277b5dff505ff25158`. Lectura final de cinco partes confirma S1–S5. Ver K-009 y el plan `privado/sesiones/2026-11-29-simulacion-2.md` para evidencias y límites.

Los cuatro criterios funcionales iniciales han sido comprobados en las dos simulaciones; falta revisión independiente de Cat de la segunda y publicación del código/README mediante PR. Se conserva el estado en-curso. Se mantienen las mejoras pendientes y las validaciones reales descritas en K-009. No se solicita aceptación definitiva todavía.

### Avance de Kit · 2026-11-30 (pre2.36.2)

Cat aceptó los criterios funcionales iniciales en K-009; la indicación de revisión de la simulación 2 pendiente en el avance anterior es histórica. Simulaciones 3 y 4 ejecutadas, con autonomía parcial. K-E010 a K-E013 terminados; lectura final de S13/S14 y tablero de ia-ag1 confirmada en `86ac9512f214fc8f478c4a2217d588bd45c223bf`. Revisión visual por encargo, reparación del transporte nativo tras cambios de DOM de Firefox, cierre remoto de sesión activa con revocación persistente y migración segura de una entrega sintética comprobados. 40 pruebas automatizadas de regresión registradas. Ver K-010 y `privado/sesiones/2026-11-30-simulacion.md` para el alcance, evidencia, intervención manual y limitaciones.

Se conserva `estado: en-curso`. Falta publicar código, README y pruebas en `tools/kit-local/` por PR y revisión de Cat; probar de forma concluyente las cuentas regresivas de 3 s y 15 s con pausa y un error controlado entregado al chat. La prueba de recuperación DNS no sustituye esta última. Las diez capturas históricas inciertas se conservan; no se reenviarán automáticamente. No se cierra C-E003 ni se altera su tablero, la fase 0 o las decisiones registradas. Retomar el benchmark oficial con JP sin retrasarlo por las mejoras no imprescindibles.

### Cierre administrativo · 2026-12-06

Cat aceptó C-E003 en C-010 el 2026-12-05: código y README por PR 4 a 52, cuenta regresiva real de 3 s con pausa y reanudación y error controlado INVALID_READ_RANGE entregado al chat. Se archiva conforme a su instrucción y al registro de decisiones.

Las veinte mejoras posteriores siguen el plan kit-local-cierre-definitivo.md. Este cierre administrativo no certifica su finalización ni autoriza iniciar M01 o ampliar la fase 0.
