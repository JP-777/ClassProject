#!/usr/bin/env python3
"""Aplica en el repo los cambios que entrega Kit, sin usar ningún agente de IA.

Kit entrega sus cambios en bloques con este formato:

    <<<COMMIT kit: C-003 cerrado
    <<<MOVER docs/comunicaciones/privado/encargos/activos/X.md docs/comunicaciones/privado/encargos/terminados/2026-11/X.md
    <<<ARCHIVO docs/comunicaciones/privado/canales/cat-kit.md
    ...contenido completo del archivo...
    >>>FIN

<<<MOVER (opcional, una línea) solo mueve encargos de activos/ a terminados/.
Se aplica antes que los <<<ARCHIVO, así un archivo movido se puede reescribir después.

Uso (en la raíz del repo):

    python3 tools/kit-aplicar.py            # pega el texto de Kit y presiona Ctrl+D
    wl-paste | python3 tools/kit-aplicar.py # o desde el portapapeles (Wayland)
    xclip -o -sel clip | python3 tools/kit-aplicar.py   # (X11)

Opciones: --prueba (muestra qué haría, sin escribir) · --sin-push · --forzar

Protección: si un archivo reescrito pierde líneas que hoy existen en main (por
ejemplo, porque Kit partió de una versión vieja o el texto llegó cortado), el
script muestra cuáles y se detiene. Con --forzar se aplica igual.

Por seguridad solo acepta archivos .md dentro de docs/ y no borra nada (mover no es borrar).
"""
import argparse
import re
import subprocess
import sys
from pathlib import Path

PERMITIDO = re.compile(r"^docs/[A-Za-z0-9_\-./]+\.md$")
AUTOR = "Kit (ChatGPT) <kit@classproject.invalid>"
ENCARGOS = "docs/comunicaciones/privado/encargos/"


def parsear(texto):
    mensaje = None
    archivos, movidas = [], []
    actual, lineas = None, []
    for linea in texto.splitlines():
        if actual is None:
            if linea.startswith("<<<COMMIT "):
                mensaje = linea[len("<<<COMMIT "):].strip()
            elif linea.startswith("<<<MOVER "):
                partes = linea[len("<<<MOVER "):].split()
                if len(partes) != 2:
                    sys.exit(f"Error: <<<MOVER necesita origen y destino: {linea}")
                movidas.append(tuple(partes))
            elif linea.startswith("<<<ARCHIVO "):
                actual, lineas = linea[len("<<<ARCHIVO "):].strip(), []
        elif linea.rstrip() == ">>>FIN":  # solo al inicio de la línea: un ">>>FIN" con sangría es contenido
            archivos.append((actual, "\n".join(lineas).rstrip("\n") + "\n"))
            actual = None
        else:
            lineas.append(linea)
    if actual is not None:
        sys.exit(f"Error: al archivo {actual} le falta la línea >>>FIN")
    return mensaje, archivos, movidas


def validar(ruta):
    if ".." in Path(ruta).parts or not PERMITIDO.match(ruta):
        sys.exit(f"Error: ruta no permitida: {ruta} (solo archivos .md dentro de docs/)")


def validar_movida(origen, destino):
    validar(origen)
    validar(destino)
    if not (origen.startswith(ENCARGOS + "activos/") and destino.startswith(ENCARGOS + "terminados/")):
        sys.exit(f"Error: solo se pueden mover encargos de activos/ a terminados/: {origen} -> {destino}")


def git(*args):
    subprocess.run(["git", *args], check=True)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--prueba", action="store_true", help="no escribe nada")
    ap.add_argument("--sin-push", action="store_true", help="hace commit pero no push")
    ap.add_argument("--forzar", action="store_true", help="aplica aunque se pierdan líneas de main")
    args = ap.parse_args()

    if sys.stdin.isatty():
        print("Pega el texto de Kit y presiona Ctrl+D:", file=sys.stderr)
    mensaje, archivos, movidas = parsear(sys.stdin.read())
    if not archivos and not movidas:
        sys.exit("Error: no encontré ningún bloque <<<ARCHIVO ... >>>FIN ni <<<MOVER")
    for ruta, _ in archivos:
        validar(ruta)
    for origen, destino in movidas:
        validar_movida(origen, destino)
    mensaje = mensaje or "kit: actualiza " + ", ".join(Path(r).name for r, _ in archivos)

    raiz = Path(subprocess.run(["git", "rev-parse", "--show-toplevel"], capture_output=True,
                               text=True, check=True).stdout.strip())
    for origen, destino in movidas:
        if not (raiz / origen).exists():
            sys.exit(f"Error: no existe {origen}")
        print(f"  mueve: {origen} -> {destino}")
    subprocess.run(["git", "-C", str(raiz), "fetch", "--quiet"], check=False)
    origen_de = {d: o for o, d in movidas}
    perdidas_total = 0
    for ruta, contenido in archivos:
        actual = origen_de.get(ruta, ruta)
        previo = subprocess.run(["git", "-C", str(raiz), "show", f"@{{u}}:{actual}"],
                                capture_output=True, text=True)
        if previo.returncode != 0:
            print(f"  crea: {ruta} ({len(contenido.splitlines())} líneas)")
            continue
        nuevas = set(contenido.splitlines())
        perdidas = [l for l in previo.stdout.splitlines() if l.strip() and l not in nuevas]
        print(f"  modifica: {ruta} ({len(previo.stdout.splitlines())} -> {len(contenido.splitlines())} líneas"
              + (f", {len(perdidas)} líneas de main desaparecen)" if perdidas else ")"))
        for l in perdidas[:8]:
            print(f"      - {l[:100]}")
        if len(perdidas) > 8:
            print(f"      ... y {len(perdidas) - 8} más")
        perdidas_total += len(perdidas)
    print(f"  commit: {mensaje}")
    if perdidas_total and not args.forzar:
        print("\nATENCIÓN: se perderían líneas que hoy están en main. Si es a propósito (por ejemplo,")
        print("mover un mensaje a Cerrados o editar una línea), revisa la lista y usa --forzar.")
        print("Si no, pide a Kit que rehaga el bloque leyendo la versión actual de main.")
        sys.exit(2)
    if args.prueba:
        print("Modo prueba: no se escribió nada.")
        return

    import os
    os.chdir(raiz)
    git("pull", "--rebase", "--quiet")
    for origen, destino in movidas:
        (raiz / destino).parent.mkdir(parents=True, exist_ok=True)
        git("mv", origen, destino)
    for ruta, contenido in archivos:
        destino = raiz / ruta
        destino.parent.mkdir(parents=True, exist_ok=True)
        destino.write_text(contenido, encoding="utf-8")
        git("add", ruta)
    git("commit", "--quiet", f"--author={AUTOR}", "-m", mensaje)
    if not args.sin_push:
        git("push", "--quiet")
    print("Listo.")


if __name__ == "__main__":
    main()
