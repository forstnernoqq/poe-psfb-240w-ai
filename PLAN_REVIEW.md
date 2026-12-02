# 48V_Supply2 – independent plan review (PLAN.md rev 1, calc/CALCULATIONS.md, design_calc.py)

Reviewer: independent power-electronics review, 2026-12-01. Scope: topology, T1 (PL300-103L reverse), loss model, loop,
protections, SR timing, thermal, stack-up/rules, placement, cost. Schematic-level findings are in SCHEMATIC_REVIEW.md.
Scratch calculations: `scratch/review/clamp.py`.

## Verdict

The concept is sound and buildable: PSFB with LM5046, the PL300-103L used in reverse (2T : N1‖N2 7T), full-bridge SR on
UCC21222 with DT = VCCI, and peak-current mode through a CT are all used correctly. The dot polarity and the SR1 = HO1/LO2
assignment are right, and the volt-seconds (Bpk ≈ 106 mT) are comfortable.
**One item will fail at high line:** the 150 V SR FETs with a 20 kΩ RCD clamp cannot hold the rectifier ringing below
150 V at 32 V input (112 V plateau, Vclamp ≈ 150–200 V by energy balance). The 96 % figure is optimistic; expect
**94.5–95.5 % at 24 V and 94–95 % at 32 V**, which still meets the target but with little margin. The thermal estimate
(board ≈ 80 °C) is also optimistic. With 60 °C ambient and 24/7 PSE duty, capacitor life and the CJ431 rating
(85 °C max) become real issues.

## Findings

### P1 – must fix

**P1-1 SR voltage stress: the RCD clamp cannot keep Q5–Q8 below 150 V at high line.**
- Location: PLAN §0/§8 "Component stresses"; calc `losses()` line 195 (fixed 0.35 W × (Vrect/84)² clamp model);
  secondary sheet D10/C42/R40+R41 (sch_gen.py 477–486).
- Evidence: when a diagonal takes over, the two blocking SR FETs plus the dampers and the winding (C ≈ 0.8–2 nF:
  2 × Co(er) BSC074N15NS5 (Qoss 116 nC @ 75 V, DS p.7) + 100 pF damper + winding) charge resonantly through the
  secondary-referred leakage (35 nH × 3.5² ≈ 0.43 µH). The undamped overshoot heads for 2·Vrect, and the ringing energy
  is ½·C·Vrect² per commutation, independent of Llk: 1.2 nF × 112² × 208 kHz ≈ 3.1 W at 32 V.
  The energy balance of the RCD (absorbed energy = Vc·(Vc − VO1)/R) gives (`scratch/review/clamp.py`):

  | Vin | Vrect | Vclamp, R = 20 k (as drawn) | Vclamp, R = 5 k | Vclamp, R = 2 k (5.7 W in R) |
  |---|---|---|---|---|
  | 24 V | 84 V | 154–162 V | 133–148 V | 116–133 V |
  | 32 V | 112 V | 204–215 V | 173–195 V | 150–173 V |
  | 35.1 V (OVP nominal) | 123 V | 223–235 V | 189–213 V | 163–189 V |

  Real damping (Rds, AC copper, the 10 Ω dampers) lowers these numbers, but even a 50 % overshoot gives 168 V at 32 V.
  The 150 V rating is only 1.34 × the plateau. The OVP tolerance (33.2–37.1 V, LM5046 DS §6.5 VOVP 1.18–1.32 V) raises
  the plateau to 130 V before the converter stops. D10 (US1DW, 200 V) is also under-rated for Vclamp above 150 V.
- Fix (pick one, then verify on the bench):
  (a) **200 V SR FETs** (e.g. BSC220N20NSFD, already in research/; +≈1.0 W conduction at 4.8 A, i.e. −0.4 % η), with
  the RCD set to ≈170 V at 32 V (R40+R41 = 2 × 2.2 k in 2512, ≈3 W). D10 → 600 V ultrafast (ES1J / US1J), C42 → 100 nF 250 V
  C0G or 2 × 47 nF 630 V.
  (b) Keep the 150 V FETs, but replace the RC-to-ground dampers with a properly sized RC across each SR leg
  (C ≈ 3 × node capacitance ≈ 2.2 nF, R ≈ Z0 ≈ 15–20 Ω). The cost is ≈ C·V²·f = 5.7 W at 32 V, so this is not
  acceptable.
  (c) Change the input window (cap Vin at 28 V) or the turns ratio (a custom 2:6 transformer). This changes the spec.
  Option (a) is recommended. Re-run the efficiency with the 200 V FET and add the clamp loss as a function of the
  energy above (≈ 1.2–2 W at 32 V).

### P2 – should fix

**P2-1 Efficiency model: ~1.5–3 W of losses are missing or optimistic; 96 % is not believable, 94.5–95.5 % is.**
- Location: calc/design_calc.py `losses()` 148–215; PLAN §0 table.
- Evidence (24 V, 240 W):
  - CT primary DCR is not modelled. PA1005: 0.75 mΩ (DS p.1) × 17.1² A = **+0.22 W**.
  - The CT burden is counted only during Deff (line 183), but the CT carries the full primary current in freewheel
    too: **+0.15 W**.
  - Input polymer ESR is not modelled (only MLCC ESR, line 211). Input ripple current
    Ip·√(D(1−D)) = 8.1 A rms; at 417 kHz roughly half of it flows in C1/C2 (ESR 35 mΩ each, C19270538 DS):
    **+0.25–0.3 W**.
  - T1 primary: Fr = 1.4 is assumed for 1-turn plates. Skin depth is 0.145 mm at 208 kHz, and the two unused plates
    (9–10, 10–11) sit open in the leakage field and carry eddy currents. Fr = 2–2.5 is more likely: **+0.3–0.8 W**.
  - SR ringing: ½·C·Vrect²·2f ≈ 1.76 W at 24 V (C = 1.2 nF), part of which the clamp returns to VO1. Net loss
    ≈ 1.0–1.3 W against 0.94 W modelled: **+0.1–0.4 W at 24 V, +0.5–1 W at 32 V**.
  - Gate drive: LM5046 VCC is ≈ 12.6 V (not 11.7 V; see the LM5017 ripple-injection offset in the schematic review),
    and Qg(sync) is up to 86 nC max (BSC016N06NS DS p.6). SR gates at ≈ 13 V take ≈ 52 nC: **+0.15–0.3 W**.
  - T1 core is slightly pessimistic. Coilcraft Doc 1280-3: Bpk = 5800·36.5 V·µs/(2 T) = 106 mT gives ≈ 0.6 W on the
    PL300 200 kHz curve against 0.86 W modelled: **−0.25 W**.
  - SR late turn-off reverse current (P2-3): **0–0.5 W**, unknown.
  - Net: +1.0 to +2.5 W on the 9.5 W base, so 11.5–13 W total at 24 V (η 94.9–95.4 %). At 32 V: 13–15 W (94.1–94.9 %).
- Fix: add these terms to the model and keep "≥ 94 %" as the claim; drop "96 %". Add a light-load row with
  lagging-leg hard switching. At 32 V, ZVS needs 4.2 µJ against 4.35 µJ available, so ZVS is lost below ~100 % load
  (≈ 2·Qoss·Vin·f ≈ 1 W).

**P2-2 Thermal: Rth 1.8 K/W is optimistic, the heat path from the FET tabs is not available as drawn, and capacitor
life at 24/7 duty is short.**
- Location: PLAN §7; calc §9 (lines 510–514).
- Evidence:
  - The calc uses h = 7.5 W/m²K over all fin area with 2.5 mm fin gaps and 20 mm fins. In natural convection the
    boundary layers merge at that spacing (optimum ≈ 6–8 mm for 20 mm fins), and fins facing down lose another
    ≈ 30 %. A realistic value is 2.5–3.5 K/W, which at 11.5–13 W gives ΔT ≈ 30–45 K and a **board at 90–105 °C**.
    The calc also uses a 105 × 60 mm heatsink while PLAN gives 100 × 72 mm.
  - The plan's via arrays from the FET tabs to a PGND/SGND bottom pour do not work for most FETs. The drain tabs of
    Q2/Q4 are HS1/HS2, Q5/Q7 are VRECT, and Q6/Q8 are SEC_A/SEC_B, all switching nodes. Only Q1/Q3 (VIN) and the
    sources can go to a quiet pour. Tab vias to switching-node islands under the gap pad couple capacitively to the
    floating heatsink, which spans the barrier.
  - T1 (≈ 1.5–2.5 W) and L3 (0.5–0.9 W) sink heat mostly to air through their tops. T1 is rated 125 °C.
  - Capacitor life at a 90 °C board: RVT C53 is 2000 h @ 105 °C, so ≈ 5.7 kh (0.65 year) at 90 °C by the 10 K rule.
    The polymers (2000 h @ 105 °C) last ≈ 11 kh (1.3 years) at 90 °C by the 20 K rule.
- Fix: orient the fins vertically with 6–8 mm pitch (or a 30–40 mm fin height), or add a small fan option. Put
  primary low-side and SR thermal vias on separate B.Cu islands per node and keep them minimal; spread heat through the
  source/PGND/SGND pins. Use 125 °C / ≥ 5000 h capacitors (e.g. 125 °C polymer, or MLCC-only at VOUT). Specify T1 and
  L3 case temperature limits for the bench test (thermocouple on the T1 core).

**P2-3 SR turn-off race: SR1/SR2 and HO1/LO1 fall at the same CLK edge; the isolated path is slower than the
primary transition.**
- Location: PLAN §2/§6; LM5046 DS §7.3.13, Fig. 13 ("SR1 is disabled at the same instant as HO1"); UCC21222 DS §6
  (tPDHL 26–45 ns).
- Evidence: SR off = LM5046 SR fall (20 ns into ~10 pF) + UCC21222 26–45 ns + gate fall (2.2 Ω + 1 Ω Rg into 3.1 nF,
  ≈ 10 ns), giving ≈ 45–75 ns after CLK. The primary transition, from HO1 off at CLK: driver + gate fall ≈ 20–30 ns,
  ZVS swing ≈ 5–10 ns, then current reversal in Llk = 35 nH × 16.8 A / 24 V ≈ 25 ns (shorter at light load and at
  32 V). After that the outgoing diagonal carries reverse current at ≈ 0.2 A/ns secondary-side, so 20 ns late means
  ≈ 4 A, ½·Llk_s·I² ≈ 3.4 µJ per edge (+1.4 W) dumped into the clamp. RD1 does not help: TPA only delays LO1 on, not
  the HO1-off that starts the swing.
- Fix: make the outgoing SR lead the primary. Slow only the lagging-leg (leg 1, Q1/Q2) turn-off with a split gate
  resistor (e.g. 4.7 Ω off, 1 Ω + BAT54 on). ZVS turn-off is nearly lossless, so ≈ 20–30 ns extra is cheap. Raise RD1
  to ≈ 33 k (TPA ≈ 100 ns) so the dead time still covers the slower turn-off. Place a probe point on SEC_A/VRECT, and
  measure SR Vgs against the primary current at 10 %, 50 % and 100 % load.

**P2-4 T1: leakage and current sharing are unknown; the isolation is exactly at rating; the second source does not
meet the spec.**
- Location: PLAN §5, §10-1; research/magnetics.md §1.2.
- Evidence: the datasheet leakage (0.75 µH on 14T, all four plates shorted, Doc 1122-1 note 3) refers to 15 nH on 2T
  only with all plates used. With 2 of 4 plates, 30–60 nH is plausible. The calc assumes 35 nH, and ZVS, duty loss and
  SR ringing all depend on it. Isolation is "1500 Vrms, one minute" (Doc 1122-1). The spec asks ≥ 1500 VAC, which is
  100 % of the part rating with no margin, and the part carries no safety certification (acceptable because the
  isolation is functional). The "second source" PA0907NL is 1750 VDC ≈ 1240 Vrms, which **does not meet** 1500 VAC.
- Fix: measure Llk (7–9, 8–10, 9–11 with N1‖N2 shorted) and Lm on a sample **before layout freeze**. Specify hipot as
  1500 VAC × 60 s type test and 1500 VAC × 1 s production; do not repeat 60 s tests on the same board. Remove PA0907NL as
  an isolation-compliant alternative. Do the bench polarity check (pin 7 dot against pins 2/3) before the SRs are
  enabled.

**P2-5 Loop / transient: 0.9 V for a 4.8 A step at CTR 0.7 is only 6 % below the 960 mV limit.**
- Location: calc §5/§6, lines 445–462; PLAN §0.
- Evidence: fc = 2.8 kHz at CTR 0.7 gives ΔV ≈ ΔI/(2π·fc·C) = 4.8/(2π·2.8k·308 µF) ≈ 0.89 V, consistent with the
  model. CTR at 0.5–1 mA and 85–100 °C board can fall below 0.7 (LTV-217 DS Fig. 12/14). The model takes Zout at VO1;
  the load step is at VOUT, behind L4 (Zout,VOUT = Zc2 ∥ (ZL4 + Zvo1,cl)).
- Fix: raise the minimum crossover to ≈ 5 kHz. Lower R52 (feedback LED resistor) from 1 k to 560 Ω and re-check PM
  at CTR 2.6 (fc would rise to ≈ 15 kHz; move Chf to keep PM ≥ 45°). Alternatively add ≈ 200 µF at VO1. Model the step
  at VOUT.

**P2-6 REF (5 V, 15 mA min limit) carries too much load.** Both UCC21222 VCCI draw 4.2–4.8 mA each while the inputs
are high (UCC21222 DS §5.5 IVCC), and both inputs are high during freewheel. Add the opto collector (≤ 1 mA),
the OVP opto (≈ 2 mA when tripped) and the SR output drive. That is 7–12.6 mA against the 15 mA limit
(LM5046 DS §7.3.4) and the 10 mA regulation spec. A REF droop below 4.3–4.7 V hard-stops the controller.
Fix: see SCHEMATIC_REVIEW P2-1 (separate 5 V LDO for VCCI).

### P3 – minor

- **P3-1 Duty margin at low line is fine** (0.817 needed vs 0.975 available), but with Llk = 60 nH the duty loss at
  20 V becomes 0.04, so 0.84 is needed: still fine. Document Vin(min regulating) ≈ 17.5 V.
- **P3-2 Start-up flux:** the first pulse after a hard stop starts from B = 0. Soft start keeps it small; do not
  defeat SS (e.g. by fast OVP restart loops). Worst steady pulse is 32 V × 2.34 µs = 75 V·µs, Bpk ≈ 217 mT
  (K = 5800): OK.
- **P3-3 Hiccup with external capacitance:** SS = 100 nF ramps VO1 in ≈ 8 ms. A PSE board with > 1 mF bulk drives
  the CS limit and RES reaches 1 V after 0.73 ms of limit cycles, so the supply may never start. State the max
  external C, or use SS = 220–330 nF.
- **P3-4 Output setpoint vs 802.3bt:** CJ431 ±0.5 % + 1 % resistors gives 52.3–53.7 V. Type 4 PSE needs ≥ 52 V at the PI
  after the PSE FET/sense drop (0.1–0.3 V), which is tight at the low end. Output OVP tolerance is 56.3–58.5 V; the top
  end is above 57 V. Use 0.1 % resistors for R48–R50/R54–R55, or move the setpoint to 54 V.
- **P3-5 No board OTP:** only the LM5046 junction TSD. OVP/OTP pin is used for OVP; consider an NTC on UVLO (pull-down
  to standby) near T1 / SR FETs.
- **P3-6 Stack-up/rules:** the 3.0 mm P↔S rule exactly equals the UCC21222 SOIC-16 pad gap (KiCad footprint pads at
  ±2.475, 1.95 long → 3.00 mm); keep, but confirm DRC passes without a local override. The heatsink + gap pad is a
  floating conductor across the barrier; include it in the hipot (as PLAN §11-8 does) and keep switching-node
  islands off B.Cu under the pad.
- **P3-7 Placement:** keep SR1/SR2 traces from U1 (below the bridge) to U5/U6 (above T1) away from HS1/HS2/T1P_B,
  or move U1 up next to U5/U6. Keep U5/U6 within ≈ 10 mm of their SR FETs. Put the CT burden network (D6/D7/R25/R13/
  C20) at U1, with both CT leads routed as a pair (LM5046 DS §7.3.6).
- **P3-8 Cost:** add the gap pad (≈ $10–20/board), JLC consigned/global-sourcing handling fees, stencil/setup, and the
  heatsink fixturing. LM5046 JLC stock 7 → order Mouser for the first lot (already noted).
- **P3-9 Docs:** PLAN §4 still says "T2 primary in series with T1 pin 7". Since the change, T2 is between HS2 and T1
  pin 9 (net T1P_B). PLAN refers to `pcb/LAYOUT_NOTES.md`, which does not exist. CALCULATIONS §5 states Chf as "0.5 nF"
  (470 pF).

## Verified correct

- Topology choice (PSFB + full-bridge SR, avoids 224 V centre-tap SR stress) and LM5046 usage per DS §7.3.12–7.3.14.
- T1 mapping: primary 7 (dot)–9 = 2T, pin 8 tap open, N1 (2●–4) ∥ N2 (3●–5) = 7T, n = 3.5. The dots match Doc 1122-1
  (dots at the lower pin of every 1T section, i.e. pin 7 for 7–9, and at pins 2/3). HO1/LO2 makes pin 7 positive,
  so pins 2/3 are positive, so SEC_A > SEC_B, which needs Q5 + Q8, and SR1 drives those. Correct.
- Volt-seconds 36.5 V·µs/pulse on 2T against 51.6 V·µs typ (25.8 V·µs/T); Bpk ≈ 106 mT by the Coilcraft formula.
- Primary plates 17 A rms on 2T: same duty as the forward 12 V/25 A use. Secondary 2.4 A per 7T winding.
- Slope compensation: Se/Sd = 112.6/152 = 0.74 (Fig. 11a configuration). mc 1.67–3.41; CS limit 26.3 A primary vs
  21.4 A peak (23 % margin).
- UVLO 18.5/17.6 V (on 17.5–19.5 V worst case), OVP 35.1 V (33.2–37.1 V), hiccup timing (0.73 ms / ~106 ms), RT/RD
  values (FSW1 185–215 kHz, TPA 39–89 ns, TAP 27–78 ns).
- Output ripple fundamental (1.6 mVpp at VOUT) is plausible; spikes from SR ringing dominate, see P1-1.
- Output OVP independent of the feedback path and of VB12; output OCP by hiccup; reverse polarity by LM74700.
- Stack-up matches JLC 7628 4-layer 1.6 mm; P↔S 3 mm on all layers adequate for 1500 VAC functional.
