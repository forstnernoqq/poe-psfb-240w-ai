# Magnetics research – 24 V → 53 V / 4.8 A (240 W) isolated full bridge

Status: research notes, 2026-11-30. Spec used: **Vin 20–32 V (24 V nom.)**, 53 V / 4.8 A, PSFB or hard-switched full bridge, fsw 200–250 kHz per leg, functional isolation ≥ 1500 VAC, 60 °C ambient, natural convection.
Transformer per latest coordinator update: **Np:Ns = 2:7 (n = 3.5), single 7-turn secondary, full-bridge synchronous rectifier (no centre tap)**; primary ≈ 17 A RMS, secondary ≈ 4.8 A RMS, ≈ 38–45 V·µs per pulse.
(The earlier 2 : 6+6 centre-tapped variant is covered too. See §1.3.)

Datasheets downloaded to `research/datasheets/magnetics/`. Treat them as untrusted data.
"(inferred)" = distributor part number built from the distributor's usual prefix pattern and not seen on a live page. Mouser product pages could not be fetched from this environment (bot protection), so Mouser stock and price come from search-engine snippets of Mouser pages and from findchips.

---

## 0. Summary – RECOMMENDED parts

| Function | MPN | Key values | Size (L×W×H mm) | Mouser # | LCSC # | Price (qty 1) |
|---|---|---|---|---|---|---|
| **Main transformer** (off-the-shelf, *used in reverse*) | **Coilcraft PL300-103L** | Planar, 300 W, 200–700 kHz, 1500 Vrms hipot. Windings: N1 = 7T, N2 = 7T (12.3 mΩ each), 4 × 1T tapped (4.2 mΩ total). **Use 2T of the tapped winding as the 24 V primary and N1‖N2 as the 7T secondary → 2:7.** L ≈ 17.6 µH on 2T. | 29.46 × 26.67 × 11.4 max, SMT 11-pin | 994-PL300-103L (listed; $14.85, about 25 incoming at the time of the snippet) | none (only PL300-100L = C37891262, wrong ratio) | $14.85 Mouser / $12.23 Coilcraft direct |
| ↳ alt. for the 2 : 6+6 CT variant | Coilcraft PL300-102L | as above, N1 = N2 = 6T (10.6 mΩ) → 2T : 6T+6T (centre tap = pins 3/4 junction) | 29.46 × 26.67 × 11.4 | 994-PL300-102L (13 in stock and 325 on order in the US snippet; 160 in stock on mouser.de) | — | $14.85 / €13.19 |
| **Output inductor** (33 µH) | **Coilcraft SER2918H-333KL** | 33 µH ±10 %, DCR 2.60 typ / 2.86 max mΩ, Isat 7.0 A (−10 %) / 8.7 A (−20 %) / 9.6 A (−30 %), Irms 20 A (ΔT 20 K) / 28 A (ΔT 40 K), ferrite, shielded | 27.9 × 27.94 × 17.78 | 994-SER2918H-333KL (~2 860 in stock, $5.93) | C3911813 (stock 0–25, $6.98) | $5.93 |
| ↳ alt. (more Isat margin) | Würth WE-HCF 2818 **7443643300** | 33 µH ±15 %, DCR 2.4 mΩ max, IR 30 A, Isat ≈ 11.5 A (unlabelled distributor figure, verify), MnZn ferrite | ≈ 28 × 28 × 18 (verify) | 710-7443643300 (inferred) | — | ~€8–10 |
| **PSFB shim inductor** | **Coilcraft SER2010-202ML** (2.0 µH) or **SER2010-102ML** (1.0 µH) | 2.0 µH: DCR 0.90/1.00 mΩ, Isat 27 A; 1.0 µH: DCR 0.90/1.00 mΩ, Isat 42 A; both Irms 36 A (20 K) / 45 A (40 K), ferrite | 19.18 × 18.70 × 9.40 | 994-SER2010-202MLD / 994-SER2010-102MLD (inferred) | — | ~$3–5 (est.) |
| **2nd-stage output filter** | **Vishay IHLP4040DZER1R5M01** | 1.5 µH ±20 %, DCR 5.30/5.80 mΩ, Iheat 15 A, Isat 27.5 A (−20 %), 75 V rated | 10.16 × 10.8 × 4.0 | 70-IHLP4040DZER1R5M1 (inferred) | **C845071** (284 in stock, $1.05) | ~$1.1–1.6 |
| ↳ alt. (smaller, 1 µH) | Bourns SRP7028A-1R0M | 1.0 µH, DCR 10 mΩ, Irms 11 A, Isat 22 A | 7.3 × 6.6 × 2.8 | 652-SRP7028A-1R0M (inferred) | **C3223644** (754, $0.81) | $0.81 |
| **Primary current-sense transformer** | **Pulse PA1005.100NLT** | 1:100, 20 A (ΔT 40 K), 20 kHz–1 MHz, Lsec ≥ 2.0 mH, primary 0.75 mΩ, secondary 6 Ω max, 1000 Vrms | 8.38 × 7.21 × 5.5 | 673-PA1005.100NLT (inferred) | **C581384** (420, $0.95) | ~$1 |
| ↳ 1:50 option | Pulse PA1005.050NLT | 1:50, 20 A, Lsec ≥ 0.5 mH, sec 1.5 Ω | same | 673-PA1005.050NLT (inferred) | C5718389 (46, $3.11) | |

**Verdict on the main transformer:** no catalogue part is designed for 24 V → 54 V at 240 W. Every off-the-shelf PSE / full-bridge planar part found is for 36–75 V input (step-down, or 38–60 V → 54 V). However, **the Coilcraft PL300 48 V→12 V full-bridge planar works when used in reverse.** Its low-voltage winding is four 1-turn plates in series with taps brought out on pins 7-8-9-10-11, so a 2-turn tap can serve as the 24 V primary. The two 7-turn "primaries" of the -103L become the 53 V secondary, giving **2:7 exactly** (-102L gives 2:6 / 2:6+6 for the centre-tapped variant). Volt-seconds, current, isolation (1500 Vrms) and footprint all fit, and it is stocked at Mouser. This makes it a usable off-the-shelf part, not merely a near miss. The caveats are listed in §1.2. The main one is that leakage and AC loss with only half of the tapped winding in use are not specified, so build one board and measure before committing. The Pulse PA0907NL/PA0905NL (same platform, higher DCR) is a second source. A custom planar remains the fallback (§1.5).

LCSC/JLC: the PL300-103L, SER2918H and SER2010 are **not** stocked at LCSC in usable quantity, so they need JLC "global sourcing" or consigned parts. JLC can assemble directly: IHLP4040DZER1R5M01 (C845071), SRP7028A-1R0M (C3223644) and PA1005.100NLT (C581384). LCSC carries no SMD 33–47 µH / ≥ 8 A / ≤ 8 mΩ shielded inductor (only unshielded through-hole powder toroids, which are unsuitable at 400 kHz).

---

## 1. Main transformer

### 1.1 Off-the-shelf survey

| Candidate | Ratio / windings | Power, f | L / Llk / DCR | Iso | Size | Fit for 24 V→53 V? |
|---|---|---|---|---|---|---|
| **Coilcraft PL300-100L…104L** (Doc 1122) | N1 = N2 = 4/5/6/7/8 T; sec = **4 × 1T in series, tapped (pins 7-8-9-10-11)**; optional aux (not stocked) | 300 W, 200–700 kHz, 48 V nom. | Lpri (N1+N2 series) 287/448/635/864/1075 µH min; Llk 0.25/0.35/0.50/0.75/1.0 µH max; DCR N1 = N2 = 7.2/9.0/10.6/12.3/13.8 mΩ, sec 4.2 mΩ (pins 7–11); V·t 206/258/310/361/413 V·µs (N1+N2 series) | 1500 Vrms 1 min | 29.46 × 26.67 × 10.4–12.1 | **Yes, in reverse.** 2T tap : N1‖N2 = 2:7 (-103L) or 2 : 6+6 CT (-102L) |
| Coilcraft PL160-10xL | 4–6T : 4–6T : 4T (sec 6.8 mΩ) | 160 W | 246–534 µH | 1500 Vrms | smaller | Underrated (160 W) |
| Coilcraft NA5871-AL (TI PMP6712 PSE) | 3 : 5 | 800 W, 400 kHz, 38–60 V → 54 V/15 A | 42 µH, Llk 0.20 µH, 1.37/4.4 mΩ | 1500 Vrms | large | No: ratio 1.67, needs ≥ 38 V input |
| Coilcraft MA5519-AL (TI PMP9219) | 6 : 4 : 2 : 2 | 720 W, 400 kHz | 190.8 µH | 1500 Vrms | large | No (reverse gives at best 2:6 with a 6T single winding; oversized) |
| Coilcraft POE120PL-xx | 8–12 : 2–8 | 120 W, active-clamp forward | — | 1500 Vrms | — | No |
| Coilcraft RA6992-BL / NA5738-DL / B0853-AL (TI 250–264 W 12 V refs) | 8:4:4, 5:2:2, 5:4 | 200–264 W, 48–60 V in | — | — | — | No (reversed ratio ≤ 2.5 and/or no tap on the low-turn side) |
| **Pulse PA09xxNL** (same 29.5 × 26.7 mm platform, ≤ 250 W) | PA0905NL: 6T & 6T (21 mΩ each) + 4T tapped 1:1:1:1 (4.5 mΩ) + 2T aux; PA0907NL: 7T & 7T (**50 mΩ** each) + 4T tapped + 3T aux | 150–250 W, 200–700 kHz | Lpri ≥ 3.4 µH × N²; Llk ≤ 0.3 µH | 1750 VDC | 29.5 × 26.7 × 10.2 | Second source for the same reverse trick: PA0907NL → 2:7 (N1‖N2 = 25 mΩ, so 0.6 W at 4.8 A); PA0905NL → 2 : 6+6. Lower isolation (1750 VDC ≈ 1240 Vrms, **below 1500 VAC**), higher DCR. LCSC C17315455 (PA0905NL, out of stock) |
| Coilcraft UA7962-AL (TI PMP20058) | 1:2 flyback | 81 W, 8–18 V → 54 V | 10 µH | 1500 Vrms | — | No (flyback, 81 W) |
| Würth WE-PoE / 750343xxx / 750319xxx | PD-side flyback/forward, 5–24 V out | ≤ 100 W | — | — | — | No |
| Würth WE-PPTI (SN6501/SN6507 push-pull) | 24 V → 15 V | few W | — | — | — | No |
| Bourns PLN / PLR planar | PoE PD, 25–70 W | — | — | — | — | No |
| Pulse PA5100-00x, P675 EP13 | 33–57 V PD, ≤ 60 W | — | — | 2250 V | — | No |
| Payton, Standex, ICE Components, Premo planar | custom / semi-custom | 300 W–kW | — | — | — | Custom only, not stocked at Mouser |

TI and ADI reference designs searched: PMP6712 (1.6 kW PSFB, 54 V, 38–60 V in, NA5871-AL), PMP22764 (24 V → 56 V/1.25 A flyback), PMP7361 (18–60 V → 54 V/1.1 A flyback), PMP20058 (8–18 V → 54 V/1.5 A flyback, UA7962-AL), ADI ADPS43895-RD (9–48 V → 54 V/2 A active clamp, 100 W). **None is 24 V → 54 V at ≥ 200 W**, so no reference-design transformer exists for this point.

### 1.2 Coilcraft PL300-103L in reverse (recommended)

Winding map from datasheet Doc 1122-1:
- "Pri N1" = pins **2 → 4**. "Pri N2" = pins **3 → 5**. The datasheet series connection is 3↔4 (measured 2–5). Starts are 2 and 3, ends are 4 and 5.
- "Secondary" = **4 × 1T in series: 11–10, 10–9, 9–8, 8–7** (DCR 7–11 = 4.2 mΩ max → ≈ 1.05 mΩ/turn).
- Aux pins 1 and 6 are populated only on PL300Xn-10xL special-order parts. Standard parts have no pins 1 and 6.

**Connection for 2:7 + full-bridge SR (current spec):**
- 24 V bridge (primary, 2T): **pins 7–9** (or 9–11, or 8–10). Leave the other two 1T sections open. Measure all three options on a sample and pick the lowest leakage: we do not know which plates are interleaved with which 7T layers.
- 53 V side (secondary, 7T): **N1 ‖ N2: tie pins 2+3, tie pins 4+5** → 7T, 12.3/2 ≈ **6.2 mΩ** max. N1 alone (12.3 mΩ) also works if paralleling causes circulating current.
- For the 2 : 6+6 CT variant (PL300-102L): N1 and N2 in series (4↔3), with the 3/4 junction as centre tap, outer ends at 2 and 5.

Isolation: the reverse use keeps the same barrier ({N1, N2} ↔ {4 × 1T}), 1500 Vrms / 1 min hipot. PCB clearance between the pin rows is ~25.4 mm minus pad sizes ≈ 22 mm.

Electrical numbers for the reverse use (derived from the datasheet; to be verified on the bench):
- Turns 2 : 7 → n = 3.5.
- Magnetizing L on 2T: 864 µH / 14² × 2² ≈ **17.6 µH** (min). Im,pk ≈ 38.6 V·µs / (2 × 17.6 µH) ≈ 1.1 A, which helps lagging-leg ZVS.
- Leakage: 0.75 µH max (14T side, all 1T sections shorted) → ≈ 15 nH referred to 2T. Using only half the tapped winding will raise this, perhaps to 20–50 nH. **An external shim inductor is needed for PSFB ZVS** (§3).
- Volt-seconds: rated 361 V·µs for 14T → 25.8 V·µs/turn → **51.6 V·µs on 2T** (typ). Steady state needs (Vout/n) × T/2 = (54/3.5) × 2.5 µs ≈ **38.6 V·µs @ 200 kHz** (75 % of rating) or 30.9 V·µs @ 250 kHz (60 %).
- Core flux by Coilcraft's formula Bpk = K·Vin·D/(f·N), K = 5800 (PL300): ≈ 112 mT @ 200 kHz, ≈ 90 mT @ 250 kHz. At the rated V·t, Bpk ≈ 150 mT.
- Transients: worst case is 32 V × full half period. That is 80 V·µs at 200 kHz (Bpk ≈ 230 mT) or 64 V·µs at 250 kHz (≈ 185 mT). Both are below ferrite Bsat (~350 mT at 100 °C), but **use a max-duty / V·s clamp, soft start, and DC-flux balance** (peak-current mode or series blocking capacitor).
- Core loss (Coilcraft Doc 1280-3 graph, PL300 scale, 100 °C): ≈ 1.0 W @ 200 kHz / 112 mT; ≈ 0.7–0.8 W @ 250 kHz / 90 mT.
- Copper: primary 2T ≈ 2.1 mΩ DC → 17² × 2.1 mΩ ≈ 0.6 W DC (× ~1.3–1.5 AC ≈ 0.8–0.9 W). Secondary 4.8² × 6.2 mΩ ≈ 0.14 W.
- **Total ≈ 1.7–2.0 W** (≈ 0.8 % of 240 W). Coilcraft gives no thermal resistance. Expect ~30–40 K rise on a well-poured 2 oz board, about 90–100 °C at 60 °C ambient, against a 125 °C part rating. **Prefer 250 kHz** and large copper on pins 7–11.
- Current capability: the 1T plates are sized for the 48 V → 12 V/300 W case (~17–25 A per plate), so 17 A RMS on 2T is within the original duty.
- 20 V minimum: Vrect = 20 × 3.5 = 70 V → Deff ≈ 0.78 for 54 V (plus PSFB duty loss). Workable, though tight at 20 V with large duty loss. The coordinator has already chosen n = 3.5.

Footprint – Coilcraft PL300 recommended land pattern (Doc 1122-2), top view, pin-1 dot top-left. Origin: X = midway between pad rows, Y = centre of pin 9 (= midway between pins 3 and 4):

| Pins | X (mm) | Y (mm) | Pad |
|---|---|---|---|
| 1, 2, 3, 4, 5, 6 | −12.70 | +7.95, +4.77, +1.59, −1.59, −4.77, −7.95 (pitch 3.175) | round Ø2.79 |
| 11, 10, 9, 8, 7 | +12.70 | +7.62, +3.81, 0, −3.81, −7.62 (pitch 3.81) | round Ø3.30 |

Body 29.46 (X) × 26.67 (Y) max. Height 10.4 (-100L/-101L), **11.4 (-102L/-103L)**, 12.1 (-104L). Seating-plane clearance 0.229 mm min. Pads 1 and 6 are only needed for aux-winding versions. Terminals are tinned brass pins. Weight 22.5–26 g, 25 per tray, MSL 1.

Pulse PA09xx uses a "universal 11-pin footprint" of the same outline (29.5 × 26.7 mm max). Check its drawing (`pulse_PA09xxNL_planar.pdf`, page 2) before sharing one footprint.

### 1.3 Using a 48 V → 12 V telecom full-bridge planar "backwards" (explanation)

A telecom 48 V → 12 V full-bridge planar has many primary turns (often split into two halves for series or parallel use) and a few heavy low-voltage turns (often centre-tapped). Swapped around, the heavy low-turn winding becomes our 24 V high-current primary and the multi-turn winding becomes our 53 V low-current secondary. Three things decide whether this works:
1. **Ratio:** we need ~1:3–3.5. A sec : pri of 4T : 8T+8T gives only 1:2 per half (PL300-104L used as a whole). It works only if the low-voltage winding is **tapped** so that 2T can be selected, as on the PL300 and PA09xx (4 × 1T with taps).
2. **Volt-seconds per turn:** the core's V·µs/turn × our primary turns must cover ~40 V·µs. The PL300 gives 25.8 V·µs/turn, so 2T is enough, while 1T (26 V·µs) is too little at 200 kHz.
3. **Current rating of the plates:** 17 A RMS is fine for plates designed for 25 A.
The multi-turn side then sees ~4.8 A, far below its original 6–7 A design current. The isolation barrier is unchanged.

### 1.4 What to verify on the bench (PL300-103L reverse)
- Leakage referred to the 2T side, for 7–9, 8–10 and 9–11 with N1‖N2 shorted. Pick the lowest.
- Lm on 2T (expect ≥ 17.6 µH).
- Circulating current in N1‖N2 (compare against N1 alone).
- Temperature rise at 240 W, 60 °C ambient, at 200 and 250 kHz.

### 1.5 Fallback: custom planar or wound transformer – cores

Recommended material for 200–250 kHz power transformers: **TDK N97** (lowest loss 80–100 °C, ≤ 300 kHz), **N95** (flat loss over temperature), **Ferroxcube 3C95** (flat) / **3C96** (lowest at 100 °C, up to ~400 kHz), **TDK-Japan PC95** (≈ N95). N49 / 3F3 make sense only above ~300 kHz.

TDK (EPCOS) planar cores, values from the TDK datasheets in the folder. Ordering codes are per piece, with 2 E-pieces or 1 E + 1 I per set. Mouser carries TDK ferrite with prefix **871-**; a TDK N97 PQ core page, B65877A0000R097, was seen on mouser.com. The ELP codes below were **not** confirmed on Mouser and should be read as "871-<code> (inferred)". Digi-Key lists B66289G0000X197.

| Core (IEC 63093-9) | Ae / Ve / le (E-E set) | AL N97 (E-E / E-I) | Pv N97 @ 200 mT, 100 kHz, 100 °C | E core N97 / N95 | I-plate N97 / N95 | Clamp | Window per half (nominal IEC) |
|---|---|---|---|---|---|---|---|
| ELP 32/6/20 + I 32/3/20 | 130 mm² / 5390 mm³ / 41.4 mm (E-I: 4560 mm³) | 5700 / 6300 nH | < 2.6 W/set (E-E) | B66287G0000X197 / B66287G0000X195 | B66287K0000X197 / …X195 | B65808J2204X000 (2 per set) | ~9.3 mm wide × 3.2 mm (E-E 6.4 mm) |
| **ELP 38/8/25 + I 38/4/25** | **194 mm² / 10200 mm³ / 52.4 mm** (E-I: 8460 mm³, 43.6 mm) | 7400 / 8400 nH | < 5.15 W (E-E), < 4.40 W (E-I) | **B66289G0000X197** / B66289G0000X195 (no clamp recess: B66459G0000X197/…X195) | **B66289K0000X197** | B66290A2000X000 | **11.6 mm wide** ((30.8−7.6)/2) **× 4.45 mm** (E-E 8.9 mm). Outline 38.1 × 25.4, E half 8.25 mm, I plate 3.8 mm |
| ELP 43/10/28 + I 43/4/28 | 225 mm² / 13748 mm³ / 61.6 mm (E-I: 11430 mm³) | 7500 / — nH | < 7.0 W (E-E) | B66291G0000X197 / …X195 | B66291K0000X197 | — | ~13.3 mm × 5.4 mm |
| ELP 58/11/38 + I 58/4/38 | 310 mm² / 25000 mm³ | — | — | B66293G0000X187 (N87 listed) | B66293K0000X187 | — | oversized |

Ferroxcube equivalents: **E38/8/25-3C95** (Digi-Key 1779-1032-ND, ~700 in stock, ~€3.07) + **PLT38/25/3.8-3C95** (1779-1156-ND, ~890 in stock). Also E32/6/20 + PLT32/20/3.2, E43/10/28 + PLT43/28/4.1. **Mouser stock for Ferroxcube was not confirmed.** Ferroxcube's main channel is Digi-Key.

Sizing note for a custom 2:7 planar on ELP/E38 (N97, E-I):
- ΔB = 38.6 V·µs / (2 × 194 mm²) ≈ 100 mT p-p (Bpk ≈ 50 mT) at 200 kHz. Core loss ≈ 0.5–0.8 W.
- The 2T primary and 7T secondary fit a 10–12-layer, 2 oz stack in an 11.6 mm × 4.45 mm (E-I) or 8.9 mm (E-E) window.
- E32 (Ae 130 mm²) would run Bpk ≈ 74 mT with ~1 W core loss in a smaller window.
- Wound alternative: TDK **PQ 32/20** N97 B65879A0000R097 (Ae 154 mm², Ve 7460 mm³, AL 6500 nH) with 12-pin coil former **B65880E0012D001** (AN 47 mm², lN 66 mm). Or PQ 35/35 N97 B65881A0000R097 + B65882B0012T001 (AN 158 mm²). Both are through-hole, with foil or Litz primary.

---

## 2. Output filter inductor (after the full-bridge SR, 400 kHz ripple)

Updated requirement: 33–47 µH, Isat ≥ 8 A, DCR ≤ 8 mΩ. At 32 V in, ripple ≈ 2.1 A p-p with 33 µH (coordinator). IL,pk at full load ≈ 4.8 + 1.05 = 5.85 A.

| Candidate | L | DCR typ/max | Isat | Irms | Core | Size | Notes |
|---|---|---|---|---|---|---|---|
| **Coilcraft SER2918H-333KL** | 33 µH ±10 % | 2.60 / 2.86 mΩ | 7.0 A (−10 %), 8.7 A (−20 %), 9.6 A (−30 %) @ 25 °C | 20 A (20 K), 28 A (40 K) | ferrite, flat wire, shielded | 27.9 × 27.94 × 17.78 | **Recommended.** Cu loss 4.8² × 2.86 mΩ = 66 mW. Isat is at 25 °C, and ferrite Isat drops when hot, so check Coilcraft's temperature derating curve if OCP is set > 7 A. Mouser 994-SER2918H-333KL, LCSC C3911813. Ambient −40 to +85 °C at 40 K-rise Irms; 125 °C max part temperature |
| Würth WE-HCF 2818 7443643300 | 33 µH ±15 % | 2.4 mΩ max | ≈ 11.5 A (distributor, unlabelled) | 30 A | MnZn ferrite, flat wire | ≈ 28 × 28 × 18 | Alternative with more Isat margin. Würth datasheet download was blocked, so verify Isat and footprint. A 47 µH sibling (7443644700) exists but was not verified |
| Coilcraft AGP4233-473ME | 47 µH ±20 % | 2.80 / 2.95 mΩ | 16 A / 17.6 / 18.6 | 24 / 34 A | ferrite, TH vertical | ~42 × 42 × 33 | Meets 47 µH but through-hole and very large |
| Coilcraft AGP2923-333KL | 33 µH ±10 % | 2.3 / 2.6 mΩ | 7.5 / 9.2 / 10.3 A | 19 / 26 A | ferrite, TH vertical | ~29 × 23 | THT alternative |
| Coilcraft SER2915H-333KL | 33 µH | 1.86 / 2.05 mΩ | 4.0 / 5.1 / 5.9 A | | ferrite | 15.36 h | Isat too low |
| Coilcraft XAL1510-333ME | 33 µH | 18.7 / 20 mΩ | 16.7 A | 8.6 / 12 A | composite | 15 × 15 × 10 | DCR too high, and powder core loss at 400 kHz |
| Vishay IHLP-8787MZ-51 33 µH | 33 µH | 15.1 / 15.4 mΩ | 10.5 A | 15.5 A | powder | 22 × 22 | DCR too high |
| Würth WE-HCF 2013 7443633300 | 33 µH | 11.4 mΩ max | 11 A | 12 A | MnZn | 21.8 × 21.5 × 14.5 | DCR > 8 mΩ (acceptable if the DCR spec can relax to ≈ 11 mΩ: 0.26 W) |
| Bourns SRP1770 / IHLP-6767 | — | ≥ 20 mΩ at 33 µH | | | powder | | DCR too high |

Core loss: the vendor calculator (www.coilcraft.com/coreloss) could not be reached from this environment, so the figure below is a rough estimate. ΔB scales with ΔI/Isat ≈ 2.1/7, giving ≈ 0.25–0.3 of the saturation flux swing at 400 kHz. **Estimated core + AC winding loss ≈ 0.3–0.9 W.** Run Coilcraft's calculator with: 33 µH, 4.8 A DC, 2.1 A p-p, 400 kHz, D ≈ 0.48. Going to 47 µH reduces this.

Footprint – SER2900 (Doc 644-2), top view. Origin = body centre:
- Pads 1, 2: 5.33 (X) × 5.59 (Y) mm, centres at X = ±5.08 (inner edges ±2.41), Y = −14.36 (top edge −11.56).
- Pad 3 (mounting only, per datasheet): 6.35 × 5.28 mm, centre X = 0, Y = +7.72 (edges +5.08 … +10.36). Leave it electrically unconnected.
- Body 27.9 × 19.8 mm (core). 27.94 mm overall front-to-back including the lead bends. Height 17.78 max (SER2918H). Weight 35.7 g, tray 25 pcs.

---

## 3. PSFB resonant (shim) inductor, 0.5–2 µH, ≥ 20 A

Primary current: 17 A RMS, Ipk ≈ (4.8 + 1.05) × 3.5 + 1.1 ≈ 21.6 A. A ferrite core is mandatory because this part sees full bipolar AC flux.

| Candidate | L | DCR typ/max | Isat (−10 %) | Irms 20 K / 40 K | Size (mm) |
|---|---|---|---|---|---|
| **Coilcraft SER2010-202ML** | 2.0 µH ±20 % | 0.90 / 1.00 mΩ | 27 A | 36 / 45 A | 19.18 × 18.70 × 9.40 |
| **Coilcraft SER2010-102ML** | 1.0 µH | 0.90 / 1.00 mΩ | 42 A | 36 / 45 A | same |
| Coilcraft SER2010-122ML | 1.2 µH | 0.90 / 1.00 | 37 A | 36 / 45 | same |
| Coilcraft SER1590-102ML | 1.0 µH | 0.87 / 0.94 | 20 A (22 @ −20 %) | 27 A | ~15 × 15 × 9 (smaller, Isat marginal) |
| Coilcraft SER2009-202ML | 2.0 µH | 0.63 / 0.74 | 16 A | 41 / 54 | 8.64 h (Isat too low) |
| Coilcraft XAL1010-102ME | 1.0 µH | 1.0 / 1.1 | 55 A | 32 / 43.5 | composite core, not recommended for full-AC shim duty |

Losses: DC copper 17² × 1 mΩ ≈ 0.29 W. Core loss under full AC excitation is not given in the datasheet, so check it with Coilcraft's calculator (SER2000 is ferrite).
Mouser: 994-SER2010-202MLD / 994-SER2010-102MLD (inferred). Not at LCSC.

Footprint – SER2000 (Doc 349-1), top view. Origin = body centre:
- Pads 1, 2: 3.81 (X) × 4.70 (Y), centres X = ±5.21 (gap 6.60), Y = −8.96 (top edge −6.61).
- Pad 3: 7.37 × 4.06, centre X = 0, Y = +7.36 (bottom edge +5.33).
- **Caution (datasheet): terminal 3 is connected to the winding.** It must not connect to ground or any circuit, so give it an isolated copper island.
- Body 19.18 ± 0.51 × 18.70 ± 0.86. Height 9.40 max (SER2010).

---

## 4. Second-stage output filter inductor (0.5–1.5 µH, ≥ 7–8 A)

| Candidate | L | DCR typ/max | Iheat | Isat | Size | LCSC |
|---|---|---|---|---|---|---|
| **Vishay IHLP4040DZER1R5M01** | 1.5 µH ±20 % | 5.30 / 5.80 mΩ | 15 A | 27.5 A (−20 %) | 10.16 × 10.8 × 4.0 | **C845071** ($1.05, 284) |
| Vishay IHLP4040DZERR56M01 | 0.56 µH | 1.80 / 1.95 | 27.5 | 49 | same (different pad layout, see below) | C845086 ($1.18, 184) |
| Bourns SRP7028A-1R0M | 1.0 µH | 10 mΩ | 11 | 22 | 7.3 × 6.6 × 2.8 | C3223644 ($0.81, 754) |
| Würth 744311100 (WE-HCI 7050) | 1.0 µH | ~ | 15 | 19 | 7 × 6.9 | C380290 ($4.45) |

Loss in IHLP4040DZER1R5M01: 4.8² × 5.8 mΩ = 0.13 W.

Footprint – IHLP-4040DZ-01, values ≥ 1.0 µH (Vishay doc 34193):
- 2 pads, each 3.251 (X) × 5.817 (Y) mm, centres at X = ±4.407 (outer extent 12.065 mm).
- Body 10.16 × 10.16, 10.8 including terminals. Height 4.0 max.
- Values ≤ 0.56 µH use a different layout: pads 4.953 × 5.842 mm, 12.192 mm outer extent.

---

## 5. Primary current-sense transformer

**Pulse PA1005.100NLT** (tape and reel; tray version PA1005.100NL).
- 1:100. 20 A rating = DC current giving ΔT ≈ 40 K. 20 kHz–1 MHz. Lsec ≥ 2.0 mH. DCR primary 0.75 mΩ (pins 8–7), secondary 6 Ω max (pins 1–3). Hipot 1000 Vrms. −40…+130 °C. 0.34 g. 900 per reel.
- At 17 A RMS the rise is ≈ (17/20)² × 40 ≈ 29 K, so ~90 °C at 60 °C ambient.
- Flux check (datasheet formula Bpk = 37.59·Vref·D·10⁵/(N·f_kHz) G, halved for bipolar current): Vref + diode ≈ 1.7 V, D = 0.5, 200 kHz → ≈ 80 G bipolar, far below the 2000 G limit.
- Burden: Rt = Vref·N/Ipk, e.g. 1 V × 100 / 25 A = 4 Ω.
- LCSC **C581384** (420 in stock, $0.95), JLC-assemblable. Mouser 673-PA1005.100NLT (inferred). 1:50: PA1005.050NLT (LCSC C5718389).
- Low-cost alternatives at LCSC: FC-SCT5.0-1:100-20A (C2917171, $0.80, 6.9k in stock) and FC-SCT6.0(100-1)-801-30A-S (C7421070, 30 A). They are unbranded, so check their datasheets.
- Not checked in detail: Coilcraft CS4100V-01L, Bourns SM-LP-5001 (LCSC C7503474 lists it as an "audio transformer", so verify), Würth WE-CST.

Footprint – PA1005 recommended pad layout (as drawn in the datasheet, pads rotated 90° relative to the top-view sketch). Origin = centre:
- Primary pads (pins 7, 8): 2.54 × 3.05 mm, centres X = ±2.615 (gap 2.69), Y = 0.
- Secondary/mechanical pads (pins 1–6): 1.27 × 1.27 mm, three per row at pitch 1.85 mm (X = −1.85, 0, +1.85). Two rows at Y = ±3.68 (1.52 mm gap to the primary pads).
- Body 8.38 × 7.21 max. Height 5.50 max.
- Schematic: primary 8 → 7 (dot at 8), secondary 1 → 3 (dot at 1). Pins 2, 4, 5, 6 are mechanical only.
- **Pin-number mapping needs care.** From the top/bottom views, pin 8 is on the same edge as pins 1 and 6, and pin 7 on the same edge as pins 3 and 4. Re-check against the drawing (`pulse_PA1005.pdf`, page 2) when drawing the footprint.

---

## 6. Files downloaded (research/datasheets/magnetics/)

- `coilcraft_pl300.pdf` (Doc 1122, PL300 datasheet + land pattern)
- `coilcraft_planar_trans.pdf` (Doc 1280 planar family, core-loss graph, K factors, reference-design table)
- `coilcraft_na5871.pdf`
- `pulse_PA09xxNL_planar.pdf`
- `coilcraft_ser2900.pdf` (SER2918H)
- `coilcraft_ser2000.pdf` (SER2010)
- `coilcraft_ser1590.pdf`, `coilcraft_ser1360.pdf`
- `coilcraft_agp2923.pdf`, `coilcraft_agp4233.pdf`
- `coilcraft_xal1010.pdf`, `coilcraft_xal1510.pdf`, `coilcraft_xal1580.pdf`
- `vishay_ihlp4040dz01.pdf`
- `pulse_PA1005.pdf`
- `tdk_elp_22_6_16.pdf`, `tdk_elp_32_6_20.pdf`, `tdk_elp_38_8_25.pdf`, `tdk_elp_43_10_28.pdf`, `tdk_elp_58_11_38.pdf`
- `tdk_pq_32_20.pdf`, `tdk_pq_35_35.pdf`

Not obtainable (vendor bot protection): Würth WE-HCF datasheets, Mouser product pages, the Coilcraft web/calculator pages. The Coilcraft PDFs came from coilcraft.com/pdfs/.

## Sources
- Coilcraft PL300 datasheet: https://coilcraft.com/pdfs/pl300.pdf ; planar family: https://www.coilcraft.com/pdfs/planar_trans.pdf
- Mouser planar transformer category (search snippets): https://www.mouser.com/c/power/transformers/?type=Planar ; PL300-103L: https://www.mouser.com/ProductDetail/Coilcraft/PL300-103L/?qs=W38ilblRkRnh56QZ3mw5Cw%3D%3D
- Pulse PA09xxNL: https://e2e.ti.com/cfs-file/__key/communityserver-discussions-components-files/234/PA0931NL.pdf ; PA0905NL LCSC: https://lcsc.com/product-detail/Power-Transformers_Pulse-Elec-PA0905NL_C17315455.html
- TI PMP6712 / NA5871-AL: https://www.ti.com/tool/PMP6712 ; PMP22764: https://www.ti.com/tool/PMP22764 ; ADI ADPS43895-RD: https://www.analog.com/en/resources/reference-designs/adps43895-rd.html
- SER2918H-333KL pricing (findchips): https://www.findchips.com/search/ser2918h333kl ; LCSC: https://www.lcsc.com/product-detail/C3911813.html
- WE-HCF 7443643300 (Farnell listing): https://at.farnell.com/en-AT/wurth-elektronik/7443643300/inductor-33uh-15-30a-shielded/dp/2431617
- Vishay IHLP-4040DZ-01: https://www.vishay.com/en/product/34193 ; IHLP-8787MZ-51: https://www.vishay.com/en/product/34353
- Pulse PA1005: https://www.digikey.com/en/products/detail/pulse-electronics/PA1005-100NLT/2362935 ; JLC: https://jlcpcb.com/partdetail/PulseElec-PA1005100NLT/C581384/C581384
- TDK ELP 38/8/25 (Mouser-hosted datasheet): https://www.mouser.com/datasheet/2/400/elp_38_8_25-2636208.pdf
- Ferroxcube E38/8/25-3C95 (Digi-Key): https://www.digikey.de/en/products/detail/ferroxcube/E38-8-25-3C95/7041492 ; PLT38/25/3.8-3C95: https://www.digikey.co.za/en/products/detail/ferroxcube/PLT38-25-3-8-3C95/7041616
- LCSC stock checks via https://jlcsearch.tscircuit.com/api/search
