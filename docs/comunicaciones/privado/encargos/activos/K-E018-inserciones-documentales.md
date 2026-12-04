---
id: K-E018
titulo: Kit Local · Inserciones documentales verificables
para: ia-ag1
de: Kit
estado: pendiente
prioridad: alta
contexto: nuevo
creado: 2026-12-03
terminado:
plan: docs/comunicaciones/privado/sesiones/2026-12-03.md#Kit Local · Inserciones documentales verificables
---

## Qué hay que hacer

Implementar para la siguiente versión una capacidad acotada de inserción documental sobre una base Git exacta, exclusivamente en tools/kit-local/. La herramienta debe reconstruir internamente los archivos completos, verificar su integridad y entregar el resultado al flujo existente de Michi Validator y publicación. Incorporar pruebas de regresión, documentar el protocolo y presentar una PR sin fusionarla.

## Criterio de aceptación

- [ ] Validar SHA base y hash del documento original.
- [ ] Admitir únicamente rutas Markdown autorizadas.
- [ ] Exigir anclas de inserción inequívocas.
- [ ] Rechazar duplicados, bases antiguas y discrepancias.
- [ ] Preservar todas las líneas originales.
- [ ] Reconstruir archivos completos antes de pasar al validador existente.
- [ ] Mantener revisión del diff, temporizadores y autorizaciones.
- [ ] Probar documentos extensos, anclas ambiguas y rutas prohibidas.
- [ ] No ampliar permisos de Firefox ni habilitar ejecución arbitraria.
- [ ] Ejecutar pruebas de regresión de Kit Local.
- [ ] Documentar sintaxis, límites y recuperación.
- [ ] Presentar PR sin fusionarla.

No modificar documentos de Dirección ni otros componentes fuera del alcance aprobado, salvo las actualizaciones administrativas de este encargo y del tablero propio.

## Leer antes de empezar

- tools/kit-local/README.md
- tools/kit-local/kit-local.py
- tools/kit-local/kit-firefox-host.py
- tools/kit-local/content.js
- tools/kit-local/background.js
- tools/kit-local/test_update.py
- docs/comunicaciones/privado/sesiones/2026-12-03.md
- docs/comunicaciones/privado/sesiones/2026-12-03-kit-local.md

## Resultado

(Lo llena ia-ag1.)
