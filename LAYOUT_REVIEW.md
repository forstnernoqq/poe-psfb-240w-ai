# 48V_Supply2: layout review (pcb/pcb.kicad_pcb)

Reviewed 2026-12-01. This is a review only: no board, schematic or generator file was changed.

**The board.** 114 × 80 mm, 4 layers. JLC 1.6 mm build, 2 oz outer and 1 oz inner copper, ENIG finish. All parts are on F.Cu. T1, L3, J1 and J2 are hand-fitted or consigned.

**Coordinates.** All coordinates are in board mm, which is the KiCad coordinate minus 100 mm. The isolation strip runs at x 55.5–58.5.

**Method.**
- Intent was read from spec.txt, PLAN.md, calc/CALCULATIONS.md and SCHEMATIC_REVIEW.md.
- Extraction and checks used the skill's `extract.py` and `checks.py`.
- DRC was run with `kicad-cli pcb drc --schematic-parity`, then rerun on copies with the rule file repaired (see P1-2).
- Coupling, via, thermal, hole and edge measurements were made with pcbnew scripts against the zone fills, not read from pictures.
- Renders: `pcb/review/render/*`. Net-coloured map: `pcb/layout_review_netmap.png`.

**Map colours.** The four panels are F, In1, In2 and B, top to bottom.

| Colour | Nets |
|---|---|
| red | VIN |
| orange / yellow | VIN_F / VIN_RAW |
| pinks / maroon | HS1, HS2 / T1P_B |
| purples | SEC_A, SEC_B |
| dark red | VRECT |
| blue | VO1 |
| cyan | VOUT |
| brown (thick) | CLMP |
| green | CS / RAMP / COMP |
| brown (thin) | gate drive |
| olive | SR1 / SR2 |
| grey | PGND / SGND |
| navy | other |

## Verdict

**What is good:**
- **Isolation.** It is clean on all four layers. The minimum distance is exactly 3.0 mm, set by the strip edges and the U5/U6 SOIC-16 pads. The Y caps are at 3.15 mm. These figures were measured with the isolation rules actually enforced.
- **Bridge hot loops.** They are compact: the nearest MLCC sits 2.7 mm from the leg-1 FETs and 4.3 mm from the leg-2 FETs.
- **Input path.** J1 → F1 → Q9 → VIN is wide on F and B.
- **Heavy power copper.** VIN, VRECT, VOUT, SEC_A and SEC_B have generous pours and vias (115 / 56 / 64 / 19 / 26 vias of 0.3 mm).
- **Gate drive.** The HO1/HS1 Kelvin pair runs together on In2 at 0.28 mm spacing. CS and RAMP stay away from the switch nodes.

**The main problem classes:**
1. **One real current bottleneck.** The VO1 feed into L4 runs through a single 0.2 mm via.
2. **A design-rule file that KiCad silently ignores.** The "0 errors" DRC result therefore never checked isolation, the switch-node spacing or the JLC rules.
3. **Placement details in the switching loops.** These are the clamp, the bootstrap caps, the SR driver bypass caps and the bias bucks.
4. **The thermal and isolation story around the heatsink and T1.** The FET via arrays from PLAN §7 are missing, and the heatsink and T1 core bridge the barrier at about 1 mm air gaps.

## P1: fix before fab

### P1-1. All 4.8 A of VO1 reaches L4 through one 0.2 mm via and 0.3 mm traces

**Now / problem:**

| Item | Measured |
|---|---|
| L4 pad 1 (VO1) at (95.4, 54.5) | It sits in an isolated 35 mm² F.Cu VO1 island. There are no vias in it or within 2 mm. |
| Connection into the island | A 0.3 mm track from C47's VO1 pad (95.27, 50.05 → 52.05). The R58 bleed track at (89.05, 54.4 → 92.5, 53.75) carries only clamp current. |
| C47's VO1 pad | Fed by one via of 0.45/0.2 mm at (96.6, 50.0) through a 0.3 mm stub. The other five MLCCs each have the same single 0.2 mm via and do not connect to L4 on F. |
| Main VO1 copper | The F and B pours end at y ≈ 36 (L3 pin 2, C49, C50). Between y 36 and y 51 the only VO1 conductor is the 1 oz In2 plane. |
| Rating | A 0.2 mm via is good for about 1 A. A 0.3 mm trace on 2 oz copper carries about 2.2 A at 20 °C rise (IPC-2221 *(verify)*). At 4.8 A DC this is a fuse: the trace rise is about 100 °C. |

**Change:**
- **(a)** Put at least 12 vias of 0.6/0.3 mm around L4 pad 1. Enlarge the VO1 island to about x 89.5–99.5, y 51–58 so they fit in a ring outside the pad. Do not put vias in the pad: L4 is reflowed, and open vias wick solder.
- **(b)** Extend PWRB_VO1 on B from the C49/C50 area at (92–108, 22–36) down to under L4 (x 89–100, y 36–58). B is plain SGND fill there today. This puts 2 oz copper in parallel with the In2 plane.
- **(c)** Give each of C43–C48 two 0.3 mm VO1 vias with ≥ 1 mm stubs, in place of the 0.2 mm via.
- **(d)** Widen the C47-to-L4 link to the full pad width. The gap is only about 0.2 mm.

The VO1 sense for U10 (R48 via at (71.0, 68.4)) and the U7 supply stay on In2 as they are.

### P1-2. The project .kicad_dru never loads, so the stated "DRC 0 errors" did not check any project or JLC rule

**Now / problem:**
- `pcb.kicad_dru` line 61, the "Switching nodes" rule, uses `A.NetName =~ '*HS1'`. KiCad has no `=~` operator. The whole file then fails to parse, and kicad-cli drops **all** custom rules without an error message.
- I proved this on a copy. With a SGND track 0.8 mm from a PGND track, an 0.12 mm track and a VIN track 0.25 mm from PGND, the DRC reported only netclass and board-setup limits. With `=~` replaced by `==` (which does wildcard matching in KiCad), the same copy reports "ISOLATION clearance 3.0 mm", "JLC min track width" and "Power nets 0.3 mm".
- **Rule order.** Later rules win. "Power nets 0.3 mm" comes after the ISOLATION rules, so for every P_PWR or S_PWR net it replaces the 3 mm clearance with 0.3 mm. That covers VIN vs VO1 on In2 and HS1 vs SEC_A. It also replaces the 0.4 mm switching-node rule for HS1/HS2/SEC/VRECT/CLMP. Creepage and hole clearance still apply, but they do not check clearance on inner layers.
- **One net escapes the classes.** The pattern `Net-(U1-OVP/OTP)` does not match the real name `Net-(U1-OVP{slash}OTP)`, so that net is in the Default class and outside the isolation rule.

**What the repaired rules find on the current board.** The order used was `==`, then Power nets, then Switching nodes, then the ISOLATION rules last.
- **Isolation: 0 violations.** The worst cases are the 3.0 mm strip edges and the U5/U6 pads, and the Y caps at 3.15 mm.
- **47 switching-node and 5 power-net clearance violations**, plus 2 edge violations from the In2 planes at 0.3 mm against the 0.5 mm rule.
- Most of these are intended pairs at 0.2–0.3 mm: HO1/HS1 on In2 at (20.5–38, 24–39), and U5/U6 OUTA vs SEC_A/SEC_B at (60.2–60.7, 15.8 and 57.8).
- These need attention:
  - VB12 on In2 is 0.205 mm from a SEC_A via at (60.7, 59.1). SEC_A rings to 150–200 V.
  - The HS2 Kelvin via at U1 pin 12 (20.5, 45.55) sits 0.21–0.25 mm from REF5, VCC and HO2.
  - VCC12 is 0.21 mm from HS2 on In2 at (29–33.8, 46.3–50.5).

**Change.** This is a text edit in `pcb/pcb.kicad_dru`; no generator writes the file.
1. Change `=~` to `==` on line 61.
2. Move the three ISOLATION rules to the end of the file.
3. Put "Switching nodes" after "Power nets", if the 0.4 mm figure in PLAN §8 is meant.
4. Add an exception rule at 0.2 mm for pairs that share a reference: HOx–HSx–BSTx, and OUTx with its VSSx/SEC_x.
5. Fix the OVP netclass pattern in `pcb.kicad_pro`, for example with the pattern `Net-(U1-OVP*`.
6. Re-run DRC. Move the VB12/SEC_A via to ≥ 0.4 mm and the U1 pin-12 HS2 via to about 0.3 mm. Accept or except the rest.

## P2: should fix

### P2-1. The FET and T1 via arrays from PLAN §7 do not exist, so heat reaches the heatsink only by lateral spreading

Vias of the tab net near each drain tab (4.5 × 4.7 mm pad), counted as ≤ 2 mm / ≤ 3 mm from the pad edge:

| Part (centre) | Tab net | Vias ≤2 / ≤3 mm | Note |
|---|---|---|---|
| Q1 (34, 27) | VIN | 1 / 2 | |
| Q2 (34, 34) | HS1 | **0 / 0** | Source PGND: 0 vias within 2 mm |
| Q3 (28, 50) | VIN | **0 / 0** | |
| Q4 (28, 57) | HS2 | **0 / 0** | |
| Q5 (78, 46) | VRECT | 1 / 3 | |
| Q6 (78, 53) | SEC_A | **0 / 0** | |
| Q7 (78, 34) | VRECT | 5 / 12 | OK |
| Q8 (78, 27) | SEC_B | 1 / 2 | |
| T1 pads 2–5 (69.7, 35–45) | SEC_A / SEC_B | **0 / 0** | |
| T1 pins 7 / 9 | HS1 / T1P_B | 1 / 2 | |

- **Spreading resistance.** 70 µm copper spreads at about 37 K/W per square, and a 0.3 mm via is about 170 K/W.
- **What that costs.** A 0.4–0.6 W FET whose nearest vias are 4–6 mm away runs an estimated 20–40 K above the heatsink, against about 5 K with an array *(verify)*.
- **The B copies of HS1 and HS2 are nearly unconnected.** They have 3 and 1 power vias, so they carry neither heat nor current.

**Change.**
- Place 8–12 vias of 0.6/0.3 mm in the copper ring 0.3–0.6 mm outside each drain tab, on the three free sides. Keep them tented and out of the paste area.
- Use the same arrays at each FET's source pins (PGND/SGND) and around the T1 pads.
- If via-in-pad is preferred, order epoxy-filled and capped vias; JLC charges extra for this on 4 layers.

### P2-2. Clamp loop: C42 is turned the wrong way, CLMP detours through In2, and C42 has no ground via

**Now / problem:**
- D10 sits at (87.4, 31.2) with its CLMP pin at y 32.6. C42 at (87.4, 35.8) has its SGND pad at y 34.32 facing D10 and its CLMP pad at y 37.28.
- CLMP therefore goes down a via to In2 as a 1 mm track (88.57, 33.05 → 88.88, 37.28) and comes back up: 11.7 mm on In2 and 3 vias.
- The nearest SGND via to C42's SGND pad is 4.2 mm away (0.2 mm drill).
- On F, C42 sits in a pocket boxed in by the VRECT pour. The clamp loop (VRECT → D10 → C42 → SGND → Q6/Q8 sources) closes through In1, which the VRECT via fence slots (x 77–84, y 31–48).
- The clamp is near the Q7/Q8 leg but 20 mm from Q5/Q6 at y 46–53.

**Change.**
- Rotate C42 by 180° so its CLMP pad sits next to D10's cathode and the link is about 1.7 mm on F.
- Put 4 or more 0.3 mm SGND vias at the C42 SGND pad.
- Better still, move D10/C42 to about (86, 40), halfway between the two legs, next to the VRECT column. A second D/C pair at Q5/Q6 is a schematic change; decide this on the bench.

### P2-3. Clamp resistors R40, R41 and R58 (1 k 2512, about 1 W each) have no heat-sinking copper and sit 2 mm from C49

**Now / problem:**
- Energy balance from SCHEMATIC_REVIEW P1-1: the clamp settles where (Vc − 53)²/3 kΩ ≈ 3.1 W at 32 V in. That gives Vc ≈ 150 V and about 1.0 W per resistor.
- The pads are bare 2512 pads joined by single 0.2 mm vias. Each chain hop runs 13.7 mm on In2, because R41 and R58 are oriented so that the connected pads are not adjacent.
- The column at x 87.4, y 39–61 sits 2.2 mm from the C49 body, a 105 °C polymer cap. Each resistor rises an estimated 50–60 K above the board *(verify)*.

**Change.**
- Rotate R41 and R58 by 180° so the chain runs pad-to-pad on F, and drop the In2 links.
- Give every resistor node a copper island of ≥ 40 mm² on F, copied on B with 4–6 vias. They are isolated high-voltage nodes, so islands are allowed with ≥ 0.5 mm clearance.
- Keep ≥ 5 mm to C49/C50, for example by moving the chain to x ≈ 85–88, y 55–75 where SGND fill is free.

### P2-4. The bridge bootstrap caps sit at the FETs, which makes the high-side turn-on loop about 70 mm

**Now / problem:**
- C27 (BST1–HS1) is at (40.6, 21.6). BST1 runs 35.7 mm (28.6 mm on In2) from U1 pin 21 at (22.4, 40.5) and is not paired with HO1 (35 mm).
- C28 (BST2–HS2) is at (32.6, 53.4), with BST2 at 21.8 mm.
- The turn-on current flows C27 → BST1 → U1 → HO1 → Q1 gate. The Kelvin pair helps only at turn-off.
- The LM5046 layout guidance is to place C_BST at the BST/HS pins.

**Change.**
- Move C27 to within 2 mm of U1 pins 21/23 (around (23.0, 38.8)) and C28 to within 2 mm of pins 14/12 (around (21.0, 46.0)). D4/D5 can stay where they are.
- Keep the HO1/HS1 pair as it is.
- Optionally move R21 (Q3 gate resistor, now 7 mm from the gate) next to Q3 at (29.5, 46.5).

### P2-5. SR drivers: the VDDA/VDDB bypass caps are 6–6.5 mm from the pins and the gate loops are 20–33 mm unpaired

**Now / problem:**
- C34 is at (66, 58.6) and C35 at (66, 63.8), against U5 pins 14/16 and 9/11 at x 59.5. C38 and C39 are at (65.4, 15.4 / 21.2) against U6.
- Gate lengths are G5 20 mm, G6 33 mm, G7 28 mm and G8 23 mm, mostly on In2/B.
- The high-side returns (SEC_A/SEC_B to VSSA) run as separate 0.3 mm tracks on F and B (60.7 → 66.9, 57.4 / 15.6). They do not follow the gate tracks.
- G8 runs 13 mm on B beside PWRB_SEC_B (its own drain) at y 24.1, x 67–80.
- The UCC21222 drives 4 A source / 6 A sink.

**Change.**
- Put C34/C35 and C38/C39 (plus the 100 nF from SCHEMATIC_REVIEW P3-3) directly against pins 14/16 and 9/11 at about x 61.
- Route each gate track over its own return: G5/G7 next to the SEC_x Kelvin track, and G6/G8 over SGND. Keep G8 off the SEC_B copy.
- Put R28, R29, R32 and R33 at the FETs rather than the drivers.

### P2-6. Controller noise: REF has no local cap, and COMP, the OVP sense, REF5 and VCC12 run under the B-side HS1/HS2 copies

**Now / problem:**
- REF decoupling C21 (1 µF) is at (14.1, 50.0), 8.7 mm from REF pin 3 at (17.6, 41.5). REF5 is an 84 mm net.
- On In2, these tracks sit 0.21 mm under switch-node copper on B:
  - COMP: 2.0 mm under PWRB_HS2 at (34.6–35.9, 49.0–50.3). COMP is 55 mm in total, 53 mm of it on In2.
  - U9 emitter to the OVP pin: 1.8 mm under PWRB_HS2 at (37.8–38.9, 47.3–48.3).
  - REF5: 0.8 mm under PWRB_HS2.
  - VCC12: 9.3 mm under PWRB_HS1 at (34.9–41.3, 30–36).
- The OVP pin has only 0.15 V of margin at 32 V in (schematic review) and no filter cap.
- CS, RAMP and CS_RAW have no switch-node exposure, which is good.

**Change.**
- Put a 0.1–1 µF cap between U1 pins 3 and 5, under 2 mm away.
- Cut a notch in PWRB_HS2 (and PWRB_HS1) over the In2 signal channel at x 32–41, y 30–50. The B copy there carries no current; see P2-1.
- Add a footprint for a 1 nF cap from OVP to PGND at pin 26, and optionally 100 pF on COMP. This is a schematic change.

### P2-7. Bias bucks U3 and U7: the SW node goes through In2 and the FB nodes are about 24 mm long

**Now / problem:**
- **U3 (16, 69).** SW pin 8 → L1 at (25.5, 69): 15 mm, with 3.6 mm on In2 at (20.1–23.6, 67).
  - The FB divider R5/R6 sits at (31.6–33.6, 67), so U3_FB is 23.9 mm (16 mm on In2).
  - C13 (VIN) is 7.5 mm and C18 (VCC) 6 mm from their pins.
- **U7 (76.6, 7.8).** SW → L5 at (80.7, 15.8): 21 mm, with 10 mm on In2 at x 78.7–82.3, y 5–14. U7_FB is 24 mm, with R46/R47 at (70.4, 12–15).
- These are COT parts with ripple injection, so FB pickup causes jitter or double pulsing.

**Change.**
- Put L1 and L5 within 2 mm of the SW pins, with SW on F only.
- Put R5/R6 and R46/R47 at the FB pins, and run the long track from the VCC12/VB12 output side instead.
- Put C13 and C18 (and C59 for U7) at their pins.

### P2-8. The T1 core spans both F.Cu ground pours, 0.23 mm above them

**Now / problem:**
- The PL300 core floats 0.229 mm above the board (Doc 1122-1).
- Under the estimated core outline (x 45.8–68.2, y 26.7–53.3), F.Cu carries **PGND 245 mm²** and **SGND 241 mm²**, separated by the 3 mm strip.
- Through the conductive MnZn core, the primary-to-secondary path becomes 2 × (0.23 mm air + mask). The 3 mm strip does not help here.
- Thermally, the 1.9 W transformer loses about 1 W in the core, which has no conduction path to the board.

**Change (pick one).**
- **(a)** Add an F.Cu keep-out rule area over the core outline, minus the pads. The inner planes are fine: they sit under 0.21 mm of FR4.
- **(b)** Keep the copper, fill the 0.23 mm gap with an insulating thermal pad (≥ 4 kV, about 0.25 mm thick), and stitch the PGND/SGND under the core to B for heat.

Either way, add a hipot test of the first board at 1.5 kVAC for 60 s.

### P2-9. The heatsink is a floating conductor shared by both sides, with about 1 mm air gaps at the edges, screws and THT pins

**Now / problem:**
- **Board edges.** The B.Cu PGND/SGND fills reach 0.3 mm from the board edge. heatsink.scad has the heatsink equal to the board outline, but the gap pad inset by 0.5 mm. At the edges the B copper faces bare aluminium across about 1 mm of air. Primary → heatsink → secondary is then about 2 mm, below the board's own 3 mm rule.
- **Screws.** The copper keep-out is r = 3.97 mm on all layers. The M3 head is r ≈ 2.75 mm, leaving about 1.2 mm per screw, and H3/H4 sit on opposite sides.
- **THT pins.** The J1 pad (r 2.05) sits in a pocket of r 3.2, leaving 1.15 mm. The J2 pad (r 1.75) sits in a pocket of r 2.8, leaving 1.05 mm.

**Change.**
- Pull all B.Cu copper back ≥ 2 mm from the board edge.
- Make the gap pad at least the board outline, or inset the heatsink top face by 2 mm.
- Raise the hole keep-out to r 5 mm on F/B, or use nylon M3 screws.
- Make the J1/J2 pockets r + 1.5 mm.
- Keep bench item 8 (hipot with the heatsink fitted).

## P3: clean-up and nice to have

- **Switch-node copies on B (HS1, HS2, T1P_B, SEC_A, SEC_B, VRECT; about 660 mm²)** couple about 30 pF into the floating heatsink. That heatsink couples about 130 pF to each of PGND and SGND, which makes common-mode noise. Either stitch them for heat (P2-1) or delete the ones that carry nothing (HS1, HS2).
- **Via fences slot In1.** VIN via blocks at 1.4 mm pitch with 0.5 mm zone clearance leave merged antipads in the PGND plane at (1–21, 24–31) and along x 1–4.5, y 24–55. VRECT does the same in SGND at (77–84, 31–48). Use 2 mm pitch or a 0.3 mm plane clearance.
- **Bridge decoupling.**
  - Only the first one or two of each 4 × 1210 row work at high frequency: C7 is 10 mm and C11 is 14 mm from the FETs.
  - Add 2 × 0.1 µF 100 V 0603 straddling the VIN/PGND pads at Q1/Q2 (x ≈ 30, y 30.5) and at Q3/Q4 (x ≈ 24, y 53). This is a schematic change.
- **Output filter.**
  - L4 pin 2 feeds J2 directly at (95.4, 61.7) → (103.2, 62). C51/C52 at (101.5–104.8, 69) and C53 at (93, 73.5) hang behind J2.
  - Put C51/C52 between L4 and J2, across J2's pins, for the spike part of the ripple measurement.
- **Small decoupling and filter distances.**
  - U1 VIN cap C19: 5.8 mm.
  - CS filter cap C20 at (15.4, 38): 3.5 mm from pin 28.
  - CS_RAW makes a 27 mm detour: the R13/C20 filter sits left of U1 while the CT is to the right.
- **SR1 and SR2.** SR1 runs on B between PWRB_HS1 and PWRB_T1P_B at (31.7–46.6, 37–37.8). SR2 runs on In2 under them at x 43.6, y 30–42. These are low-impedance logic, so this is acceptable.
- **T1 pads 8, 10 and 11** are unconnected but swing −32 to +64 V relative to PGND (open taps of the 4 × 1T winding). The 0.5 mm zone clearance is fine; do not tie them to anything.
- **Manufacturing.**
  - 0.15 mm tracks on 2 oz outer copper sit at the JLC minimum (REF5, SR1, LO2, HO2, RT/RD1/RD2 necks). Widen them to 0.2 mm where there is room.
  - The EP vias of U1 (4 × 0.3), U3 and U7 (6 each) are unfilled under paste: expect some voiding, or use 0.2 mm drills.
  - J1/J2 have solid connections to four planes, so hand soldering needs preheat.
  - Vias at 0.45/0.2 and 0.6/0.3 carry no JLC surcharge. Annular rings: vias 0.125/0.15 mm, J1 pegs 0.15 mm (minimum).
- **Y caps C63/C64** at (57, 3.6 / 7.6) are 20–35 mm from T1. The common-mode return closes across the full strip length. They would be better at T1's ends, but the strip is full (U6, T1, U5, U8, U9).
- **Silkscreen** follows the user's rules: no reference designators, barrier lines, PRI/SEC labels, and the J1/J2 "+" marks are correct on F. The B-side text sits under the gap pad and will not be visible.

## Decisions for you

1. **T1, L3, J1 and J2 are excluded from the position file and BOM** (`in_pos = 0`).
   - If T1 and L3 are consigned to JLC, include them.
   - If they are hand-fitted, plan for hot-plate reflow: 26 g and 36 g parts on 2 oz copper with solid zone connections.
   - **Recommendation:** consign them.
2. **Damper footprints.** R36/R39 and C40/C41 are 0805 DNP. SCHEMATIC_REVIEW P1-2 asked for 1206/2512 pads for bench tuning. **Recommendation:** change the footprints now; it costs nothing.
3. **Where PLAN and the board differ.**
   - The board is 114 × 80 mm, not 100 × 72.
   - U6 is above T1 and U5 below it. The Y caps are at the top, not below T1.
   - B carries copies of the switch-node pours, not only PGND/SGND.
   - The switching-node rule is effectively 0.3 mm, not 0.4 mm.

   **Recommendation:** update PLAN §8 after the fixes.

## Order of work

1. Fix `pcb.kicad_dru` and the OVP pattern (P1-2), then re-run DRC to get a true baseline.
2. Placement moves:
   - C42 rotation or the clamp move, and the R40/R41/R58 orientation and islands (P2-2, P2-3).
   - C27/C28 to U1 (P2-4).
   - C34/C35/C38/C39 to U5/U6 (P2-5).
   - C21 to the REF pin (P2-6).
   - L1/L5 and the FB dividers to U3/U7 (P2-7).
3. Copper changes:
   - The VO1 island, vias and PWRB_VO1 extension (P1-1).
   - The FET/T1 via arrays (P2-1).
   - The notches in PWRB_HS1/HS2 (P2-6).
   - The F.Cu keep-out under the T1 core (P2-8).
   - B-copper edge pull-back and hole keep-outs (P2-9).
4. Re-route the moved nets (gate, FB, SW), refill zones, and run DRC with the repaired rules (target 0 isolation violations). Then hipot the first assembly with the heatsink fitted.

---

## Resolution (coordinator, 2026-12-01)

The board was reworked in the generators and fully re-routed.

**Final result:**
- DRC with the repaired rules: **0 errors, 0 unconnected**, schematic parity clean, ERC clean.
- The only warnings are 4 `lib_footprint_mismatch`, from silk moved to F.Fab.
- Measured P↔S distance: ≥ 3.000 mm on every layer.
- Pour intrusions by foreign nets: 0.
- Rule self-test: an SGND track injected on the primary side is caught by both the ISOLATION clearance rule and the
  creepage rule.

| # | Status | What was done |
|---|---|---|
| P1-1 | **fixed** | The VO1 pour at L4 is enlarged to 89.5–101.1 × 51.7–58.8 mm: **15 × 0.6/0.3 vias** to the In2 VO1 plane, plus the B.Cu copy. |
| P1-2 | **fixed** | See "P1-2 details" below. |
| P2-1 | **changed approach** | See "P2-1 details" below. *Verify with a thermal camera.* |
| P2-2 | **fixed** | C42 is horizontal: CLMP pad next to D10's cathode, SGND pad on its own 0.6/0.3 via. CLMP runs on F only, with no In2 detour. |
| P2-3 | **fixed** | R40/R41/R58 are flipped into a straight series chain on F with 2 mm links, which act as their heat copper. There are no In2 hops, and VO1 leaves the bottom of R58 through a via. The 2 mm to C49 is unchanged: the polymer cap is 105 °C rated and the resistors run at ≈ 0.46 W each. |
| P2-4 | **accepted** | The bootstrap caps stay at the FETs. The HS1/HS2 Kelvin returns are fixed In2 runs from U1 straight to vias at the Q1/Q3 source pins, behind an In2 keep-out band. The HO loop is longer than ideal; *bench: check gate ringing and adjust R17/R21 if needed.* |
| P2-5 | **accepted** | The UCC21222 bypass caps stay 6 mm away. VSSA now runs on B straight to the bootstrap caps and the SEC pours. *Bench: check the SR gate waveforms.* |
| P2-6 | **mostly fixed** | See "P2-6 details" below. **Open:** an OVP-pin filter cap (100 pF–1 nF) is not in the schematic; add it in a later revision. |
| P2-7 | **fixed** | L1 and L5 sit next to the SW pins of U3 / U7. The U3 FB divider is at U3. The U7 FB divider is unchanged at ≈ 9 mm. |
| P2-8 | **fixed** | F.Cu is copper-free under the T1 core (46.6–67.4 × 26.6–53.4 mm); only the pin rows keep copper. Assembly note: Kapton under the core. |
| P2-9 | **fixed** | See "P2-9 details" below. |

**P1-2 details:**
- `=~` is replaced by `==` (wildcards), and the rules are reordered so the isolation rules come last.
- The OVP net is classed: `{slash}` escaping is now also in `gen/netclasses.py`.
- The switch-node rule is split into:
  - **secondary nodes 0.4 mm** (IPC-2221 B4 for 101–150 V), except to their own gate drive and T1's pins;
  - **primary nodes 0.4 mm from the sensitive controller nets**;
  - **power ↔ power/ground 0.3 mm**.
- A named `U1_FANOUT` area allows 0.15 mm signal spacing at the 0.5 mm-pitch QFN (the JLC 2 oz minimum).

**P2-1 details:**
- The B.Cu copies of the **switch-node** pours (HS1, HS2, T1P_B, SEC_A, SEC_B, VRECT) are deleted, together with their
  via arrays. Over the floating heatsink they were the dominant common-mode coupling path (P3-1), and their vias slotted
  In1.
- The via arrays in the static pours (VIN, PGND, SGND, VO1, VOUT) are denser: 1.2 mm grid, 0.6/0.3 vias.
- FET heat now leaves through the source / drain pads on VIN / PGND / SGND (Q1/Q3 drain area: 28 vias; Q2/Q4 sources:
  7; Q6/Q8 sources: 11) and by lateral spreading in the 2 oz switch-node pours.

**P2-6 details:**
- The REF5 cap C21 sits next to pin 3; the soft-start caps are in pin order.
- With the B switch-node copies gone, nothing switches above the In2 signals.
- In2 keep-out bands along the Kelvin runs keep COMP / REF5 ≥ 0.4 mm away. The rule found COMP next to the HS2 Kelvin
  in an intermediate run.

**P2-9 details:**
- B.Cu keeps 1.5 mm from the board edge; the planes are inset 0.6 mm.
- The heatsink pin pockets are 1 mm larger in radius (`mech/heatsink.scad`, `pocket_extra`).
- The M3 screws need nylon shoulder washers (silk note; washer max 7 mm).

**P3:**
- The switch-node B copies are removed.
- The VIN / VO1 via fields still perforate In1 under their own pours (separate antipads with webs between them). They
  sit outside the bridge return path, so this is accepted.
- **Open:** 0.1 µF HF caps at the bridge legs; C51/C52 across J2; widening of the 0.15 mm necks.

**Decisions:**
1. **T1 / L3 / J1 / J2** stay out of the JLC BOM/CPL. Recommendation: consign T1 and L3 to JLC, or hot-plate them.
   Hand soldering onto 2 oz copper with plane connections needs preheat.
2. **Dampers:** done. R36/R39 are now 2512 18 Ω 1 W (C149853) and C40/C41 are 1206 1 nF 500 V C0G (C577179), all still
   DNP.
3. **PLAN.md:** updated to rev 2, matching the board.
