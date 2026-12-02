# KiCad helper scripts

Small helpers the generators in `pcb/gen/` call. They come from the author's own KiCad workflow and are copied here so
the repository rebuilds on its own.

| File | Purpose |
|---|---|
| `scripts/kcli`, `scripts/kpy` | run `kicad-cli` / KiCad's Python (with `pcbnew`) on this machine; resolved by `kenv.sh` |
| `scripts/kenv.sh`, `env/*.sh` | platform detection: Linux Flatpak (`org.kicad.KiCad`), Windows (untested here), or `kicad-cli` + a `pcbnew`-capable `python3` on `PATH`. Override with `KCLI_BIN` / `KPY_BIN` (or `KPY_PY`) |
| `scripts/schgen.py` | minimal KiCad 10 schematic writer used by `pcb/gen/sch_gen.py` |
| `scripts/export_jlcpcb.sh`, `scripts/jlc_assembly.py` | Gerbers, drill files, zip, and JLC BOM + CPL from the schematic and board |
| `scripts/check_netlist.py` | compares KiCad's netlist of a schematic with an intent file (`pcb/gen/intent.json`): every intended net must be exactly one KiCad net |
| `scripts/drc_summary.py`, `scripts/angles.py`, `scripts/render.sh` | DRC report summary, 45° routing check, layer renders (needs `rsvg-convert` and ImageMagick) |

Set `KICAD_SCRIPTS=/other/path` to use a different copy.
