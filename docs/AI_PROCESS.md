# How this design was made: an AI agent designing a 240 W isolated converter from a spec

This document records the experiment behind this repository. An AI agent got a one-page spec and produced a complete,
orderable hardware design. A human gave the brief, one spec correction and a few "continue" messages, and reviewed
nothing until the end. Everything below comes from the session transcript and the files the agents wrote.

It is the second run of this experiment. The first, a 24 V → 48 V / 72 W flyback, is the
[48v-flyback-ai](https://github.com/forstnernoqq/48v-flyback-ai) repository. This one is about 3.3× the power, uses a
different topology and has an off-the-shelf transformer.

> The design is **untested**. This log describes how the design came about, not whether it works. See the disclaimer
> in the [README](../README.md).

## 1. Setup

| Item | Detail |
|---|---|
| Agent | Claude (model Claude Opus 5.5) in Claude Code, running in the VS Code extension on Linux |
| Structure | One **coordinator** session, plus **sub-agents** it started for research, part and footprint checks, and independent reviews. Unlike the first run, the coordinator did the schematic and the layout itself. |
| Tools available to the agents | shell; file read/write; web search and page fetch; LCSC/JLC part search through the public `jlcsearch` API; KiCad 10 (`kicad-cli` and KiCad's Python `pcbnew` API, Flatpak); Freerouting 2.5; Python with numpy/matplotlib; OpenSCAD; ImageMagick/rsvg for rendering images the agent then looked at |
| Prior knowledge given | Two "skills" written by the human for earlier projects: a **KiCad workflow** skill (schematic writer, JLC rules and fees, 4-layer method, review checklist, export scripts) and a **hardware-plan drawings** skill. The helper scripts the generators use are copied into [`tools/kicad/`](../tools/kicad/). |
| Duration | 2026-11-30 21:55 to 2026-12-01 ≈ 23:50 CET (wall clock). About 22 hours of that were a usage-limit stop; the active time was roughly 6 hours. |

## 2. Everything the human said

**The brief** (30 Nov, 21:55 CET; `spec.txt` was already in the folder, verbatim):

```
You are the coordinator of this project. Feel free to use sub-agents.
The pcb spec is in spec.txt and is an isolated 24V to 48V power supply for PoE++ applications.
- Create a plan for this project with diagrams, placement estimates
- choose components available from jlcpcb or mouser.
- make the design space efficient
- Try to utilize off-the-shelf magnetics if available from mouser; if not possible: create a specification of the
  transformer and a drawing for manufacturing or if planar - create the planar transformer pcb in kicad
- create a full schematic in kicad (/pcb folder)
- create the design constraints in kicad
- choose a stackup thats feasible and easily available on jlcpcb
- try to keep most placement single sided for cheap assembly
- create a placement and a full layout
- create any mechanical designs with openscad if necessary
- be sure to review plan, schematic and layout
Try to optimize for efficiency. I just want to review the full design once finished
```

**Follow-ups:**

| When | Message | Effect |
|---|---|---|
| first evening | "input voltage range is 20V to 32V max. i forgot to update spec in time" | `spec.txt` updated (the original is [`spec_original.txt`](../spec_original.txt)). The change rippled through the design: 60 V primary FETs, 50 V input caps, the TVS and OVP levels, and a full-bridge SR because n · 32 V = 112 V would have needed 250 V centre-tap SR FETs. |
| 1 Dec 18:59, 20:31 | "continue" | Resumed after a usage-limit stop and after a context compaction. |
| 1 Dec 23:56 | "can you prepare the files into a github folder like for the 48v 1.5A version?" | This repository. |

The human answered no questions; the agent asked none.

## 3. What the agents did

| # | Agent (brief title) | Output |
|---|---|---|
| – | **Coordinator** | Everything else, specifically:<br>• [PLAN.md](../PLAN.md);<br>• [calc/design_calc.py](../calc/design_calc.py) → [CALCULATIONS.md](../calc/CALCULATIONS.md);<br>• the drawings;<br>• the symbol and footprint generators and [sch_gen.py](../pcb/gen/sch_gen.py) (5-sheet schematic);<br>• placement, copper, the routing pipeline and the A* leftover router;<br>• the design rules;<br>• the heatsink ([mech/heatsink.scad](../mech/heatsink.scad));<br>• the production files;<br>• all decisions and the application of the review results |
| 1 | Research ICs and semiconductors | [research/semiconductors.md](../research/semiconductors.md):<br>• PSFB controllers (LM5046, LM5045, UCC28951);<br>• 60 / 150 / 200 V MOSFETs and GaN;<br>• SR drivers and isolators;<br>• bias regulators, with LCSC stock and JLC classes |
| 2 | Research off-the-shelf magnetics | [research/magnetics.md](../research/magnetics.md). Its key find: **Coilcraft PL300-103L used in reverse** (2 T : 7 T), so no custom transformer is needed. |
| 3 | Check JLC 4-layer copper options | Stack-up choice: 2 oz outer / 1 oz inner, 7628 prepreg |
| 4 | Footprints and pinout verification | Started, then stopped by a rate limit; the coordinator made the footprints itself from the datasheet drawings |
| 5 | Review plan, calculations and schematic | [PLAN_REVIEW.md](../PLAN_REVIEW.md) (1 × P1, 6 × P2) and [SCHEMATIC_REVIEW.md](../SCHEMATIC_REVIEW.md) (3 × P1, 8 × P2) |
| 6 | Layout review | [LAYOUT_REVIEW.md](../LAYOUT_REVIEW.md) (2 × P1, 9 × P2, P3 list), with net maps and its own check scripts ([review_scratch/layout](../review_scratch/layout/)) |

The reviewers were fresh agents. They had the files and documents but not the reasoning behind them, and they were told
not to change anything.

## 4. Timeline (CET)

| When | What happened |
|---|---|
| 30 Nov 21:55 | Brief received. Research agents 1 and 2 start in parallel. |
| 22:21 | Research reports in. Topology: PSFB with LM5046, full-bridge SR, PL300 in reverse. Agents 3 and 4 start (stack-up, footprints). The user corrects the input range to 20–32 V. |
| 22:30–22:50 | The coordinator starts the calculation script (22:30) and the schematic generator (22:41). |
| ≈ 22:50 | **Usage limit reached**; all agents stop. |
| 1 Dec 18:59 | "continue". Calculations and PLAN rev 1 finished, the schematic completed, ERC and the netlist check against `gen/intent.json`. |
| 19:09 | Plan + schematic reviewer (5) starts. Its P1s are about SR overvoltage, damper power and opto current into COMP; the coordinator fixes them in calc and schematic. |
| 19:46 | The coordinator's context window fills up and is compacted (summarised); work continues from the summary. "continue" at 20:31. |
| 20:31–22:20 | Layout. Freerouting plus scripted post-processing, many iterations (§6). First DRC-clean board at about 22:10. |
| 22:23 | Layout reviewer (6) starts; it reports at about 23:00. |
| 23:00–23:50 | Review rework: rules file repaired, output via field, clamp, switch-node copper, T1 core, placement moves, re-route. Final DRC clean with the real rules, re-export, docs. |
| 23:56 | Request to prepare this repository. |

## 5. How the work was checked

The agents could not test anything physically, so every check was on paper or in software:

- **Calculation script.** [design_calc.py](../calc/design_calc.py) covers:
  - the operating points at 20 / 24 / 32 V and a loss budget with 25 items plus a 12 % margin;
  - transformer flux;
  - output ripple;
  - the peak-current-mode loop at all line, load and opto-CTR corners;
  - the load step, protection thresholds and the RCD clamp equilibrium;
  - component stresses and the heatsink thermal model.
- **Netlist intent.** [gen/intent.json](../pcb/gen/intent.json) lists the intended nets. `tools/kicad/scripts/check_netlist.py`
  compares KiCad's netlist with it: 92 intended nets, 0 differences.
- **KiCad's own checks:** ERC, and DRC with schematic parity. The design rules ([pcb.kicad_dru](../pcb/pcb.kicad_dru)) are:
  - 3 mm clearance and creepage between any primary and any secondary net class;
  - switch-node keep-aways;
  - power-copper spacing;
  - JLC manufacturing limits.
- **A rule self-test.** A primary/secondary violation is injected into a copy of the board, and DRC has to catch it. This
  was added after the layout review showed that the rules file had not been loading at all (§6).
- **Extra scripted checks:**
  - exact primary-to-secondary copper distance on every layer ([iso_check.py](../pcb/gen/iso_check.py));
  - foreign tracks inside power pours ([pour_intrusions.py](../pcb/gen/pour_intrusions.py));
  - ground-fill fragments without a via ([frag_check.py](../pcb/gen/frag_check.py));
  - via counts at the high-current points.
- **Looking at pictures.** The agent rendered every critical area as a zoomed, net-coloured image
  ([zv_dump.py](../pcb/gen/zv_dump.py), [zv_plot.py](../pcb/gen/zv_plot.py)) and looked at it. Most layout bugs below
  were found this way.
- **Three independent reviews** with P1/P2/P3 findings. Every finding was either fixed or accepted with a reason. See the
  "Resolution" section of [LAYOUT_REVIEW.md](../LAYOUT_REVIEW.md) and the plan's review log.

## 6. Mistakes, and who found them

"Self" means the coordinator found it, from a number, a DRC report or a rendered picture.

| Stage | Mistake | Found by | Fix |
|---|---|---|---|
| Plan | The RCD clamp could not hold the 150 V SR FETs below their rating at high line (≈ 155–160 V) | Plan + schematic review (P1) | Clamp resistance lowered to 3 × 1 k 2 W, clamp ≈ 117 V at 32 V; 150 V FETs kept, because 200 V parts lose more to Qrr |
| Plan | Efficiency 96 % was optimistic: 1.5–3 W of losses were missing | Plan review (P2) | Loss items added (CT, clamp, input ESR, T1 extras) + 12 % margin: 95.4–95.8 % |
| Plan | Thermal estimate (1.8 K/W) optimistic; capacitor life too short for 24/7 at 90 °C | Plan / schematic review (P2) | Heatsink model 2.1 K/W (review estimate 2.5–3.5); all electrolytics 10 000 h at 105 °C |
| Schematic | RC dampers at twice their power rating, and ineffective | Schematic review (P1) | DNP; later 2512 / 1206 pads for a real 18 Ω / 1 nF damper |
| Schematic | Feedback opto could source > 10 mA into COMP (abs max) and pull REF down | Schematic review (P1) | R57 470 Ω in the opto collector |
| Schematic | The two driver VCCI supplies overloaded the controller's 5 V REF | Schematic review (P2) | Separate HT7550 5 V LDO (V5P) |
| Schematic | Bias inductors saturating at start-up (LM5017 current limit); CJ431 rated only to 85 °C; CT rectifier diodes under-rated | Schematic review (P2) | LM5019 (lower current limit); TL432BQ (125 °C); BAT54S |
| Layout | **Freerouting ignores the "power" layer type** and routed 590 mm of signals on the In1 ground plane | Self (layer statistics) | In1 removed from the router's DSN altogether |
| Layout | A wire keep-out on In1 also blocked every via; the router silently produced a single-layer board | Self (0 vias in the session file) | As above |
| Layout | **Freerouting routes other nets through DSN "plane" areas.** BST2 and REF5 cut the HS2 switch-node pour between Q3 and Q4 | Self (rendered picture) | Every power pour becomes a track/via keep-out in the router copy; intrusion check added (0 left) |
| Layout | **The leg-2 VIN pour (Q3 drain, C8–C11) had no vias, so half the bridge had no input connection.** DRC reported it only as an "unconnected zone" | Self (rendered picture) | Pour enlarged for two via rows, plus a 3.4 mm VIN strip on F.Cu along the board edge |
| Layout | Parts above the LM5046 were not in pin order, so the 0.5 mm-pitch escapes crossed and 3–5 nets were unroutable in every run | Self | Top band re-placed in pin order; pre-routed Kelvin and VIN escapes |
| Layout | The agent concluded that custom rules cannot lower a net-class clearance. That was wrong: it was an artefact of the broken rules file below | Self, after the rules were fixed | 0.15 mm fan-out rule for the QFN |
| Layout | **The project rules file never loaded** (an `=~` operator KiCad does not have). kicad-cli dropped every custom rule without a warning, so "DRC 0 errors" had checked no isolation, keep-away or JLC rule. The isolation rules were also ordered so that a later rule would have overridden them | **Layout review (P1)** | Syntax fixed, rules reordered (isolation last), rule self-test added; 52 hidden violations then fixed or reclassified |
| Layout | All 4.8 A of VO1 reached L4 through one 0.2 mm via | Layout review (P1) | Enlarged pour, 15 × 0.6/0.3 vias |
| Layout | Clamp capacitor turned the wrong way (CLMP detour through In2); clamp resistors without heat copper | Layout review (P2) | Re-oriented; straight 2 mm F.Cu chain |
| Layout | Switch-node pours copied to B.Cu faced the floating heatsink: a primary↔secondary common-mode coupling path | Layout review (P2/P3) | Switch-node copies removed; FETs cool through their static-net pads |
| Layout | Copper under the T1 ferrite core (conductive core across the barrier), B copper close to the heatsink edge | Layout review (P2) | F.Cu keep-out under the core, Kapton; 1.5 mm B.Cu edge frame |
| Layout | COMP routed on In2 right next to the HS2 Kelvin run | Self, once the rules worked | In2 keep-out bands along the Kelvin runs |
| Process | A placement edit dropped C17; the pipeline then ran on a stale board because `| tail` hid the error | Self (absurd DRC) | `pipefail`, outputs tested |
| Process | The finishing DRC ran without the rules file next to the board, so it looked cleaner than it was | Self | Rules copied next to every intermediate board |
| Process | A via-merge cleanup moved track ends without checking clearance | Self (new DRC errors) | Merge only overlapping drills |

The pattern from the first run repeated: **the most serious error was a check that silently checked nothing.** In run 1
an unconditional rule overrode the net classes; here the whole rules file was ignored. Both times only an independent
reviewer, who asked whether a stated number was really on the board, found it.

## 7. Decisions the agent made on its own

See [PLAN.md §2 and §10](../PLAN.md). A human engineer might have decided these differently:

- **PSFB with a full-bridge SR** rather than centre-tap. It costs 2 more FETs and 2 isolated drivers, but avoids 250 V SR
  parts.
- **PL300-103L in reverse.** It is an off-the-shelf part, as the brief asked, but its 1500 Vrms rating is exactly the
  spec, with no margin.
- **150 V SR FETs with an RCD clamp at ≈ 117 V** (78 % of rating) instead of 200 V parts.
- **No shim inductor.** ZVS is expected only above about half load.
- **A finned heatsink under the board.** Natural convection, as specified, with a 1 mm gap pad. This forced the
  floating-heatsink isolation measures.
- **No switch-node copper on B.Cu**, trading FET heat paths for less common-mode noise.
- **Accepted review items:**
  - bootstrap caps at the FETs;
  - SR driver bypass caps 6 mm from the pins;
  - no test points.

## 8. What worked, and what did not

**Worked well**
- **Generators instead of hand edits.** The schematic regenerates identically (only UUIDs differ). The board is rebuilt
  from scripts: every review fix was a generator change followed by a re-run.
- **Rendering and looking.** The two worst layout bugs (half the bridge unconnected, a switch node cut by signal tracks)
  were visible in a picture long before any rule caught them.
- **A small custom A\* router with rip-up and "drop a via" targets** closed what Freerouting left, including the
  LM5046 fan-out.
- **Independent reviewers**, again.

**Did not work so well**
- **Freerouting.**
  - It ignores layer types and routes through plane areas.
  - It stops on stagnation.
  - Its result changes chaotically with tiny input changes: one moved resistor could turn 6 leftovers into 30.
  - The final board needed a handful of one-off A\* jobs and one hand-placed via (`pcb/gen/route_fixups/`). The board
    pipeline is therefore *reproducible in method*, but not bit-for-bit like the first run.
- **Trusting a clean DRC.** For about two hours of layout work, "0 errors" meant nothing, because the rules file did not
  load.
- **Usage and context limits.** One 22-hour usage stop and one context compaction.
- **Placement density.** The first controller placement looked compact but could not be routed. It took three
  re-placements, and the board grew from the planned 100 × 72 mm to 114 × 80 mm.

**Not possible for the agent at all**
- Building, measuring or testing anything: ZVS, ringing, loop response, temperatures, EMC, hipot.
- Holding the real PL300, XT60 or XT30 against a 1:1 printout to confirm a footprint.
- Checking part rotations in JLC's assembly preview.

## 9. What a human still has to do

1. Read the design. The human's own review is the last check, and it had not happened when this repository was
   prepared.
2. Print the T1 (PL300), L3, J1 and J2 footprints 1:1 and compare them with the real parts.
3. Order, check the JLC placement preview, and assemble T1 / L3 (consigned or hot plate).
4. Bring the board up following the bench list in [PLAN.md §11](../PLAN.md#11-bench-verification-list), from a
   current-limited supply, starting at low input voltage and light load.
5. Hipot with the heatsink fitted. T1 is rated exactly 1500 Vrms.

## 10. Numbers

| Item | Count |
|---|---|
| Human messages | 3 with content (brief, input-range correction, repository request), plus 2 × "continue" |
| Questions the agent asked the human | 0 |
| Sub-agents started | 6 (2 research, 2 verification, 2 reviews; one stopped by a rate limit) |
| Review findings rated P1 | 6: 1 plan, 3 schematic, 2 layout; all fixed |
| Schematic | 5 sheets, 165 symbols, 108 nets; ERC 0; netlist vs intent: 0 differences |
| Board | 114 × 80 mm, 4 layers, 153 assembled parts + 4 hand-fit, 739 track segments (5 % off 45°), 996 vias, 38 copper zones |
| DRC (with the project rules) | 0 errors, 0 unconnected, 0 parity |
| Isolation (measured in the layout) | ≥ 3.000 mm copper-to-copper on every layer |
| Calculated efficiency | 95.8 / 95.7 / 95.4 % at 20 / 24 / 32 V, 240 W |
