# 48V_Supply2 layout notes

Board: `pcb.kicad_pcb`, 114 × 80 mm, 4 layers (JLC 1.6 mm, 2 oz outer / 1 oz inner), every assembled part on top.

**Status** (after the layout review rework, see [LAYOUT_REVIEW.md](../LAYOUT_REVIEW.md) "Resolution"):
- DRC with the full project rules: 0 errors, 0 unconnected, schematic parity clean, ERC clean.
- The only warnings are 4 "footprint differs from library": silk moved to F.Fab, see Silkscreen.
- Rule self-test: an injected P↔S violation is caught by the isolation clearance and creepage rules.

## Layers

| Layer | Content |
|---|---|
| F.Cu | parts, power pours `PWR_<net>` (priorities 3–6), PGND / SGND background fill (priority 0) |
| In1.Cu | solid PGND (x < 55.5) / SGND (x > 58.5) planes. **No routing**: In1 is removed from the autorouter's DSN |
| In2.Cu | VIN (primary) / VO1 (secondary) planes, plus signal routing where F/B are full, including the pre-routed HS1/HS2 Kelvin returns |
| B.Cu | copies of the **static** F.Cu pours only (`PWRB_` VIN, VIN_F, VIN_RAW, PGND, SGND, VO1, VOUT: heat into the gap pad), PGND / SGND fill, short signal links. No switch-node copper faces the floating heatsink. 1.5 mm copper-free frame along the edge |

Rule areas:
- `KO_T1CORE`: F.Cu copper-free under the T1 ferrite core.
- `KO_BEDGE`: B.Cu edge frame.
- `KO_SLIVER`: no fill between the VIN, PGND and HS1 pours at Q2.
- `U1_FANOUT`: a named area around the LM5046. It restricts nothing; the rules use it.

Isolation: a 3 mm copper-free rule area at x 55.5–58.5 on every layer. The measured P↔S minimum is 3.000 mm on each
layer (`gen/iso_check.py`).

## How the board is built (re-runnable, KiCad closed)

All of this runs from `pcb/` through `~/.claude/skills/kicad/scripts/kpy`.

1. `gen/sch_gen.py` builds the schematic, `gen/intent.json` and `gen/parts.json`. `gen/build_board.py` makes the
   unplaced board (offline F8).
2. `gen/place.py built.kicad_pcb route_job/stage1/stage1.kicad_pcb` adds:
   - placement (`gen/placement.py`), outline, isolation and hole keep-outs, stack-up;
   - zones (`gen/copper.py`: `PLANES`, `POWER`);
   - exposed-pad vias (`copper.ep_vias`);
   - **pre-routes** (`copper.PREROUTES`):
     - the LM5046 Kelvin escapes and the In2 Kelvin runs;
     - the VIN-pin and VCC links;
     - the UCC21222 VSSA links on B.Cu;
     - the LM74700 VIN_F stub;
     - the RCD clamp chain;
     - the plane escapes for R7/R8, C25, U5, U6 and U7.
3. `gen/router_copy.py` makes the Freerouting input:
   - planes removed;
   - every `PWR_*` pour turned into a track/via keep-out on F and B, because Freerouting otherwise routes through pours;
   - keep-out squares around the noisy pre-route vias, and keep-out bands along the In2 Kelvin runs (so COMP / REF5
     keep 0.4 mm);
   - In1 deleted from the DSN;
   - plane nets (PGND, SGND, VIN, VO1) stripped.
4. Freerouting 2.5 (headless, `-mp 80`).
5. `gen/post.py stage1 out.ses s2` does the rest:
   - imports the SES and turns its F–B "buried" vias into through vias;
   - removes vias whose tracks are all on one layer;
   - widens tracks to 0.2 mm, except the 0.15 mm LM5046 fan-out;
   - adds the B.Cu copies of the static pours;
   - places via arrays in the static pours (0.6/0.3, 1.2 mm grid) and ground stitching (0.45/0.2, 2.5 mm grid);
   - adds stub vias for plane-net pads and gives every ground-fill fragment a via.
6. Leftover links go through `gen/miniroute2.py`, a grid A* router on F/In2/B with rip-up and a "drop a via" target.
   Its jobs come from the DRC unconnected list (`gen/autojobs.py`).
7. Finishing:
   - `gen/refill.py` refills and stitches;
   - `gen/fixclear.py` narrows tracks that miss clearance by < 0.03 mm (Freerouting rounding);
   - `gen/cleanup.py` merges near-duplicate vias and drops isolated B copies;
   - `gen/silk.py` does the silkscreen;
   - `gen/install.py` escapes `/` in auto net names as `{slash}`, to match the schematic netlist.

**Driver:** `gen/make_board.sh` runs all of the above and copies the result to `pcb.kicad_pcb` only when DRC is clean
(0 errors, 0 unconnected). `EXPORT=1` also writes `jlcpcb/` and the layer images in `plots/`. A full run takes about
6 minutes. After manual leftover routing on `route_job/stage2/s3.kicad_pcb`, `gen/finish_board.sh` does the last steps.

**Variance:** Freerouting's result changes with every input change. Expect 0–3 leftovers that the automatic passes cannot close. On the
current board these needed one-off A* jobs (`gen/route_fixups/jobs*.json`, coordinates in KiCad mm = board mm + 100) and one hand-placed PGND via between U6's GND pins,
which is now in `PREROUTES`.

**Rules** (`pcb.kicad_dru`): later rules win in KiCad, so the order is:
1. JLC template;
2. power ↔ power/ground 0.3 mm;
3. U1 fan-out 0.15 mm;
4. secondary switch nodes 0.4 mm;
5. primary switch nodes 0.4 mm from the sensitive nets;
6. ISOLATION (clearance, creepage and hole clearance 3.0 mm) last.

The file must parse: kicad-cli silently ignores a broken rules file. Run the self-test after edits by injecting a P↔S
track into a copy of the board.

## Key layout decisions

- **Bridge:**
  - Q1/Q2 (leg 1) and Q3/Q4 (leg 2) sit next to T1's primary pins.
  - 8 × 10 µF 1210 sit directly at the drains, on F pours with via arrays to the In2 VIN plane and the In1 PGND plane.
  - Leg 2 gets VIN on F through a 3.4 mm strip along the left board edge (upper VIN pour → C2 (+) → leg-2 pour), so it
    does not depend on In2, which carries signals under the bridge.
- **Switch nodes:**
  - HS1 / HS2 / T1P_B / SEC_A / SEC_B / VRECT are solid pours with no foreign tracks: the router copy treats them as
    keep-outs, and `gen/pour_intrusions.py` reports 0.
  - Other nets keep 0.4 mm from them.
- **LM5046 (U1):**
  - The top-band parts follow the pin order (CS, RAMP, OTP, UVLO, VIN, HS1, HO1): CS parts and R12 on the left, the
    mirrored UVLO/OVP ladder in the middle, the R7/C19 VIN filter on the right.
  - VCC cap C26 has its VCC pad facing pin 17.
  - EP: 2 × 2 thermal vias, and pins 5 and 18 tied to the EP.
  - The HS1 and HS2 Kelvin returns leave the pin straight to a via and run on In2 to vias inside the HS1/HS2 pours,
    next to the Q1/Q3 source pins.
- **SR drivers U5/U6:** they straddle the barrier with inputs on the primary side and outputs on the secondary side.
  VSSA (pin 14) runs on B.Cu to the bootstrap cap and the SEC_A/SEC_B pour, because the cap's VSSA pad faces away from
  the pin.
- **Secondary:**
  - SR FETs Q5–Q8 sit on SEC_A / SEC_B / VRECT / SGND pours right at T1's secondary pins.
  - The clamp (D10, C42, R40/R41/R58) sits between VRECT and VO1.
  - L3 is top right; the VO1 MLCC bank and C49/C50 sit at the L3 output; then L4, C51–C53 and J2.
- **RCD clamp:** D10 → C42 (horizontal; SGND pad on its own via) → R40 → R41 → R58 → VO1. It is a straight column on
  F with 2 mm links, which act as the resistors' heat copper.
- **L4 input:** an enlarged VO1 pour with 15 × 0.6/0.3 vias to the In2 VO1 plane. All 4.8 A pass here.
- **Bias bucks:** L1 / L5 sit next to the SW pins, and the U3 feedback divider is at U3.
- **T1:** no F.Cu under the ferrite core. Kapton under the core at assembly.
- **Holes:** H1–H4 are M3 NPTH with a 4 mm copper keep-out, so the heatsink screws float.

## Probe points (no test points on the board)

| Signal | Where |
|---|---|
| VIN / PGND | C4–C7 pads (top row VIN, bottom row PGND) |
| HS1 / HS2 (switch nodes) | Q2 drain tab / Q4 drain tab; reference PGND at the C4–C11 PGND pads |
| CS | C20 pad 1 (above-left of U1) |
| COMP | U8 pin 3 (barrier, below T1) |
| SS / SSSR / RES | C23 pad 1 (17.4, 46) / C24 pad 1 / C22 pad 1 |
| VCC (LM5046) | C26 pad 1 (top pad, faces U1 pin 17) |
| SR gates | R28/R29 (leg A), R32/R33 (leg B), driver side |
| VRECT (SR node) | C42 pad / D10 anode; reference SGND at the Q6/Q8 sources |
| VO1 / VOUT | C43–C48 / C51–C52 pads; ripple at J2 with a ground spring |
| VB12 / VCC12 | C59 / C17 |

## Assembly notes

- JLC SMT, top side only. Use `jlcpcb/pcb_BOM_JLC.csv` + `pcb_CPL_JLC.csv`, and check the rotations in JLC's
  preview for U1 (QFN pin 1), the SOT-23 / SOT-23-6 parts and the diodes.
- Fitted by hand after SMT: T1 (PL300-103L, hot-air or iron with a large tip; the SMD pads are large), L3, J1, J2.
  Put Kapton under the T1 core where it spans the barrier.
- DNP: R36/C40, R39/C41 (SR RC dampers, 2512 18 Ω 1 W + 1206 1 nF C0G). Fit them only if the SR ring needs damping
  (bench item 3); each one then dissipates ≈ 0.9 W at 32 V.
- Heatsink: 1 mm gap pad cut from `mech/heatsink.scad` with `part = "pad"`. M3 screws with nylon shoulder washers,
  ≤ 0.4 Nm.

## Silkscreen

- No reference designators: they are on F.Fab.
- Connector names and +/- marks (top and bottom).
- PRI / SEC labels, plus a dashed barrier outline inside the 3 mm strip on both sides.
- "ISOLATION 1500 VAC" on the bottom.
- Board name, and the M3 washer note.
- Footprint silk that would print on another part's pad or off the board edge is moved to F.Fab, which is what causes
  the 4 "footprint differs from library" warnings.
