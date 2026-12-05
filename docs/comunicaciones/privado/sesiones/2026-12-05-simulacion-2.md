---
sesion: 2026-12-05
fase: 0
tipo: simulacion
excepcion: recepcion-tres-agentes
equipo: app-cx1:nuevo plat-cl1:nuevo ia-ag1:nuevo
encargos: app-cx1=K-E022 plat-cl1=K-E023 ia-ag1=K-E024
---

# Simulación de recepción simultánea de tres agentes

Autorizada directamente por JP. Pendiente de revisión de Cat.

## Objetivo

Validar con Kit Local .55 la apertura de tres agentes, el despacho al destinatario correcto y la recepción diferenciada de sus inicios y resultados.

## Trabajo por agente

### app-cx1
1. **Prueba COD-60**. `contexto: nuevo`
   Después de publicar En curso, registra la hora de inicio, espera 60 segundos mediante una sola espera local acotada y registra la hora final, el tiempo transcurrido y el resultado COD-60 en el encargo. Termina y publica según el procedimiento habitual. No modifiques código ni uses servicios externos.

### plat-cl1
1. **Prueba CLA-120**. `contexto: nuevo`
   Después de publicar En curso, registra la hora de inicio, espera 120 segundos mediante una sola espera local acotada y registra la hora final, el tiempo transcurrido y el resultado CLA-120 en el encargo. Termina y publica según el procedimiento habitual. No modifiques código ni uses servicios externos.

### ia-ag1
1. **Prueba AGY-180**. `contexto: nuevo`
   Después de publicar En curso, registra la hora de inicio, espera 180 segundos mediante una sola espera local acotada y registra la hora final, el tiempo transcurrido y el resultado AGY-180 en el encargo. Termina y publica según el procedimiento habitual. No modifiques código ni uses servicios externos.

## Criterios de la simulación

- Tres pestañas identificadas, una por instancia, sin duplicados.
- Un aviso por encargo, sin confundir destinatarios.
- Confirmación manual de disponibilidad y publicación de cada encargo.
- Tres inicios y tres resultados identificados individualmente.
- Evidencia temporal en cada encargo y commits correspondientes.
- Comparar el solapamiento real de las tres ejecuciones.
- Resolver conflictos de Git sin forzar pushes ni sobrescribir trabajo ajeno.
- No repetir envíos inciertos.
- Tres tableros libres al finalizar.
- Revocar el ámbito temporal y retirar el aviso de excepción al cierre.

## Fuera de alcance

Benchmark, cambios de código, PR de agentes, llamadas a las API de generación de clases, ampliación de fase y nuevas mejoras de Kit Local.

El plan M01 del día permanece intacto.
