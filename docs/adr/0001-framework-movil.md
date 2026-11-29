# 0001 · Framework de la app móvil

- Estado: **propuesta** (se decide con la prueba técnica de la fase 1)
- Fecha: 2026-11-29
- Propone: Cat · Acepta: JP

## Contexto

La app es sobre todo un **aula animada**: personajes que hablan con la boca sincronizada con la voz, pizarra, transiciones; además, cuentas, catálogo, progreso y descargas sin conexión. Tiene que ir a 30 fps o más en un Android de gama baja (2 a 3 GB de RAM). Los personajes se hacen en **Rive** (decisión del documento maestro). El backend y el contrato de la API (`packages/shared`) son TypeScript. Los agentes que escriben el código son Claude Code, Codex y Antigravity.

## Opciones

| | React Native + Rive | Flutter + Rive | Unity + Rive |
|---|---|---|---|
| Runtime de Rive | `@rive-app/react-native` (nuevo, con Nitro), sobre los runtimes nativos y el Rive Renderer | `rive` sobre `rive_native` (C++ por FFI), con el Rive Renderer | Runtime de Unity |
| Lenguaje | TypeScript, el mismo que la API: tipos compartidos en `packages/shared` | Dart: tipos generados desde OpenAPI | C#: tipos generados desde OpenAPI |
| Animación pesada | Bien con el Rive Renderer; el resto de la interfaz pasa por el puente JS | Ventaja: Flutter controla todo el dibujo | Ventaja para escenas 2D/3D complejas |
| Interfaz común (formularios, listas, accesibilidad) | Componentes nativos, buena accesibilidad | Buena, con sus propios componentes | Débil: hay que construir casi todo |
| Tamaño de la app | Medio | Medio | Grande |
| Experiencia de JP | — | — | Sí (juegos en Unity) |
| Agentes de IA | Muy buenos en TypeScript/React | Buenos en Dart | Aceptables en C#; más difícil de probar sin el editor |

## Lip sync

Gemini TTS entrega solo audio, sin tiempos de fonemas. Como las clases se **generan una vez**, la sincronización de la boca se puede calcular **en el servidor, al generar la clase**: alinear el texto de la narración con su audio (por ejemplo, un alineador forzado o tiempos de palabra de un modelo de transcripción), convertirlo a visemas y guardar un JSON por línea. La app solo reproduce el audio y le pasa el visema actual al personaje (con data binding de Rive). Así funciona igual con cualquiera de los tres frameworks y no gasta CPU del celular. Plan de respaldo: boca según el volumen del audio (RMS), como en el prototipo de video.

## Prueba técnica (fase 1, una semana)

En **React Native y en Flutter**: una pantalla de aula con 2 personajes Rive (reposo, hablar con visemas desde un JSON, reaccionar), pizarra con texto que aparece y audio de una clase real. Medir en un Android de gama baja: fps (promedio y peor 1 %), arranque, memoria, tamaño del APK, y cuánto tardaron los agentes en construirla.

**Unity** queda fuera de la prueba salvo que JP quiera incluirlo: rinde bien en animación, pero la parte "app" (cuentas, listas, accesibilidad, descargas) cuesta mucho más y es más difícil de automatizar con agentes.

## Propuesta

Ir a la prueba con una preferencia por **React Native**, por el TypeScript compartido con la API y por cómo trabajan los agentes. **Elegir Flutter si React Native no llega a 30 fps** en el celular de gama baja con los dos personajes. La decisión final la toma JP con los números de la prueba.

## Consecuencias

- Si es React Native: monorepo TypeScript completo (`apps/mobile`, `apps/api`, `packages/shared`).
- Si es Flutter: generar el cliente Dart desde el OpenAPI de `packages/shared` en el CI.
- En ambos casos: los visemas se calculan en el motor al generar la clase (trabajo del rol IA y contenido).

## Fuentes

- Rive, runtime de React Native: https://rive.app/docs/runtimes/react-native
- Rive, runtime nativo de Flutter: https://rive.app/docs/runtimes/flutter/rive-native
- Rive, data binding: https://rive.app/docs/editor/data-binding/migration-guide
- Duolingo, visemas de sus personajes: https://blog.duolingo.com/world-character-visemes
