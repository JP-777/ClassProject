#!/usr/bin/env bash
# Prepara la carpeta de cada agente y abre una ventana de Konsole con una pestaña
# por agente (instancias.conf), cada una en su carpeta, más dos auxiliares en
# ~/ClassProject/repo. Todas usan el perfil de Konsole indicado.
# Uso: abrir-equipo.sh                  prepara carpetas y abre el equipo (sin confirmaciones)
#      abrir-equipo.sh --nuevo          todos empiezan con conversación nueva (por defecto retoman la anterior)
#      abrir-equipo.sh --solo-carpetas  solo crea o actualiza las carpetas
# Variables: PERFIL_KONSOLE (por defecto "Profile 1") · MODO_AGENTES=total|seguro
#            CLASSPROJECT_DIR (por defecto ~/ClassProject)
set -eu
AQUI="$(dirname "$(readlink -f "$0")")"
RAIZ="${CLASSPROJECT_DIR:-$HOME/ClassProject}"
PERFIL="${PERFIL_KONSOLE:-Profile 1}"
MODO="${MODO_AGENTES:-total}"
NUEVA=0; [ "${1:-}" = "--nuevo" ] && NUEVA=1

instancias() { grep -v -E '^\s*(#|$)' "$AQUI/instancias.conf" | cut -d'|' -f1; }

echo "Preparando las carpetas de los agentes en $RAIZ/agentes ..."
mkdir -p "$RAIZ/agentes"
for nombre in $(instancias); do
  bash "$AQUI/agente.sh" --preparar "$nombre" || true
done
[ "${1:-}" = "--solo-carpetas" ] && exit 0

command -v konsole >/dev/null || { echo "Este script usa Konsole (KDE)."; exit 1; }
if ! grep -qsx "Name=$PERFIL" "$HOME"/.local/share/konsole/*.profile; then
  echo "Aviso: no encontré el perfil de Konsole \"$PERFIL\". Perfiles disponibles:"
  grep -hs '^Name=' "$HOME"/.local/share/konsole/*.profile | sed 's/^Name=/  - /'
  echo "Usa: PERFIL_KONSOLE=\"<nombre>\" bash $0"
fi

TABS="$(mktemp --suffix=.konsole-tabs)"
for nombre in $(instancias); do
  echo "title: $nombre ;; workdir: $RAIZ/agentes/$nombre ;; profile: $PERFIL ;; command: env MODO_AGENTES=$MODO SESION_NUEVA=$NUEVA bash $AQUI/agente.sh $nombre" >> "$TABS"
done
for i in 1 2; do
  echo "title: aux-$i ;; workdir: $RAIZ/repo ;; profile: $PERFIL ;; command: bash" >> "$TABS"
done

konsole --profile "$PERFIL" --tabs-from-file "$TABS" >/dev/null 2>&1 &
disown
( sleep 15; rm -f "$TABS" ) >/dev/null 2>&1 &
echo "Abriendo el equipo en Konsole ($(instancias | wc -l) agentes + 2 auxiliares, perfil \"$PERFIL\")."
