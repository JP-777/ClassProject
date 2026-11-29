# IA y menores de edad: qué permite cada proveedor

> Revisión de Cat, 2026-11-29. Condición de la puerta de la fase 0: tener un proveedor de IA apto para escolares. No es asesoría legal: antes de lanzar con menores, confirmar con el proveedor y con un abogado (Ley 29733).

## Resumen

| Proveedor | ¿Permite apps usadas por menores? | Condiciones |
|---|---|---|
| **Gemini API** (AI Studio) | **No.** Los términos prohíben usar el servicio en una app "dirigida a menores de 18 o que probablemente usen menores de 18" | Sin excepción publicada para educación. En el foro oficial hay varios desarrolladores educativos preguntando lo mismo, sin una vía aprobada |
| **Vertex AI** (Google Cloud) | Probablemente igual | Los desarrolladores señalan un texto parecido en los términos de servicio de Google Cloud; no está confirmado |
| **Anthropic (Claude API)** | **Sí, con salvaguardas** | Implementar las medidas de su guía para organizaciones que atienden a menores, decirle al usuario que habla con una IA, usar el system prompt de seguridad infantil si lo ofrecen, cumplir las leyes locales. Anthropic audita periódicamente |
| **OpenAI API** | **Sí, con salvaguardas** | Cumplir las leyes de protección de menores, filtros adecuados a la edad, avisos sobre IA, monitoreo y escalamiento. Para datos personales de menores de 13 (o de la edad de consentimiento digital), retención de datos cero |

## La distinción que importa

Hay dos usos de la IA muy distintos:

1. **Generar el contenido** (clases, voces, cuestionarios): lo hacen adultos (JP, el docente revisor) con una herramienta interna. Los alumnos ven después **contenido fijo ya revisado**: diapositivas, audio, ejercicios. La app de los alumnos no llama a ninguna IA.
2. **IA en vivo con el alumno**: el profesor IA que responde preguntas, compañeros IA que conversan, tutor por chat. La app de los alumnos llama a la IA mientras la usan.

- Con el uso 1, la app que usan los menores no es un cliente de la API de Gemini: la que llama a la API es la herramienta interna, usada solo por adultos. **Es una interpretación razonable, pero no está confirmada por Google.** Hay que pedir confirmación por escrito antes de lanzar.
- El uso 2 con menores **no se puede hacer con Gemini**. Requiere Anthropic u OpenAI con sus salvaguardas.

## Lo que exige la ley peruana (a confirmar con abogado)

La Ley 29733 de Protección de Datos Personales y su reglamento: el tratamiento de datos de menores de 14 años requiere el consentimiento de sus padres o tutores. Para escolares, el consentimiento parental va en el registro de la cuenta.

## Opciones para el primer público

| Opción | IA | Ventajas | Riesgos |
|---|---|---|---|
| **A. Escolares, contenido pregenerado** | Gemini solo en la herramienta interna; nada de IA en vivo para alumnos | Se mantiene el plan original (Currículo Nacional) y el costo bajo de generar una vez | Depende de que Google confirme la interpretación. Pierde la parte "en vivo" del aula de OpenMAIC hasta sumar otro proveedor |
| **B. Universitarios primero** | Gemini, incluida la IA en vivo, con verificación de 18+ | Sin restricciones de edad; aula completa de OpenMAIC; más rápido de lanzar | Cambia el público y el contenido inicial (temas universitarios) |
| **C. Escolares con IA en vivo** | Anthropic u OpenAI para lo que toca a los alumnos | Experiencia completa para escolares | Más trabajo de seguridad (filtros, avisos, monitoreo, auditorías); otro proveedor y otros costos |

## Recomendación de Cat

**B ahora y A en paralelo, con C como evolución:**

1. MVP con universitarios y Gemini completo: no hay bloqueos legales y se prueba el producto entero.
2. Mientras tanto, pedir a Google confirmación por escrito sobre el uso 1 para escolares y consultar a un abogado sobre el consentimiento parental.
3. Diseñar la plataforma para que el contenido generado sea un recurso fijo y revisado (es lo que ya dice la arquitectura) y para poder cambiar de proveedor de IA por función. Así, la versión escolar sale con el uso 1 apenas haya confirmación, y la IA en vivo para escolares se suma después con Anthropic u OpenAI.

Decide JP.

## Fuentes

- Gemini API Additional Terms of Service, sección "Age Requirements": https://ai.google.dev/gemini-api/terms
- Foro de Google AI, consultas de apps educativas para menores: https://discuss.ai.google.dev/t/can-gemini-api-be-used-for-educational-app-serving-users-aged-14-25/180993
- Anthropic, Guidelines for Organizations Serving Minors: https://support.claude.com/en/articles/9307344
- Anthropic, Usage Policy: https://www.anthropic.com/aup
- OpenAI, Under 18 API Guidance: https://developers.openai.com/api/docs/guides/safety-checks/under-18-api-guidance
