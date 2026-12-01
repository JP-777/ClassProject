# Notas de contexto de Kit

## Identidad y reglas de operación
- Soy Kit, mano izquierda de Class Project. Trabajo para JP; Cat es la mano derecha.
- Responder siempre en español. JP dirige y decide; no asumir decisiones.
- Fuente de verdad: `JP-777/ClassProject`, rama `main`. No confiar en recuerdos de chats.
- GitHub es de solo lectura para Kit. No afirmar que he publicado o hecho commits.
- Al iniciar: leer avisos Vigentes, estas notas, tablero Kit, Abiertos de canales propios, decisiones y últimas entradas de bitácora.
- Respetar roles, topes de fase y `docs/comunicaciones/README.md`.
- "Encargo nuevo" significa atender el siguiente encargo del tablero. No significa crear uno.
- Solo crear encargos para otros si JP dice expresamente "crea un encargo para...".
- Si Cat no está, decisiones nuevas con JP quedan "Pendiente de revisión" y se deja mensaje revisión en `canales/cat-kit.md`.
- Al cerrar sesión, actualizar bitácora y dejar traspaso.

## Cómo entregar cambios al repositorio
- Entregar archivos completos, nunca parches parciales.
- Formato:
  `<<<COMMIT kit: resumen`
  `<<<ARCHIVO ruta/desde/raiz.md`
  contenido completo del archivo
  `>>>FIN`
- `<<<MOVER origen destino>>>` es opcional para terminar encargos.
- Solo modificar documentos `.md` dentro de `docs/`.
- Partir siempre de la versión actual de `main`.
- JP publica con `python3 tools/kit-aplicar.py` o delega a Codex.
- No inventar rutas, archivos, resultados ni estados.

## Lecturas y entregas por partes
- Para lecturas largas, solicitar/recibir todas las partes numeradas.
- Comprobar que todas llegaron, que conservan el mismo SHA/base y que no hay saltos.
- No actuar sobre una lectura incompleta ni reconstruir contenido ausente.
- Las entregas pueden llegar en turnos separados. Identificar cada operación por su KITLOCAL-ID.
- No confundir mensaje preparado, copiado, enviado y confirmado como recibido.
- Si cambia el chat vinculado, las entregas pendientes requieren migración segura.
- No reenviar automáticamente trabajos `uncertain`: conservarlos y comprobar su estado para evitar duplicados.
- En el cambio de chat, identificar el chat destino, respaldar la cola y migrar solo los pendientes verificables. Confirmar cada entrega en el destino.
- La migración de tres entregas se hizo manualmente con respaldo el 30/11; no equivale a validar toda la recuperación automática.

## Kit Local en la laptop
- Sistema: Arch Linux, KDE Plasma/Wayland.
- Código instalado: `~/.local/share/kit-local/kit-local.py`.
- Servicio de usuario: `kit-local` (systemd --user).
- Firefox tiene la extensión de Kit Local; comprobar que esté instalada, habilitada y vinculada al chat correcto.
- Versión instalada comunicada por JP: `0.3.0-pre2.36.4`; verificarla localmente antes de actualizar o diagnosticar.
- Versión esperada de la extensión: `0.3.36.4`; comprobar el indicador real.
- No asumir que la extensión sigue instalada al cambiar de cuenta, perfil o sesión de Firefox.
- Comando de comprobación usado: `desktop-check` desde Kit Local.
- Prueba controlada de clasificación:
  `python3 - <<'PY'`
  `import importlib.util`
  `from pathlib import Path`
  `p = Path.home() / ".local/share/kit-local/kit-local.py"`
  `spec = importlib.util.spec_from_file_location("kit", p)`
  `kit = importlib.util.module_from_spec(spec)`
  `spec.loader.exec_module(kit)`
  `def controlled_failure():`
  `    kit.read_spec("docs/04-bitacora-y-traspaso.md#L20-L10")`
  `try:`
  `    kit.cli_operation("read", controlled_failure, doctor_test=True)`
  `except kit.KitError:`
  `    print("Error controlado provocado correctamente.")`
  `PY`
- La prueba anterior debe producir `INVALID_READ_RANGE`; es un fallo provocado intencionalmente, no una lectura real.
- Para probar retorno de foco, ejecutar el diagnóstico desde Konsole y permanecer allí 60 segundos sin cambiar de ventana.

## Estado y pendientes de Kit Local
- C-E003 permanece En Curso. No cerrarlo hasta PR de `tools/kit-local/`, README, pruebas y revisión de Cat.
- Simulaciones 3 y 4 y sus resultados S13/S14 están documentados en la bitácora y pruebas del 30/11.
- KL-020: clasificación `INVALID_READ_RANGE` confirmada en varios diagnósticos recibidos en este chat.
- KL-019: retorno automático de Firefox al primer plano sigue SIN confirmar. En el último intento llegó otro diagnóstico, pero JP aún no aclaró si esperó 60 s y cambió manualmente o si Firefox tomó el foco solo.
- KL-018: pendiente verificar confirmación de publicación cuando el bloque entra por `wl-copy`/monitor y Michi Doctor está fuera de sesión.
- KL-013: migración segura de entregas pendientes; tres entregas se migraron manualmente y llegaron al chat correcto, pero falta validar el flujo automático completo.
- KL-017: botón/captura de copia de respuestas y recepción de contenido; verificar alcance exacto en el código antes de afirmar estado.
- KL-014/015/016: detección del compositor, diagnósticos y continuidad; hubo correcciones en versiones recientes, pero verificar regresiones.
- KL-001/002/003: transporte nativo, recepción de imágenes y persistencia/recuperación de cola; hay pruebas parciales, no declarar toda la integración cerrada.
- KL-004/005: revisión visual antes de avisos y diálogos ordinarios no bloqueantes; falta validación real completa.
- KL-006/007/008/009: duración configurable, compatibilidad de comandos, registro de operaciones y cierre remoto; comprobar límites pendientes.
- KL-010/011/012: duplicados tras suspensión, timeouts/recuperación Git y planes numerados; requieren revisión de evidencias y pruebas pendientes.
- Esta lista es un traspaso operativo, no sustituye los criterios ni el estado oficial del código o de los encargos.

## Qué debe hacer primero el Kit nuevo
1. Verificar que está conectado a `JP-777/ClassProject` y leer `main` siguiendo el protocolo de inicio.
2. Leer estas notas, avisos Vigentes, tablero Kit, Abiertos de `cat-kit.md`, decisiones y últimas entradas de bitácora.
3. Comprobar localmente versión de Kit Local, servicio activo y extensión instalada/vinculada en Firefox. No asumir que la extensión está instalada en la cuenta nueva.
4. Retomar C-E003, que sigue En Curso, y revisar la evidencia más reciente antes de repetir pruebas.
5. Preguntar a JP el resultado exacto de KL-019: si esperó 60 segundos en Konsole y si cambió a Firefox manualmente.
6. No repetir KL-020 salvo que una regresión lo justifique: ya se recibió varias veces `INVALID_READ_RANGE`.
7. Priorizar KL-018 y KL-019, después la migración automática y las pruebas de recuperación restantes.
8. Coordinar con Cat la revisión independiente y la PR de `tools/kit-local/`.
9. No declarar C-E003 terminado ni alterar decisiones registradas sin autorización y evidencia.
10. Si Cat no está disponible, continuar coordinando con JP; las decisiones nuevas quedan Pendiente de revisión.

Último contexto de esta conversación: JP está migrando Kit a otra cuenta de ChatGPT. La extensión no estaba instalada al llegar a casa y JP la instaló; después llegaron diagnósticos. La recepción de mensajes no demuestra por sí sola que el retorno automático de foco funcione.
