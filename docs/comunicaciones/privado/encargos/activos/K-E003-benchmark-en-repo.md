---
id: K-E003
titulo: Benchmark en el repositorio
para: ia-ag1
de: Kit
estado: pendiente
prioridad: alta
contexto: nuevo
creado: 2026-11-28
terminado:
enlaces: docs/comunicaciones/privado/sesiones/2026-11-28.md
---

## Qué hay que hacer

Implementar el segundo trabajo del plan de sesión del 2026-11-28.

1. Copia exclusivamente el archivo `~/ClassProject/bench/medir_clases.py` a `tools/benchmark/medir_clases.py`.
2. Agrega la opción `--temas <archivo>`, con un tema por línea. Si no se especifica, conserva los tres temas actuales.
3. Crea `tools/benchmark/precios.json` con los precios por modelo en USD por millón de tokens de entrada y salida.
4. Agrega la columna `costo_usd` al CSV, calculada a partir de los tokens medidos.
5. Implementa pruebas unitarias con `unittest` para el cálculo de costos y la lectura de temas.
6. Escribe `tools/benchmark/README.md` con requisitos, instrucciones de uso, descripción de las columnas del CSV y procedimiento para actualizar precios.

Precios de partida definidos en el plan:

| Modelo | Entrada | Salida |
|---|---:|---:|
| gemini-4-hydrogen | 1.50 | 7.50 |
| gemini-4-carbon | 4.00 | 20.00 |

Los precios indicados de Carbon corresponden al 1 de diciembre de 2026 en adelante.

Consulta la página oficial de precios de la API de Gemini para `gemini-3.8-flash` y `gemini-3.5-flash-lite`. Registra las fuentes y fechas de consulta en el JSON. Si algún precio o identificador no puede verificarse, informa la discrepancia sin inventar datos.

El costo estimado debe distinguir los tokens de entrada y salida. No presentes costos desconocidos como cero.

## Restricciones

- No ejecutar el benchmark ni generar clases.
- No realizar llamadas a la API de Gemini ni a otras APIs de generación.
- No copiar `resultados*.csv`, `.env.local`, claves ni credenciales.
- No modificar el archivo original fuera del repositorio.
- No modificar código de la aplicación.
- No adelantar el tercer trabajo del plan.
- Todo cambio de código debe realizarse mediante rama y PR.
- No fusionar la PR. En fase 0 la revisión corresponde a Cat y JP.

## Criterio de aceptación

- [ ] Script incorporado en `tools/benchmark/medir_clases.py`.
- [ ] `--temas` admite un archivo con un tema por línea.
- [ ] Se conservan los tres temas predeterminados.
- [ ] Existe `tools/benchmark/precios.json` con precios, fuentes y fechas.
- [ ] La columna `costo_usd` calcula correctamente el costo estimado.
- [ ] Las pruebas unitarias pasan sin utilizar APIs.
- [ ] `--help` funciona sin generar clases.
- [ ] README completo.
- [ ] PR abierta y lista para revisión.
- [ ] La PR no contiene resultados privados, datos sensibles ni credenciales.
- [ ] Resultado del encargo documentado con enlace a la PR.

## Leer antes de empezar

- `docs/comunicaciones/README.md`
- `docs/02-roles-y-equipo.md` (sección IA y contenido).
- `docs/comunicaciones/privado/sesiones/2026-11-28.md` (segundo trabajo).
- `~/ClassProject/bench/medir_clases.py`

## Resultado

(Lo llena ia-ag1.)
