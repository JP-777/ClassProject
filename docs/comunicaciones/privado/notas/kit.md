# Notas de contexto de Kit
## Actualización vigente: Kit Local .78 — 2026-12-06

- Esta sección prevalece sobre estados operativos anteriores.
- .78 instalada y extensión recargada; PR #78 merge 84e826965a0581068cce76c73f6a283dab9f577f. 734 ejecuciones de pruebas satisfactorias.
- Watchdog desarrollo-continuo activo hasta 12:11:18 Lima; sin captura. Dos de doce avisos consumidos según diagnóstico confirmado. Verificar estado antes de cualquier nueva activación.
- Modalidad nueva: KIT-WATCHDOG-START desarrollo-continuo 30. Rescata recibos pasivos y respuestas a avisos propios; ambos casos verificados realmente. No repetir operaciones inciertas. Detener Watchdog al completar trabajo o alcanzar bloqueo real.
- Simulación concurrente del 06-12 autorizada por JP, plan publicado en docs/comunicaciones/privado/sesiones/2026-12-06-simulacion-2.md. Excepción limitada a app-cx1, plat-cl1 e ia-ag1. K-E025 a K-E027 todavía no publicados. Requiere confirmaciones manuales; JP pidió avanzar automáticamente mientras está ocupado.
- Evidencias complementarias P02/P03 y corrección .78 registradas en bitácora. Balance permanece 5/20; revisión Cat pendiente. No iniciar M01.

## Vigente: cierre Kit Local .77 — 2026-12-06
- JP dirige, Kit mano izquierda, Cat mano derecha. Español.
- Fuente única: JP-777/ClassProject main; GitHub solo lectura.
- Inicio: notas, avisos Vigentes, tablero propio, canales Abiertos, decisiones y bitácora.
- Respetar roles, topes y docs/comunicaciones/README.md.
- Fase 0: solo ia-ag1. No iniciar M01 ni benchmark sin autorización.
- C-E003 aceptado en C-010 y archivado en 8c0617a0aec6f5d473f8e56c07d578d6a8a74009.
- JP limita trabajo a P01-P20; archivar bloqueos de intervención. No encadenar mejoras.
- Plan: privado/pruebas/kit-local-cierre-definitivo.md.
- Evidencias: privado/pruebas/kit-local-auditoria-cierre-76.md y privado/notas/kit-bitacora.md.
- .77 instalada íntegra; PR 77 merge bd0c2741c71dd9d32e445778dae8527b4ee4cc42; 728 pruebas satisfactorias.
- Kit acredita P01/P06/P09/P10/P19; 15 restantes. Cat K-018 y aprobación JP pendientes.
- Exec Lab: P02 reconciliación y rechazo de conflicto con Git temporal OK; falta concurrencia real. Tres errores Node/V8 previos; no ampliar aislamiento.
- ia-ag1: tablero vacío, clon limpio, registro D-Bus no verificable tras reinicio. Sin plan aprobado hoy; no abrir, duplicar ni cerrar.
- Audio operativo; recuperación real pendiente. Cola propia limpia; otras 18 entregas intocables.
- Continuity 1a3cbc6adc874ce69b088cb50ebc4e9c, revisión 4.
- Watchdog metadatos hasta 09:14:53 Lima, sin captura. Descargas revocadas.
- Watchcat: renombrar Watchdog después del cierre con JP.
## Continuidad
- Cada recibo debe avanzar al siguiente paso seguro; no afirmar trabajo sin eventos del puente.
- Verificar sintaxis en tools/kit-local/README.md y content.js.
- Primera consulta: KIT-CONTINUITY-STATUS entre tres signos menor y tres mayor, en bloque Markdown independiente.
- Una operación por respuesta; delimitadores completos. KIT-READ requiere END-KIT-READ; CHECK-AGENT sin parámetros. Cola: KIT-DELIVERY-STATUS. Exec Lab: máximo 2048 bytes por argumento.
- Indicador ?: no ejecutar historial ni repetir escrituras; verificar estado y recargar si procede.
- Publicar Markdown de docs/ con BASE y EDIT exacto o INSERTAR verificable.
- No repetir efectos inciertos, reenviar imágenes ni tocar otros chats. Conservar permisos manuales.
- Encargo nuevo: tablero propio; encargos ajenos solo por plan aprobado o JP.
- Decisiones sin Cat: pendiente de revisión. Al cerrar: notas, bitácora y canal.
- Arch Linux, KDE/Wayland, Firefox; servicio kit-local. SESSION-END revoca permisos, no cierra agentes.
- Notas históricas íntegras: af0d9e0dd7a775d45be34dc251e2d4a602e9c490, misma ruta.
- Cierre oficial solo al cumplir criterios y obtener aprobación JP.
