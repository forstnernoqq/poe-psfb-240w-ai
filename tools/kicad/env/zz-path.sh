# Platform: any OS with kicad-cli on PATH and a python3 that can `import pcbnew` (native KiCad 10 install).
# Sourced last by kenv.sh (after linux-flatpak.sh / windows.sh). Override the python with KPY_PY=/path/to/python.
if [ -z "$KENV" ] && command -v kicad-cli >/dev/null 2>&1; then
  _py=${KPY_PY:-python3}
  if "$_py" -c "import pcbnew" >/dev/null 2>&1; then
    KENV=path
    kcli() { kicad-cli "$@"; }
    kpy() { "$_py" "$@"; }
  fi
fi
