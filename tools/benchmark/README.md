# Benchmark de generación de clases (`tools/benchmark`)

Herramienta para medir tiempos, consumo de tokens y costo estimado en USD al generar clases con OpenMAIC.

## Archivos

- `medir_clases.py`: script CLI que envía temas a OpenMAIC, monitorea el progreso, consulta `/api/usage` antes y después de cada clase y guarda los resultados en un archivo CSV.
- `precios.json`: tabla de precios por modelo en USD por millón de tokens de entrada y salida, con fuentes y fechas de consulta.
- `test_medir_clases.py`: pruebas unitarias con `unittest` (no requieren red, APIs ni OpenMAIC en ejecución).

## Requisitos

- Python 3.9+ (solo usa la biblioteca estándar; no requiere instalar dependencias).
- Una instancia local de OpenMAIC corriendo (por ejemplo con `pnpm dev` en `http://localhost:3000`).
- Opcionalmente, acceso a la carpeta de OpenMAIC (`--repo`, por defecto `~/ClassProject/OpenMAIC`) para leer `openmaic.yml` (modelo configurado por defecto para la etiqueta) y `.env.local` (`ACCESS_CODE`, `OWNER_SINGLE_USER`).

> **Importante:** nunca subas al repositorio archivos `resultados*.csv` privados, `.env.local`, claves ni credenciales.

## Uso

Ver opciones disponibles sin generar clases ni conectar al servidor:

```bash
python3 tools/benchmark/medir_clases.py --help
```

Correr con los 3 temas predeterminados:

```bash
python3 tools/benchmark/medir_clases.py
```

Pasar temas directamente por línea de comandos:

```bash
python3 tools/benchmark/medir_clases.py "Fracciones para 6.º de primaria" "La célula animal y vegetal"
```

Leer temas desde un archivo (un tema por línea; ignora líneas vacías y comentarios con `#`):

```bash
python3 tools/benchmark/medir_clases.py --temas content/benchmark/temas.txt --etiqueta "gemini-3.8-flash" --csv /tmp/resultados-benchmark.csv
```

### Opciones principales

| Opción | Descripción | Valor por defecto |
|---|---|---|
| `temas` (posicionales) | Temas a generar directamente desde la línea de comandos. No se combina con `--temas`. | 3 temas predeterminados |
| `--temas ARCHIVO` | Archivo de texto UTF-8 con un tema por línea (ignora vacías y `#`). | ninguno |
| `--precios ARCHIVO` | Archivo JSON con precios por modelo. | `tools/benchmark/precios.json` |
| `--url URL` | URL base del servidor local de OpenMAIC. | `http://localhost:3000` |
| `--repo CARPETA` | Carpeta local de OpenMAIC (para leer `.env.local` y `openmaic.yml`). | `~/ClassProject/OpenMAIC` |
| `--etiqueta TEXTO` | Nombre de la configuración en el CSV. | Modelo de `openmaic.yml` |
| `--csv ARCHIVO` | Ruta del archivo CSV de salida. | `tools/benchmark/resultados.csv` |
| `--limite-min N` | Minutos máximos por clase antes de marcar `tiempo_agotado`. | `30` |
| `--reintentos N` | Máximo de reanudaciones ante pausas por cuota o demanda. | `8` |
| `--pausa-entre N` | Segundos de descanso entre clases. | `60` |

## Columnas del CSV

Si el archivo CSV ya existía con otro esquema de columnas, el script lo respalda automáticamente como `<nombre>.viejo.csv` antes de crear el nuevo.

| Columna | Descripción |
|---|---|
| `fecha` | Fecha y hora local de registro (`YYYY-MM-DD HH:MM`). |
| `configuracion` | Etiqueta de la prueba (`--etiqueta` o modelo detectado en `openmaic.yml`). |
| `tema` | Tema enviado a OpenMAIC. |
| `estado` | Estado final reportado por OpenMAIC (`succeeded`, `failed`, `tiempo_agotado`, `error`). |
| `segundos` | Tiempo total transcurrido en segundos (incluye esperas por cuota). |
| `minutos` | Tiempo total en minutos (`segundos / 60`). |
| `segundos_esperando_cuota` | Segundos acumulados en pausas por cuota/reintentos. |
| `minutos_activos` | Minutos efectivos de generación sin contar esperas por cuota. |
| `reintentos` | Cantidad de veces que se reanudó la generación por error reintentable. |
| `escenas` | Cantidad de escenas generadas. |
| `peticiones_ia` | Total de peticiones a modelos medidas en `/api/usage`. |
| `tokens_entrada` | Total de tokens de entrada consumidos en la clase. |
| `tokens_salida` | Total de tokens de salida consumidos en la clase (incluye tokens de pensamiento si el proveedor los contabiliza allí). |
| `tokens_total` | Suma de `tokens_entrada + tokens_salida`. |
| `costo_usd` | Costo estimado en USD (6 decimales), calculado por modelo separando tokens de entrada y salida según `precios.json`. **Queda vacío (`""`) si el costo no puede calcularse** (modelo sin tarifa en `precios.json`, uso no basado en tokens o ausencia de medición de tokens), para no presentar costos desconocidos como `0`. |
| `detalle_por_modelo` | Desglose legible por modelo reportado por `/api/usage`. |
| `url` | URL local de la clase generada (si existe). |
| `error` | Error o aviso reportado durante la generación. |
| `nota_diapositivas_1a5` | Columna manual para evaluar diapositivas (1 a 5). |
| `nota_examen_1a5` | Columna manual para evaluar el cuestionario (1 a 5). |
| `nota_espanol_1a5` | Columna manual para evaluar calidad del español (1 a 5). |
| `errores_de_contenido` | Columna manual para anotar errores factuales o pedagógicos. |
| `comentarios` | Columna manual para observaciones generales. |

## Precios de referencia y cómo actualizarlos

Los precios vigentes registrados en `tools/benchmark/precios.json` (consultados el `2026-11-28`) son en **USD por millón de tokens**:

| Modelo | Entrada (USD / 1M) | Salida (USD / 1M) | Notas de vigencia |
|---|---:|---:|---|
| `gemini-4-hydrogen` | 1.50 | 7.50 | Tarifa estándar del tier de pago |
| `gemini-4-carbon` | 4.00 | 20.00 | Vigente desde el 1 de diciembre de 2026 |
| `gemini-3.8-flash` | 0.75 | 3.75 | Tarifa introductoria hasta el 31 de diciembre de 2026; desde el 1 de enero de 2027 pasa a 1.50 / 7.50 |
| `gemini-3.5-flash-lite` | 0.30 | 2.50 | Tarifa estándar global del tier de pago |

### Procedimiento para actualizar `precios.json`

1. Consulta la documentación oficial de precios de la API de Gemini: <https://ai.google.dev/gemini-api/docs/pricing>.
2. Verifica el identificador exacto del modelo y las tarifas del **tier de pago** para tokens de entrada y salida (en USD por millón de tokens).
3. Actualiza `tools/benchmark/precios.json`:
   - Ajusta `entrada_usd_por_millon` y `salida_usd_por_millon` del modelo (o agrega una entrada nueva bajo `"modelos"`).
   - Actualiza `"fecha_consulta"` en el modelo y `"actualizado"` en la raíz del JSON con la fecha ISO (`YYYY-MM-DD`).
   - Conserva o actualiza `"fuente"` y `"notas"` (incluyendo fechas de vigencia si aplica).
   - Si un modelo no tiene precio oficial confirmado, **no inventes valores ni pongas `0`**; deja el modelo fuera o con valor `null` para que `costo_usd` quede vacío.
4. Ejecuta las pruebas unitarias para validar que el JSON y los cálculos siguen pasando.
5. Sube el cambio mediante rama y PR.

## Pruebas unitarias

Las pruebas verifican la lectura de temas, la carga de `precios.json`, el cálculo de `costo_usd` y el comportamiento de `--help` sin llamar a ninguna API:

```bash
python3 -m unittest discover -s tools/benchmark -v
```
