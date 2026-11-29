---
id: K-E004
titulo: Temas de referencia del benchmark
para: ia-ag1
de: Kit
estado: terminado
prioridad: normal
contexto: nuevo
creado: 2026-11-28
terminado: 2026-11-28
enlaces: docs/comunicaciones/privado/sesiones/2026-11-28.md
---

## Qué hay que hacer

Implementar el tercer trabajo del plan de sesión.

Crear los siguientes archivos:

- `content/benchmark/temas-referencia.md`
- `content/benchmark/temas.txt`

Seleccionar exactamente 20 temas de referencia:

- 16 escolares, de primaria y secundaria.
- 4 universitarios, de primeros ciclos.

Los temas escolares deben proceder del Currículo Nacional del MINEDU y distribuirse entre Matemática, Ciencia y Tecnología, Comunicación y Ciencias Sociales.

Para cada tema escolar, indicar:

- Tema.
- Grado.
- Área curricular.
- Competencia del currículo.
- Justificación de su inclusión en el benchmark.

La selección debe permitir evaluar fórmulas, diagramas, narración histórica y actividades prácticas.

Para los temas universitarios, considerar cálculo, programación, química general y estadística.

Incluir fuentes oficiales del MINEDU con sus enlaces. No inventar competencias ni referencias.

El archivo `temas.txt` debe contener los mismos 20 temas, uno por línea, compatibles con la opción `--temas` del benchmark.

## Restricciones

- No generar clases.
- No ejecutar el benchmark.
- No realizar llamadas a APIs de IA de pago.
- No modificar el código del benchmark ni de la aplicación.
- No decidir el público objetivo del producto.
- Trabajar mediante rama y PR.
- No fusionar la PR: corresponde a Cat y JP revisarla.
- No iniciar trabajos adicionales al terminar.

## Criterio de aceptación

- [x] Exactamente 20 temas.
- [x] 16 escolares y 4 universitarios.
- [x] Representación de primaria y secundaria.
- [x] Representación de las cuatro áreas curriculares.
- [x] Grado, área, competencia y justificación para cada tema escolar.
- [x] Fuentes oficiales del MINEDU citadas.
- [x] Diversidad de recursos y actividades educativas.
- [x] Archivo temas.txt con 20 temas, uno por línea.
- [x] Correspondencia entre ambos archivos.
- [x] PR abierta y lista para revisión.
- [x] Ningún consumo de APIs de pago.
- [x] Resultado documentado con enlace a la PR.

## Leer antes de empezar

- `docs/comunicaciones/README.md`
- `docs/02-roles-y-equipo.md` (sección IA y contenido).
- `docs/comunicaciones/privado/sesiones/2026-11-28.md` (tercer trabajo).

## Resultado

- **Rama:** `ia-ag1/k-e004-temas-benchmark`
- **PR:** https://github.com/JP-777/ClassProject/pull/2 (abierta, sin fusionar; pendiente de revisión por Cat y JP).
- **Qué se hizo:**
  - Se creó `content/benchmark/temas-referencia.md` con 20 temas de referencia: 16 escolares del Currículo Nacional de la Educación Básica (CNEB) del MINEDU (8 de primaria de 3.º a 6.º grado y 8 de secundaria de 1.º a 5.º grado; 4 por cada área: Matemática, Ciencia y Tecnología, Comunicación y Ciencias Sociales, respetando la denominación oficial de *Personal Social* en primaria) y 4 universitarios de primeros ciclos (Cálculo, Programación, Química general y Estadística).
  - Para cada tema escolar se registró grado, área curricular, competencia literal del CNEB y justificación en el benchmark (cubriendo fórmulas, diagramas, narración histórica y actividades prácticas), citando las fuentes oficiales del MINEDU con enlaces verificados.
  - Se creó `content/benchmark/temas.txt` con exactamente los mismos 20 temas, uno por línea (UTF-8 limpio, sin comentarios ni líneas vacías), compatible con `--temas` de `tools/benchmark/medir_clases.py`.
  - Se verificó mediante script local la correspondencia exacta 1 a 1 entre ambos archivos, sin generar clases ni llamar a APIs de pago.
- **Qué queda pendiente:**
  - Revisión y fusión de la PR #2 (y de la PR #1) por Cat y JP.
  - Ejecución del benchmark en una sesión futura cuando esté disponible la prepaga de Gemini.
