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
- KL-011: registro de timeout de Git sin reejecucion automatica comprobada mediante simulacion aislada.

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

## Consolidación del 2026-12-02

La lista de pendientes anterior es histórica. El código, README y pruebas focalizadas ya están publicados en tools/kit-local/ mediante PR. La revisión independiente de Cat sigue pendiente.

### Evolución técnica

- .6: preparación e instalación de actualizaciones con hash, pruebas y respaldo.
- .7–.8: avisos persistentes de error, recuperación y éxito; interfaz CAT QUEST, sonidos, voz y temporizadores.
- .9–.10: descarga verificada, continuidad y resolución acotada de entregas pendientes.
- .11–.13: Michi Build, PR, Merge, Update y Diagnostics; aislamiento del generador, revisión de identidad de PR y consultas de diagnóstico.
- .14: primera fusión automática exitosa del flujo integrado.
- .15: ciclo limitado de descargas, recuperación de archivos fallidos, evidencia de integridad y autorrecarga de Firefox.
- .16: validación integral de las nuevas capacidades sin cambios funcionales adicionales.
- .17: precisión del diagnóstico exterior de ejecución y escritura.

### Fusiones e instalaciones confirmadas

| PR | Commit de fusión | SHA256 del instalador |
|---|---|---|
| 14 | 97385306bc63db48341cf8f988456df010d71042 | cd791211fd124c6015f16821c881ab4e9ad0497563c950dd6090e3133bb93354 |
| 15 | f314f3ff5b681abdb2c9b1868c3f7d1c874ecb4b | e5038c225aee1e72d5b3454d5c3e093b933b41085236473502940eb918bb2ec5 |
| 16 | 84e9eff02a6cbd66a7a90972d9369dbe08606d17 | 944d3c819bd872eef201d2bc8680816c82be7fdb1e7e00270df0426271026aea |
| 17 | 5da699507a968a92f1f4100a61e0378ac88c2bb8 | 8ce79524a3660957fa89aadc265c47bcba37f70ccdfa6388afb3b4df95e82685 |

Cuatro fusiones automáticas consecutivas verificadas en GitHub. Las instalaciones fueron confirmadas mediante recibos nativos de Michi Update. La .15 todavía requirió recarga manual de la extensión; .16 y .17 confirmaron autorrecarga.

### Prueba integral .15 → .16

Resultado: 8 de 8 etapas del escenario superadas. No se comunicaron intervenciones manuales de JP durante el ciclo.

| Etapa | Evidencia |
|---|---|
| Autorización autónoma | download-cycle-9bb44e23d456476fbff7bd1a2bc7f5d4 |
| Descarga del generador deliberadamente defectuoso | download-op-cd6dc3ed-0917-4767-b798-419a2f0af116 |
| Fallo real antes de publicación | build-error-38614b13d3c54f96b014f0e77d08a6b8 |
| Estado de operaciones | op-status-252585a353724bb6acc32b5c47a2897b |
| Integridad y permiso restante | michi-query-ea6144b749f648989e448f8380ddb3b3 |
| Recuperación sin sobrescritura | download-recovered-op-cd6dc3ed-0917-4767-b798-419a2f0af116 |
| Ruta libre y cuarentena confirmadas | michi-query-3dce21734e27409a9a420fe09ceb729d |
| Descarga corregida | download-op-bad44e47-d3ac-43ff-a361-8706e80ec19c |
| Publicación | build-published-a6bf901bf46497344e0e5560b6310b356f563122 |
| PR y fusión | PR 16; merge 84e9eff02a6cbd66a7a90972d9369dbe08606d17 |
| Instalación | update-installed-944d3c819bd872eef201d2bc8680816c82be7fdb1e7e00270df0426271026aea |
| Autorrecarga | reload-confirmed-944d3c819bd872eef201d2bc8680816c82be7fdb1e7e00270df0426271026aea |
| Ida y vuelta | test-f3205d8eb14446c7890ab482b599e4dc |
| Revocación verificada | michi-query-39d971389d7a42fba9e32cb57edbc6a4 |

El generador defectuoso falló en test_download_reject_future_version: 62 pruebas, un fallo, retorno 1. Build quedó finished; GitHub no mostró rama ni PR de .16 antes de la recuperación. El archivo fue apartado con su SHA256 intacto y estado quarantined. No se repitió automáticamente el intento fallido.

Se utilizó el mismo ciclo de autorización para descargar la corrección. Tras instalar, armed=false, cycle_active=false y cycle_remaining=0. Los cuatro indicadores de bloqueo estaban inactivos.

### Corrección .17

El diagnóstico exterior de .16 informó write_started=true aunque el Build había fallado en generación. En .17 se separa execution_started de write_started. Un informe único y correlacionado de fallo temprano de Build permite write_started=false; ante incertidumbre se informa null. Una regresión correlacionada se clasifica test_failed.

La PR 17 incorpora dos pruebas automatizadas de esta clasificación. Su código fue revisado por Kit, fusionado e instalado.

- Autorrecarga: reload-confirmed-8ce79524a3660957fa89aadc265c47bcba37f70ccdfa6388afb3b4df95e82685.
- Comunicación: test-c39bbadf5d7e4202b72c6f39c2d9466f.
- Extensión confirmada: 0.3.36.17.
- El recibo de recarga informa revocación de permisos de descarga.
- Pendiente: verificar la nueva clasificación ante otro fallo real de Build. Las pruebas automatizadas no sustituyen esa evidencia.

### Límites y aceptación

- Las pruebas de autonomía acreditan el escenario probado, no ausencia universal de errores.
- La suite DOM completa y la revisión de seguridad independiente no se declaran superadas.
- Los recibos de publicación no certifican por sí solos el número de pruebas superadas.
- Conservar las diez capturas históricas inciertas sin reenviarlas automáticamente.
- C-E003 sigue en curso hasta la revisión de Cat.
- Se mantiene la fase 0 y la prioridad del benchmark oficial.
- JP autorizó una simulación menor adicional con ia-ag1, captura de un error controlado, corrección y publicación de resultados, antes del traspaso a Cat.
