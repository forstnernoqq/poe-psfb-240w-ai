#!/bin/bash
# finish_board.sh: after manual leftover routing on route_job/stage2/s3.kicad_pcb (gen/miniroute2.py jobs):
# refill, cleanup, silkscreen, net-name escaping, DRC; copies to pcb.kicad_pcb only when clean.
set -e
cd "$(dirname "$0")/.."
K="${KICAD_SCRIPTS:-$(pwd)/../tools/kicad/scripts}"; S2=route_job/stage2; L=scratch/l1; mkdir -p $L
for b in s3 s5 final; do cp pcb.kicad_pro $S2/$b.kicad_pro; cp pcb.kicad_dru $S2/$b.kicad_dru; done
$K/kpy gen/refill.py $S2/s3.kicad_pcb | tail -1
cp $S2/s3.kicad_pcb $S2/s5.kicad_pcb
$K/kpy gen/cleanup.py $S2/s5.kicad_pcb | tail -1
$K/kpy gen/silk.py $S2/s5.kicad_pcb $S2/final.kicad_pcb | grep -v "^wrote"
$K/kpy gen/install.py $S2/final.kicad_pcb
$K/kcli pcb drc --severity-all --schematic-parity --format json -o $L/drc_final.json $S2/final.kicad_pcb >/dev/null 2>&1 || true
python3 gen/drc_report.py $L/drc_final.json || { echo "not clean: pcb.kicad_pcb left unchanged"; exit 1; }
cp $S2/final.kicad_pcb pcb.kicad_pcb; echo "pcb.kicad_pcb updated"
