# Benchmark de la fase 0: método

> Cat, 2026-11-29. Responde la primera condición de la puerta de la fase 0: **cuánto cuesta una clase y con qué modelo se genera.** Lo ejecuta `ia-ag1` con `tools/benchmark/medir_clases.py`; la calidad la evalúa JP con la rúbrica de abajo.

## Qué se mide

| Dato | De dónde sale |
|---|---|
| Tokens de entrada y salida por clase y por modelo | `/api/usage` de OpenMAIC (ya lo registra el script) |
| Costo por clase en USD | Tokens × `tools/benchmark/precios.json` |
| Costo de la voz | Uso del modelo TTS (agregar su precio a `precios.json`) |
| Tiempo de generación y reintentos | El script |
| Escenas generadas frente a pedidas | El script |
| Calidad | Rúbrica de JP (abajo) |

## Modelos

| Modelo | Precio por millón (entrada / salida) | Nota |
|---|---|---|
| `gemini-3.8-flash` | $0.75 / $3.75 | Introductorio hasta el 31 de diciembre de 2026; después $1.50 / $7.50 |
| `gemini-4-hydrogen` | $1.50 / $7.50 | — |
| `gemini-4-carbon` | $2.00 / $10.00 hasta el 30 de noviembre; desde el 1 de diciembre, $4.00 / $20.00 | Conviene medirlo antes del cambio |

Desde enero, Flash y Hydrogen cuestan lo mismo: si la calidad es parecida, se elige por calidad y velocidad, no por precio.

## Estimación de gasto

Con lo medido en el nivel gratuito (unos 150 000 tokens por clase de 7 escenas, suponiendo 75 % de entrada):

| Modelo | Costo estimado por clase (sin voz) |
|---|---|
| Flash 3.8 | ~$0.22 |
| Hydrogen | ~$0.45 |
| Carbon (hasta el 30 de noviembre) | ~$0.60 |

## Etapas

1. **Etapa 1 · comparar modelos:** 5 temas × 3 modelos = 15 clases, unos $6 a $7. Temas: los 4 universitarios de `content/benchmark/temas.txt` y "Teorema de Pitágoras" (escolar, para contrastar). Carbon primero, si todavía es 30 de noviembre o antes.
2. **Etapa 2 · confirmar el elegido:** los 20 temas con el modelo ganador, unos $4.50 (Flash) o $9 (Hydrogen).

**Tope de gasto:** el agente suma `costo_usd` del CSV y **se detiene si la sesión pasa de $10**, aunque falten clases.

## Rúbrica de calidad (la llena JP, de 1 a 5)

| Criterio | 1 | 5 |
|---|---|---|
| Exactitud | Errores de contenido | Sin errores |
| Explicación | Confusa o desordenada | Clara, de lo simple a lo complejo |
| Español | Traducido o forzado | Natural, como un buen profesor peruano |
| Actividades interactivas | No funcionan o no aportan | Funcionan y ayudan a entender |
| Cuestionario | Preguntas mal hechas | Evalúan lo enseñado |
| Voz (si hay) | Errores de pronunciación o ritmo | Natural y expresiva |

Además, anotar **errores graves** (dato falso, fórmula mal, contenido inapropiado): uno solo descalifica la clase.

## Cómo se decide

- **Modelo por defecto:** el más barato con un promedio de 4 o más y ningún error grave en la etapa 1.
- **Puerta de la fase 0 (costo):** el costo por clase, con voz, del modelo elegido es **menor de $1**. Como las clases se generan una vez y se reutilizan, eso alcanza para el modelo de negocio.
- Si ningún modelo llega a 4, se revisan los prompts de generación antes de seguir (trabajo de IA y contenido en la fase 1).

## Precondiciones (JP)

- OpenMAIC con la **clave de pago** (la del proyecto con facturación, terminada en `…ud7A`) en `~/ClassProject/OpenMAIC/.env.local`. La clave la pone JP; ningún agente la ve ni la copia.
- Alerta de presupuesto creada en Google Cloud.
