---
sesion: 2026-12-06
fase: 0
tipo: simulacion
excepcion: recepcion-tres-agentes
equipo: app-cx1:nuevo plat-cl1:nuevo ia-ag1:nuevo
encargos: app-cx1=K-E025 plat-cl1=K-E026 ia-ag1=K-E027
---

# Simulación concurrente de Kit Local .77

Autorizada directamente por JP el 2026-12-06. Pendiente de revisión de Cat.

## Objetivo

Comprobar apertura segura, identidad de agentes, publicación concurrente, despacho individual, solapamiento temporal y recepción íntegra de resultados. Reducir las intervenciones ordinarias sin eliminar confirmaciones imprescindibles.

## Trabajo por agente

### app-cx1
1. **Prueba COD-600**. `contexto: nuevo`
   Publica En curso según el procedimiento habitual. Registra la hora local de inicio con zona horaria, realiza una espera local acotada de 600 segundos y registra la hora final, duración efectiva y marcador COD-600. Si la herramienta limita la duración de una espera, utiliza un máximo de tres esperas consecutivas de 200 segundos. Termina el encargo según el procedimiento habitual. No modifiques código ni uses servicios externos.

### plat-cl1
1. **Prueba CLA-600**. `contexto: nuevo`
   Publica En curso según el procedimiento habitual. Registra la hora local de inicio con zona horaria, realiza una espera local acotada de 600 segundos y registra la hora final, duración efectiva y marcador CLA-600. Si la herramienta limita la duración de una espera, utiliza un máximo de tres esperas consecutivas de 200 segundos. Termina el encargo según el procedimiento habitual. No modifiques código ni uses servicios externos.

### ia-ag1
1. **Prueba AGY-600**. `contexto: nuevo`
   Publica En curso según el procedimiento habitual. Registra la hora local de inicio con zona horaria, realiza una espera local acotada de 600 segundos y registra la hora final, duración efectiva y marcador AGY-600. Si la herramienta limita la duración de una espera, utiliza un máximo de tres esperas consecutivas de 200 segundos. Termina el encargo según el procedimiento habitual. No modifiques código ni uses servicios externos.

## Criterios de aceptación

- Tres instancias identificadas y disponibles antes del primer despacho.
- Distinguir terminal abierta de interfaz activa.
- Publicar encargos individualmente, conservando cambios concurrentes legítimos.
- Un despacho por destinatario; no repetir efectos inciertos.
- Tres inicios y tres resultados completos, sin duplicación.
- Solapamiento temporal positivo entre las tres ejecuciones.
- Registrar cualquier intervención de JP y distinguir permisos imprescindibles de intervenciones ordinarias.
- Comprobar los tres tableros libres y evaluar cierre seguro conservando contexto.
- Retirar la excepción temporal y revocar los permisos de sesión al terminar.

## Fuera de alcance

M01, benchmark, cambios de código de Class Project, servicios externos de generación de clases, PR de agentes y ampliación permanente de fase.

P17 requerirá una prueba independiente con una PR legítima de agente. No se acredita mediante esta simulación documental.

## Resultado

Pendiente de ejecución.
