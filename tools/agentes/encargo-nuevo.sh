#!/usr/bin/env bash
# Escribe "encargo nuevo" (y Enter) en la pestaña de Konsole de una instancia,
# como si JP lo hubiera tecleado. Solo envía ese texto fijo: nunca texto libre,
# porque los agentes ejecutan sin confirmaciones.
# Uso: encargo-nuevo.sh <nombre> [<nombre> ...]     ·  encargo-nuevo.sh --lista
# Requiere que la pestaña se haya abierto con agente.sh (registra su sesión).
set -u
SESIONES="${XDG_STATE_HOME:-$HOME/.local/state}/classproject/sesiones"
QDBUS="$(command -v qdbus6 || command -v qdbus || true)"
[ -n "$QDBUS" ] || { echo "Falta qdbus (en Arch: sudo pacman -S qt6-tools)."; exit 1; }

if [ "${1:-}" = "--lista" ]; then
  for f in "$SESIONES"/*.env; do
    [ -e "$f" ] || { echo "No hay pestañas registradas."; exit 0; }
    # shellcheck disable=SC1090
    . "$f"; n="$(basename "$f" .env)"
    if "$QDBUS" "$KONSOLE_SERVICIO" "$KONSOLE_SESION" title 1 >/dev/null 2>&1; then echo "  $n: abierta"; else echo "  $n: cerrada"; fi
  done
  exit 0
fi

[ $# -gt 0 ] || { echo "Uso: $0 <nombre> [<nombre> ...]  |  $0 --lista"; exit 1; }
estado=0
for nombre in "$@"; do
  f="$SESIONES/$nombre.env"
  if [ ! -e "$f" ]; then echo "  $nombre: sin pestaña registrada"; estado=1; continue; fi
  # shellcheck disable=SC1090
  . "$f"
  # Texto y Enter por separado: las interfaces de los agentes distinguen pegar de teclear.
  if "$QDBUS" "$KONSOLE_SERVICIO" "$KONSOLE_SESION" sendText "encargo nuevo" >/dev/null 2>&1 \
     && sleep 0.3 && "$QDBUS" "$KONSOLE_SERVICIO" "$KONSOLE_SESION" sendText $'\r' >/dev/null 2>&1; then
    echo "  $nombre: avisado"
  else
    echo "  $nombre: la pestaña ya no existe (vuelve a abrirla con agente.sh)"; estado=1
  fi
done
exit $estado
