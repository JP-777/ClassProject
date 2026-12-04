---
id: K-E021
titulo: Kit Local · Corrección residual de seguridad .30
para: ia-ag1
de: Kit
estado: pendiente
prioridad: alta
contexto: continuar
creado: 2026-12-04
terminado:
enlaces: https://github.com/JP-777/ClassProject/pull/30
plan: docs/comunicaciones/privado/sesiones/2026-12-04.md#Kit Local · Corrección residual de seguridad .30
---

## Qué hay que hacer

Corregir exclusivamente los defectos residuales identificados por Kit tras revisar K-E020 y el head bc29d2322070f83d22a31f2d429d8209476dca5f de PR #30: separar la base informada por GitHub de la base actual verificada de main y del ancestro común, y evitar aceptar restauraciones de ventanas basadas únicamente en identificadores de stream cuya estabilidad entre sesiones no esté garantizada. Mantener las protecciones, añadir regresiones representativas del caso real, repetir las pruebas completas y aisladas del actualizador .28 y actualizar la misma PR #30 sin fusionarla ni incrementar la versión.

## Criterio de aceptación

### PR de agentes

- [ ] Corregir la llamada a michi_pr_validate desde michi30_verify_agent_pr, que todavía exige igualdad entre p.base.sha y main actual.
- [ ] Reproducir la respuesta real consultada por Kit: base.sha 61a600ee0686b45ab0cc43ef9ab09d068a02bf72, head bc29d2322070f83d22a31f2d429d8209476dca5f y main bd45e7845bdba390ee4ad2b4249c3c8587233f02.
- [ ] Separar base informada, ancestro común y main actual verificado.
- [ ] Comprobar las relaciones de ascendencia y rechazar bases ajenas al historial permitido.
- [ ] Mantener las validaciones estrictas del flujo Michi Build existente.
- [ ] Conservar comprobaciones de alcance, archivos, hashes, conflictos, checks y cambios administrativos.
- [ ] Vincular la revisión a main actual y al contenido exacto revisado.
- [ ] Verificar nuevamente las referencias antes de escribir.
- [ ] Verificar padres y árbol resultante de la fusión.
- [ ] Documentar los límites de atomicidad de GitHub. Una comprobación posterior no garantiza ausencia de carreras concurrentes.
- [ ] No repetir escrituras inciertas.

### Michi Eyes

- [ ] No aceptar id de stream o mapping_id como prueba suficiente de identidad persistente entre sesiones distintas.
- [ ] Mantener la reutilización autorizada de la misma sesión y nodo PipeWire.
- [ ] Conservar tokens solamente dentro de su autorización vigente.
- [ ] Ante restauración no verificable, exigir selector manual y nueva revisión visual antes de entregar imágenes.
- [ ] Probar colisión de identificadores entre sesiones distintas.
- [ ] Probar caducidad y revocación durante la recuperación.
- [ ] Comprobar que los diálogos de retorno al selector no se bloquean entre sí.
- [ ] No ampliar permisos ni automatizar clics en el selector de KDE.

### Validación

- [ ] Mantener todas las mejoras de K-E019 y K-E020 que no formen parte de las correcciones indicadas.
- [ ] Ejecutar nuevamente todas las pruebas de actualización y estabilidad en el repositorio.
- [ ] Ejecutarlas en el paquete aislado exacto del actualizador .28, sin red, HOME ni repositorio anfitrión.
- [ ] Verificar FIREFOX_FILES, sintaxis JavaScript y compatibilidad directa .28 a .30.
- [ ] Actualizar README con garantías, límites y validaciones reales pendientes.
- [ ] Actualizar exclusivamente la rama ia-ag1/k-e019-cierre-autonomia-30 y la PR #30.
- [ ] Mantener versión 0.3.0-pre2.36.30 y extensión 0.3.36.30.
- [ ] Entregar head completo, SHA256 del instalador y resultados diferenciados de pruebas.
- [ ] No fusionar ni instalar.
- [ ] Limitar cambios de código a tools/kit-local/.

## Leer antes de empezar

- docs/comunicaciones/privado/sesiones/2026-12-04.md
- docs/comunicaciones/privado/encargos/terminados/2026-12/K-E020-correcciones-finales-30.md
- PR #30, head bc29d2322070f83d22a31f2d429d8209476dca5f.
- tools/kit-local/kit-local.py
- tools/kit-local/test_update.py
- tools/kit-local/test_stability.py
- tools/kit-local/README.md

Continuar desde el contexto de K-E020. No releer archivos ajenos al alcance ni introducir funcionalidades adicionales.

## Resultado

(Lo llena ia-ag1.)
