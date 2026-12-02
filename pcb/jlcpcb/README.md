# 48V_Supply2 rev A: JLCPCB order files

Generated 2026-12-01 from `pcb.kicad_pcb` and the schematic, after the layout-review rework (see
[../../LAYOUT_REVIEW.md](../../LAYOUT_REVIEW.md), "Resolution"). The exporter is `tools/kicad/scripts/export_jlcpcb.sh`
(`EXPORT=1 sh gen/make_board.sh` re-runs it). Re-export after every board or schematic change.

DRC at export, with the project rules loaded (isolation 3 mm, switch-node keep-aways, JLC limits):
- 0 errors, 0 unconnected, 0 schematic-parity issues;
- 4 cosmetic `lib_footprint_mismatch` warnings, because footprint silk was moved to F.Fab on the board only.

## Files

| File | Use |
|---|---|
| `pcb_jlcpcb_gerbers.zip` | Upload as the PCB. 13 files: F/In1/In2/B copper, F/B mask, F/B paste, F/B silk, Edge.Cuts, PTH + NPTH drill |
| `gerbers/` | The same files unzipped, for a Gerber viewer check |
| `pcb_BOM_JLC.csv` | Assembly BOM: 61 lines, 153 parts, all with LCSC numbers (DNP and hand-fit parts left out) |
| `pcb_CPL_JLC.csv` | Pick-and-place file: 153 parts, all on the top side, KiCad rotations (check the preview; see the table below) |
| `BOM_full.csv` | Every part: designators, value, MPN, LCSC, Mouser where known, footprint, assembly method, DNP |
| `BOM_mouser.csv` | Mouser order for the parts JLC does not place, plus backups. Quantities are for 5 boards; numbers marked "(inferred)" or "search:" need checking |

## PCB order settings

| Setting | Value |
|---|---|
| Layers | 4 |
| Thickness | 1.6 mm |
| Copper | **2 oz outer, 1 oz inner** (the board's stack-up: 70 µm / 0.21 mm 7628 / 35 µm / ≈ 0.94 mm core / 35 µm / 0.21 mm 7628 / 70 µm). If JLC only offers 0.5 oz inner with 2 oz outer, accept it: the inner planes carry little current (the leg-2 VIN feed has its own F.Cu strip) |
| Size | 114 × 80 mm, 2 mm corner radius, 4 × M3 NPTH |
| Material / Tg | FR-4, standard Tg is enough |
| Surface finish | **ENIG** recommended. The LM5046 is a 0.5 mm-pitch WQFN, and the TDSON-8 FETs and HSOP-8 bucks have large exposed pads |
| Mask / silk | Any colour |
| Via covering | **Tented** (default) |
| Min track / space | 0.15 mm (LM5046 fan-out only); 0.2 mm elsewhere |
| Min via | 0.45 / 0.2 mm (no surcharge); power vias 0.6 / 0.3 |

### Vias in exposed pads

These are unfilled 0.3 mm vias under paste: U1 (LM5046) EP 4 ×, U3 / U7 (LM5019) EP 6 × each. Expect a little solder
wicking and some voiding. These parts dissipate < 0.5 W, so tented vias are acceptable. Epoxy-filled and capped vias
(POFV) are optional, at extra cost.

## Assembly settings

| Setting | Value |
|---|---|
| Type | Standard or Economic, **top side only** (all 153 placed parts are on top) |
| Parts | 25 extended types (≈ $75 loading fee), 33 basic, 3 preferred |

**Check the rotation in JLC's placement preview** for:
- U1 LM5046 (WQFN-28, pin 1);
- U2 LM74700 (SOT-23-6);
- U3 / U7 LM5019 (HSOP-8);
- U5 / U6 UCC21222 (SOIC-16);
- U8 / U9 LTV-217 (SOP-4);
- U10 / U11 TL432 (SOT-23);
- U12 HT7550 (SOT-89);
- the diodes (D1 SMC, D10 SOD-123F, D11);
- the polarity of the hybrid / polymer caps C1, C2, C49, C50, C53.

**Not fitted (DNP, on the board, left out of the BOM / CPL):** R36 / C40 and R39 / C41. These are the SR RC dampers
(2512 18 Ω 1 W + 1206 1 nF C0G). Fit them only if the bench shows they are needed.

## Hand-fit (not in the BOM / CPL)

| Ref | Part | Source | Note |
|---|---|---|---|
| T1 | Coilcraft PL300-103L planar transformer (used in reverse) | Mouser 994-PL300-103L | SMD, about 26 g. **Recommended:** consign it to JLC. Otherwise use a hot plate or preheater: it sits on 2 oz copper with plane connections. Put Kapton (≥ 50 µm) under the ferrite core, which spans the isolation barrier |
| L3 | Coilcraft SER2918H-333KL, 33 µH | Mouser 994-SER2918H-333KL | Same soldering note as T1 |
| J1 | AMASS XT60PW-M (input) | LCSC C98732 | THT. "+" is the upper pin (pad 2, VIN_RAW), "−" the lower one (pad 1, PGND). Check against the moulded marks |
| J2 | AMASS XT30PW-F (output) | LCSC C2913282 | THT. "−" (SGND) upper, "+" (VOUT) lower, as printed on both sides |
| H1–H4 | M3 holes | — | NPTH with a 4 mm copper keep-out. Use nylon shoulder washers (max Ø7 mm) under metal screws into the heatsink |

**Heatsink and gap pad:** `mech/heatsink.scad`, with ready STLs in `mech/stl/`. The gap pad is 1 mm, ≥ 3 W/mK, ≥ 4 kV.
