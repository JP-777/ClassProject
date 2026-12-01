# Validacion de Kit Local

## 2026-12-01

- KL-018: publicacion mediante wl-copy validada.
- Michi Doctor inactivo, temporizador de 3 segundos y retorno automatico de Firefox confirmados por JP.
- Commit de evidencia: 9101c877937354ba7a1787d0de09e9a6e6496232.
- Prueba de temporizador de 15 segundos con pausa pendiente de confirmacion.
- C-E003 permanece en curso.

## Resultados complementarios

- JP confirmo el temporizador de 15 segundos, la pausa durante 20 segundos y la reanudacion desde 15 segundos.
- Commit de evidencia: 63a4a5ed906a18efe41bd3227643da1e10c4132f.
- KL-013: migracion de tres partes sin duplicados, respaldo con permisos 600 y restauracion integra comprobados en SQLite temporal.
- KL-017: prueba de publicacion mediante transporte nativo de Firefox, pendiente de confirmacion.

## Consolidacion de pre2.36.4

- KL-017 confirmado por JP: publicacion nativa sin copiar manualmente. Commit f008af06cc9245cdbf4689079e3885dfc37d0a8b.
- KL-019: retorno automatico de Firefox confirmado.
- KL-020: INVALID_READ_RANGE recibido en pruebas anteriores.
- KL-003: persistencia, recuperacion y reconciliacion de cola comprobadas mediante simulacion aislada.
- KL-010: agrupacion de fallos DNS y recuperacion sin duplicados comprobadas mediante simulacion aislada.
- KL-011: registro de timeout de Git sin reejecucion automatica comprobado mediante simulacion aislada.

## Incidencia real

La solicitud op-1c68dbdc-f68e-4572-aa24-a85e915fb713 fallo durante la preparacion de una publicacion a las 07:29:03 por Git TimeoutExpired.
El diagnostico quedo en historial local porque Michi Doctor estaba inactivo.
JP autorizo corregir esta incidencia.

## pre2.36.5

- Timeout de fetch de preparacion ampliado a 45 segundos.
- Clasificacion GIT_TIMEOUT por etapa.
- Diagnosticos de publicaciones nativas fuera de sesion de Doctor.
- Proteccion contra cambio de chat y duplicados.
- Recuperacion segura de publicaciones inciertas.
- 16 de 16 pruebas aisladas superadas en la laptop.
- SHA256 del instalador generado: f04baa7144750ecd3ec960b7ad11a911b83af535bac4a9e1c9207e6d854a9b03.
- Instalacion y servicio activo confirmados.
- Comunicacion bidireccional confirmada.
- Retorno automatico tras cambio de pestana confirmado por JP.
- Diagnostico de publicacion rechazada recibido con Doctor inactivo: publication-error-op-2f054730-e9ed-4fcc-b7f6-66c6fed13a47.
- Publicacion con SHA invalido rechazada sin modificar main.
- Publicacion valida en pre2.36.5 pendiente de confirmacion.

## Siguiente version

JP autoriza desarrollar Michi Update para pre2.36.6, pendiente de revision de Cat.

Objetivo: actualizacion semiautomatica desde el chat, con integridad verificable, pruebas, respaldo, consentimiento de JP y recuperacion segura.

No se autorizara ejecucion arbitraria de comandos desde el chat.

## Pendientes

- Publicar el codigo actualizado mediante PR.
- Sincronizar README, componentes Firefox y suite de regresion.
- Mantener las diez capturas historicas inciertas sin reenvio.
- Revision independiente de Cat.
- C-E003 permanece en curso.
- El benchmark oficial conserva prioridad.
