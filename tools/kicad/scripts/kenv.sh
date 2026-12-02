# kenv.sh: sourced by the scripts (the caller sets S to its own directory: scripts/ or scripts/route4l/).
# Defines the shell functions kcli (kicad-cli) and kpy (KiCad's python with pcbnew), and FR_JAR (Freerouting jar).
# Platform specifics live in tools/kicad/env/*.sh (linux-flatpak.sh, windows.sh, path.sh). Each one defines them only on a machine
# it matches and then sets KENV. To use your own tools instead, set KCLI_BIN and KPY_BIN (and FR_JAR).
KENV=""
if [ -n "$KCLI_BIN" ] && [ -n "$KPY_BIN" ]; then
  KENV=custom
  kcli() { "$KCLI_BIN" "$@"; }
  kpy() { "$KPY_BIN" "$@"; }
else
  for _envdir in "$S/../env" "$S/../../env"; do
    for _e in "$_envdir"/*.sh; do
      [ -f "$_e" ] || continue
      . "$_e"
      [ -n "$KENV" ] && break 2
    done
  done
fi
[ -n "$KENV" ] || { echo "kenv: no env/*.sh of the kicad skill matches this machine; set KCLI_BIN and KPY_BIN" >&2; exit 1; }
