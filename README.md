# 48V_Supply2: an isolated 20–32 V → 53 V / 240 W PoE++ supply, designed by an AI agent from a text spec

> [!WARNING]
> **This board has not been built or tested. Nothing in this repository has been checked on real hardware.**
>
> - The performance numbers (efficiency, ripple, loop stability, temperatures) are **calculated** from models and
>   datasheet values, not measured.
> - The design has **not** been safety-certified, hipot-tested or EMC-tested. The 1500 VAC isolation is a design
>   target, not a verified property. The transformer is rated exactly 1500 Vrms, with no margin.
> - The schematic, layout, calculations and documents were produced by an AI agent (see
>   [docs/AI_PROCESS.md](docs/AI_PROCESS.md)). AI-made reviews found real errors at every stage; more may remain.
> - The circuit handles 240 W and switches 20 A-class primary currents and ≈ 120 V secondary nodes at 208 kHz. It sits
>   between a 24 V supply and powered Ethernet equipment. Faults can cause fire, damaged equipment or electric shock on
>   the isolated side.
>
> Use it only as a starting point or as a case study. If you build one, follow the bench checks in
> [PLAN.md §11](PLAN.md#11-bench-verification-list) and use a current-limited supply. No warranty of any kind.

![Routed board, 3D view](pcb/plots/3d_iso.png)

## What this repository is

1. **A complete open hardware design:** an isolated DC/DC converter for a 4-port Power-over-Ethernet PSE (PoE++,
   IEEE 802.3bt): 20–32 V in, 53 V / 4.8 A out. It includes:
   - calculations;
   - a KiCad 10 schematic and 4-layer layout;
   - JLCPCB order files;
   - an off-the-shelf planar transformer;
   - an OpenSCAD heatsink.
2. **A record of an experiment.** The whole design was made by an AI coding agent (Claude, in Claude Code, with
   sub-agents). Its input was the spec in [`spec.txt`](spec.txt) plus three short messages from a human. All
   intermediate documents, the independent AI reviews and the fixes are kept, mistakes included. The log is in
   [docs/AI_PROCESS.md](docs/AI_PROCESS.md).

This is the second run of the experiment. The first was a 24 V → 48 V / 72 W flyback
([48v-flyback-ai](https://github.com/forstnernoqq/48v-flyback-ai)).

The human did not draw, place, route or calculate anything, and was asked no design questions ("I just want to review
the full design once finished"). The human's whole input was:
- the brief;
- one correction of the input range (20–32 V instead of 24 V ± 15 %), see
  [`spec_original.txt`](spec_original.txt);
- "continue" after a usage-limit stop and a context compaction;
- the request to prepare this repository.

## The spec and how the design meets it

Calculated results, from [calc/CALCULATIONS.md](calc/CALCULATIONS.md):

| Requirement | Spec | Design (calculated, **not measured**) |
|---|---|---|
| Input | 20–32 V (24 V nominal) | UVLO on 18.5 V / off 17.6 V; input OVP 35.1 V; LM74700 ideal-diode reverse protection; 25 A fuse; SMCJ33CA |
| Output | 53 V (in the 802.3bt PSE window), 4.8 A, 240 W | 53.0 V set point, sensed before the second LC stage |
| Isolation | ≥ 1500 VAC functional | 3 mm copper-free barrier on all 4 layers (≥ 3.000 mm measured); PL300 1500 Vrms; UCC21222 3 kVrms; LTV-217 optos; Y2 caps |
| Ripple | < 50 mVpp | 3.5 mVpp switching ripple at the output (HF spikes come on top) |
| Load transient | ≤ 2 % | 1.15 % worst case for a 0 → 4.8 A step |
| Efficiency | as high as possible (spec ≥ 94 %) | 95.8 / 95.7 / 95.4 % at 20 / 24 / 32 V, full load, including a 12 % unmodelled-loss margin |
| Protection | UVLO, OVP, OCP; output OVP / OCP | Input UVLO + OVP; cycle-by-cycle current limit + hiccup; independent output OVP at 57.4 V (TL432 + opto); output TVS |
| Ambient / cooling | 60 °C, natural convection | Finned aluminium heatsink under the board: board ≈ 84 °C, hot spots ≈ 100–110 °C (model) |

Loop stability over all line, load and opto-CTR corners: crossover 4–12.6 kHz, phase margin ≥ 64°.

## Design at a glance

![Block diagram](diagrams/block.svg)

- **Topology:** phase-shifted full bridge (PSFB) with zero-voltage switching, 208 kHz per leg, peak-current mode via a
  1:100 current-sense transformer. Other topologies were compared in [PLAN.md §2](PLAN.md#2-topology-decision).
- **Controller:** TI LM5046, with integrated bridge drivers and synchronous-rectifier timing outputs.
- **Primary:** 4 × BSC016N06NS (60 V, 1.6 mΩ), 8 × 10 µF 1210 + 2 × 100 µF hybrid bulk caps.
- **Transformer: off-the-shelf.** A Coilcraft **PL300-103L** planar transformer (a 48 V → 12 V part) is used **in
  reverse**: 2 of its 1-turn plates form the primary, and its two 7-turn windings in parallel form the secondary, so the
  ratio is exactly 2 : 7. No custom magnetics are needed.
- **Secondary:** full-bridge synchronous rectifier, 4 × BSC074N15NS5 (150 V), driven by two UCC21222 isolated drivers
  that allow the overlapping gate signals a PSFB needs. An RCD clamp holds the SR node at ≈ 117 V.
- **Output filter:** 33 µH Coilcraft SER2918H choke, then a second LC stage (0.56 µH + MLCCs + 100 µF).
- **Feedback:** TL432 + LTV-217 opto into COMP; a second TL432 + opto for output OVP.
- **Bias:** LM5019 bucks on both sides.
- **PCB:** 114 × 80 mm, 4 layers (JLC 1.6 mm, 2 oz outer / 1 oz inner). All 153 assembled parts are on the top side,
  for JLC assembly. T1, L3 and the two connectors (XT60 in, XT30 out) are fitted by hand or consigned.

| Power stage | Placement |
|---|---|
| ![Power stage](diagrams/power_stage.svg) | ![Placement](diagrams/placement.png) |

## Repository map

| Path | What it is |
|---|---|
| [`spec.txt`](spec.txt), [`spec_original.txt`](spec_original.txt) | The input spec as corrected by the human (20–32 V), and the original |
| [`PLAN.md`](PLAN.md) | Design plan: requirements, topology, transformer, key parts, control and protection, thermal, PCB rules and placement, cost, decisions, bench checks |
| [`calc/`](calc/) | [`design_calc.py`](calc/design_calc.py) computes everything and writes [`CALCULATIONS.md`](calc/CALCULATIONS.md), [`efficiency.svg`](calc/efficiency.svg), [`bode.svg`](calc/bode.svg) and `operating.json` |
| [`diagrams/`](diagrams/) | Block diagram and power stage ([`make_diagrams.py`](diagrams/make_diagrams.py)); placement drawing and layer images |
| [`pcb/`](pcb/) | KiCad 10 project: schematic (5 sheets), board, project symbol/footprint libraries, design rules ([`pcb.kicad_dru`](pcb/pcb.kicad_dru)) |
| [`pcb/gen/`](pcb/gen/) | Python generators for the schematic and the whole board, the routing pipeline and the check scripts (see below) |
| [`pcb/plots/`](pcb/plots/) | Schematic as [PDF](pcb/plots/schematic.pdf) and [SVG per sheet](pcb/plots/schematic_svg/), copper/silk layer images, 3D renders |
| [`pcb/jlcpcb/`](pcb/jlcpcb/) | Gerbers, drill files, JLC BOM and CPL, full BOM, Mouser order list, and an [order README](pcb/jlcpcb/README.md) |
| [`pcb/LAYOUT_NOTES.md`](pcb/LAYOUT_NOTES.md) | Layout notes: layers, rule areas, build pipeline, rules, key layout decisions, probe points, assembly |
| [`mech/`](mech/) | OpenSCAD heatsink ([`heatsink.scad`](mech/heatsink.scad)) and STL files for the heatsink and the gap pad |
| [`research/`](research/) | The research agents' notes (semiconductors, magnetics). Datasheets are not included, see [`research/DATASHEETS.md`](research/DATASHEETS.md) |
| [`PLAN_REVIEW.md`](PLAN_REVIEW.md), [`SCHEMATIC_REVIEW.md`](SCHEMATIC_REVIEW.md), [`LAYOUT_REVIEW.md`](LAYOUT_REVIEW.md) | The independent AI reviews, findings ranked P1/P2/P3. The layout review ends with the coordinator's "Resolution" section |
| [`review_scratch/`](review_scratch/) | The reviewers' own check scripts and the net map referenced from the reviews |
| [`docs/AI_PROCESS.md`](docs/AI_PROCESS.md) | The experiment log: prompts, agents, timeline, mistakes found and fixed, what worked and what did not |
| [`tools/kicad/`](tools/kicad/) | Helper scripts the generators use (kicad-cli / pcbnew wrappers, schematic writer, netlist check, JLC export, renders) |
| [`tools/jlc/`](tools/jlc/) | The small LCSC/JLC part-search helpers the agents used (public `jlcsearch` API) |

Some documents, mostly the reviews, which are kept unedited, mention `scratch/`, `route_job/` or `research/datasheets/`
paths. These were working folders (intermediate boards, renders, datasheet PDFs) and are not part of the repository.

## Rebuilding from the sources

The schematic and the board are generated by scripts. When a review found a problem, the agent changed a generator and
rebuilt instead of hand-editing KiCad files.

**Requirements:**
- Python 3 with `numpy` and `matplotlib`.
- KiCad 10 (`kicad-cli`, plus KiCad's Python with `pcbnew`). The Linux Flatpak `org.kicad.KiCad` is detected
  automatically. With a native install, `kicad-cli` must be on `PATH` and `python3 -c "import pcbnew"` must work.
  See [`tools/kicad/README.md`](tools/kicad/README.md).
- For the board: Java 25+ and the Freerouting 2.5 jar. KiCad's Freerouting plugin is found automatically; otherwise set
  `FREEROUTING_JAR`.
- For renders: `rsvg-convert` and ImageMagick. For the heatsink: OpenSCAD.

```sh
python3 calc/design_calc.py                  # -> calc/CALCULATIONS.md, efficiency.svg, bode.svg, operating.json
python3 diagrams/make_diagrams.py            # -> diagrams/block.svg, power_stage.svg
cd pcb
python3 gen/lib_gen.py && python3 gen/fp_gen.py && python3 gen/sch_gen.py    # libraries + 5 schematic sheets
python3 ../tools/kicad/scripts/check_netlist.py . gen/intent.json             # must report 0 differences
sh gen/make_board.sh                         # netlist -> placement -> Freerouting -> post -> A* leftovers -> silk -> DRC
EXPORT=1 SKIP_BUILD=1 sh gen/make_board.sh   # same, plus jlcpcb/ and plots/
openscad -o ../mech/stl/heatsink.stl ../mech/heatsink.scad
```

**Tested from a clean copy of this folder:**
- The calculations reproduce `CALCULATIONS.md` exactly.
- The schematic and symbol library regenerate identically except for random UUIDs; the netlist check reports 0
  differences.
- The board pipeline (`make_board.sh`, about 6 minutes) ran end to end. It produced a board with 0 DRC errors and
  **1 leftover connection** (SSSR, at the LM5046's 0.5 mm-pitch bottom pins), and correctly left `pcb.kicad_pcb`
  unchanged. See [Board rebuild](#board-rebuild).

### Board rebuild

The committed `pcb/pcb.kicad_pcb` is the reference board: DRC 0 errors, 0 unconnected, 0 parity issues, with all
project rules. The board build is scripted end to end, but the autorouter is not deterministic in practice. Freerouting
2.5's result changes with small input changes, and on the published board a handful of leftover connections were
closed with one-off jobs for the bundled A\* router (`pcb/gen/route_fixups/`) and one hand-placed via (now a pre-route).
A rebuild therefore produces an equivalent, not identical, board. If `make_board.sh` stops with leftovers, it leaves
`pcb.kicad_pcb` unchanged and lists them; route them with `gen/miniroute2.py` and finish with `gen/finish_board.sh`.
Details: [pcb/LAYOUT_NOTES.md](pcb/LAYOUT_NOTES.md).

> Do not edit `pcb.kicad_pcb` or the `.kicad_sch` files in KiCad and then rerun the generators: they overwrite the
> files. Either change the generators, or stop using them and continue by hand in KiCad.

## Ordering and building

- **PCB + assembly:** upload `pcb/jlcpcb/pcb_jlcpcb_gerbers.zip`, `pcb_BOM_JLC.csv` and `pcb_CPL_JLC.csv` to JLCPCB.
  - Settings are in [pcb/jlcpcb/README.md](pcb/jlcpcb/README.md): 4 layers, 1.6 mm, 2 oz outer / 1 oz inner, ENIG,
    top-side assembly.
  - 153 parts on 61 lines; 25 extended part types.
  - Check part rotations in JLC's placement preview.
- **From Mouser** (`pcb/jlcpcb/BOM_mouser.csv`): T1 Coilcraft PL300-103L (994-PL300-103L) and L3 Coilcraft
  SER2918H-333KL (994-SER2918H-333KL). Consigning them to JLC is recommended; hand-soldering them onto 2 oz copper needs
  a hot plate or preheater.
- **Hand-fit:** J1 XT60PW-M (input), J2 XT30PW-F (output). Check the polarity against the moulded marks.
- **Before ordering:** print the T1, L3, J1 and J2 footprints 1:1 and compare them with the real parts. These footprints
  were made from datasheet drawings and have no 3D models.
- **Heatsink:** machine it from [`mech/heatsink.scad`](mech/heatsink.scad) (114 × 80 mm base, 15 fins of 28 mm), or
  adapt an extrusion. Use a 1 mm gap pad (≥ 3 W/mK, ≥ 4 kV), nylon shoulder washers on the M3 screws, and mount it with
  the fins vertical.
- **Estimated cost:** roughly $120–140 per board for 5 boards, including PCB, assembly, loading fees, Mouser magnetics
  and a machined heatsink ([PLAN.md §9](PLAN.md#9-cost-per-board-5-pcs-rough)).

## Open items and known risks

1. **Everything is untested.** See the bench list in [PLAN.md §11](PLAN.md#11-bench-verification-list): transformer
   leakage and tap choice, ZVS dead times, SR timing and ringing against the 150 V rating, the loop with the real opto,
   thermal at 60 °C, protections, hipot.
2. **Isolation margin.** The PL300 is rated exactly 1500 Vrms; its ferrite core spans the barrier (no copper under it,
   Kapton required). The heatsink floats under both sides, separated by the gap pad. Hipot with the heatsink fitted.
3. **The PL300 is used outside its intended direction.** The leakage on the chosen 2-turn tap and the current sharing of
   the two parallel secondaries are unknown until measured.
4. **SR node voltage.** The RCD clamp holds ≈ 117 V (78 % of the FET rating) by calculation; ringing comes on top. The
   RC dampers are on the board as DNP.
5. **Gate-drive loops are longer than ideal:** the bootstrap caps are at the FETs, and the controller is about 15 mm
   from the bridge. Check the gate waveforms and adjust the gate resistors if needed.
6. **Thermal numbers rely on an estimated heatsink model** (2.1 K/W; the plan review estimated 2.5–3.5 K/W). Verify with
   a thermal camera.
7. **Next-revision items** (schematic changes not made): a filter cap on the LM5046 OVP pin, HF caps at each bridge leg,
   output caps across J2, and test points.
8. Some Mouser part numbers were inferred from search results; check them before ordering.

## License

No license has been chosen yet. Until a `LICENSE` file is added, the default "all rights reserved" applies.
