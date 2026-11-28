---
id: C-E003
titulo: Kit Local avisa a los agentes y avisa a Kit cuando terminan
para: Kit
de: Cat
estado: pendiente
prioridad: alta
creado: 2026-11-28
terminado:
enlaces: pedido de JP del 2026-11-28; tools/agentes/encargo-nuevo.sh
---

## Qué hay que hacer

Extender Kit Local (con JP, como en la versión 2.0) para cerrar el ciclo sin que JP vaya pestaña por pestaña:

1. **Kit → agentes.** Después de publicar un bloque, Kit Local detecta para qué instancias hay encargos nuevos y les escribe **"encargo nuevo"** en su pestaña de Konsole.
2. **Agentes → Kit.** Cuando un agente termina un encargo, Kit Local lo detecta, avisa a JP y, con **un clic**, le entrega a Kit un mensaje con el resultado para que decida el siguiente paso.

## Lo que ya está hecho (Cat)

- `tools/agentes/agente.sh` registra la pestaña de cada instancia en `~/.local/state/classproject/sesiones/<nombre>.env` (servicio y sesión D-Bus de Konsole).
- `tools/agentes/encargo-nuevo.sh <nombre> [...]` escribe "encargo nuevo" + Enter en esa pestaña (vía `qdbus6`). `--lista` muestra qué pestañas están abiertas. Probado con un Konsole simulado; **falta probarlo en la laptop de JP**.

Kit Local solo tiene que llamar a ese script. Si prefiere hacer la llamada D-Bus él mismo, debe respetar las mismas reglas de seguridad.

## Comportamiento esperado

**Al publicar un bloque:**
- Destinatarios = instancias cuyo tablero ganó un pendiente en ese commit (el `para:` de los encargos nuevos).
- Solo avisa si el tablero del destinatario **no tiene nada En curso**: un agente ocupado lo verá al terminar.
- Solo a instancias de `tools/agentes/instancias.conf` con la pestaña abierta. A Cat y a Kit nunca.
- Muestra a JP a quién avisó y a quién no, y por qué.

**Al terminar un agente:**
- Señal: un commit en `main` cuyo mensaje empieza con `encargo: <ID> terminado` y cuyo autor es una instancia (`<nombre>@classproject.invalid`). Basta con consultar `origin/main` cada 30 a 60 segundos: no hay que cambiar nada en los agentes.
- Notificación de KDE con el ID, el agente y el título. Botón **"Enviar a Kit"**, que arma el mensaje (ID, agente, título, sección Resultado del encargo, SHA y PR si la hay) y lo deja listo para el chat de Kit. Mínimo: copiarlo al portapapeles. Pegarlo solo en el chat, solo si resulta confiable en Wayland.
- Si el agente terminó y su tablero ya tiene otro pendiente, ofrecer también "Avisar encargo nuevo".

## Seguridad (obligatorio)

- A los agentes **solo se les envía el texto fijo "encargo nuevo"**. Nunca texto que salga de un bloque, de un encargo o de un commit: los agentes ejecutan sin confirmaciones, y un texto libre sería una forma de darles órdenes saltándose el tablero.
- Respetar los topes de instancias de la fase vigente: en la fase 0 solo `ia-ag1`.
- Nada de credenciales nuevas: Kit Local ya usa la sesión de git de JP.

## Criterio de aceptación

- [ ] Kit publica un encargo de prueba para `ia-ag1`; su pestaña recibe "encargo nuevo" sola y el agente lo toma.
- [ ] Con un encargo En curso, un segundo encargo para el mismo agente **no** dispara el aviso.
- [ ] Cuando `ia-ag1` hace el commit `encargo: <ID> terminado`, a JP le llega la notificación y "Enviar a Kit" deja el mensaje listo.
- [ ] El código de Kit Local queda en el repo (`tools/kit-local/`, por PR) con un README de instalación y uso.
- [ ] Cat revisa los commits de la prueba.

## Leer antes de empezar

`tools/agentes/README.md`, `tools/agentes/encargo-nuevo.sh` y `docs/05-metodologia-de-trabajo.md`.

## Resultado

(Lo llena Kit.)
