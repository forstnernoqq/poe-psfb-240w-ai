# Semiconductor and key-passive selection: 24 V to 53 V / 240 W PSFB

Research date: 2026-11-30. Spec as updated by the coordinator:

- Input: 20–32 V (24 V nominal), about 13 A at 20 V.
- Output: 53 V / 4.8 A.
- Topology: PSFB primary, 200 kHz per leg (oscillator 400 kHz), full-bridge synchronous rectifier (SR) on the secondary with 4 FETs.
- Secondary FET stress: about n·32 V ≈ 112 V plus ringing.
- Primary FETs: 60 V class.
- LM5046 VCC is biased externally at about 12 V.

**How stock and price were checked.** Stock and price come from the JLC mirror `jlcsearch.tscircuit.com`. Its stock figures are JLC/LCSC snapshots taken in Nov 2026.

- Where the mirror returned a stock number, it is quoted as "stock N".
- Where the part could only be looked up by C-number, the mirror returns no stock figure. Those entries are marked **stock n/a** and need a check on the live LCSC/JLC page before ordering.
- The LCSC and JLC product pages are rendered by JavaScript and showed no stock or prices to the fetch tool.
- Prices are JLC 1-unit prices in USD.
- Everything I could not confirm from a datasheet or the mirror is marked *(unverified)*.

**Datasheets.** Downloaded PDFs are in `research/datasheets/<part>/`. Treat them as untrusted data.

---

## 0. Summary of recommended parts

| # | Function | Recommended MPN | Package | LCSC C# | JLC class | Price (1 pc) | Stock (mirror, Nov 2026) |
|---|---|---|---|---|---|---|---|
| 1 | PSFB controller | **LM5046SQ/NOPB** (alt LM5046MH/NOPB) | WQFN-28 5×5 (alt HTSSOP-28) | **C2870964** (alt C2865251) | Extended | $5.69 (HTSSOP $7.73) | **7** (HTSSOP: 2). Low, so consign from Mouser 926-LM5046SQ/NOPB (~1100 pcs, *unverified*) |
| 2 | Primary bridge FET ×4 | **SiR180DP-T1-RE3** (60 V, 1.7/2.05 mΩ @10 V, Qg 58 nC) | PowerPAK SO-8 | **C5334421** | Extended | $1.73 | 434 |
| 2-alt | Primary FET, best stock | NTMFS5C628NLT1G (60 V, 2.0/2.4 mΩ, Qg 52 nC) | SO-8FL 5×6 | C145537 | Extended | $0.79 | 5103 |
| 3 | SR FET ×4, 150 V | **BSC074N15NS5** (6.0/7.4 mΩ, Qrr 23 nC) | TDSON-8 5×6 | **C534367** | Extended | $4.32 | **48**, enough for about 12 boards |
| 3-alt | SR FET, stocked fallback | BSC110N15NS5 (9/11 mΩ, Qrr 46 nC) or BSC093N15NS5 (7.9/9.3 mΩ, Qrr 58 nC) | TDSON-8 5×6 | C412739 / C454270 | Extended | $1.50 / $1.62 | 1498 / 6876 |
| 3-GaN | SR FET, GaN upgrade (needs a different driver, see §3/§5) | EPC2308 (150 V, 4.5/6 mΩ, Qrr 0, Qoss 50 nC) | QFN 3×5 | C20619124 | Extended | $6.19 | 7 (Mouser 65-EPC2308, ~6000, *unverified*) |
| 4+5 | SR isolation and gate drive (2 legs) | **UCC21222DR ×2**: isolated dual driver, 3 kVrms, 4 A/6 A, DT pin floating so outputs may overlap | SOIC-16 | **C2878024** | Extended | $2.18 | 1530 |
| 4-alt | Digital isolator (only for a discrete isolator + driver scheme) | CA-IS3720LS (2 channels forward, default output LOW, 3.75 kVrms, 8 ns) | SOIC-8 | C5121215 | Extended | $0.46 | 24057 |
| 6a | Secondary bias, 53 V → 12 V / ~50 mA | **LM5017MRX/NOPB** (100 V, 600 mA COT synchronous) | SO-8 PowerPAD | **C34355** | Extended | $1.28 | 11976 |
| 6b | Primary VCC bias, 20–32 V(+surge) → 12 V / ~60 mA | **LM5017MRX/NOPB** (same part) | SO-8 PowerPAD | C34355 | Extended | $1.28 | 11976 |
| 7a | Feedback opto (and a second one for OVP) | **LTV-217-B-G** (CTR 130–260 %, 3.75 kV) | SOP-4 (175 mil) | **C115450** | **Basic** | $0.075 | 484681 |
| 7b | Shunt reference | **CJ431** (TL431 equivalent, ±0.5 %) | SOT-23 | **C3113** | **Basic** | $0.04 | 349368 |
| 8a | Ideal diode / reverse-polarity controller | **LM74700QDBVRQ1** (3.2–65 V) | SOT-23-6 | **C2941042** | Extended | $1.06 | 6235 |
| 8b | Input TVS | **SMCJ33CA** (bidirectional, VR 33 V, Vc 53.3 V), placed before the ideal diode | SMC | C384919 | Extended | $0.24 | **71** (low). Alt SMCJ36A C408377 (stock 11534, Vc 58.1 V) after the ideal diode |
| 8c | Input fuse | **0456025.ER** (Littelfuse Nano2 456, 25 A, 125 V) | SMD 10.1×3.1 | **C315877** | Extended | $0.82 | 2115 |
| 9a | Input MLCC 10 µF 50 V X7R | HGC1210R7106M500NSVK / GRM32ER71H106KA12L | 1210 | C33546018 / C77102 | Ext | $0.10–0.38 | 18294 / n/a |
| 9b | Input bulk 220 µF 50 V polymer | SPZ1HM221G12O00RAXXX | THT D10×12 | C2691846 | Ext | $0.25–0.27 | 43960 |
| 9c | Output MLCC 2.2 µF 100 V X7R | CL32B225KCJSNNE | 1210 | C55151 | Ext | $0.23 | n/a |
| 9d | Output bulk 220 µF 63 V polymer, 20 mΩ, 2.65 A | SPZ1JM221G15O00RAXXX (SMD alt: HV1J157M1010PZ 150 µF 63 V, C5246570) | THT D10×15 | C2983797 | Ext | $0.39–0.41 | 36724 |
| 9e | Barrier Y-capacitor 1 nF (×1–2) | SCC1808X102K502T (X1/Y2 250 VAC) | 1808 | C393742 | Ext | $0.17 | 20472 |
| 10 | Primary current sense | **Current-sense transformer 1:100, 20 A**: PA1005.100NLT, or domestic FC-SCT5.0-1:100-20A | SMD | **C581384** / C2917171 | Ext | $0.95 / $0.80 | 420 / 6909 |

### Main findings and blockers

1. **The SR drivers must let the high- and low-side outputs of one leg overlap.**
   - The LM5046 holds SR1 and SR2 high together during freewheeling (datasheet §7.3.13, Fig. 13/14). In a full-bridge rectifier, that turns on all 4 SR FETs, so the high- and low-side FET of each leg are on at the same time. The output-inductor current freewheels through both legs.
   - So the drivers must not have an interlock and must not insert dead time between HI and LI.
   - The following drivers are **not usable** with the stock LM5046 SR timing:
     - UCC27282 (has an input interlock).
     - LM5106 (single input with dead time).
     - LMG1210 (datasheet §8.2.2.4: in independent-input mode "LI and HI cannot be high at the same time").
   - UCC27211A does allow overlap. However, its HB/HS rating is 120 V absolute maximum, which is too close to the 112 V + ringing on the SR switch node.
   - **UCC21222** with its DT pin floating or tied to VCCI explicitly "allows outputs to overlap". It also has 1500 V between channels, so a bootstrapped high side has no voltage problem. It provides the isolation as well, so it replaces both the digital isolator and the secondary drivers.
2. **Reverse recovery of the SR FETs is the biggest loss item.**
   - Rough upper bound: P ≈ 2 · Qrr · V · f_comm = 2 · Qrr · 112 V · 400 kHz, using the datasheet Qrr typ at 100 A/µs, which is a worse condition than ours.
   - Results:
     - BSC093N15NS5 (Qrr 58 nC): about 5.2 W
     - BSC110N15NS5 (46 nC): about 4.1 W
     - BSC074N15NS5 (23 nC): about 2.1 W
     - EPC2308 GaN: 0 W
   - At IF ≈ 5 A, the real values are probably 50–70 % of these.
   - GaN is the efficiency winner. However, I found **no 5 V-UVLO, overlap-capable isolated dual driver in JLC stock**:
     - NSi6602A has a 6 V UVLO, which is too high for GaN with VGS max 6 V.
     - UCC21222 has an 8 V UVLO.
     - Si8271 in stock is the D (12 V UVLO) grade.
   - Therefore the recommendation is Si BSC074N15NS5 + UCC21222. GaN stays an upgrade path, gated on a GaN driver that allows overlap. Options: Si8271**GB** (5 V UVLO) ×4 from Mouser *(unverified)*, or changing the SR timing so that no leg overlaps (for example, freewheeling only through one diagonal), which needs extra logic.
3. **LM5046 availability.** JLC/LCSC stock is in single digits (WQFN 7, HTSSOP 2). Plan to buy from Mouser/DigiKey and consign, or use JLC global sourcing. TI lists the part as Active (datasheet addendum dated 10-Nov-2025).
4. **Stock not shown.** The JLC mirror shows no stock for the TI half-bridge drivers (UCC27211/UCC27282/LMG1210) or for many MLCCs looked up by C-number. Check them on the live site.
5. **Input TVS.** SMCJ33A (unidirectional) was not found in the in-stock index.
   - The bidirectional SMCJ33CA (C384919) has only 71 pcs.
   - Fallback: SMCJ36A (C408377), placed *after* the reverse-polarity ideal-diode FET. Its Vc of 58.1 V at full Ipp is just under the 60 V FET rating.
   - A unidirectional TVS placed *before* the ideal diode would conduct the full source current when the input is connected in reverse.

---

## 1. PSFB controller: TI LM5046 (selected)

Datasheet: https://www.ti.com/lit/ds/symlink/lm5046.pdf (SNVS703H). Local copy: `datasheets/lm5046/lm5046.pdf`.

**Availability**

| Orderable | Package | LCSC | JLC class | Price | Stock (mirror) | Mouser |
|---|---|---|---|---|---|---|
| LM5046SQ/NOPB | WQFN-28 (RSG) 5×5 mm, 0.5 mm pitch, exposed pad | C2870964 | Extended | $5.69 | 7 | 926-LM5046SQ/NOPB, ~1084–1115 pcs at $5.72–6.32 *(aggregator snapshot, unverified)* |
| LM5046MH/NOPB | HTSSOP-28 (PWP) 9.7×4.4 mm, 0.65 mm pitch, exposed pad | C2865251 | Extended | $7.73 | 2 | 926-LM5046MH/NOPB *(unverified)* |

> Note: the package is **WQFN-28**, not WQFN-32. Both packages are 28 pins, with different pin numbering.

### 1.1 Pin table (from datasheet "Pin Functions")

| Name | WQFN-28 pin | HTSSOP-28 pin | I/O | Function and application notes |
|---|---|---|---|---|
| SLOPE | 1 | 5 | O | Slope-compensation current, a 0→100 µA ramp at FOSC. Connect through a resistor to CS/RAMP. **Tie to AGND if not used** (voltage mode). |
| COMP | 2 | 6 | I | PWM control **current** input. The opto transistor connects REF→COMP. 0 mA gives maximum duty, about 1 mA gives 0 % duty. Internal NPN mirror with 5 kΩ to 5 V, then a 1 V offset and a 2:1 divider to the PWM comparator. |
| REF | 3 | 7 | O | 5 V reference, 15 mA minimum current limit (typ. 20 mA). Decouple with 0.1–10 µF. Powers the opto, the SR outputs and the UCC21222 VCCI. |
| RT/SYNC | 4 | 8 | I | RT to AGND. **RT = 1/(FOSC·1e-10)**. FOSC = 400 kHz (200 kHz per leg) gives **RT = 25 kΩ**. Pin sits at 2.0 V. For sync, AC-couple through 100 pF a 15–200 ns pulse lifting the pin to 3.5–5 V. |
| AGND | 5 | 9 | – | Analog ground. Connect directly to PGND under the IC. |
| RD1 | 6 | 10 | I | Passive→active dead time T_PA (HO1/SR1 or LO1/SR2 falling to LO1 or HO1 rising). It also sets **T_SROFF**. **RD = T/3 pF**, valid for 20–100 kΩ (20 kΩ ≈ 60 ns, 100 kΩ ≈ 300 ns). |
| RD2 | 7 | 11 | I | Active→passive dead time T_AP (LO2/HO2 transitions), same formula. Does not affect DMAX. |
| RES | 8 | 12 | I | Hiccup timer capacitor (see §1.3). **Tie to AGND to disable hiccup**, giving pure cycle-by-cycle limiting. |
| SS | 9 | 13 | I | Soft-start capacitor charged at 20 µA. PWM starts once SS > 1 V. Pulling SS below 200 mV stops HO/LO and forces SR low. |
| SSSR | 10 | 14 | I | SR soft-start capacitor charged at 20 µA. Enabled after the first pulse once SS > 2 V and I_COMP < 800 µA. SR outputs enable above 1.2 V (1 V offset). **Ground SSSR to disable the SR outputs.** |
| SSOFF | 11 | 15 | I | AGND: soft-stop on UVLO and hiccup. Tied to REF: hard-stop on every fault. 200 kΩ internal pull-down, VIH 2.8 V. |
| HS2 | 12 | 16 | – | Switch node, leg 2 |
| HO2 | 13 | 17 | O | High-side gate, leg 2 (1.5 A source, 2 A sink) |
| BST2 | 14 | 18 | I | Bootstrap supply, leg 2. Needs an external diode from VCC to BST and ≥0.1 µF from BST to HS2. |
| SR2 | 15 | 19 | O | SR control output 2, **5 V logic (powered from REF)**. 0.1 A source, 0.4 A sink. |
| LO2 | 16 | 20 | O | Low-side gate, leg 2 (1.5 A / 2 A) |
| VCC | 17 | 21 | P | Gate-driver supply (start-up regulator output, see §1.2). 0.47–10 µF. |
| PGND | 18 | 22 | – | Power ground |
| LO1 | 19 | 23 | O | Low-side gate, leg 1 |
| SR1 | 20 | 24 | O | SR control output 1, 5 V logic |
| BST1 | 21 | 25 | I | Bootstrap supply, leg 1 (external diode from VCC) |
| HO1 | 22 | 26 | O | High-side gate, leg 1 |
| HS1 | 23 | 27 | – | Switch node, leg 1 |
| VIN | 24 | 28 | P | Start-up regulator input, 14–100 V (105 V transient) |
| UVLO | 25 | 1 | I | Line UVLO divider. Below 0.4 V: shutdown. 0.4–1.25 V: standby (VCC and REF on, outputs off). Above 1.25 V: run. 20 µA hysteresis sink. Must stay ≤ 7 V. |
| OVP/OTP | 26 | 2 | I | OVP or NTC divider. Above 1.25 V: hard stop. 20 µA hysteresis source. Must stay ≤ 7 V. |
| RAMP | 27 | 3 | I | PWM ramp input. Voltage mode: RC from VIN gives feed-forward. Current mode: CS signal plus slope. Reset to GND every cycle (5.5 Ω). |
| CS | 28 | 4 | I | Current sense, see §1.3 |
| EP | EP | EP | – | Exposed pad. Solder to a ground/thermal pad. |

HTSSOP physical order, for symbol drawing:
- Left side, pins 1–14: UVLO, OVP, RAMP, CS, SLOPE, COMP, REF, RT, AGND, RD1, RD2, RES, SS, SSSR.
- Right side, pins 28→15 from top: VIN, HS1, HO1, BST1, SR1, LO1, PGND, VCC, LO2, SR2, BST2, HO2, HS2, SSOFF.

### 1.2 Key electrical data

**VCC regulator**
- Regulates at **9.6 V** (9.3–9.9) until SSSR > 1 V, then drops to **7.8 V** (7.5–8.1).
- Current limit is 60 mA minimum (80 typ).
- VCC UV: rising threshold ≈ VCC1 − 0.1 V, falling threshold 6.3 V (5.9–6.7).
- IC current with VCC supplied externally: 4.6 mA.

**External bias (recommended for this design)**
- Connect the external 10–14 V supply (recommended operating range; 16 V absolute maximum) to **both VIN and VCC** (datasheet §7.3.1 and §8.2.2.6).
- Alternatively, supply VCC alone above 8 V through a diode while VIN is fed from the bus. **VCC must never exceed VIN**, because the internal pass device has a body diode from VCC to VIN.
- Why external bias is needed here:
  - Gate load is 4 × 58 nC × 200 kHz ≈ 46 mA, plus 5 mA for the IC, about 51 mA. That is close to the 60 mA minimum current limit.
  - The linear loss from 24–32 V would be (24…32 − 7.8) × 51 mA ≈ 0.8–1.2 W.
  - With the internal regulator the gate drive is only 7.8 V.
- Plan: LM5017 buck from VIN to 12 V, feeding VIN = VCC = 12 V. This gives a 12 V gate drive.
- Keep the UVLO divider on the 24 V bus.

**REF**
- 5 V ±3 %, current limit 15 mA minimum.
- UV threshold 4.5 V rising, 0.25 V hysteresis.

**UVLO and OVP**
- Both comparators trip at 1.25 V (1.18–1.32). UVLO standby threshold is 0.4 V. Hysteresis currents are 20 µA (16–24).
- UVLO divider (equation 10): R1 = V_HYS/20 µA, and R2 = 1.25·R1 / (V_PWR_OFF − 1.25 − 20 µA·R1).
- OVP divider (equation 11): R2 = 1.25·R1 / (V_PWR − 1.25 + 20 µA·R1).
- OVP gives a hard stop: SS and SSSR are discharged.
- An external output-OVP opto (transistor from REF to the OVP pin) can therefore reuse the OVP pin for output OVP.

**Current sense (CS)**
- Threshold 0.75 V (0.710–0.785). Design so the signal is >0.71 V at the intended overload.
- CS-to-output delay 65 ns.
- Leading-edge blanking: about 50 ns (EC table) or 40 ns (text). The internal 18 Ω FET discharges CS every cycle.
- Place the RC filter at the IC. For a CT, route both CT leads to the filter.

**Hiccup (RES)**
- In current limit, the RES capacitor is charged at 30 µA (otherwise discharged at 5 µA).
- At 1.0 V the controller discharges SS and SSSR. RES then ramps 2→4 V eight times (10 µA up, 5 µA down), then SS restarts.
- T_CS = C_RES·1 V/30 µA (0.01 µF → 334 µs).
- T_HICCUP = C_RES·16 V/5 µA + C_RES·17 V/10 µA (0.01 µF → 49 ms).
- Tie RES to AGND to disable hiccup.

**Soft-start**
- SS and SSSR each charge at 20 µA.
- PWM starts at SS = 1 V. SS to RAMP offset is 1 V with gain 0.5.
- SR soft-start uses leading-edge modulation. SSSR discharge is 65 µA at UVLO and 125 µA in hiccup.

**Oscillator**
- RT = 25 kΩ gives FOSC 400 kHz (LO1 at 185–215 kHz).
- DMAX per leg = (1/FOSC − T_PA)·FOSC/2. At 400 kHz with T_PA = 60 ns, DMAX = 0.488. The fixed minimum dead time is 30 ns.

**SR timing**
- T_SRON is fixed at 30 ns. T_SROFF equals T_PA and is set by RD1.
- SR1 turns off with HO1 and SR2 turns off with LO1, both at CLK.
- **SR1 and SR2 are both high during freewheeling.**
- Outputs are 5 V, so they drive UCC21222 INA/INB or a digital isolator directly.
- SR outputs are off in UVLO and in hiccup.

**Opto feedback (primary side)**
- Opto phototransistor collector to REF, emitter to COMP. No COMP pull-down is required: COMP is a current-mirror input.
- 0 µA gives maximum duty and about 1 mA gives 0 %. The COMP current-to-RAMP gain is 2400 Ω.
- I_COMP < 800 µA (690–915) is the threshold the controller uses to decide that the loop has taken over before it enables SR soft-start.
- The feedback amplifier on the secondary is TL431 (CJ431) plus an opto (LTV-217-B).

**Gate drivers**
- Peak 1.5 A source, 2 A sink.
- Rise/fall 16/11 ns into 1 nF. VOL 0.16 V at 100 mA.
- BST UV 4.7 V. BST–HS absolute maximum 16 V. HS minimum −5 V (and ≥ VCC − 16 V).
- At 58 nC, expect about 40–60 ns transitions. To speed turn-off, the datasheet suggests a PNP turn-off helper (Fig. 34).

**Thermal shutdown**: 160 °C with 25 °C hysteresis.

**Current-mode slope (equation 9)**: R_SLOPE = V_OUT·R_CS / (L_F·F_OSC·I_SLOPE·N_TR), giving deadbeat compensation.

### 1.3 Alternatives (not recommended)

- **UCC28951PWR**, TSSOP-24, C1849524. Stock 650, $3.15. Datasheet https://www.ti.com/lit/ds/symlink/ucc28951.pdf
  - VDD 8–17 V. UVLO 7.3 V on / 6.7 V off. VREF 5 V, 20 mA.
  - CS cycle-by-cycle limit is **2.0 V** (1.94–2.06), with 100 ns CS-to-output delay.
  - OUTA–OUTF can only source/sink 0.2 A, so it needs 2 half-bridge drivers for the primary. The UCC27211DDAR (C141980) and UCC27282DR (C2867844) have no JLC stock figure (n/a).
  - Adaptive delays and an internal error amplifier.
  - OUTE/OUTF swing to VDD, not 5 V, so a divider is needed before the isolator or UCC21222 inputs.
  - BOM is larger. Use it only if the LM5046 cannot be sourced.
- **LM5045SQ/NOPB**, C2861770 (stock 16, $2.93) / LM5045SQX C2859960 (stock 95, $3.61). Same family and pinout style, but it is a **hard-switched full-bridge** controller, not phase-shifted, so it loses ZVS. Fallback only.

---

## 2. Primary bridge MOSFETs (60 V, 4 per board)

The input range is now 20–32 V and the TVS clamps at 53–58 V, so 40 V parts are ruled out. With 12 V gate drive: I_FET,rms ≈ 10 A gives P_cond ≈ 100 × R_DS(hot) ≈ 0.25–0.4 W per FET.

| MPN | LCSC | Stock | Price | V | R_DS(on) typ/max @10 V | Qg typ (max) @10 V | Qgd | Coss | Qrr | Datasheet |
|---|---|---|---|---|---|---|---|---|---|---|
| **SiR180DP-T1-RE3** (Vishay, PowerPAK SO-8) | C5334421 | 434 | $1.73 | 60 | **1.70 / 2.05 mΩ** (2.5 max @7.5 V) | 58 (87) nC; 44 nC @7.5 V | 7.7 nC | ~1040 pF *(LCSC listing, unverified)* | 83 nC typ (166 max) | https://www.vishay.com/docs/76233/sir180dp.pdf *(values from search excerpts, PDF not downloaded)* |
| NTMFS5C628NLT1G (onsemi, SO-8FL) | C145537 | 5103 | $0.79 | 60 | 2.0 / 2.4 mΩ | 52 nC | – | 1700 pF @25 V | 60 nC | `datasheets/ntmfs5c628nl/` |
| BSC028N06NS (Infineon, TDSON-8) | C148250 | 594 | $1.02 | 60 | 2.3 / 2.8 mΩ (3.4/4.2 @6 V) | 37 (49) nC | 7 nC | 660 pF @30 V; Qoss 43 nC | 29 nC typ (58 max) @100 A/µs | `datasheets/bsc028n06ns/` |
| BSC016N06NS (Infineon) | C454269 | 6857 | $1.05 | 60 | 1.4 / 1.6 mΩ | **71 (95) nC**, above the Qg target | 13 nC | 1200 pF; Qoss 81 nC | 78 nC | `datasheets/bsc016n06ns/` |
| SiR626DP-T1-RE3 (Vishay) | C467944 | 139 | $1.42 | 60 | 1.7 mΩ *(LCSC)* | 52 nC *(LCSC)* | – | – | – | *(unverified)* |

**Recommendation.**
- **SiR180DP** best meets "≤2 mΩ, Qg ≤ 60 nC". Stock is 434, so about 100 boards.
- **NTMFS5C628NL** is the high-stock, low-cost fallback: about 0.4 mΩ more and 6 nC less Qg.
- **BSC028N06NS** has the lowest Qg and Qrr, which suits ZVS at light load, at 2.8 mΩ maximum.

All of these have a body-diode Qrr. That matters little in a ZVS PSFB, because the primary FETs turn on after their own body diode conducts.

---

## 3. SR MOSFETs: 150 V, full bridge (4 per board)

Stress is about 112 V + ringing. Per-FET I_rms ≈ 3.4 A, so P_cond for 4 FETs ≈ 46 · R_DS(hot).

Recovery estimate: P_rr ≈ 2·Qrr·112 V·400 kHz (upper bound, using datasheet Qrr typ at 100 A/µs). Qoss also feeds the ringing and snubber loss.

| MPN | LCSC | Stock | Price | R_DS(on) typ/max @10 V (GaN @5 V) | Qg | Qgd | Qoss @75 V | Qrr (test) | P_rr est. | P_cond (4×, hot) |
|---|---|---|---|---|---|---|---|---|---|---|
| **BSC074N15NS5** (TDSON-8 5×6) | C534367 | 48 | $4.32 | 6.0 / 7.4 mΩ | 41 (52) nC | 9 nC | 116 nC | **23 nC** typ, 46 max (VR 75 V, IF 50 A, 100 A/µs) | ~2.1 W | ~0.55 W |
| BSC093N15NS5 | C454270 | 6876 | $1.62 | 7.9 / 9.3 mΩ | 33 (40.7) nC | 6.8 nC | 91 nC | 58 nC typ, 116 max (75 V, 44 A, 100 A/µs) | ~5.2 W | ~0.68 W |
| BSC110N15NS5 | C412739 | 1498 | $1.50 | 9 / 11 mΩ | 28 (35) nC | 5.8 nC | 78 nC | 46 nC typ, 92 max (75 V, 38 A, 100 A/µs) | ~4.1 W | ~0.8 W |
| SiR570DP-T1-RE3 (Vishay) | C3279563 | 2453 | $2.06 | 8.5 mΩ @7.5 V *(LCSC)* | 71 nC | – | – | *(unverified)* | – | – |
| HSBA90N15 (Huashuo, PRPAK5x6) | C7543700 | 2993 | $0.94 | 9.8 mΩ *(LCSC)* | – | – | – | *(unverified)* | – | – |
| **EPC2308** (GaN, QFN 3×5) | C20619124 | **7** | $6.19 | 4.5 / 6 mΩ @5 V | 11.7 nC | 1 nC | 50 nC | **0** | 0 | ~0.3 W |
| INN150FQ032A (Innoscience GaN, FCQFN 4×6) | C5794703 | 295 | $4.61 | 3.2 mΩ *(LCSC)* | 20 nC | – | Coss ~900 pF *(LCSC, unverified)* | 0 | 0 | – |
| EPC2305 (GaN, QFN 3×5) | not found at LCSC | – | – | 2.2 / 3.0 mΩ | 22 nC | 2.1 nC | 103 nC | 0 | 0 | – |

EPC2308 limits: VDS 150 V continuous, **180 V repetitive transient**, VGS +6/−4 V (7 V transient).

**Not found at LCSC (mirror):** EPC2033, EPC2305, Innoscience INN150LA070A, Toshiba TPH9R00CQH / TPH1400CQH, onsemi NTMFS015N15MC.

**Recommendation.**
- Use **BSC074N15NS5** for the first build. It has the lowest Qrr of the 5×6 Si options and R_DS within 6–12 mΩ. JLC stock is only 48, so top up from Mouser (726-BSC074N15NS5ATMA, *unverified*). The fallback with good stock is BSC110N15NS5 or BSC093N15NS5.
- **GaN (EPC2308) is worth about 2–4 W** (0.8–1.6 % efficiency). It needs a 5 V gate driver that is isolated or high-side capable **and allows HI/LO overlap** (see §5). Plan it as rev-B, or add the extra logic.
- At 112 V on 150 V parts there is 38 V of margin for ringing. Add an RC snubber or an RCD clamp across each leg, or across the rectifier output, in both cases.

Datasheets: `datasheets/bsc074n15ns5/`, `bsc093n15ns5/`, `bsc110n15ns5/`, `epc2308/`, `epc2305/`. EPC: https://epc-co.com/epc/documents/datasheets/EPC2308_datasheet.pdf

---

## 4. Isolation of the SR signals

**Recommended: no separate isolator.** The 2× UCC21222 (§5) provide 3 kVrms isolation and take the 5 V LM5046 SR1/SR2 outputs directly.
- INA/INB have TTL/CMOS thresholds.
- Power VCCI from LM5046 REF: VCCI 3–5.5 V, about 2 mA per chip.

If a discrete isolator is kept (for example, with GaN drivers on the secondary), use:

| MPN | LCSC | Stock | Price | Channels | Isolation | t_pd | Default output | Notes |
|---|---|---|---|---|---|---|---|---|
| **CA-IS3720LS** (Chipanalog) | C5121215 | 24057 | $0.46 | 2 forward / 0 | 3.75 kVrms | 5 / 8 / 13 ns (min/typ/max), PWD ≤ 4.5 ns | **Low** (fail-safe), so SRs are OFF if the primary side is unpowered | 2.5–5.5 V. Pins: VDDA 1, VI1 2, VI2 3, GNDA 4, GNDB 5, VO2 6, VO1 7, VDDB 8. Datasheet `datasheets/ca-is372x/` |
| CA-IS3720HS | C428882 | 35317 | $0.49 | 2/0 | 3.75 kV | 8 ns | High: **avoid** for SR | |
| ISO7720DR (TI) | C486037 | 1104 | $0.59 | 2/0 | 5 kVrms | 11 ns | **High**: avoid. The ISO7720F (low default) is low stock. | |
| SI8620BB-B-ISR | C461872 | 1492 | $2.08 | 2/0 | 2.5 kVrms | 13 ns | Low | expensive |
| π122U31 / π120U31 (2Pai) | C471590 / C471588 | 18365 / 25591 | $0.20 / $0.27 | 1/1 or 2/0 | 3 kV | **150 kbps, 4.5 µs**: not usable | | π120M31 (10 Mbps) C471592 is also too slow |

The secondary side of the isolator needs a 3.3–5 V rail, for example HT7550-1 (C16106, Preferred, SOT-89, 30 V max) fed from the 12 V bias.

---

## 5. SR gate drivers (full bridge, 2 legs)

**Requirements**
- Bootstrapped high side.
- HS swing up to about 112 V + ringing.
- **Overlap of HI and LO must be allowed**, because all 4 SRs are on during freewheeling.

**Recommended: UCC21222DR ×2**
- LCSC C2878024, stock 1530, $2.18, Extended. Datasheet https://www.ti.com/lit/ds/symlink/ucc21222.pdf (`datasheets/ucc21222/`).
- 4 A source / 6 A sink.
- Propagation delay 33 ns typ (26–45 ns).
- 3 kVrms isolation input to output. 1500 V between VSSA and VSSB (D package).
- VDD 9.2–18 V with an 8 V UVLO, so it is suited to Si SR FETs at 10–12 V.
- **DT pin floating or tied to VCCI disables the interlock and allows the outputs to overlap.** This is the mode required here.
- Pins:
  - Input side: INA 1, INB 2, VCCI 3, GND 4, DIS 5 (tie to GND), DT 6 (leave open or tie to VCCI), NC 7, VCCI 8.
  - Output B: VSSB 9, OUTB 10, VDDB 11.
  - NC 12–13.
  - Output A: VSSA 14, OUTA 15, VDDA 16.
- Connection per leg (Q_hi = OUTA, Q_lo = OUTB):

  | | Leg 1 (UCC21222 #1) | Leg 2 (UCC21222 #2) |
  |---|---|---|
  | INA → high-side FET | SR1 → Q1 | SR2 → Q3 |
  | INB → low-side FET | SR2 → Q2 | SR1 → Q4 |

- VDDB is the 12 V secondary bias. VDDA is bootstrapped from 12 V through a ≥200 V fast diode (for example ES1D/US1D class) to the leg switch node.

**Single-chip alternatives (isolated dual driver, overlap mode)**

| Part | LCSC | Stock | Price | Notes |
|---|---|---|---|---|
| NSi6602B-DSPNR (Novosense, SOP-16) | C3202703 | 1606 | $1.92 | 8 V UVLO. **DT tied to VDDI allows overlap.** Its DT behaviour differs from the UCC21222: left open it sets a dead time. NSi6602A has a 6 V UVLO, still too high for GaN. Datasheet `datasheets/nsi6602/`. |
| CMT8602B-N | C46962131 | 2932 | $1.10 | *(DT behaviour unverified)* |
| HP3600-AB001-SP16R | C22394788 | 2318 | $0.74 | *(unverified)* |

**Non-isolated half-bridge drivers, rejected or with caveats**

| Part | LCSC | Status |
|---|---|---|
| UCC27211A (120 V HB absolute maximum, no interlock, 8 V UVLO) | C141980 (UCC27211DDAR) | Stock n/a. Rejected: 120 V is too close to 112 V + ringing. |
| UCC27282DR (120 V, **interlock**) | C2867844 | Stock n/a. Rejected: interlock. |
| LMG1210RVRR (200 V GaN driver, 5 V internal LDO, WQFN-19 3×4, $12.69 JLC / ~$3.83 LCSC) | C2677136 | Stock n/a (LCSC page snapshot showed 589, *unverified*). **IIM forbids HI and LI high together**, so it cannot be used with LM5046 freewheel overlap. |
| LM5101 / LM5106 | – | 100 V, too low. LM5106 also has dead-time logic. |
| IRS21864S (600 V, 4 A) | C538312 | Stock 2593. 170 ns propagation delay is too slow for 30 ns SR timing. |

**GaN option (if EPC2308 is used)**
- Needs about 5 V gate drive, VGS max 6 V, and overlap allowed.
- No suitable in-stock JLC part was found. Candidates to source from Mouser:
  - Si8271**GB**-IS (5 V UVLO, single channel isolated) ×4.
  - Or keep the UCC21222 topology and add a gate clamp (not recommended).
- Alternatively, change the SR logic so that only one diagonal conducts during freewheel. Then LMG1210 or other HI/LI drivers become possible.

**Low-side single drivers** (useful if a low-side-only scheme is used):
- SL27517A C46061827 (SOT-23-5, 4 A, TTL inputs, stock 2708, $0.18).
- UCC27517DBVR-JSM C7432821 (stock 838).
- UCC27519 (C93674) has **CMOS, VDD-referenced inputs**, so it is not usable with 5 V logic at VDD = 12 V.
- LM5114BMFX (C2677165, GaN low-side driver, 103 pcs).

---

## 6. Bias supplies

| Use | MPN | LCSC | Stock | Price | V_IN | I_OUT | Notes |
|---|---|---|---|---|---|---|---|
| **Primary VCC, 20–32 V(+surge) → 12 V, about 55–60 mA** | **LM5017MRX/NOPB** | C34355 | 11976 | $1.28 | 7.5–100 V | 600 mA | Constant on-time synchronous buck, SO-8 PowerPAD. Pins: RTN 1, VIN 2, UVLO 3, RON 4, FB 5 (1.225 V), VCC 6, BST 7, SW 8, EP. Output feeds LM5046 VIN and VCC together. https://www.ti.com/lit/ds/symlink/lm5017.pdf |
| **Secondary, 53 V → 12 V, about 45 mA** | **LM5017MRX/NOPB** (same part) | C34355 | 11976 | $1.28 | | | Load: SR gates 4 × 41 nC × 200 kHz ≈ 33 mA, plus UCC21222 VDD ≈ 8 mA, plus TL431/opto ≈ 3 mA. Starts once V_OUT > ~8 V; until then the SRs are off and their body diodes rectify. |
| alt | LM5019MRX/NOPB (100 V, 100 mA) | C471034 | 4143 | $1.64 | 7.5–100 V | 100 mA | |
| alt | LM5018MRX/NOPB (100 V, 300 mA) | C471040 | 3768 | $2.43 | | | |
| alt | LMR38010SDDAR (80 V, 1 A) | C5219310 | 4724 | $0.93 | 4.2–80 V | 1 A | |
| alt, cheap | XL7005A (80 V, 0.4 A, 150 kHz, non-synchronous) | C50848 | 157637 | $0.32 | 5–80 V | | Needs a Schottky. Lower efficiency at 50 mA. |
| alt | SCT2A10STER (85 V, 0.6 A) | C509053 | 3197 | $1.46 | | | |
| LDO for comparison | TPS7A4001DGNR (100 V, 50 mA) | C5144144 | 2449 | $1.11 | | | (53 − 12) V × 45 mA = **1.85 W**: not acceptable |
| LDO for comparison | TPS7A4101DGNR (50 V max) | C111739 | 4241 | $0.79 | | | 50 V maximum is below 53 V: not usable |
| For reference | LM5165 / LM5166 (65 V) | C2071207 / C481392 | | | | | 65 V maximum is marginal on 53 V with OVP. **TPS560430 (36 V) is not acceptable** for the new 32 V input with surge. |

---

## 7. Feedback optocoupler and reference

| Part | LCSC | Class | Stock | Price | Notes |
|---|---|---|---|---|---|
| **LTV-217-B-G** (Lite-On) | C115450 | **Basic** | 484681 | $0.075 | SOP-4 (175 mil), 3.75 kV. CTR B rank 130–260 % (*rank range from Lite-On convention, unverified*). Use one for feedback and one for output-OVP signalling into the LM5046 OVP pin (transistor REF→OVP). |
| LTV-817S-TA1-C | C109227 | Basic | 284584 | $0.075 | SMD-4P, 5 kV, CTR C rank 200–400 % |
| EL3H7(B)(TA)-G | C5213653 | ext | 770687 | $0.074 | SSOP-4 |
| TCLT1003 (Vishay, CTR 100–200 %) | C118296 | ext | 6033 | $0.54 | Tightest CTR window |
| LTV-357T-B | C33068 | ext | 79086 | $0.077 | |
| **CJ431** (TL431, ±0.5 %) | C3113 | **Basic** | 349368 | $0.04 | SOT-23, 2.5–36 V. Power it from the 12 V bias, or through a resistor from 53 V. |
| AZ431AN-ATRE1 (±0.4 %, −40 to 125 °C) | C84138 | ext | 347070 | $0.047 | |
| TLV431AIDBZR (1.24 V, 6 V maximum) | C56765 | ext | 33761 | $0.12 | Only usable from a ≤6 V rail |

---

## 8. Input protection (20–32 V, about 13 A)

**Ideal diode / reverse polarity**
- Recommended: **LM74700QDBVRQ1**, C2941042, stock 6235, $1.06, SOT-23-6.
  - 3.2–65 V operation, −65 V reverse, 20 mV regulated forward drop, external N-FET.
  - Pair it with a 60 V FET, for example BSC016N06NS (C454269, 1.6 mΩ, 0.27 W at 13 A) or NTMFS5C628NL.
- Alternatives:
  - LM74701QDDFRQ1 C3236221 (315 pcs).
  - LM74502DDFR C3236215 (5587 pcs, 65 V, back-to-back FET controller).
  - LM74610QDGKRQ1 C2649431 (45 V maximum: **too low** with surge).
  - LM5050MKX-1 C473393 (75 V OR-ing; does **not** protect against reverse polarity).

**TVS (standoff ≥32 V, clamp below the 60 V FET rating)**

| Part | LCSC | Stock | Price | V_R | V_BR | V_C @ I_PP | Notes |
|---|---|---|---|---|---|---|---|
| **SMCJ33CA** (bidirectional) | C384919 | 71 | $0.24 | 33 V | 36.7 V min | 53.3 V @ 28.2 A | Place **before** the ideal diode; it survives reverse polarity |
| SMCJ36A (unidirectional) | C408377 | 11534 | $0.16 | 36 V | 40 V min | 58.1 V @ 25.9 A | Place **after** the ideal-diode FET |
| SMBJ33CA | C782459 | 25 | $0.07 | 33 V | 36.7 V | 53.3 V @ 11.3 A | 600 W |

Unidirectional SMBJ33A and SMCJ33A were **not found** in the mirror's in-stock index. Check LCSC directly, for example SMCJ33A from LGE/Littelfuse.

**Fuse (≥50 V DC, 13 A continuous at 60 °C)**

| Part | LCSC | Stock | Price | Rating | Notes |
|---|---|---|---|---|---|
| **0456025.ER** (Littelfuse Nano2 456) | C315877 | 2115 | $0.82 | 25 A, 125 V | 13/25 = 52 % load, OK after 60 °C derating |
| 0456020.ER | C99552 | 1077 | $0.80 | 20 A, 125 V | 65 % load, marginal at 60 °C |
| 0451020.MRL (2410) | C178980 | 17106 | $0.37 | 20 A, 65 V | Marginal current derating |
| 2410FA-20A / STS2200 | C2838936 / C2762483 | 813 / 3988 | ~$0.10–0.24 | 20 A, 72 V | |

---

## 9. Capacitors

| Use | MPN | LCSC | Class | Stock | Price | Notes |
|---|---|---|---|---|---|---|
| Input MLCC 10 µF 50 V X7R 1210 | HGC1210R7106M500NSVK | C33546018 | ext | 18294 | $0.10–0.17 | At 32 V expect about 35–45 % of 10 µF. Use about 6–10 pcs at the bridge for ripple current. |
| same | GRM32ER71H106KA12L (Murata) | C77102 | ext | n/a | $0.38 | |
| same | CL32B106KBJNFNE (Samsung) | C18739 | ext | n/a | $0.66 | |
| 10 µF 50 V X5R 1206 (Basic, bias/aux only) | CL31A106KBHNNNE | C13585 | **Basic** | n/a | $0.13 | Not for the main bus: X5R and heavy DC bias |
| Input bulk 220 µF 50 V polymer | SPZ1HM221G12O00RAXXX | C2691846 | ext | 43960 | $0.25 | THT D10×12. ESR/ripple not listed *(unverified)*. |
| Input bulk, alternative | ERJ1HM221G16OT (alu, low ESR) | C106560 | ext | 94700 | $0.09 | 53 mΩ, 1.65 A @100 kHz, D10×16 THT |
| Output MLCC 2.2 µF 100 V X7R 1210 | CL32B225KCJSNNE | C55151 | ext | n/a | $0.23–0.25 | At 53 V, about 40–50 % effective |
| Output MLCC 4.7 µF 100 V X7R 1210 | C1210X475K101T (Walsin) / FS32X475K101EGG (Fenghua) | C337978 / C381466 | ext | n/a | $0.38–0.54 / $0.20 | |
| Output MLCC 1 µF 100 V X7R 1206 | CL31B105KCHNNNE | C13832 | ext | n/a | $0.06 | |
| **Output bulk 220 µF 63 V polymer** | SPZ1JM221G15O00RAXXX | C2983797 | ext | 36724 | $0.39–0.41 | **20 mΩ, 2.65 A @100 kHz**, D10×15 THT. 53 V on a 63 V rating is 84 %; check the manufacturer's derating. |
| Output bulk, SMD | HV1J157M1010PZ (150 µF 63 V polymer) | C5246570 | ext | 9916 | $0.39 | D10×10.5 SMD. ESR/ripple not listed *(unverified)*. |
| Output bulk, 80 V alu | NXA 80V150 10*25 (150 µF 80 V) | C165648 | ext | 3000 | $0.28 | 69 mΩ, 0.9 A. More voltage margin. |
| **Y-capacitor across the barrier** | SCC1808X102K502T (X1/Y2, 250 VAC, 1 nF) | C393742 | ext | 20472 | $0.17 | Use 1–2 in parallel for 1–2.2 nF |
| Y-cap alternatives | SC08B102K302YB (Y2 1 nF 1808) / GA342DR7GF102KW02L (Murata X1/Y2 1 nF) / GA343QR7GD222KW01L (Y3 2.2 nF 1812) | C20611631 / C237595 / C161102 | ext | 15374 / 1943 / 2004 | $0.21 / $0.32 / $0.54 | |
| Non-safety 2–3 kV MLCC (functional isolation only) | C1808X222K202T (2.2 nF 2 kV) / FV42X222K302EFG (2.2 nF 3 kV) / 1206B102K202NT (1 nF 2 kV, **Basic**) | C106129 / C382196 / C9196 | ext / ext / Basic | n/a | $0.12 / $0.12 / $0.02 | The spec requires no safety isolation, so these are acceptable. Prefer Y2 types for 1500 VAC hipot margin. |

---

## 10. Primary current sensing

**Recommendation: current-sense transformer.** A shunt for peak-current/OCP in the bridge return would see I_rms ≈ 13–14 A.
- To reach the LM5046 0.75 V threshold at about 25 A peak, a shunt needs about 30 mΩ, which dissipates **≈ 6 W**.
- A 2 mΩ shunt plus an amplifier would still dissipate about 0.4 W and add amplifier delay.
- A 1:100 CT has about 0.75 mΩ primary resistance (≈ 0.15 W) and gives isolation and clean ground referencing.

**Circuit**
- Put the CT in series with the power-transformer primary, in the bridge midpoint path.
- Full-wave rectify its secondary with 4× fast small-signal diodes (for example 1N4148WS / BAV99).
- Burden resistor: R_CS = 0.75 V / (I_pk,OCP / 100). For 25 A that is 3.0 Ω.
- Add a reset resistor or Zener, and an RC filter (for example 100 Ω / 470 pF) at the LM5046 CS pin.

| Part | LCSC | Stock | Price | Spec | Mouser |
|---|---|---|---|---|---|
| **PA1005.100NLT** (Pulse) | C581384 | 420 | $0.95 | 1:100, 20 A, 0.75 mΩ, 20 kHz–1 MHz, SMD | 673-PA1005.100NLT *(unverified)* |
| FC-SCT5.0-1:100-20A (domestic) | C2917171 | 6909 | $0.80 | 1:100, 20 A, 0.75 mΩ, 2 mH, 5.5 Ω, 1.5 kV | – |
| B82801B0205A100 (TDK) | C531107 | 351 | $1.32 | 1:100, 0.8 mΩ, 50 kHz–1 MHz | |
| SM-LP-5001 (Bourns) | C7503474 | 434 | $3.06 | listed as "Audio transformer" at LCSC, 1:100 *(unverified)* | |
| Coilcraft CS4100V-01L | not found at LCSC | – | – | 1:100, 20 A | 994-CS4100V-01L *(unverified)* |

---

## Datasheet sources

TI:
- LM5046: https://www.ti.com/lit/ds/symlink/lm5046.pdf
- LM5045: https://www.ti.com/lit/ds/symlink/lm5045.pdf
- UCC28951: https://www.ti.com/lit/ds/symlink/ucc28951.pdf
- UCC21222: https://www.ti.com/lit/ds/symlink/ucc21222.pdf
- LMG1210: https://www.ti.com/lit/ds/symlink/lmg1210.pdf
- UCC27211A: https://www.ti.com/lit/ds/symlink/ucc27211a.pdf
- LM5017: https://www.ti.com/lit/ds/symlink/lm5017.pdf

Infineon: `https://www.infineon.com/assets/row/public/documents/24/49/infineon-<part>-datasheet-en.pdf`, for part = bsc074n15ns5, bsc093n15ns5, bsc110n15ns5, bsc016n06ns, bsc028n06ns, bsc220n20nsfd, bsc019n04ls, bsc026n04ls, bsc014n04ls.

onsemi:
- https://www.onsemi.com/download/data-sheet/pdf/ntmfs5c628nl-d.pdf
- https://www.onsemi.com/download/data-sheet/pdf/ntmfs5c442n-d.pdf
- https://www.onsemi.com/download/data-sheet/pdf/ntmfs5c430nl-d.pdf

Vishay:
- SiR180DP: https://www.vishay.com/docs/76233/sir180dp.pdf

EPC:
- EPC2308: https://epc-co.com/epc/documents/datasheets/EPC2308_datasheet.pdf
- EPC2305: https://epc-co.com/epc/documents/datasheets/EPC2305_datasheet.pdf
- EPC2307: https://epc-co.com/epc/documents/datasheets/EPC2307_datasheet.pdf

Chipanalog:
- CA-IS372x (LCSC mirror): https://atta.szlcsc.com/upload/public/pdf/source/20200518/C528650_02353653632F6C7403C36BF37DA2C58D.pdf

Novosense:
- NSi6602: local copy in `datasheets/nsi6602/`, downloaded from a third-party host.

---

## Appendix: superseded 200 V center-tap and 40 V primary data (for reference)

These were dropped after the change to a full-bridge SR and a 20–32 V input.

**200 V SR candidates**
- BSC220N20NSFD (C534425, 39 pcs, $4.54): 17.7/22 mΩ, Qg 34 nC, Qrr 195 nC.
- TPH2900ENH (C5370529, 3451 pcs, 29 mΩ max, Qrr about 300 nC *(unverified)*).
- EPC2307 (C44009358, 146 pcs, $6.04): 200 V, 7.2/10 mΩ, Qoss 58 nC, 220 V transient rating.

**40 V primary candidates**
- BSC019N04LS (C534301, 1176 pcs): 1.5/1.9 mΩ, Qg 41 nC, Qrr 27 nC.
- NTMFS5C442NT1G (C464094): 1.9/2.3 mΩ, 32 nC.
- BSC026N04LS (C3039672, 11483 pcs): 2.1/2.6 mΩ, 32 nC.
