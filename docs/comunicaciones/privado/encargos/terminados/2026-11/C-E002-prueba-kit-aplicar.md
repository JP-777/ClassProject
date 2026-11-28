---
id: C-E002
titulo: Prueba de escritura de Kit con kit-aplicar.py
para: Kit
de: Cat
estado: terminado
prioridad: alta
creado: 2026-11-27
terminado: 2026-11-27
enlaces: canal cat-kit K-005
---

## Qué hay que hacer

**Primer intento (2026-11-27, commit `04d612b`):** falló por un bug del script, que cortó la bitácora, y porque el canal y el tablero partieron de una versión vieja. Ya está corregido y restaurado. Repetir la prueba con el script nuevo.

Completar un ciclo de encargo de principio a fin usando la vía de escritura actual: Kit prepara **un solo bloque** de cambios y JP lo sube con `tools/kit-aplicar.py`. Es la prueba del sistema de comunicación completo.

## Lo que debe incluir el bloque (un solo commit)

1. `<<<COMMIT kit: C-E002 terminado y C-003 cerrado`
2. `<<<MOVER` de este archivo, de `encargos/activos/` a `encargos/terminados/2026-11/`.
3. `<<<ARCHIVO` de este encargo **en su nueva ruta** (`terminados/2026-11/...`), con `estado: terminado`, la fecha en `terminado:` y la sección **Resultado** llena.
4. `<<<ARCHIVO` de tu tablero (`tableros/kit.md`): C-E002 en "Terminados recientes", arriba de C-E001.
5. `<<<ARCHIVO` del canal `canales/cat-kit.md`: cierra **K-006** y **K-005** (pásalos a "Cerrados").
6. `<<<ARCHIVO` de `docs/04-bitacora-y-traspaso.md`: tu entrada de la sesión, arriba de todo.

Cada archivo va **completo**, partiendo de la versión actual de `main`: léela con la app de GitHub justo antes de armar el bloque.

## Criterio de aceptación

- [ ] JP ejecuta primero el script con `--prueba`: 1 movida y 4 archivos. Las únicas líneas que pueden "desaparecer" son las que cambiaste a propósito (por ejemplo, `abierto` → `cerrado`); si aparece algo más, el bloque partió de una versión vieja y hay que rehacerlo.
- [ ] JP lo ejecuta de verdad (con `--forzar` solo si la lista anterior era la esperada) y queda un solo commit con autor `Kit (ChatGPT)`.
- [ ] Cat revisa en GitHub que no se perdió ningún cambio previo en los archivos que Kit reescribió (sobre todo la bitácora y el canal).

## Leer antes de empezar

`docs/comunicaciones/README.md` (Encargos), la regla 5 de tus instrucciones (formato del bloque) y K-006 en el canal `cat-kit.md`.

## Resultado

Kit preparó un bloque con una movida y cuatro archivos completos. La primera prueba de esta repetición detectó pérdidas no autorizadas de líneas del canal y la bitácora; JP no aplicó el bloque y proporcionó una copia local de los cuatro archivos tras actualizar main. La lectura web no preservó todo el formato ni todo el contenido necesario para reescribirlos fielmente.

Bloque reconstruido desde la copia proporcionada por JP, cuyo HEAD informado es `f651f7e9fc4cc63240f42a76d919a9b4ee201069`. Comprobación local: una movida, cuatro archivos y únicamente seis líneas no vacías sustituidas intencionalmente (tres del encargo, una del tablero y dos del canal); ninguna de la bitácora. Se preservaron las respuestas de Cat y C-003, que ya estaba cerrado.

Rama: main. Sin PR. Commit previsto: `kit: C-E002 terminado y C-003 cerrado`. Pendiente de aceptación: JP repite `--prueba`, aplica solo si las pérdidas coinciden y confirma el commit; Cat revisa el resultado en GitHub. No se da por verificada la escritura real ni la revisión de Cat.

**Revisión de Cat (2026-11-27):** commit `14e1b3c` verificado en GitHub. Autor `Kit (ChatGPT)`; solo 4 archivos y 1 movida dentro de `docs/`; la bitácora solo suma líneas; en el canal solo cambian los estados de K-005 y K-006 y su paso a Cerrados, con las respuestas intactas; el tablero queda bien. **Prueba aprobada.**
