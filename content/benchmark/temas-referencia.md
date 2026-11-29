# Temas de referencia del benchmark (Fase 0)

> Fecha: 2026-11-28 · Autor: `ia-ag1` (IA y contenido) · Encargo: `K-E004`
> Archivo ejecutable asociado: [`temas.txt`](./temas.txt) (20 líneas, compatible con `python3 tools/benchmark/medir_clases.py --temas content/benchmark/temas.txt`).

## Propósito y alcance

Este conjunto reúne **20 temas de referencia** diseñados para evaluar la calidad pedagógica, el uso del español, la exactitud disciplinar y el costo de generación de clases en el benchmark de la Fase 0:

- **16 temas escolares** del Currículo Nacional de la Educación Básica (CNEB) del Ministerio de Educación del Perú (MINEDU): **8 de primaria** (3.º a 6.º grado) y **8 de secundaria** (1.º a 5.º grado), repartidos en partes iguales entre **Matemática**, **Ciencia y Tecnología**, **Comunicación** y **Ciencias Sociales** (4 temas por área).
- **4 temas universitarios** de primeros ciclos: **Cálculo**, **Programación**, **Química general** y **Estadística**.

La inclusión simultánea de temas escolares y universitarios responde a que el primer público objetivo del producto sigue en evaluación por Dirección y no se decide en este documento.

> **Nota curricular sobre Ciencias Sociales en primaria:** En el CNEB del MINEDU, las tres competencias de ciencias sociales (*Construye interpretaciones históricas*, *Gestiona responsablemente el espacio y el ambiente* y *Gestiona responsablemente los recursos económicos*) se agrupan en el área de **Ciencias Sociales** en Educación Secundaria y dentro del área de **Personal Social** en Educación Primaria. En la tabla escolar se conserva el nombre oficial de cada nivel para mantener fidelidad al currículo.

---

## Resumen de cobertura

| Dimensión | Distribución en los 20 temas |
|---|---|
| **Nivel educativo** | 8 primaria · 8 secundaria · 4 universitario (primeros ciclos) |
| **Áreas escolares (16)** | Matemática (4) · Ciencia y Tecnología (4) · Comunicación (4) · Ciencias Sociales / Personal Social (4) |
| **Materias universitarias (4)** | Cálculo (1) · Programación (1) · Química general (1) · Estadística (1) |
| **Fórmulas y rigor simbólico** | Temas 1, 2, 3, 4, 7, 8, 16, 17, 19, 20 |
| **Diagramas, gráficas y esquemas** | Temas 1, 2, 3, 4, 5, 6, 7, 8, 9, 11, 12, 13, 14, 15, 17, 18, 19, 20 |
| **Narración histórica y análisis de fuentes** | Temas 13, 15 (y estructura narrativa literaria en tema 9) |
| **Actividades prácticas, indagación y producción** | Temas 1, 2, 3, 5, 6, 9, 10, 11, 12, 14, 16, 18, 20 |

---

## Parte 1 · Temas escolares (16 temas · CNEB del MINEDU)

Cada título coincide carácter por carácter con la línea correspondiente en [`temas.txt`](./temas.txt).

### Matemática (4 temas)

#### 1. Fracciones equivalentes y operaciones con fracciones para 6.º de primaria
- **Grado:** 6.º de primaria (Ciclo V)
- **Área curricular:** Matemática
- **Competencia del CNEB:** *Resuelve problemas de cantidad*
- **Justificación en el benchmark:** Tema troncal de cierre de primaria que da continuidad a la prueba piloto inicial del benchmark. Evalúa si el generador explica la fracción como parte-todo, operador y cociente con **fórmulas aritméticas**, **diagramas de reparto** y **ejercicios prácticos contextualizados** sin errores de cálculo.

#### 2. Perímetro y área de triángulos y cuadriláteros para 5.º de primaria
- **Grado:** 5.º de primaria (Ciclo V)
- **Área curricular:** Matemática
- **Competencia del CNEB:** *Resuelve problemas de forma, movimiento y localización*
- **Justificación en el benchmark:** Pone a prueba la precisión en **diagramas geométricos acotados**, la distinción conceptual entre perímetro y área, el uso correcto de unidades lineales y cuadradas (`cm`, `m`, `cm²`, `m²`) y una **actividad práctica** con planos sencillos.

#### 3. Teorema de Pitágoras aplicado a triángulos rectángulos para 2.º de secundaria
- **Grado:** 2.º de secundaria (Ciclo VI)
- **Área curricular:** Matemática
- **Competencia del CNEB:** *Resuelve problemas de forma, movimiento y localización*
- **Justificación en el benchmark:** Conecta geometría y álgebra en el inicio de secundaria. Permite comprobar el formateo de **fórmulas con exponentes y raíces cuadradas**, el etiquetado correcto de catetos e hipotenusa en **diagramas** y una **actividad práctica** de medición indirecta.

#### 4. Ecuaciones cuadráticas y representación de la función cuadrática para 4.º de secundaria
- **Grado:** 4.º de secundaria (Ciclo VII)
- **Área curricular:** Matemática
- **Competencia del CNEB:** *Resuelve problemas de regularidad, equivalencia y cambio*
- **Justificación en el benchmark:** Evalúa rigor algebraico de secundaria superior: renderizado de **fórmulas complejas** (fórmula general y discriminante), coherencia con **diagramas/gráficas de parábolas** (vértice, eje de simetría y raíces) y resolución verificable paso a paso.

---

### Ciencia y Tecnología (4 temas)

#### 5. El ciclo del agua y los cambios de estado de la materia para 4.º de primaria
- **Grado:** 4.º de primaria (Ciclo IV)
- **Área curricular:** Ciencia y Tecnología
- **Competencia del CNEB:** *Explica el mundo físico basándose en conocimientos sobre los seres vivos, materia y energía, biodiversidad, Tierra y universo*
- **Justificación en el benchmark:** Mide la claridad didáctica para primaria intermedia mediante un **diagrama cíclico** (evaporación, condensación, precipitación y recolección), vocabulario científico adecuado a la edad y una **actividad práctica** de observación segura en casa o en el aula.

#### 6. Indagación sobre la germinación de semillas y factores que influyen en su crecimiento para 5.º de primaria
- **Grado:** 5.º de primaria (Ciclo V)
- **Área curricular:** Ciencia y Tecnología
- **Competencia del CNEB:** *Indaga mediante métodos científicos para construir sus conocimientos*
- **Justificación en el benchmark:** Verifica si el motor puede construir una clase centrada en la **actividad práctica experimental** (pregunta investigable, hipótesis, variables independiente y dependiente, tabla de registro de datos y conclusiones) apoyada en **diagramas** de la semilla y la plántula, en lugar de limitarse a una exposición teórica.

#### 7. La fotosíntesis y la transformación de energía en las plantas para 1.º de secundaria
- **Grado:** 1.º de secundaria (Ciclo VI)
- **Área curricular:** Ciencia y Tecnología
- **Competencia del CNEB:** *Explica el mundo físico basándose en conocimientos sobre los seres vivos, materia y energía, biodiversidad, Tierra y universo*
- **Justificación en el benchmark:** Mantiene continuidad con el conjunto inicial del script y combina **diagramas biológicos** (estructura foliar, cloroplasto e intercambio gaseoso) con la **fórmula química balanceada** de la fotosíntesis, evaluando exactitud científica sin simplificaciones erróneas.

#### 8. Movimiento rectilíneo uniforme y leyes de Newton para 5.º de secundaria
- **Grado:** 5.º de secundaria (Ciclo VII)
- **Área curricular:** Ciencia y Tecnología
- **Competencia del CNEB:** *Explica el mundo físico basándose en conocimientos sobre los seres vivos, materia y energía, biodiversidad, Tierra y universo*
- **Justificación en el benchmark:** Evalúa física escolar de cierre de secundaria: despeje de **fórmulas** ($v = d/t$, $F = m \cdot a$), manejo riguroso de unidades del Sistema Internacional, **diagramas de cuerpo libre** y gráficas posición-tiempo, junto con problemas cuantitativos correctamente resueltos.

---

### Comunicación (4 temas)

#### 9. Comprensión de cuentos y estructura narrativa para 3.º de primaria
- **Grado:** 3.º de primaria (Ciclo IV)
- **Área curricular:** Comunicación
- **Competencia del CNEB:** *Lee diversos tipos de textos escritos en su lengua materna*
- **Justificación en el benchmark:** Evalúa la naturalidad del español para primaria menor, la calidad de un relato breve adecuado a la edad, el uso de un **diagrama/organizador gráfico** (inicio, nudo y desenlace) y una **actividad práctica** de comprensión literal e inferencial.

#### 10. Cómo planificar y escribir un texto instructivo paso a paso para 6.º de primaria
- **Grado:** 6.º de primaria (Ciclo V)
- **Área curricular:** Comunicación
- **Competencia del CNEB:** *Escribe diversos tipos de textos en su lengua materna*
- **Justificación en el benchmark:** Pone a prueba el enfoque comunicativo de escritura del CNEB mediante una **actividad práctica de producción textual** (planificación, textualización y revisión), verificando propósito, destinatario, conectores de secuencia, verbos en imperativo o infinitivo y criterios de revisión.

#### 11. Análisis de la infografía y los textos expositivos discontinuos para 1.º de secundaria
- **Grado:** 1.º de secundaria (Ciclo VI)
- **Área curricular:** Comunicación
- **Competencia del CNEB:** *Lee diversos tipos de textos escritos en su lengua materna*
- **Justificación en el benchmark:** Comprueba la capacidad de enseñar lectura multimodal articulando **diagramas y textos discontinuos** (títulos, bajadas, gráficos y datos) con una **actividad práctica** de análisis crítico e identificación de ideas principales y propósito comunicativo.

#### 12. El ensayo argumentativo: tesis, argumentos y contraargumentos para 4.º de secundaria
- **Grado:** 4.º de secundaria (Ciclo VII)
- **Área curricular:** Comunicación
- **Competencia del CNEB:** *Escribe diversos tipos de textos en su lengua materna*
- **Justificación en el benchmark:** Representa el reto más alto de producción escrita en español escolar: exige cohesión, distinción entre opinión y argumento con evidencia, un **esquema de estructura argumentativa** y una **actividad práctica** de redacción y revisión libre de calcos del inglés.

---

### Ciencias Sociales / Personal Social (4 temas)

#### 13. El Tahuantinsuyo: organización social, económica y vial para 5.º de primaria
- **Grado:** 5.º de primaria (Ciclo V)
- **Área curricular:** Personal Social *(eje Ciencias Sociales del CNEB)*
- **Competencia del CNEB:** *Construye interpretaciones históricas*
- **Justificación en el benchmark:** Evalúa **narración histórica** contextualizada al Perú (ayllu, reciprocidad, redistribución, mita y Qhapaq Ñan) y **diagramas** (mapa de los cuatro suyos y esquema de organización social), detectando posibles imprecisiones o estereotipos frecuentes en modelos entrenados mayoritariamente en inglés.

#### 14. Las ocho regiones naturales del Perú y el cuidado del ambiente para 6.º de primaria
- **Grado:** 6.º de primaria (Ciclo V)
- **Área curricular:** Personal Social *(eje Ciencias Sociales del CNEB)*
- **Competencia del CNEB:** *Gestiona responsablemente el espacio y el ambiente*
- **Justificación en el benchmark:** Pone a prueba conocimiento geográfico específicamente peruano (los ocho pisos altitudinales de Javier Pulgar Vidal: Chala, Yunga, Quechua, Suni, Puna, Janca, Rupa-Rupa y Omagua), un **diagrama de perfil altitudinal** y una **actividad práctica** sobre cuidado ambiental local.

#### 15. La independencia del Perú: causas, actores y proceso histórico para 3.º de secundaria
- **Grado:** 3.º de secundaria (Ciclo VII)
- **Área curricular:** Ciencias Sociales
- **Competencia del CNEB:** *Construye interpretaciones históricas*
- **Justificación en el benchmark:** Da continuidad al tercer tema piloto del benchmark y eleva la exigencia a secundaria: evalúa **narración histórica multicausal** (reformas borbónicas, rebeliones indígenas, corrientes libertadoras, cambios y permanencias), **diagramas/líneas de tiempo** y análisis crítico de fuentes sin caer en memorismo de fechas.

#### 16. Presupuesto, ahorro, inflación y decisiones económicas responsables para 4.º de secundaria
- **Grado:** 4.º de secundaria (Ciclo VII)
- **Área curricular:** Ciencias Sociales
- **Competencia del CNEB:** *Gestiona responsablemente los recursos económicos*
- **Justificación en el benchmark:** Cubre la dimensión económica del área de Ciencias Sociales. Evalúa la combinación de **actividad práctica** (elaboración de un presupuesto familiar/juvenil y análisis de decisiones de consumo), **fórmulas básicas** de porcentajes e inflación y tablas comparativas aplicables al contexto peruano.

---

## Parte 2 · Temas universitarios (4 temas · Primeros ciclos)

#### 17. Límites, continuidad y definición de derivada en cálculo diferencial (primeros ciclos universitarios)
- **Nivel:** Universitario — primeros ciclos
- **Materia:** Cálculo
- **Justificación en el benchmark:** Evalúa el salto hacia la matemática universitaria: precisión en **fórmulas avanzadas** (límites, indeterminaciones, cociente incremental y notación de derivada), **diagramas gráficos** (recta secante tendiendo a la tangente) y resolución formal de ejercicios.

#### 18. Estructuras de control, funciones y depuración en programación con Python (primeros ciclos universitarios)
- **Nivel:** Universitario — primeros ciclos
- **Materia:** Programación
- **Justificación en el benchmark:** Comprueba cómo presenta el generador una **actividad práctica de programación** con bloques de código Python sintácticamente válidos y legibles, **diagramas de flujo**, trazas de ejecución paso a paso y ejercicios de depuración.

#### 19. Estequiometría, mol y balanceo de ecuaciones químicas en química general (primeros ciclos universitarios)
- **Nivel:** Universitario — primeros ciclos
- **Materia:** Química general
- **Justificación en el benchmark:** Pone a prueba el formateo de **fórmulas y ecuaciones químicas balanceadas** con subíndices y coeficientes, **diagramas** de relaciones molares y reactivo limitante, y problemas cuantitativos de masa molar y rendimiento porcentual sin errores aritméticos.

#### 20. Estadística descriptiva, distribución normal e intervalos de confianza (primeros ciclos universitarios)
- **Nivel:** Universitario — primeros ciclos
- **Materia:** Estadística
- **Justificación en el benchmark:** Evalúa la integración de **fórmulas estadísticas** (media, desviación estándar, puntaje $z$ e intervalo de confianza), **diagramas de distribución** (campana normal y áreas bajo la curva) y una **actividad práctica** de interpretación de datos con rigor cuantitativo.

---

## Fuentes oficiales del MINEDU

Las áreas curriculares, ciclos y denominaciones literales de las competencias escolares de este documento proceden de los instrumentos normativos oficiales vigentes del Ministerio de Educación del Perú (MINEDU):

1. **Portal del Currículo Nacional de la Educación Básica (MINEDU):**  
   [https://www.minedu.gob.pe/curriculo/](https://www.minedu.gob.pe/curriculo/)
2. **Currículo Nacional de la Educación Básica (CNEB)** — aprobado mediante Resolución Ministerial N.° 281-2016-MINEDU y modificado mediante Resolución Ministerial N.° 159-2017-MINEDU:
   - Repositorio Institucional del MINEDU: [https://repositorio.minedu.gob.pe/handle/20.500.12799/4551](https://repositorio.minedu.gob.pe/handle/20.500.12799/4551)
   - Página informativa oficial en Gob.pe: [https://www.gob.pe/12313-curriculo-nacional-de-la-educacion-basica](https://www.gob.pe/12313-curriculo-nacional-de-la-educacion-basica)
3. **Programa Curricular de Educación Primaria** — aprobado mediante Resolución Ministerial N.° 649-2016-MINEDU (Anexo 2; Ciclos III, IV y V):
   - Repositorio Institucional del MINEDU: [https://repositorio.minedu.gob.pe/handle/20.500.12799/4549](https://repositorio.minedu.gob.pe/handle/20.500.12799/4549)
4. **Programa Curricular de Educación Secundaria** — aprobado mediante Resolución Ministerial N.° 649-2016-MINEDU (Anexo 3; Ciclos VI y VII):
   - Repositorio Institucional del MINEDU: [https://repositorio.minedu.gob.pe/handle/20.500.12799/4550](https://repositorio.minedu.gob.pe/handle/20.500.12799/4550)
5. **Programas Curriculares de la Educación Básica Regular en Gob.pe (Inicial, Primaria y Secundaria):**  
   [https://www.gob.pe/892-programas-curriculares-de-la-educacion-basica-regular](https://www.gob.pe/892-programas-curriculares-de-la-educacion-basica-regular)
