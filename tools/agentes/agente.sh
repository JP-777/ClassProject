#!/usr/bin/env bash
# Abre una instancia de agente en su propia copia del repo y le da sus indicaciones.
# Uso: agente.sh <nombre>             abre el agente y retoma su conversación anterior
#      agente.sh --nuevo <nombre>     abre el agente con una conversación nueva (contexto limpio)
#      agente.sh --preparar <nombre>  solo crea o actualiza su carpeta, sin abrirlo
# Variables: MODO_AGENTES=total (sin confirmaciones, por defecto) | seguro
#            CLASSPROJECT_DIR (por defecto ~/ClassProject)
set -u
SOLO_PREPARAR=0
NUEVA="${SESION_NUEVA:-0}"
case "${1:-}" in
  --preparar) SOLO_PREPARAR=1; shift ;;
  --nuevo) NUEVA=1; shift ;;
esac
NOMBRE="${1:?Falta el nombre de la instancia}"
AQUI="$(dirname "$(readlink -f "$0")")"
RAIZ="${CLASSPROJECT_DIR:-$HOME/ClassProject}"
MODO="${MODO_AGENTES:-total}"
REMOTO="${CLASSPROJECT_REMOTO:-git@github.com:JP-777/ClassProject.git}"

seguir_en_shell() {
  echo; echo "$1"
  if [ "$SOLO_PREPARAR" = 1 ]; then exit 1; fi
  exec bash
}

linea="$(grep -E "^${NOMBRE}\|" "$AQUI/instancias.conf")" \
  || seguir_en_shell "No existe '$NOMBRE' en $AQUI/instancias.conf"
IFS='|' read -r _ HERR ROL <<<"$linea"

# Cada instancia trabaja en su propio clon: nunca dos agentes en la misma carpeta.
DIR="$RAIZ/agentes/$NOMBRE"
if [ ! -d "$DIR/.git" ]; then
  echo "Clonando el repo para $NOMBRE en $DIR ..."
  git clone -q "$REMOTO" "$DIR" || seguir_en_shell "No se pudo clonar el repo."
fi
cd "$DIR" || seguir_en_shell "No se pudo entrar a $DIR"
# Commits firmados con el nombre de la instancia, para saber quién hizo qué.
git config user.name "$NOMBRE"
git config user.email "$NOMBRE@classproject.invalid"
if [ -z "$(git status --porcelain)" ] && [ "$(git branch --show-current)" = "main" ]; then
  git pull -q --rebase || echo "Aviso: no se pudo actualizar main."
fi
if [ "$SOLO_PREPARAR" = 1 ]; then echo "  listo: $DIR"; exit 0; fi

# Registra la pestaña de Konsole de esta instancia, para que Kit Local pueda
# avisarle "encargo nuevo" (ver encargo-nuevo.sh).
SESIONES="${XDG_STATE_HOME:-$HOME/.local/state}/classproject/sesiones"
if [ -n "${KONSOLE_DBUS_SERVICE:-}" ] && [ -n "${KONSOLE_DBUS_SESSION:-}" ]; then
  mkdir -p "$SESIONES"
  printf 'KONSOLE_SERVICIO=%s\nKONSOLE_SESION=%s\nHERRAMIENTA=%s\n' \
    "$KONSOLE_DBUS_SERVICE" "$KONSOLE_DBUS_SESSION" "$HERR" > "$SESIONES/$NOMBRE.env"
fi

# Conversación: se retoma la anterior de esta carpeta si existe (como un proyecto).
INICIADO="$SESIONES/$NOMBRE.iniciado"
if [ "$NUEVA" = 1 ] || [ ! -e "$INICIADO" ]; then RETOMAR=0; else RETOMAR=1; fi

# Ejecuta el comando para retomar; si falla enseguida (no había conversación),
# abre una nueva con el mensaje inicial.
retomar_o_nueva() {
  local inicio=$SECONDS
  if [ "$RETOMAR" = 1 ]; then
    echo "Retomando la conversación anterior de $NOMBRE (para empezar de cero: agente.sh --nuevo $NOMBRE)."
    "$@" && return 0
    if [ $((SECONDS - inicio)) -ge 15 ]; then return 0; fi
    echo "No había una conversación para retomar: abriendo una nueva."
  fi
  return 1
}

PROMPT="Eres $NOMBRE, la instancia del rol $ROL en Class Project. Lee completos AGENTS.md (o CLAUDE.md), docs/comunicaciones/README.md y la sección de tu rol en docs/02-roles-y-equipo.md. Tu tablero es docs/comunicaciones/privado/tableros/$NOMBRE.md. No empieces ningún trabajo todavía: responde en máximo 5 líneas con tu nombre, tu rol, tus carpetas y qué harás cuando JP te diga \"encargo nuevo\". Luego espera."

echo "════════════════════════════════════════════════════════════"
echo "  $NOMBRE · rol: $ROL · herramienta: $HERR · modo: $MODO"
echo "  Conversación: $([ "$RETOMAR" = 1 ] && echo "se retoma la anterior" || echo "nueva")"
echo "  Carpeta: $DIR"
echo "════════════════════════════════════════════════════════════"

case "$HERR" in
  claude)
    command -v claude >/dev/null || seguir_en_shell "Claude Code no está instalado."
    if [ "$MODO" = "total" ]; then PERM=(--dangerously-skip-permissions); else PERM=(--permission-mode auto); fi
    mkdir -p "$SESIONES"; touch "$INICIADO"
    retomar_o_nueva claude --continue "${PERM[@]}" || claude "${PERM[@]}" "$PROMPT" ;;
  codex)
    command -v codex >/dev/null || seguir_en_shell "Codex CLI no está instalado."
    if [ "$MODO" = "total" ]; then PERM=(--dangerously-bypass-approvals-and-sandbox)
    else PERM=(--full-auto -c sandbox_workspace_write.network_access=true); fi
    mkdir -p "$SESIONES"; touch "$INICIADO"
    retomar_o_nueva codex resume --last "${PERM[@]}" || codex "${PERM[@]}" "$PROMPT" ;;
  agy)
    if ! command -v agy >/dev/null; then
      seguir_en_shell "Antigravity CLI (agy) no está instalado. Instálalo con las instrucciones
de https://antigravity.google/product/antigravity-cli y vuelve a abrir esta pestaña con:
  bash $AQUI/agente.sh $NOMBRE"
    fi
    mkdir -p "$SESIONES"; touch "$INICIADO"
    if [ "$MODO" = "total" ]; then
      PERM=(--dangerously-skip-permissions)
    else
      PERM=(--mode auto)
    fi
    if ! retomar_o_nueva agy --continue "${PERM[@]}"; then
      # -i / --prompt-interactive: envía el mensaje inicial y deja la sesión abierta.
      if agy --help 2>&1 | grep -q -- '--prompt-interactive'; then
        agy "${PERM[@]}" --prompt-interactive "$PROMPT"
      else
        echo "Esta versión de agy no acepta un mensaje inicial. Pégale esto:"
        echo; echo "$PROMPT"; echo
        agy "${PERM[@]}"
      fi
    fi ;;
  *) seguir_en_shell "Herramienta desconocida: $HERR" ;;
esac

seguir_en_shell "La sesión de $NOMBRE terminó. Para reabrirla: bash $AQUI/agente.sh $NOMBRE"
