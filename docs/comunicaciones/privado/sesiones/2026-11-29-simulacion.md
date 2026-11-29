---
sesion: 2026-11-29
tipo: simulacion
fase: 0
equipo: ia-ag1:nuevo
---

# Plan de sesión 2026-11-29 · Simulación del ciclo completo

> Escrito por Cat a pedido de JP (K-007). Sirve para aceptar C-E003: JP observa el ciclo completo **sin pasar a mano instrucciones ni resultados** entre las herramientas, y puede pausar o cancelar en cualquier momento. Solo `ia-ag1`, trabajos inocuos: **sin API de IA de pago, sin código y sin PR.**

## Objetivo

Recorrer una sesión de principio a fin: plan → apertura según el plan → encargos uno tras otro → avisos automáticos → protección de agente ocupado → resultados de vuelta a Kit → cierre.

## Trabajo por agente (en orden)

Todos escriben solo en `docs/comunicaciones/privado/pruebas/simulacion-2026-11-29.md` (más el tablero, las notas y el encargo, como siempre).

### ia-ag1 · Antigravity

1. **S1 · Crear el archivo de prueba.** `contexto: nuevo`
   - Crea el archivo con el título `# Simulación 2026-11-29` y la línea `- S1 ok · <fecha y hora>`.
   - **Antes de terminar, espera 2 minutos** (`sleep 120`): es el tiempo para que Kit publique S2 mientras S1 sigue En curso.
   - Aceptación: commit `encargo: <ID> terminado` de autor `ia-ag1`.
2. **S2 · Continuar en la misma conversación.** `contexto: continuar`
   - Agrega `- S2 ok · <fecha y hora> · recuerdo S1: <qué hora escribiste en S1, sin releer el archivo>`.
   - Prueba que la conversación se conservó (Kit Local avisa **sin** limpiar).
3. **S3 · Empezar de cero.** `contexto: nuevo`
   - Agrega `- S3 ok · <fecha y hora> · líneas S previas: <cuántas hay>` y actualiza tus notas de contexto.
   - Prueba que Kit Local limpió la conversación (`/clear`) antes de avisar y que te orientaste con tus notas.

## Instrucciones para Kit y Kit Local

- **Inicio:** "Iniciar sesión" muestra este plan y, al confirmar, abre solo `ia-ag1` con conversación nueva.
- **S1:** Kit lo publica; Kit Local avisa a `ia-ag1`.
- **Prueba de agente ocupado:** mientras S1 está En curso (durante la espera de 2 minutos), Kit publica S2. Kit Local **no debe avisar** y debe mostrar por qué. Cuando llega el commit de fin de S1, debe ofrecer avisar S2.
- **S2:** aviso sin `/clear` (`contexto: continuar`). **S3:** aviso con `/clear` (`contexto: nuevo`).
- **Resultados:** cada `encargo: <ID> terminado` llega al chat de Kit sin que JP copie ni pegue nada.
- **Cierre:** después de S3, Kit hace "Cierre de sesión": entrada en la bitácora y un mensaje en el canal Cat-Kit con la lista de commits y lo que observó en cada punto.

## Lista de comprobación (la llena Kit al cierre, la revisa Cat)

- [ ] Apertura según el plan: solo `ia-ag1`, con conversación nueva
- [ ] S1, S2 y S3 se crearon uno tras otro, cada uno después del resultado del anterior (S2, adelantado a propósito)
- [ ] Aviso automático de S1, S2 y S3
- [ ] Protección de agente ocupado: S2 no se avisó mientras S1 estaba En curso
- [ ] S2 sin `/clear` y S3 con `/clear`
- [ ] Los tres resultados llegaron a Kit sin copiar ni pegar
- [ ] Ninguna confirmación de publicación de encargos se aplicó sola (ver K-007, respuesta de Cat)
- [ ] Cierre: bitácora y mensaje en el canal
- [ ] JP pudo pausar o cancelar cuando quiso

## Fuera de esta sesión

Todo lo demás. Después de la simulación, la siguiente sesión es la del benchmark (fase 0).
