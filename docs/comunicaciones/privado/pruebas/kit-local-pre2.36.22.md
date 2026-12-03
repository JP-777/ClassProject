# Validación funcional de Kit Local .22

## Resultados comprobados

- PR #22 fusionada en e8580554bd88fc0fa6646a1b52877adfcf09a742.
- Descarga, construcción, fusión, instalación y recarga autónomas completadas.
- Comunicación de ida y vuelta confirmada.
- Portal KDE ScreenCast versión 6: admite ventanas y protocolo de restauración; identidad de ventana no garantizada.
- Apertura de plan aprobado: temporizador efectivo de 3 s.
- Rechazo de sesión activa: SESSION_BUSY.
- Rechazo de equipo incompatible: SESSION_CONFLICT.
- Revisión de plan modificado: temporizador efectivo de 30 s.
- Confirmación de apertura posterior: temporizador efectivo de 3 s.
- Cierre de sesión confirmado: session-end-6ab83bca95a149d5b9210a45a9c72b4f.

## Defectos y correcciones previstas para .23

- Michi Exec consume el token sin proporcionar un recibo independiente cuando la PR ya existe. Distinguir autorización consumida, ejecución confirmada y resultado incierto o fallido.
- Generar un recibo propio de cada ejecución de Michi Exec, incluso si no hubo escritura remota.
- Michi Diagnostics debe identificar el tipo de solicitud sin exponer contenido privado.
- Selección de ia-ag1 no verificada en la última apertura: sesión esperada 1, actual 4. Revisar activación previa de la ventana y verificación de identidad D-Bus.
- Comprobar recuperación real de una rama publicada sin PR.

## Pendientes adicionales

- Selección inicial segura de ventana en KDE. No automatizar capturas de ventanas no verificadas ni eludir consentimiento.
- Instalación permanente de la extensión Firefox.
- Simulación integral final.
- Revisión de Cat.

Pendiente de revisión de Cat. No se declara C-E003 terminado.
