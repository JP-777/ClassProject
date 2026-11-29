# Catálogo inicial del MVP universitario

> Cat, 2026-11-29. Propuesta para la decisión abierta "qué cursos universitarios entran en el catálogo inicial". Decide JP; conviene validarla con el piloto universitario.

## Qué cursos tienen casi todos los primeros ciclos

En los planes de estudios generales de universidades peruanas se repiten los mismos cursos en el primer año: matemática (Matemática Básica, Cálculo I o Fundamentos de Cálculo), Física I, Química General, Estadística General y Álgebra y Geometría Analítica, más cursos de comunicación, historia y ecología. Ejemplos revisados: UNSAAC (Estudios Generales 2024-2025), UNALM (Estudios Generales), PUCP (Estudios Generales Ciencias y Letras) y URP.

## Criterios

1. **Lo llevan muchas carreras** (más alumnos posibles por curso).
2. **Es difícil y se desaprueba seguido** (más necesidad de ayuda).
3. **Le saca provecho al aula de OpenMAIC**: pizarra, fórmulas, diagramas, actividades interactivas.
4. **Contenido estable**: no cambia entre universidades ni entre años.

## Propuesta: 3 cursos

| Curso | Por qué | Temas de muestra |
|---|---|---|
| **Cálculo I** (o Fundamentos de Cálculo) | Lo llevan ingenierías, ciencias y economía; es de los más desaprobados; mucha pizarra | Funciones, límites, continuidad, derivada, reglas de derivación, aplicaciones |
| **Química General** | Ingenierías, ciencias de la salud y ciencias; mucha visualización (átomos, enlaces, reacciones) | Estructura atómica, tabla periódica, enlaces, mol y estequiometría, soluciones |
| **Estadística General** | Lo llevan casi todas las carreras, incluidas las de letras; ideal para actividades con datos | Estadística descriptiva, probabilidad, distribución normal, intervalos de confianza |

**Física I** es la cuarta opción (le sacaría mucho provecho a las simulaciones interactivas). Se suma si el benchmark muestra que las actividades interactivas salen bien.

## Tamaño

Cada curso, unas 12 a 15 clases para el MVP (un semestre resumido): unas 40 clases en total. Con el costo estimado del benchmark (menos de $1 por clase con voz), generar el catálogo cuesta menos de $40, más la revisión humana de cada clase.

## Siguiente paso

- JP valida la lista con el piloto universitario.
- Para cada curso, el rol IA y contenido arma el temario (sumillas públicas de varias universidades) en `content/cursos/<curso>/temario.md`, en la fase 1 o la 3.

## Fuentes

- UNSAAC, Plan de Estudios Generales (Escuela de Química, 2024): https://qu.unsaac.edu.pe/wp-content/uploads/2025/04/Plan-de-Estudios-Generales.pdf
- UNALM, Estudios Generales: https://www.lamolina.edu.pe/deg/PMSUT/Plan_Mejora_Reformulado_UNALM.pdf
- PUCP, cursos de Estudios Generales Ciencias: https://estudios-generales-ciencias.pucp.edu.pe/wp-content/uploads/2024/11/CURSOS-EEGGCC-2023-2.pdf
- PUCP, plan de Estudios Generales Letras 2026: https://estudios-generales-letras.pucp.edu.pe/wp-content/uploads/2026/06/Plan-de-estudios-2026-version-web-editable-19-JUNIO.pdf
