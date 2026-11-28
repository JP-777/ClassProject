#!/usr/bin/env bash
# Abre una ventana de Konsole con una pestaña por agente (instancias.conf)
# y dos pestañas auxiliares en ~/ClassProject/repo.
# Uso: abrir-equipo.sh          (sin confirmaciones)
#      MODO_AGENTES=seguro abrir-equipo.sh
set -eu
AQUI="$(dirname "$(readlink -f "$0")")"
RAIZ="${CLASSPROJECT_DIR:-$HOME/ClassProject}"
command -v konsole >/dev/null || { echo "Este script usa Konsole (KDE)."; exit 1; }
mkdir -p "$RAIZ/agentes"

TABS="$(mktemp --suffix=.konsole-tabs)"
while IFS="|" read -r nombre _; do
  [ -z "$nombre" ] || [ "${nombre#\#}" != "$nombre" ] && continue
  echo "title: $nombre ;; workdir: $RAIZ ;; command: env MODO_AGENTES=${MODO_AGENTES:-total} bash $AQUI/agente.sh $nombre" >> "$TABS"
done < "$AQUI/instancias.conf"
for i in 1 2; do
  echo "title: aux-$i ;; workdir: $RAIZ/repo ;; command: bash" >> "$TABS"
done

konsole --tabs-from-file "$TABS" >/dev/null 2>&1 &
disown
( sleep 15; rm -f "$TABS" ) >/dev/null 2>&1 &
echo "Abriendo el equipo en Konsole ($(grep -cv '^\s*\(#\|$\)' "$AQUI/instancias.conf") agentes + 2 auxiliares)."
