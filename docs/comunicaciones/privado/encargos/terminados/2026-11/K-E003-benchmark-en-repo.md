---
id: K-E003
titulo: Benchmark en el repositorio
para: ia-ag1
de: Kit
estado: terminado
prioridad: alta
contexto: nuevo
creado: 2026-11-28
terminado: 2026-11-28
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

- [x] Script incorporado en `tools/benchmark/medir_clases.py`.
- [x] `--temas` admite un archivo con un tema por línea.
- [x] Se conservan los tres temas predeterminados.
- [x] Existe `tools/benchmark/precios.json` con precios, fuentes y fechas.
- [x] La columna `costo_usd` calcula correctamente el costo estimado.
- [x] Las pruebas unitarias pasan sin utilizar APIs.
- [x] `--help` funciona sin generar clases.
- [x] README completo.
- [x] PR abierta y lista para revisión.
- [x] La PR no contiene resultados privados, datos sensibles ni credenciales.
- [x] Resultado del encargo documentado con enlace a la PR.

## Leer antes de empezar

- `docs/comunicaciones/README.md`
- `docs/02-roles-y-equipo.md` (sección IA y contenido).
- `docs/comunicaciones/privado/sesiones/2026-11-28.md` (segundo trabajo).
- `~/ClassProject/bench/medir_clases.py`

## Resultado

- **Rama:** `ia-ag1/k-e003-benchmark-en-repo`
- **PR:** https://github.com/JP-777/ClassProject/pull/1 (abierta y lista para revisión de Cat y JP; no fusionada).
- **Qué se hizo:**
  - Se incorporó `tools/benchmark/medir_clases.py` a partir de `~/ClassProject/bench/medir_clases.py` sin modificar el original ni copiar resultados ni secretos.
  - Se agregó `--temas <archivo>` (un tema por línea, ignorando líneas vacías y comentarios `#`) conservando los 3 temas predeterminados cuando no se especifica `--temas` ni argumentos posicionales, y `--precios <archivo>` apuntando por defecto a `tools/benchmark/precios.json`.
  - Se creó `tools/benchmark/precios.json` con fuentes y fecha de consulta (`2026-11-28`):
    - `gemini-4-hydrogen`: `1.50` entrada / `7.50` salida USD/1M (plan de sesión 2026-11-28).
    - `gemini-4-carbon`: `4.00` entrada / `20.00` salida USD/1M (vigente desde `2026-12-01`).
    - `gemini-3.8-flash`: `0.75` entrada / `3.75` salida USD/1M (tarifa introductoria oficial vigente hasta `2026-12-31`; desde `2027-01-01` pasa a tarifa estándar `1.50` / `7.50`, registrado en las notas del JSON).
    - `gemini-3.5-flash-lite`: `0.30` entrada / `2.50` salida USD/1M (tarifa estándar global oficial).
  - Se agregó la columna `costo_usd` al CSV separando tokens de entrada y salida por modelo; si algún modelo no tiene precio conocido, el uso no es por tokens o no hay tokens medidos, la celda queda vacía (`""`) y no se presenta como `0`.
  - Se añadieron 20 pruebas unitarias con `unittest` en `tools/benchmark/test_medir_clases.py` y la documentación en `tools/benchmark/README.md`.
- **Verificación:**
  - `python3 -m unittest discover -s tools/benchmark -v` → 20/20 OK (sin red ni llamadas a APIs).
  - `python3 tools/benchmark/medir_clases.py --help` → salida 0 sin conectar ni generar clases.
- **Qué quedó pendiente:**
  - Revisión y fusión de la PR #1 por Cat y JP.
  - Trabajo 3 del plan de sesión (`content/benchmark/`), en su propio encargo.
  - Actualizar `gemini-3.8-flash` en `precios.json` a `1.50` / `7.50` a partir del `2027-01-01`.
