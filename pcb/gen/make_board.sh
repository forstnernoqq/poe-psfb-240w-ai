#!/bin/bash
# make_board.sh: the whole 48V_Supply2 board from the schematic, KiCad closed. Run from anywhere.
#   1  netlist -> net classes (pcb.kicad_pro) -> unplaced board (gen/build_board.py)
#   2  placement, outline, keep-outs, zones, exposed-pad vias, pre-routes   (gen/place.py)       -> route_job/stage1
#   3  Freerouting input: pours as keep-outs, In1 removed, plane nets stripped (gen/router_copy.py) -> route_job/fr
#   4  Freerouting 2.5 (headless)
#   5  SES import, via cleanup, B.Cu copies of the static pours, via arrays, stitching, stub vias (gen/post.py) -> s2
#   6  leftovers: jobs from the DRC unconnected list (gen/autojobs.py), grid A* router (gen/miniroute2.py), 2 passes -> s3
#   7  refill + fragment stitching (gen/refill.py), sub-0.03 mm clearance slips (gen/fixclear.py)
#   8  cleanup (gen/cleanup.py), silkscreen (gen/silk.py), escaped net names (gen/install.py) -> route_job/stage2/final
#   9  DRC with the project rules and schematic parity; copied to pcb.kicad_pcb only if 0 errors and 0 unconnected.
# Options: SKIP_BUILD=1 reuse scratch/l1/built.kicad_pcb; MP=n Freerouting passes (80); EXPORT=1 also jlcpcb/ + plots/
# Needs: KiCad 10, Java 25+ and the Freerouting 2.5 jar (FREEROUTING_JAR=...; KiCad's Freerouting plugin is found
# automatically on Linux Flatpak). Freerouting's result changes with every input change: expect 0-3 leftovers that
# step 6 cannot close; see LAYOUT_NOTES.md ("Variance") and gen/route_fixups/ for the jobs used on the published board.
set -e
cd "$(dirname "$0")/.."
K="${KICAD_SCRIPTS:-$(pwd)/../tools/kicad/scripts}"
FR="${FREEROUTING_JAR:-$(ls $HOME/.var/app/org.kicad.KiCad/data/kicad/*/3rdparty/plugins/app_freerouting_kicad-plugin/jar/freerouting-*.jar \
     $HOME/.local/share/kicad/*/3rdparty/plugins/app_freerouting_kicad-plugin/jar/freerouting-*.jar 2>/dev/null | tail -1)}"
[ -f "$FR" ] || { echo "Freerouting jar not found: set FREEROUTING_JAR"; exit 1; }
S1=route_job/stage1; S2=route_job/stage2; FRD=route_job/fr; L=scratch/l1
mkdir -p $S1 $S2 $FRD $L
drc() { $K/kcli pcb drc --severity-all --schematic-parity --format json -o $L/drc_$(basename $1 .kicad_pcb).json $1 >/dev/null 2>&1 || true
        python3 gen/drc_report.py $L/drc_$(basename $1 .kicad_pcb).json; }
rules() { cp pcb.kicad_pro ${1%.kicad_pcb}.kicad_pro; cp pcb.kicad_dru ${1%.kicad_pcb}.kicad_dru; }   # rules next to every board
if [ -z "$SKIP_BUILD" ]; then
  $K/kcli sch export netlist --format kicadxml -o $L/pcb.xml pcb.kicad_sch >/dev/null
  python3 gen/netclasses.py $L/pcb.xml
  $K/kpy gen/build_board.py $L/pcb.xml $L/built.kicad_pcb
  $K/kpy gen/geom_dump.py >/dev/null || true
fi
rules $S1/stage1.kicad_pcb; rm -f $S1/stage1.kicad_pcb
$K/kpy gen/place.py $L/built.kicad_pcb $S1/stage1.kicad_pcb; test -f $S1/stage1.kicad_pcb
$K/kpy gen/router_copy.py $S1/stage1.kicad_pcb $FRD/in.kicad_pcb $FRD/in.dsn
(cd $FRD && rm -f out.ses && timeout 1700 java -Djava.awt.headless=true -jar "$FR" --gui.enabled=false -de in.dsn -do out.ses -mp ${MP:-80} > fr.log 2>&1 || true)
test -f $FRD/out.ses; grep "Auto-routing stage completed" $FRD/fr.log | tail -1 | cut -c1-200
rules $S2/s2.kicad_pcb; rm -f $S2/s2.kicad_pcb
timeout 900 $K/kpy gen/post.py $S1/stage1.kicad_pcb $FRD/out.ses $S2/s2.kicad_pcb | grep -v "^  no via"; test -f $S2/s2.kicad_pcb
drc $S2/s2.kicad_pcb | head -3 || true
# leftovers: pass A (F/B, small windows), pass B (F/In2/B, larger windows) for what pass A could not route
$K/kpy gen/frag_check.py $S2/s2.kicad_pcb > $L/frags.txt 2>/dev/null || true
python3 gen/autojobs.py $L/drc_s2.json $L/frags.txt $L/jobsA.json 0
(cd gen && timeout 1500 $K/kpy miniroute2.py ../$S2/s2.kicad_pcb ../$S2/s3.kicad_pcb ../$L/jobsA.json x ../$L/failA.json | grep "^NO PATH\|^ripped" | cut -c1-110 || true)
python3 - $L/failA.json $L/jobsB.json <<'PY'
import json, sys
j = json.load(open(sys.argv[1]))
for x in j:
    x['layers'] = ['F', 'In2', 'B'] if x['b'] != 'via' else ['F', 'B']
    if x.get('win'): x['win'] = [x['win'][0] - 6, x['win'][1] - 6, x['win'][2] + 6, x['win'][3] + 6]
json.dump(j, open(sys.argv[2], 'w')); print('pass B jobs', len(j))
PY
(cd gen && timeout 1500 $K/kpy miniroute2.py ../$S2/s3.kicad_pcb ../$S2/s3.kicad_pcb ../$L/jobsB.json x ../$L/failB.json | grep "^NO PATH" | cut -c1-110 || true)
rules $S2/s3.kicad_pcb
$K/kpy gen/refill.py $S2/s3.kicad_pcb | tail -1
drc $S2/s3.kicad_pcb >/dev/null || true
$K/kpy gen/fixclear.py $S2/s3.kicad_pcb $L/drc_s3.json | tail -1
$K/kpy gen/refill.py $S2/s3.kicad_pcb | tail -1
# finish
cp $S2/s3.kicad_pcb $S2/s5.kicad_pcb; rules $S2/s5.kicad_pcb; rules $S2/final.kicad_pcb
$K/kpy gen/cleanup.py $S2/s5.kicad_pcb | tail -1
$K/kpy gen/silk.py $S2/s5.kicad_pcb $S2/final.kicad_pcb | grep -v "^wrote"
$K/kpy gen/install.py $S2/final.kicad_pcb
echo "DRC route_job/stage2/final.kicad_pcb:"
if ! drc $S2/final.kicad_pcb; then
  echo "not clean: pcb.kicad_pcb left unchanged. Route the leftovers above with gen/miniroute2.py (examples in gen/route_fixups/),"
  echo "then run: gen/finish_board.sh"; exit 1
fi
cp $S2/final.kicad_pcb pcb.kicad_pcb
echo "pcb.kicad_pcb updated"; drc pcb.kicad_pcb
$K/kpy gen/iso_check.py pcb.kicad_pcb | sed -n 2,5p
if [ -n "$EXPORT" ]; then
  sh $K/export_jlcpcb.sh pcb.kicad_pcb jlcpcb | tail -4
  $K/render.sh pcb.kicad_pcb $L/render 12 >/dev/null 2>&1 && for n in F B In1 In2 silkF silkB court; do cp $L/render/$n.png plots/layer_$n.png; done
fi
