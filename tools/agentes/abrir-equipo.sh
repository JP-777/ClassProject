#!/usr/bin/env bash
# Prepara la carpeta de cada agente y abre una ventana de Konsole con una pestaña
# por agente, cada una en su carpeta, más dos auxiliares en ~/ClassProject/repo.
#
# Uso: abrir-equipo.sh                         todos los agentes, retoman su conversación
#      abrir-equipo.sh --nuevo                 todos, con conversación nueva
#      abrir-equipo.sh ia-ag1:nuevo cal-cl1    solo esos agentes; ":nuevo" = conversación
#                                              nueva, ":continuar" o nada = retoma la anterior
#      abrir-equipo.sh --plan <archivo>        los agentes de la línea "equipo:" de un plan
#                                              de sesión (docs/comunicaciones/privado/sesiones/)
#      abrir-equipo.sh --solo-carpetas         solo crea o actualiza las carpetas
# Variables: PERFIL_KONSOLE (por defecto "Profile 1") · MODO_AGENTES=total|seguro
#            CLASSPROJECT_DIR (por defecto ~/ClassProject)
set -eu
AQUI="$(dirname "$(readlink -f "$0")")"
RAIZ="${CLASSPROJECT_DIR:-$HOME/ClassProject}"
PERFIL="${PERFIL_KONSOLE:-Profile 1}"
MODO="${MODO_AGENTES:-total}"

instancias() { grep -v -E '^\s*(#|$)' "$AQUI/instancias.conf" | cut -d'|' -f1; }

# Lista de "nombre:nuevo|continuar" a abrir.
SOLO_CARPETAS=0; TODOS_NUEVOS=0; PEDIDOS=()
while [ $# -gt 0 ]; do
  case "$1" in
    --solo-carpetas) SOLO_CARPETAS=1 ;;
    --nuevo) TODOS_NUEVOS=1 ;;
    --plan)
      [ -f "${2:-}" ] || { echo "No encuentro el plan: ${2:-}"; exit 1; }
      linea="$(grep -m1 -E '^equipo:' "$2" | sed 's/^equipo:[[:space:]]*//; s/,/ /g')"
      [ -n "$linea" ] || { echo "El plan no tiene una línea \"equipo:\"."; exit 1; }
      read -r -a extra <<<"$linea"; PEDIDOS+=("${extra[@]}"); shift ;;
    -*) echo "Opción desconocida: $1"; exit 1 ;;
    *) PEDIDOS+=("$1") ;;
  esac
  shift
done
if [ ${#PEDIDOS[@]} -eq 0 ]; then
  for n in $(instancias); do PEDIDOS+=("$n"); done
fi

ABRIR=()
for p in "${PEDIDOS[@]}"; do
  nombre="${p%%:*}"; ctx="continuar"; [ "$p" != "$nombre" ] && ctx="${p#*:}"
  [ "$TODOS_NUEVOS" = 1 ] && ctx="nuevo"
  instancias | grep -qx "$nombre" || { echo "No existe '$nombre' en instancias.conf"; exit 1; }
  case "$ctx" in nuevo|continuar) ;; *) echo "Contexto inválido en '$p' (usa :nuevo o :continuar)"; exit 1 ;; esac
  ABRIR+=("$nombre:$ctx")
done

echo "Preparando las carpetas de los agentes en $RAIZ/agentes ..."
mkdir -p "$RAIZ/agentes"
for p in "${ABRIR[@]}"; do
  bash "$AQUI/agente.sh" --preparar "${p%%:*}" || true
done
[ "$SOLO_CARPETAS" = 1 ] && exit 0

command -v konsole >/dev/null || { echo "Este script usa Konsole (KDE)."; exit 1; }
if ! grep -qsx "Name=$PERFIL" "$HOME"/.local/share/konsole/*.profile; then
  echo "Aviso: no encontré el perfil de Konsole \"$PERFIL\". Perfiles disponibles:"
  grep -hs '^Name=' "$HOME"/.local/share/konsole/*.profile | sed 's/^Name=/  - /'
  echo "Usa: PERFIL_KONSOLE=\"<nombre>\" bash $0"
fi

TABS="$(mktemp --suffix=.konsole-tabs)"
for p in "${ABRIR[@]}"; do
  nombre="${p%%:*}"; nueva=0; [ "${p#*:}" = "nuevo" ] && nueva=1
  echo "title: $nombre ;; workdir: $RAIZ/agentes/$nombre ;; profile: $PERFIL ;; command: env MODO_AGENTES=$MODO SESION_NUEVA=$nueva bash $AQUI/agente.sh $nombre" >> "$TABS"
done
for i in 1 2; do
  echo "title: aux-$i ;; workdir: $RAIZ/repo ;; profile: $PERFIL ;; command: bash" >> "$TABS"
done

konsole --profile "$PERFIL" --tabs-from-file "$TABS" >/dev/null 2>&1 &
disown
( sleep 15; rm -f "$TABS" ) >/dev/null 2>&1 &
echo "Abriendo en Konsole (perfil \"$PERFIL\"): ${ABRIR[*]} + 2 auxiliares."
