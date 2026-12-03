# Validación funcional de Kit Local .21

## Resultados comprobados

- P1: comunicación de ida y vuelta correcta.
- P2: rechazo de instrucción inválida.
- P3: detección de delimitador final ausente.
- P4: rechazo de SHA base inválido.
- P5: detección de alteración documental no declarada; main intacto.
- P6: consulta de solo lectura de Michi Exec.
- P7: rechazo de recuperación de PR no registrada.

- P8: publicación legítima confirmada mediante temporizador de 15 segundos.
- P9: sustitución declarada confirmada mediante temporizador de 30 segundos.
- P10: pausa y reanudación confirmadas; publicación db9d2576dc389008b2a316e9998a978dedf56253.
- JP confirmó sonido y cierre automático de CAT QUEST en tres segundos.
- P11: publicación literal de K-E016 con temporizador efectivo de 3 s; commit 71884d9f17c36ee33b444afa3a391619809f1125.
- S17 terminado y verificado en 28aba32395c0eda58769feb5f0c0f11abff2d7a4; tablero libre. Cierre de sesión: session-end-08f15e437c28466ca53c3ba10323f6bf.

## Pendientes

- P12: recuperación efectiva de una PR registrada por Michi Exec; requiere candidata .22.
- Revisión final de Cat.

## Mejoras solicitadas por JP para .22

- Revisión de plan nuevo con 30 s y confirmación de apertura con 3 s, cancelables y con pausa/reanudación. Conservar controles de fase, equipo y base.
- Diagnóstico automático de conflicto de sesión, incluso fuera de Michi Doctor.
- Evaluar restauración de la selección de ventana mediante el portal KDE, sin eludir consentimiento ni capturar ventanas ajenas. Si no se puede verificar la identidad, exigir selección manual.
- Prueba positiva de recuperación de PR mediante Michi Exec, sin fusionar ni instalar durante la prueba.

Pendiente de revisión de Cat. No se declara C-E003 terminado.
