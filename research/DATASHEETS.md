# Datasheets and reference documents used (not included)

The agents downloaded these documents into `research/datasheets/` while they worked. They are vendor copyright and are
**not** included in this repository. Get them from the manufacturer's website, or from the LCSC part page, using the
part or document number. Paths in the research notes and reviews that point into `research/datasheets/` refer to these
files.

| Folder (as referenced) | Document |
|---|---|
| `lm5046/` | TI LM5046 phase-shifted full-bridge PWM controller (the controller used) |
| `lm5045/` | TI LM5045 full-bridge controller (hard-switched fallback in the same family) |
| `ucc28951/` | TI UCC28951 PSFB controller (compared, rejected: external drivers needed) |
| `ti_rsg0028/` | TI RSG0028 (WQFN-28) package drawing (MPQF190A), used for the LM5046 footprint |
| `lm5019/`, `lm5017/` | TI LM5019 / LM5017 100 V COT buck converters (bias supplies; the LM5019 is used) |
| `lm74700/` | TI LM74700-Q1 ideal-diode controller (reverse polarity) |
| `ucc21222/` | TI UCC21222 isolated dual gate driver (SR drivers) |
| `ucc27211a/`, `lmg1210/`, `nsi6602/`, `ca-is372x/` | Other drivers / isolators compared for the SR stage (rejected; see PLAN §2) |
| `bsc016n06ns/`, `bsc014n04ls/`, `bsc019n04ls/`, `bsc026n04ls/`, `bsc028n06ns/` | Infineon 40 / 60 V OptiMOS MOSFETs (BSC016N06NS used for the bridge and the ideal diode) |
| `bsc074n15ns5/`, `bsc093n15ns5/`, `bsc110n15ns5/`, `bsc220n20nsfd/` | Infineon 150 / 200 V OptiMOS MOSFETs (BSC074N15NS5 used for the SR) |
| `ntmfs5c430nl/`, `ntmfs5c442n/`, `ntmfs5c628nl/` | onsemi MOSFETs (compared) |
| `epc2305/`, `epc2307/`, `epc2308/` | EPC GaN FETs (considered for the SR, PLAN §10) |
| `ltv217/` | Lite-On LTV-217 optocoupler (LCSC C115450) |
| `littelfuse_456/` | Littelfuse 456 series NANO2 fuse (LCSC C315877) |
| `xt60pw-m/`, `xt30pw-f/` | AMASS XT60PW-M / XT30PW-F connectors (LCSC C98732 / C2913282), used for the footprints |
| `cap_*` | Capacitor datasheets of candidates (LCSC C19270538, C53120969, C5246576) |
| `ind_YNR4030-221M/`, `ind_SMDRH104R-221MT/` | Bias inductors (LCSC C724281 used; C10145 compared) |
| `magnetics/` | Coilcraft PL300 planar transformer (used, in reverse), planar transformer catalogue, SER2000/SER2900 chokes (SER2918H used), and the other Coilcraft parts in `research/magnetics.md` |

Other datasheets (passives, small diodes, TL432, Pulse PA1005 current transformer, Vishay IHLP inductor) were read from
their LCSC or manufacturer pages. The LCSC numbers are in `pcb/jlcpcb/BOM_full.csv`.
