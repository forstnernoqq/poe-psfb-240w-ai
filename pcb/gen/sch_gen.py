"""48V_Supply2 schematic generator (KiCad 10), built on tools/kicad/scripts/schgen.py.

Run:  /usr/bin/python3 sch_gen.py [OUTDIR]        (default OUTDIR = ..  i.e. the pcb/ project folder)
Writes pcb.kicad_sch (root) + input.kicad_sch, bridge.kicad_sch, secondary.kicad_sch, feedback.kicad_sch,
gen/intent.json (intended netlist by ref.pin for check_netlist.py) and gen/parts.json (BOM data).

Source of truth: ../../PLAN.md (block description, net names) and ../../calc/CALCULATIONS.md (values).
Coordinates are in units of 2.54 mm (half units allowed), y down.
"""
import sys, os, json, collections
sys.path.insert(0, os.environ.get('KICAD_SCRIPTS') or os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'tools', 'kicad', 'scripts'))
import schgen as G
from schgen import Pt, P

HERE = os.path.dirname(os.path.abspath(__file__))
PCB = os.path.dirname(HERE)
G.PROJLIBS.update({'pcb': f'{PCB}/pcb.kicad_sym', 'WRT_passives': f'{PCB}/WRT_passives.kicad_sym'})
G.PROJECT = 'pcb'
DATE, REV = '2026-11-30', 'A (draft 1)'
ROOT_UUID = 'f44e14ce-8248-49c3-b2e8-fe0cb2d57c8a'      # uuid of the project's original (empty) root sheet

# Connector polarity (footprint pad numbers): set from research/footprints.md
J1_PLUS, J1_MINUS = '2', '1'     # XT60PW-M  (verify: footprints.md)
J2_PLUS, J2_MINUS = '2', '1'     # XT30PW-F  (verify: footprints.md)

# ------------------------------------------------------------------ parts database
# key -> (LCSC, MPN, JLC class B/P/E/hand). Checked on jlcsearch.tscircuit.com 2026-11-30.
DB = {
    # resistors 0603 1 % (UniOhm 0603WAF, Basic)
    'R 1': ('C22936', '0603WAF100KT5E', 'B'), 'R 2.2': ('C22939', '0603WAF220KT5E', 'B'),
    'R 10': ('C22859', '0603WAF100JT5E', 'B'), 'R 47': ('C23182', '0603WAF470JT5E', 'B'),
    'R 100': ('C22775', '0603WAF1000T5E', 'B'), 'R 1k': ('C21190', '0603WAF1001T5E', 'B'),
    'R 1.8k': ('C4177', '0603WAF1801T5E', 'B'), 'R 2.7k': ('C13167', '0603WAF2701T5E', 'B'),
    'R 3.9k': ('C23018', '0603WAF3901T5E', 'B'), 'R 4.7k': ('C23162', '0603WAF4701T5E', 'B'),
    'R 4.99k': ('C23046', '0603WAF4991T5E', 'B'), 'R 6.2k': ('C4260', '0603WAF6201T5E', 'B'),
    'R 9.1k': ('C23260', '0603WAF9101T5E', 'B'), 'R 10k': ('C25804', '0603WAF1002T5E', 'B'),
    'R 20k': ('C4184', '0603WAF2002T5E', 'B'), 'R 24k': ('C23352', '0603WAF2402T5E', 'B'),
    'R 33k': ('C4216', '0603WAF3302T5E', 'B'), 'R 47k': ('C25819', '0603WAF4702T5E', 'B'),
    'R 49.9k': ('C23184', '0603WAF4992T5E', 'B'), 'R 82k': ('C23254', '0603WAF8202T5E', 'B'),
    'R 100k': ('C25803', '0603WAF1003T5E', 'B'), 'R 220k': ('C22961', '0603WAF2203T5E', 'B'),
    'R 470k': ('C23178', '0603WAF4703T5E', 'B'),
    'R0805 2.7': ('C17532', '0805W8F270KT5E', 'E'), 'R0805 10': ('C17415', '0805W8F100JT5E', 'B'),
    'R1206 10k': ('C17902', '1206W4F1002T5E', 'B'),
    'R2512 1k': ('C2075482', 'CRGP2512F1K0 (2 W)', 'E'),
    'R 470': ('C23179', '0603WAF4700T5E', 'B'), 'R 680': ('C23228', '0603WAF6800T5E', 'B'),
    'R 330k': ('C23137', '0603WAF3303T5E', 'B'), 'R 150k': ('C22807', '0603WAF1503T5E', 'B'),
    # capacitors
    'C 33p': ('C1663', 'CL10C330JB8NNNC', 'B'), 'C 470p': ('C1620', '0603B471K500NT', 'B'),
    'C 1n': ('C1588', 'CL10B102KB8NNNC', 'B'), 'C 3.3n': ('C1613', 'CL10B332KB8NNNC', 'B'),
    'C 10n': ('C57112', '0603B103K500NT', 'B'), 'C 22n': ('C21122', 'CL10B223KB8NNNC', 'B'),
    'C 100n': ('C14663', 'CC0603KRX7R9BB104', 'B'), 'C 100n 100V': ('C15725', 'CL10B104KC8NNNC', 'E'),
    'C 1u': ('C15849', 'CL10A105KB8NNNC', 'B'), 'C 10u 25V': ('C15850', 'CL21A106KAYNNNE', 'B'),
    'C 100p 500V': ('C696866', 'TCC0805COG101J501BT', 'E'), 'C 1n 500V C0G': ('C577179', 'CC1206JRNPOBBN102 (C0G)', 'E'),
    'R2512 18': ('C149853', 'CR2512F18R0E04Z (1 W)', 'E'), 'C 100n 250V': ('C1946', '1206B104K251NT', 'E'),
    'C 2.2u 100V': ('C55151', 'CL32B225KCJSNNE', 'E'), 'C 10u 50V': ('C33546018', 'HGC1210R7106M500NSVK', 'E'),
    'CP 220u 50V': ('C19270538', '2210501010TR (polymer, 3.7 A)', 'E'),
    'CP 100u 80V poly': ('C53120969', 'MA80V100M10X12 (polymer, 35 mOhm)', 'E'),
    'CP 100u 80V': ('C5246576', 'RVT100UF80V167RV0112', 'E'),
    'CP 100u 50V hyb': ('C454363', 'Panasonic EEHZA1H101V (hybrid, 28 mOhm, 10000 h at 105 C)', 'E'),
    'CP 100u 80V long': ('C487410', 'Lelon VKME1001K101MV (10000 h at 105 C, 0.74 A)', 'E'),
    'Y 1n': ('C393742', 'SCC1808X102K502T (X1/Y2)', 'E'),
    # semiconductors
    'LM5046': ('C2870964', 'LM5046SQ/NOPB', 'E'), 'BSC016N06NS': ('C454269', 'BSC016N06NS', 'E'),
    'BSC074N15NS5': ('C534367', 'BSC074N15NS5', 'E'), 'UCC21222': ('C2878024', 'UCC21222DR', 'E'),
    'LM5017': ('C34355', 'LM5017MRX/NOPB', 'E'), 'LM5019': ('C471034', 'LM5019MRX/NOPB', 'E'),
    'TL432': ('C544546', 'TL432BQDBZRQ1 (-40..125 C)', 'E'), 'BAT54S': ('C7420333', 'BAT54S', 'P'),
    'HT7550': ('C16106', 'HT7550-1 (SOT-89)', 'P'), 'LTV-217': ('C115450', 'LTV-217-B-G', 'B'),
    'CJ431': ('C3113', 'CJ431', 'B'), 'LM74700': ('C2941042', 'LM74700QDBVRQ1', 'E'),
    'SMCJ33CA': ('C384919', 'SMCJ33CA', 'E'), 'SMBJ58A': ('C362093', 'SMBJ58A', 'E'),
    'BAS21': ('C181108', 'BAS21', 'E'), 'BAV99': ('C145146', 'TBAV99,LM', 'E'),
    'BAT54WS': ('C17702994', 'BAT54WS', 'E'), 'US1DW': ('C169410', 'US1DW', 'E'),
    'BZT52C30': ('C19077418', 'BZT52C30 (SOD-123)', 'P'),
    # magnetics, protection, connectors
    'FUSE': ('C315877', 'Littelfuse 0456025.ER (25 A, 125 V)', 'E'),
    'PA1005': ('C581384', 'PA1005.100NLT', 'E'), 'L2': ('C845086', 'IHLP4040DZERR56M01', 'E'),
    'L 220u': ('C724281', 'YNR4030-221M (220 uH, 2.5 ohm, Isat 0.35 A, shielded 4x4)', 'E'),
    'PL300': ('', 'Coilcraft PL300-103L', 'hand'), 'SER2918': ('', 'Coilcraft SER2918H-333KL', 'hand'),
    'XT60': ('C98732', 'AMASS XT60PW-M', 'hand'), 'XT30': ('C2913282', 'AMASS XT30PW-F20.G.Y', 'hand'),
}
MOUSER = {'PL300': '994-PL300-103L', 'SER2918': '994-SER2918H-333KL', 'LM5046': '926-LM5046SQ/NOPB',
          'BSC074N15NS5': '726-BSC074N15NS5ATMA (inferred)'}
PARTS = []


def _fields(key, extra=None):
    lc, mpn, cls = DB[key]
    f = {'MPN': mpn, 'JLC_Class': cls}
    if key in MOUSER:
        f['Mouser'] = MOUSER[key]
    if extra:
        f.update(extra)
    return lc, f


def part(S, lib_id, ref, value, at, key=None, fp='', hand=False, dnp=False, fields=None, **kw):
    """Any symbol with LCSC/MPN/class fields. hand=True: excluded from BOM and position files."""
    if key:
        lc, f = _fields(key, fields)
    else:
        lc, f = '', dict(fields or {})
    asm = 'hand' if hand else 'JLC'
    s = S.add(lib_id, ref, value, at, fp=fp, lcsc=lc, asm=asm, dnp=dnp, bom=not hand, pos=not hand,
              fields=f, **kw)
    PARTS.append(dict(ref=ref, value=value, fp=fp or '(lib default)', lcsc=lc, mpn=f.get('MPN', ''),
                      cls=f.get('JLC_Class', ''), asm=asm, dnp=dnp, sheet=S.name, mouser=f.get('Mouser', '')))
    return s


def R(S, ref, val, at, size='0603', tol='1%', h=False, key=None, dnp=False, power=None, **kw):
    key = key or (f'R{size} {val}' if size != '0603' else f'R {val}')
    lc, f = _fields(key)
    if power:
        f['Power'] = power
    s = S.R(ref, val, at, size=size, tol=tol, h=h, lcsc=lc, asm='JLC', dnp=dnp, fields=f, **kw)
    PARTS.append(dict(ref=ref, value=val, fp=s.fp, lcsc=lc, mpn=f['MPN'], cls=f['JLC_Class'], asm='JLC',
                      dnp=dnp, sheet=S.name, mouser=''))
    return s


def C(S, ref, val, at, size='0603', diel='X7R', h=False, key=None, dnp=False, **kw):
    key = key or f'C {val}'
    lc, f = _fields(key)
    s = S.C(ref, val, at, size=size, diel=diel, h=h, lcsc=lc, asm='JLC', dnp=dnp, fields=f, **kw)
    PARTS.append(dict(ref=ref, value=val, fp=s.fp, lcsc=lc, mpn=f['MPN'], cls=f['JLC_Class'], asm='JLC',
                      dnp=dnp, sheet=S.name, mouser=''))
    return s


def CP(S, ref, val, at, key, fp, **kw):
    return part(S, 'Device:C_Polarized', ref, val, at, key=key, fp=fp, rp=(0.8, -0.6, 'L'), vp=(0.8, 0.6, 'L'), **kw)


PWRLIB = {n: f'pcb:{n}' for n in ('PGND', 'SGND', 'VIN', 'VCC12', 'VB12', 'VO1', 'VOUT', 'REF5', 'V5P')}


def pw(S, name, at, rot=0):
    """Power symbol from the project library (net name = value)."""
    G._pwr_count[0] += 1
    ref = '#PWR%03d' % G._pwr_count[0]
    vp = {90: (-2.2, 0, 'R'), 270: (2.2, 0, 'L'), 180: (0, 3.6, 'C')}.get(rot)
    s = G.Sym(S, PWRLIB[name], ref, name, at, rot=rot, vp=vp, hide_val=name in ('PGND', 'SGND'))
    S.syms.append(s)
    s.pwrnet = name
    if isinstance(at, Pt) and at.ref:
        S.intent_pins[S.netkey(name)].add((at.ref, at.pin))
    return s


def gnd(S, name, at, drop=0):
    """Ground symbol at 'at' (or 'drop' units below it with a wire)."""
    if drop:
        end = Pt(at[0], at[1] + drop)
        S.w(name, at, end)
        return pw(S, name, end)
    return pw(S, name, at)


def flag(S, at):
    return S.pw('', at, flag=True)


def tp(S, ref, net, at, rot=0, left=False):
    s = part(S, 'Connector:TestPoint', ref, f'TP {net}', at, fp='TestPoint:TestPoint_Pad_D1.5mm', hand=True,
             fields={'MPN': 'test pad (no part)', 'JLC_Class': '-'}, rot=rot,
             rp=(-0.6, -2.2, 'R') if left else (0.6, -2.2, 'L'),
             vp=(-0.6, -1.2, 'R') if left else (0.6, -1.2, 'L'))
    return s


BLUE = (0, 0, 194)


def gl(S, net, at, d, n=1, shape='passive'):
    """Global label with the net name on a short stub (n units) from point 'at' in direction d (U/D/L/R)."""
    dx, dy = {'U': (0, -n), 'D': (0, n), 'L': (-n, 0), 'R': (n, 0)}[d]
    end = (at[0] + dx, at[1] + dy)
    S.w(net, at, end)
    S.lbl(net, end, d, kind='global_label', shape=shape)


def ll(S, net, at, d, n=1):
    """Local label on a short stub."""
    dx, dy = {'U': (0, -n), 'D': (0, n), 'L': (-n, 0), 'R': (n, 0)}[d]
    end = (at[0] + dx, at[1] + dy)
    S.w(net, at, end)
    S.lbl(net, end, d)


def fet(S, ref, val, at, key, rot=0, mirror=None, **kw):
    return part(S, 'pcb:Q_NMOS_TDSON8', ref, val, at, key=key, fp='Package_SON:Infineon_PG-TDSON-8_6.15x5.15mm',
                rot=rot, mirror=mirror, **kw)


# =====================================================================================================
def bias_buck(S, ox, oy, refs, vin_net, out_net, g, uv_bot, title, rr_val='100k'):
    """LM5019 (LM5017 family, 100 mA, 150-300 mA current limit) constant-on-time buck, 12 V out, type-3 ripple injection. refs: dict of reference designators.
    U at (ox, oy): VIN (ox-4, oy-2), RON (ox-4, oy-1), UVLO (ox-4, oy+1), RTN (ox-1, oy+5), EP (ox, oy+5),
    BST (ox+4, oy-2), SW (ox+4, oy-1), FB (ox+4, oy+1), VCC (ox+4, oy+3)."""
    n = refs['U']
    U = part(S, 'Regulator_Switching:LM5017MR', n, 'LM5019MR', (ox, oy), key='LM5019',
             fp='Package_SO:HSOP-8-1EP_3.9x4.9mm_P1.27mm_EP2.41x3.1mm', rp=(-3, -4.2, 'L'), vp=(-3, 6.6, 'L'))
    # VIN rail, input cap, UVLO divider, RON
    S.w(vin_net, U['2'], (ox - 20, oy - 2))
    pw(S, vin_net, (ox - 20, oy - 2))
    ci = C(S, refs['Cin'], '2.2u 100V', (ox - 18, oy - 1), size='1210', key='C 2.2u 100V')
    S.w(vin_net, ci['1']); gnd(S, g, ci['2'])
    rt = R(S, refs['Rut'], '100k', (ox - 14, oy - 1))
    S.w(vin_net, rt['1'])
    ub = R(S, refs['Rub'], uv_bot, (ox - 14, oy + 3))
    uvn = f'{n}_UVLO'
    S.w(uvn, rt['2'], ub['1']); S.w(uvn, (ox - 14, oy + 1), U['3']); gnd(S, g, ub['2'])
    ron = R(S, refs['Ron'], '330k', (ox - 9, oy - 1))
    S.w(vin_net, ron['1'])
    S.w(f'{n}_RON', ron['2'], (ox - 5, oy), (ox - 5, oy - 1), U['4'])
    # ground
    S.w(g, U['1'], U['9']); gnd(S, g, U['9'], drop=1)
    # BST, SW, inductor
    S.w(f'{n}_BST', U['7'], (ox + 6, oy - 2))
    cb = C(S, refs['Cbst'], '10n', (ox + 6, oy - 1), side='L'); S.w(f'{n}_BST', cb['1'])
    sw = f'{n}_SW'
    S.w(sw, U['8'], (ox + 5, oy - 1), (ox + 5, oy), (ox + 6, oy))
    L = part(S, 'Device:L', refs['L'], '220u', (ox + 12, oy), key='L 220u', fp='Inductor_SMD:L_Sunlord_SWPA4030S',
             rot=90, rp=(0, -1.3, 'C'), vp=(0, 1.3, 'C'))
    S.w(sw, cb['2'], (ox + 6, oy), L['1']); ll(S, sw, (ox + 9, oy), 'D', 1)
    # type-3 ripple: Rr from SW, Cr to the output, Cac from the Rr/Cr node to FB (local label)
    rr = R(S, refs['Rr'], rr_val, (ox + 8, oy - 2))
    S.w(sw, rr['2'], (ox + 8, oy))
    rrn = f'{n}_RR'
    cr = C(S, refs['Cr'], '3.3n', (ox + 16, oy - 3))
    S.w(rrn, rr['1'], (ox + 8, oy - 4), (ox + 16, oy - 4), cr['1'])
    S.w(out_net, cr['2'], (ox + 16, oy))
    cac = C(S, refs['Cac'], '100n', (ox + 12, oy - 6), h=True, side='U')
    S.w(rrn, (ox + 8, oy - 4), (ox + 8, oy - 6), cac['1'])
    fbn = f'{n}_FB'
    ll(S, fbn, cac['2'], 'R', 2)
    # output rail, divider, output cap
    S.w(out_net, L['2'], (ox + 26, oy))
    rft = R(S, refs['Rft'], '82k', (ox + 20, oy + 1))
    rfb = R(S, refs['Rfb'], '9.1k', (ox + 20, oy + 3))
    S.w(out_net, rft['1'])
    S.w(fbn, rft['2'], rfb['1']); gnd(S, g, rfb['2'])
    S.w(fbn, (ox + 20, oy + 2), (ox + 7, oy + 2), (ox + 7, oy + 1), U['5'])
    ll(S, fbn, (ox + 20, oy + 2), 'R', 2)
    co = C(S, refs['Cout'], '10u 25V', (ox + 24, oy + 1), size='0805', diel='X5R', key='C 10u 25V')
    S.w(out_net, co['1']); gnd(S, g, co['2'])
    pw(S, out_net, (ox + 26, oy))
    # VCC cap
    S.w(f'{n}_VCC', U['6'], (ox + 6, oy + 3))
    cv = C(S, refs['Cvcc'], '1u', (ox + 6, oy + 4), side='L'); S.w(f'{n}_VCC', cv['1'])
    gnd(S, g, cv['2'])
    S.rect(ox - 23, oy - 10, ox + 29, oy + 9, title)
    return U


def sheet_input():
    S = G.Sheet('input', 'input.kicad_sch', 'Input protection, bulk capacitors, primary 12 V bias', paper='A3')
    # ---- A: connector, fuse, TVS, ideal diode ------------------------------------------------------------
    J1 = part(S, 'Connector_Generic:Conn_01x02', 'J1', 'XT60PW-M', (9, 25), key='XT60', hand=True,
              fp='Connector_AMASS:AMASS_XT60PW-M_1x02_P7.20mm_Horizontal', rot=180,
              rp=(-0.5, -3.2, 'C'), vp=(-0.5, 2.4, 'C'))
    pin_plus, pin_minus = J1[J1_PLUS], J1[J1_MINUS]
    F1 = part(S, 'Device:Fuse', 'F1', '25A 125V', (15, 24), key='FUSE', fp='pcb:Littelfuse_456_Nano2', rot=90,
              rp=(0, -1.3, 'C'), vp=(0, 1.3, 'C'))
    S.w('VIN_RAW', pin_plus, F1['1']); ll(S, 'VIN_RAW', (12, 24), 'U', 1)
    S.w('PGND', pin_minus, (11, 29)); gnd(S, 'PGND', (11, 29)); flag(S, (12, 29)); S.w('PGND', (11, 29), (12, 29))
    D1 = part(S, 'Device:D_TVS', 'D1', 'SMCJ33CA', (21, 25.5), key='SMCJ33CA', fp='Diode_SMD:D_SMC', rot=90,
              rp=(0.8, -0.5, 'L'), vp=(0.8, 0.5, 'L'))
    S.w('VIN_F', F1['2'], (32, 24)); ll(S, 'VIN_F', (25, 24), 'D', 1)
    gnd(S, 'PGND', D1['1']); S.w('VIN_F', D1['2'])
    Q9 = fet(S, 'Q9', 'BSC016N06NS', (34, 23), 'BSC016N06NS', rot=270, rp=(-2.5, 3.2, 'R'), vp=(2.5, 3.2, 'L'))
    S.w('VIN_F', (32, 24), Q9['S'])
    U2 = part(S, 'pcb:LM74700', 'U2', 'LM74700QDBVRQ1', (28, 15), key='LM74700', rp=(-4, -4.2, 'L'),
              vp=(-4, 5.0, 'L'))
    S.w('VIN_F', (18, 24), (18, 13), U2['ANODE'])
    S.w('VIN_F', U2['EN'], (18, 15))
    cvc = C(S, 'C3', '100n', (21, 17), h=True, side='D')
    S.w('VIN_F', (18, 17), cvc['1']); S.w('Q9_VCAP', cvc['2'], (23, 17), U2['VCAP'])
    S.w('Q9_G', U2['GATE'], (34, 15), Q9['G'])
    gnd(S, 'PGND', U2['GND'], drop=1)
    S.w('VIN', U2['CATHODE'], (38, 13), (38, 24))
    S.w('VIN', Q9['D'], (90, 24))
    # bulk + MLCC bank
    for ref, x in (('C1', 42), ('C2', 46)):
        c = CP(S, ref, '100u 50V', (x, 25.5), 'CP 100u 50V hyb', 'Capacitor_SMD:CP_Elec_10x10.5')
        gnd(S, 'PGND', c['2']); S.w('VIN', c['1'])
    for i, x in enumerate(range(51, 83, 4)):
        c = C(S, f'C{4 + i}', '10u 50V', (x, 25), size='1210', key='C 10u 50V')
        S.w('VIN', c['1']); gnd(S, 'PGND', c['2'])
    c = C(S, 'C12', '100n 100V', (85, 25), key='C 100n 100V')
    S.w('VIN', c['1']); gnd(S, 'PGND', c['2'])
    pw(S, 'VIN', (90, 24)); flag(S, (88, 22)); S.w('VIN', (88, 22), (88, 24))
    S.rect(5, 6, 95, 33, 'A  INPUT: XT60, 25 A FUSE, TVS, LM74700 IDEAL DIODE (Q9), BULK + MLCC',
           'VIN_RAW -> F1 -> VIN_F -> Q9 (source = input side) -> VIN. D1 bidirectional: survives reverse polarity.')
    # ---- B: primary 12 V bias -----------------------------------------------------------------------------
    bias_buck(S, 30, 48, dict(U='U3', Cin='C13', Rut='R1', Rub='R2', Ron='R3', Cbst='C14', L='L1', Rr='R4',
                              Cr='C15', Cac='C16', Rft='R5', Rfb='R6', Cout='C17', Cvcc='C18'),
              'VIN', 'VCC12', 'PGND', '10k', 'B  PRIMARY BIAS: LM5019 COT BUCK, VIN -> VCC12 (12.3 V, ~70 mA), '
              'UVLO ON 13.5 V', rr_val='100k')
    flag(S, (54, 46)); S.w('VCC12', (54, 46), (54, 48))
    return S


def sheet_bridge():
    S = G.Sheet('bridge', 'bridge.kicad_sch', 'PSFB controller, full bridge, T1, current sense', paper='A3')
    # ---- C: LM5046 ---------------------------------------------------------------------------------------
    U1 = part(S, 'pcb:LM5046SQ', 'U1', 'LM5046SQ', (40, 62), key='LM5046',
              fp='Package_DFN_QFN:QFN-28-1EP_5x5mm_P0.5mm_EP3.1x3.1mm')
    # VIN rail, VIN-pin RC, UVLO/OVP ladder
    S.w('VIN', (14, 46), (28, 46)); pw(S, 'VIN', (14, 46))
    r = R(S, 'R7', '10', (28, 47)); S.w('VIN', (28, 46), r['1'])
    S.w('U1_VIN', r['2'], (28, 51), U1['VIN'])
    c = C(S, 'C19', '100n 100V', (25, 50), key='C 100n 100V', side='L')
    S.w('U1_VIN', c['1'], (28, 49)); gnd(S, 'PGND', c['2']); flag(S, (28, 50))
    r1 = R(S, 'R8', '47k', (22, 49), side='L'); S.w('VIN', (22, 46), r1['1'])
    r2 = R(S, 'R9', '1.8k', (22, 54), side='L')
    S.w('UVLO', r1['2'], r2['1']); S.w('UVLO', (22, 53), U1['UVLO'])
    r3 = R(S, 'R10', '1.8k', (22, 57), side='L')
    S.w('OVP', r2['2'], r3['1']); S.w('OVP', (22, 55), U1['OVP/OTP']); gnd(S, 'PGND', r3['2'])
    # output-OVP opto (transistor side) into the OVP node
    o9 = part(S, 'pcb:LTV-217_2U', 'U9', 'LTV-217-B', (12, 54), key='LTV-217', unit=2, fp='Package_SO:SOP-4_4.4x2.6mm_P1.27mm',
              rp=(-1, -3.2, 'C'), vp=(-1, 3.4, 'C'))
    r = R(S, 'R11', '1k', (18, 55), h=True, side='D')
    S.w('OVP_E', o9['E'], r['1']); S.w('OVP', r['2'], (22, 55))
    S.w('REF5', o9['C'], (15, 51)); pw(S, 'REF5', (15, 51))
    # RAMP / CS / SLOPE (current mode, slope via R12 between RAMP and CS)
    rs = R(S, 'R12', '2.7k', (27, 59), side='L')
    S.w('RAMP', U1['RAMP'], rs['1']); S.w('CS', rs['2'], U1['CS'])
    ll(S, 'RAMP', (27, 58), 'L', 2)
    ll(S, 'RAMP', U1['SLOPE'], 'L', 1)
    cf = C(S, 'C20', '470p', (25, 61), side='L')
    rf = R(S, 'R13', '100', (22, 60), h=True, side='U')
    S.w('CS', rf['2'], (27, 60)); S.w('CS', cf['1']); gnd(S, 'PGND', cf['2'])
    ll(S, 'CS_RAW', rf['1'], 'L', 2)
    # COMP: feedback opto transistor (collector at REF5)
    o8 = part(S, 'pcb:LTV-217_2U', 'U8', 'LTV-217-B', (23, 66), key='LTV-217', unit=2, mirror='x',
              fp='Package_SO:SOP-4_4.4x2.6mm_P1.27mm', rp=(-1, -3.0, 'C'), vp=(-1, 3.2, 'C'))
    S.w('COMP', o8['E'], U1['COMP']); ll(S, 'COMP', (29, 65), 'D', 1)
    r57 = R(S, 'R57', '470', (27, 67), h=True, side='D')     # limits COMP current (10 mA abs max) and REF load
    S.w('U8_C', o8['C'], r57['1'])
    S.w('REF5', U1['REF'], (17, 68)); S.w('REF5', r57['2'], (28, 68))
    cref = C(S, 'C21', '1u', (19, 69), side='L'); S.w('REF5', cref['1']); gnd(S, 'PGND', cref['2'])
    pw(S, 'REF5', (17, 68))
    # bottom pins
    for (pin, ref, val, y, kind) in (('RT', 'R14', '24k', 78, 'R'), ('RD1', 'R15', '33k', 82, 'R'),
                                     ('RD2', 'R16', '20k', 78, 'R'), ('RES', 'C22', '22n', 82, 'C'),
                                     ('SS', 'C23', '100n', 78, 'C'), ('SSSR', 'C24', '100n', 82, 'C')):
        p = U1[pin]
        part_ = R(S, ref, val, (p[0], y), side='L') if kind == 'R' else C(S, ref, val, (p[0], y), side='L')
        S.w(f'U1_{pin}', p, part_['1']); gnd(S, 'PGND', part_['2'])
    S.w('REF5', U1['SSOFF'], (44, 78)); pw(S, 'REF5', (44, 78), rot=180)
    S.w('PGND', U1['AGND'], U1['EP']); S.w('PGND', U1['PGND']); gnd(S, 'PGND', U1['PGND'], drop=3)
    # VCC: 12 V bias through D3 (keeps the internal start-up regulator off), decoupling
    S.w('VCC', U1['VCC'], (52, 51), (52, 46), (61, 46))
    for ref, x in (('C25', 56), ('C26', 59)):
        cc = C(S, ref, '1u', (x, 47)); S.w('VCC', cc['1']); gnd(S, 'PGND', cc['2'])
    d3 = part(S, 'Device:D_Schottky', 'D3', 'BAT54WS', (62.5, 46), key='BAT54WS', fp='Diode_SMD:D_SOD-323',
              rp=(0, -1.6, 'C'), vp=(0, 1.6, 'C'))
    S.w('VCC12', d3['A'], (66, 46)); pw(S, 'VCC12', (66, 46))
    S.w('VCC', d3['K'])
    ll(S, 'VCC', (54, 46), 'U', 1); flag(S, (60, 46))
    for pin in ('BST1', 'HO1', 'HS1', 'LO1', 'BST2', 'HO2', 'HS2', 'LO2'):
        ll(S, pin, U1[pin], 'R', 2)
    gl(S, 'SR1', U1['SR1'], 'R', 3, shape='output'); gl(S, 'SR2', U1['SR2'], 'R', 3, shape='output')
    # 5 V for the UCC21222 input sides (VCCI, DT) from VCC12: keeps the LM5046 REF load low
    u12 = part(S, 'Regulator_Linear:HT75xx-1-SOT89', 'U12', 'HT7550-1', (60, 84), key='HT7550',
               fp='Package_TO_SOT_SMD:SOT-89-3', rp=(0, -3.4, 'C'), vp=(0, 4.6, 'C'))
    S.w('VCC12', (53, 83), u12['VIN']); pw(S, 'VCC12', (53, 83))
    ci = C(S, 'C65', '1u', (55, 84), side='L'); S.w('VCC12', ci['1']); gnd(S, 'PGND', ci['2'])
    S.w('V5P', u12['VOUT'], (67, 83)); pw(S, 'V5P', (67, 83))
    co = C(S, 'C66', '1u', (65, 84)); S.w('V5P', co['1']); gnd(S, 'PGND', co['2'])
    gnd(S, 'PGND', u12['GND'])
    S.rect(5, 38, 70, 92, 'C  LM5046 PSFB CONTROLLER',
           'Fosc 417 kHz (208 kHz/leg), UVLO 18.5/17.6 V, OVP 35 V, CS limit 0.75 V, hiccup, SS / SSSR')
    # ---- D: full bridge -------------------------------------------------------------------------------------
    S.w('VIN', (76, 30), (105, 30)); pw(S, 'VIN', (76, 30))
    legs = (('Q1', 'Q2', 80, 'HO1', 'LO1', 'HS1', 'BST1', ('R17', 'R18', 'R19', 'R20'), 'D4', 'C27', 'G1', 'G2'),
            ('Q3', 'Q4', 104, 'HO2', 'LO2', 'HS2', 'BST2', ('R21', 'R22', 'R23', 'R24'), 'D5', 'C28', 'G3', 'G4'))
    for qh, ql, x, ho, lo, hs, bst, rr, dd, cb, gh, glo in legs:
        Qh = fet(S, qh, 'BSC016N06NS', (x, 38), 'BSC016N06NS', rp=(1.4, -0.6, 'L'), vp=(1.4, 0.6, 'L'))
        Ql = fet(S, ql, 'BSC016N06NS', (x, 50), 'BSC016N06NS', rp=(1.4, -0.6, 'L'), vp=(1.4, 0.6, 'L'))
        S.w('VIN', Qh['D'], (x + 1, 30))
        S.w(hs, Qh['S'], Ql['D'])
        gnd(S, 'PGND', Ql['S'], drop=2)
        rgh = R(S, rr[0], '1', (x - 5, 38), h=True); S.w(gh, rgh['2'], Qh['G']); ll(S, ho, rgh['1'], 'L', 2)
        rgl = R(S, rr[1], '1', (x - 5, 50), h=True); S.w(glo, rgl['2'], Ql['G']); ll(S, lo, rgl['1'], 'L', 2)
        rph = R(S, rr[2], '10k', (x - 3, 41), side='L'); S.w(gh, rph['1'], (x - 3, 38))
        S.w(hs, rph['2'], (x - 3, 43), (x + 1, 43))
        rpl = R(S, rr[3], '10k', (x - 3, 53), side='L'); S.w(glo, rpl['1'], (x - 3, 50))
        S.w('PGND', rpl['2'], (x - 3, 54), (x + 1, 54))
        d = part(S, 'Diode:BAS21', dd, 'BAS21', (x + 6, 36.5), key='BAS21', rot=90, rp=(1.2, -0.5, 'L'), vp=(1.2, 0.5, 'L'))
        cbs = C(S, cb, '1u', (x + 6, 40))
        S.w(bst, d['K'], cbs['1']); S.w(hs, cbs['2'], (x + 6, 44), (x + 1, 44))
        ll(S, 'VCC', d['A'], 'U', 1)
        ll(S, bst, (x + 6, 39), 'R', 3)
        ll(S, hs, (x + 1, 45), 'R', 4)
    S.rect(72, 24, 120, 60, 'D  FULL BRIDGE (ZVS), BOOTSTRAP',
           'Q1/Q2 leg 1 (HS1), Q3/Q4 leg 2 (HS2); 1 ohm gate R, 10k pull-down')
    # ---- E: T1 (PL300 in reverse), current-sense transformer --------------------------------------------------
    T1 = part(S, 'pcb:PL300_Reverse', 'T1', 'PL300-103L', (142, 40), key='PL300', hand=True,
              fp='pcb:Coilcraft_PL300', rp=(-6, -7.5, 'L'), vp=(-6, 7.5, 'L'))
    ll(S, 'HS1', T1['7'], 'L', 3)
    ll(S, 'T1P_B', T1['9'], 'L', 3)
    for n_ in ('8', '10', '11'):
        S.nc(T1[n_])
    gl(S, 'SEC_A', T1['2'], 'R', 3, shape='output'); gl(S, 'SEC_A', T1['3'], 'R', 3, shape='output')
    gl(S, 'SEC_B', T1['4'], 'R', 3, shape='output'); gl(S, 'SEC_B', T1['5'], 'R', 3, shape='output')
    T2 = part(S, 'pcb:PA1005', 'T2', 'PA1005.100NLT', (126, 66), key='PA1005', fp='pcb:Pulse_PA1005',
              rp=(-3, -4.6, 'L'), vp=(-3, 5.4, 'L'))
    ll(S, 'HS2', T2['8'], 'L', 3)
    ll(S, 'T1P_B', T2['7'], 'L', 3)
    d6 = part(S, 'Device:D_Dual_Series_AKC', 'D6', 'BAT54S', (136, 62), key='BAT54S', fp='Package_TO_SOT_SMD:SOT-23',
              rp=(0, -1.6, 'C'), vp=(0, 3.2, 'C'))
    d7 = part(S, 'Device:D_Dual_Series_AKC', 'D7', 'BAT54S', (136, 70), key='BAT54S', fp='Package_TO_SOT_SMD:SOT-23',
              mirror='x', rp=(0, 1.6, 'C'), vp=(0, -3.2, 'C'))
    S.w('CT_S1', T2['1'], (136, 64)); S.w('CT_S1', d6['3'])
    S.w('CT_S3', T2['3'], (136, 68)); S.w('CT_S3', d7['3'])
    S.w('CS_RAW', d6['2'], (139, 66), d7['2'])
    S.w('PGND', d6['1'], (133, 60)); pw(S, 'PGND', (133, 60), rot=180)
    gnd(S, 'PGND', d7['1'], drop=1)
    rb = R(S, 'R25', '2.7', (143, 67), size='0805', key='R0805 2.7')
    S.w('CS_RAW', (139, 66), rb['1']); gnd(S, 'PGND', rb['2'])
    ll(S, 'CS_RAW', (143, 66), 'R', 3)
    S.rect(120, 24, 160, 80, 'E  T1 PL300-103L (REVERSE) + CURRENT SENSE',
           'T1 pri = pins 7 (HS1) - 9 (via CT from HS2), sec = N1||N2 (7T). CT 1:100, BAT54S full-wave, 2.7 ohm')
    return S


def sr_driver(S, X, Y, ref, ina, inb, ga, gb, ssa, rr):
    """UCC21222: channel A drives the high-side SR FET (VSSA = its switch node), channel B the low-side one.
    rr: refs (Rina, Rinb, Cvcci1, Cvcci2, Dboot, Cboot, Rga, Rgb, Cvddb)."""
    U = part(S, 'pcb:UCC21222D', ref, 'UCC21222D', (X, Y), key='UCC21222',
             fp='Package_SO:SOIC-16_3.9x9.9mm_P1.27mm', rp=(-7, 11.6, 'L'), vp=(-7, 12.8, 'L'))
    for pin, net, r in (('INA', ina, rr[0]), ('INB', inb, rr[1])):
        p = U[pin]
        res = R(S, r, '47', (p[0] - 3, p[1]), h=True, side='U')
        S.w(f'{ref}_{pin}', res['2'], p)
        gl(S, net, res['1'], 'L', 2, shape='input')
    v = U['VCCI']
    S.w('V5P', v, (X - 18, v[1])); pw(S, 'V5P', (X - 18, v[1]))
    for r, val, dx in ((rr[2], '100n', -12), (rr[3], '1u', -15)):
        c = C(S, r, val, (X + dx, v[1] + 1)); S.w('V5P', c['1']); gnd(S, 'PGND', c['2'])
    S.w('PGND', U['DIS'], (X - 10, U['DIS'][1])); gnd(S, 'PGND', (X - 10, U['DIS'][1]), drop=1)
    S.w('V5P', U['DT'], (X - 13, U['DT'][1])); pw(S, 'V5P', (X - 13, U['DT'][1]))
    S.w('PGND', U['GND'], (X - 10, U['GND'][1])); gnd(S, 'PGND', (X - 10, U['GND'][1]), drop=1)
    # channel A (high side, bootstrapped)
    boot = f'{ref}_BOOT'
    S.w(boot, U['VDDA'], (X + 18, Y - 8))
    d = part(S, 'Diode:BAS21', rr[4], 'BAS21', (X + 14, Y - 9.5), key='BAS21', rot=90, rp=(1.2, -0.5, 'L'),
             vp=(1.2, 0.5, 'L'))
    S.w(boot, d['K']); pw(S, 'VB12', d['A']); flag(S, (X + 16, Y - 8))
    cb = C(S, rr[5], '1u', (X + 18, Y - 7)); S.w(boot, cb['1'])
    gl(S, ssa, cb['2'], 'R', 2)
    rg = R(S, rr[6], '2.2', (X + 11, Y - 6), h=True, side='U')
    S.w(f'{ref}_OUTA', U['OUTA'], rg['1']); ll(S, ga, rg['2'], 'R', 2)
    gl(S, ssa, U['VSSA'], 'R', 2); flag(S, (X + 9, Y - 4))
    # channel B (low side)
    S.w('VB12', U['VDDB'], (X + 22, Y + 4)); pw(S, 'VB12', (X + 22, Y + 4))
    cv = C(S, rr[8], '1u', (X + 20, Y + 5)); S.w('VB12', cv['1']); gnd(S, 'SGND', cv['2'])
    rg = R(S, rr[7], '2.2', (X + 11, Y + 6), h=True, side='D')
    S.w(f'{ref}_OUTB', U['OUTB'], rg['1']); ll(S, gb, rg['2'], 'R', 2)
    S.w('SGND', U['VSSB'], (X + 10, Y + 8)); gnd(S, 'SGND', (X + 10, Y + 8), drop=1)
    return U


def sheet_secondary():
    S = G.Sheet('secondary', 'secondary.kicad_sch', 'Synchronous rectifier, output filter, secondary 12 V bias',
                paper='A3')
    # ---- F: isolated SR gate drivers -------------------------------------------------------------------------
    sr_driver(S, 26, 24, 'U5', 'SR1', 'SR2', 'G5', 'G6', 'SEC_A',
              ('R26', 'R27', 'C32', 'C33', 'D8', 'C34', 'R28', 'R29', 'C35'))
    sr_driver(S, 26, 52, 'U6', 'SR2', 'SR1', 'G7', 'G8', 'SEC_B',
              ('R30', 'R31', 'C36', 'C37', 'D9', 'C38', 'R32', 'R33', 'C39'))
    S.rect(4, 10, 52, 66, 'F  SR GATE DRIVERS (UCC21222, ISOLATED)',
           'DT = VCCI: outputs may overlap (all 4 SRs on while the bridge freewheels)')
    # ---- G: SR full bridge, RC dampers, RCD clamp ------------------------------------------------------------
    S.w('VRECT', (65, 18), (100, 18))
    for qh, ql, x, ga, gb, node, rp, rpl, rd, cd, snb in (
            ('Q5', 'Q6', 64, 'G5', 'G6', 'SEC_A', 'R34', 'R35', 'R36', 'C40', 'SNB_A'),
            ('Q7', 'Q8', 84, 'G7', 'G8', 'SEC_B', 'R37', 'R38', 'R39', 'C41', 'SNB_B')):
        Qh = fet(S, qh, 'BSC074N15NS5', (x, 26), 'BSC074N15NS5', rp=(1.4, -0.6, 'L'), vp=(1.4, 0.6, 'L'))
        Ql = fet(S, ql, 'BSC074N15NS5', (x, 38), 'BSC074N15NS5', rp=(1.4, -0.6, 'L'), vp=(1.4, 0.6, 'L'))
        S.w('VRECT', Qh['D'], (x + 1, 18))
        S.w(node, Qh['S'], Ql['D'])
        ll(S, ga, Qh['G'], 'L', 3); ll(S, gb, Ql['G'], 'L', 3)
        r1 = R(S, rp, '10k', (x - 2, 29), side='L'); S.w(ga, r1['1'], (x - 2, 26)); S.w(node, r1['2'], (x + 1, 30))
        r2 = R(S, rpl, '10k', (x - 2, 41), side='L'); S.w(gb, r2['1'], (x - 2, 38))
        S.w('SGND', Ql['S'], (x + 1, 42)); S.w('SGND', r2['2'], (x - 2, 42), (x + 1, 42))
        # dampers: DNP bench option, pads sized for a real damper (1 nF C0G + 18 ohm 1 W, ~0.9 W at 32 V; SCH review P1-2)
        r3 = R(S, rd, '18', (x + 5, 31), size='2512', key='R2512 18', dnp=True)
        c3 = C(S, cd, '1n 500V', (x + 5, 35), size='1206', diel='C0G', key='C 1n 500V C0G', dnp=True)
        S.w(node, r3['1'], (x + 5, 29)); S.w(node, (x + 5, 29), (x + 5, 30)) if False else None
        S.w(node, (x + 1, 32), (x + 3, 32), (x + 3, 29), (x + 5, 29))
        S.w(snb, r3['2'], c3['1']); ll(S, snb, (x + 5, 33), 'R', 1); S.w('SGND', c3['2'], (x + 5, 42))
        S.w('SGND', (x + 1, 42), (x + 5, 42)); gnd(S, 'SGND', (x + 5, 42), drop=1)
        gl(S, node, (x + 3, 32), 'D', 2)
    # RCD clamp: VRECT -> D10 -> CLMP (C42 to SGND) -> R40 + R41 -> VO1
    d = part(S, 'Device:D', 'D10', 'US1DW', (100, 20.5), key='US1DW', fp='Diode_SMD:D_SOD-123F', rot=90,
             rp=(1.2, -0.5, 'L'), vp=(1.2, 0.5, 'L'))
    S.w('VRECT', (100, 18), d['A'])
    c = C(S, 'C42', '100n 250V', (100, 25), size='1206', key='C 100n 250V')
    S.w('CLMP', d['K'], c['1']); ll(S, 'CLMP', d['K'], 'L', 2); gnd(S, 'SGND', c['2'])
    rs = [R(S, ref, '1k 2W', (103 + 3 * i, 23), size='2512', h=True, key='R2512 1k', power='2W')
          for i, ref in enumerate(('R40', 'R41', 'R58'))]
    S.w('CLMP', (100, 23), rs[0]['1'])
    for i in range(2):
        S.w(f'CLMP_M{i + 1}', rs[i]['2'], rs[i + 1]['1'])
    S.w('VO1', rs[2]['2'], (112, 23))
    pw(S, 'VO1', (112, 23))
    ll(S, 'VRECT', (100, 18), 'R', 4)
    S.rect(54, 10, 118, 50, 'G  SYNCHRONOUS RECTIFIER (4 x BSC074N15NS5), DAMPERS (DNP), RCD CLAMP',
           'Q5/Q8 conduct with SR1, Q7/Q6 with SR2; clamp ~130 V at 32 V in, energy partly returned to VO1')
    # ---- H: output filter -------------------------------------------------------------------------------------
    y = 62
    ll(S, 'VRECT', (60, y), 'L', 2)
    Lo = part(S, 'Device:L', 'L3', '33u', (63.5, y), key='SER2918', hand=True, fp='pcb:Coilcraft_SER2918H',
              rot=90, rp=(0, -1.3, 'C'), vp=(0, 1.3, 'C'))
    S.w('VRECT', (60, y), Lo['1'])
    S.w('VO1', Lo['2'], (105, y))
    for i, x in enumerate(range(70, 94, 4)):
        c = C(S, f'C{43 + i}', '2.2u 100V', (x, y + 1), size='1210', key='C 2.2u 100V')
        S.w('VO1', c['1']); gnd(S, 'SGND', c['2'])
    for ref, x in (('C49', 95), ('C50', 99)):
        c = CP(S, ref, '100u 80V', (x, y + 1.5), 'CP 100u 80V long', 'Capacitor_SMD:CP_Elec_10x10')
        S.w('VO1', c['1']); gnd(S, 'SGND', c['2'])
    pw(S, 'VO1', (103, y)); flag(S, (103, y - 2)); S.w('VO1', (103, y - 2), (103, y))
    L2 = part(S, 'Device:L', 'L4', '0.56u', (107.5, y), key='L2', fp='pcb:Vishay_IHLP4040DZ_LowL', rot=90,
              rp=(0, -1.3, 'C'), vp=(0, 1.3, 'C'))
    S.w('VO1', (105, y), L2['1'])
    S.w('VOUT', L2['2'], (136, y))
    for ref, x in (('C51', 113), ('C52', 117)):
        c = C(S, ref, '2.2u 100V', (x, y + 1), size='1210', key='C 2.2u 100V')
        S.w('VOUT', c['1']); gnd(S, 'SGND', c['2'])
    c = CP(S, 'C53', '100u 80V', (121, y + 1.5), 'CP 100u 80V long', 'Capacitor_SMD:CP_Elec_10x10')
    S.w('VOUT', c['1']); gnd(S, 'SGND', c['2'])
    d = part(S, 'Device:D_Zener', 'D11', 'SMBJ58A', (125, y + 1.5), key='SMBJ58A', fp='Diode_SMD:D_SMB', rot=270,
             rp=(1.2, -0.5, 'L'), vp=(1.2, 0.5, 'L'))
    S.w('VOUT', d['K']); gnd(S, 'SGND', d['A'])
    pw(S, 'VOUT', (129, y)); flag(S, (129, y - 2)); S.w('VOUT', (129, y - 2), (129, y))
    if J2_PLUS == '2':
        J2 = part(S, 'Connector_Generic:Conn_01x02', 'J2', 'XT30PW-F', (138, y + 1), key='XT30', hand=True,
                  fp='Connector_AMASS:AMASS_XT30PW-F_1x02_P2.50mm_Horizontal', mirror='x',
                  rp=(0.5, -3.0, 'C'), vp=(0.5, 2.6, 'C'))
    else:
        J2 = part(S, 'Connector_Generic:Conn_01x02', 'J2', 'XT30PW-F', (138, y), key='XT30', hand=True,
                  fp='Connector_AMASS:AMASS_XT30PW-F_1x02_P2.50mm_Horizontal',
                  rp=(0.5, -2.0, 'C'), vp=(0.5, 3.6, 'C'))
    S.w('VOUT', (136, y), J2[J2_PLUS])
    gnd(S, 'SGND', J2[J2_MINUS], drop=2)
    S.rect(54, 54, 146, 74, 'H  OUTPUT FILTER: Lo 33 uH (SER2918H), 6x2.2 uF + 2x100 uF 80 V, L 0.56 uH, 53 V OUT',
           'Feedback senses VO1 (before L4): L4/C51-C53 second stage outside the loop')
    # ---- I: secondary 12 V bias ------------------------------------------------------------------------------
    bias_buck(S, 28, 88, dict(U='U7', Cin='C54', Rut='R42', Rub='R43', Ron='R44', Cbst='C55', L='L5', Rr='R45',
                              Cr='C56', Cac='C57', Rft='R46', Rfb='R47', Cout='C58', Cvcc='C59'),
              'VO1', 'VB12', 'SGND', '6.2k', 'I  SECONDARY BIAS: LM5019 COT BUCK, VO1 -> VB12 (12.3 V, ~45 mA), '
              'UVLO ON 21 V', rr_val='150k')
    flag(S, (52, 86)); S.w('VB12', (52, 86), (52, 88))
    return S


def sheet_feedback():
    S = G.Sheet('feedback', 'feedback.kicad_sch', 'Feedback, output OVP, barrier parts, mechanics', paper='A3')
    # ---- J: TL431 type-2 feedback + opto LED -----------------------------------------------------------------
    pw(S, 'VO1', (30, 26))
    r1 = R(S, 'R48', '100k', (30, 29), side='L'); S.w('VO1', (30, 26), r1['1'])
    r2 = R(S, 'R49', '1k', (30, 32), side='L'); S.w('FB_T', r1['2'], r2['1'])
    r3 = R(S, 'R50', '4.99k', (30, 36), side='L'); S.w('FB_DIV', r2['2'], r3['1']); gnd(S, 'SGND', r3['2'])
    U10 = part(S, 'pcb:CJ431', 'U10', 'TL432BQ', (40, 40), key='TL432', rot=90, rp=(1.2, 0.2, 'L'), vp=(1.2, 1.3, 'L'))
    S.w('FB_DIV', (30, 34), (33, 34), (33, 40), U10['REF'])
    S.w('FB_K', U10['K'], (40, 30))
    rz = R(S, 'R51', '33k', (35, 35), h=True, side='U'); cz = C(S, 'C60', '10n', (39, 35), h=True, side='U')
    S.w('FB_DIV', (33, 35), rz['1']); S.w('FB_Z', rz['2'], cz['1']); S.w('FB_K', cz['2'], (40, 35))
    chf = C(S, 'C61', '470p', (37, 37), h=True, side='D'); S.w('FB_DIV', (33, 37), chf['1'])
    S.w('FB_K', chf['2'], (40, 37))
    gnd(S, 'SGND', U10['A'], drop=1)
    o8 = part(S, 'pcb:LTV-217_2U', 'U8', 'LTV-217-B', (43, 29), key='LTV-217', unit=1,
              fp='Package_SO:SOP-4_4.4x2.6mm_P1.27mm', rp=(1.6, -4.4, 'C'), vp=(1.6, 4.4, 'C'))
    S.w('FB_K', o8['K'])
    rl = R(S, 'R52', '680', (40, 25)); S.w('LED_A', rl['2'], o8['A']); S.w('VB12', rl['1'], (40, 23))
    pw(S, 'VB12', (40, 23))
    rb = R(S, 'R53', '1k', (37, 29), side='L'); S.w('LED_A', rb['1'], (37, 28), (40, 28))
    S.w('FB_K', rb['2'], (37, 30), (40, 30))
    S.rect(20, 14, 60, 48, 'J  FEEDBACK: TL432 TYPE 2 + LTV-217 (U8)',
           'VO1 = 2.495 V x (1 + 101k / 4.99k) = 53.0 V; Rz 33k, Cz 10n, Chf 470p; LED from VB12 (no fast lane)')
    # ---- K: output OVP --------------------------------------------------------------------------------------------
    pw(S, 'VO1', (70, 26))
    r1 = R(S, 'R54', '220k', (70, 29), side='L'); S.w('VO1', (70, 26), r1['1'])
    r2 = R(S, 'R55', '10k', (70, 36), side='L'); S.w('OVP_DIV', r1['2'], r2['1']); gnd(S, 'SGND', r2['2'])
    cf = C(S, 'C62', '1n', (73, 34)); S.w('OVP_DIV', (70, 33), (76, 33)); S.w('OVP_DIV', cf['1'])
    gnd(S, 'SGND', cf['2'])
    U11 = part(S, 'pcb:CJ431', 'U11', 'TL432BQ', (80, 44), key='TL432', rot=90, rp=(1.2, 0.2, 'L'), vp=(1.2, 1.3, 'L'))
    S.w('OVP_DIV', (76, 33), (76, 44), U11['REF'])
    gnd(S, 'SGND', U11['A'], drop=1)
    pw(S, 'VO1', (80, 22))
    r4 = R(S, 'R56', '4.7k', (80, 25)); S.w('VO1', (80, 22), r4['1'])
    o9 = part(S, 'pcb:LTV-217_2U', 'U9', 'LTV-217-B', (83, 29), key='LTV-217', unit=1,
              fp='Package_SO:SOP-4_4.4x2.6mm_P1.27mm', rp=(1.6, -4.4, 'C'), vp=(1.6, 4.4, 'C'))
    S.w('OVP_LA', r4['2'], o9['A'])
    dz = part(S, 'Device:D_Zener', 'D12', 'BZT52C30', (80, 33.5), key='BZT52C30', fp='Diode_SMD:D_SOD-123',
              rot=270, rp=(1.2, -0.5, 'L'), vp=(1.2, 0.5, 'L'))
    S.w('OVP_Z', o9['K'], dz['K']); S.w('OVP_K', dz['A'], U11['K'])
    S.rect(62, 14, 100, 52, 'K  OUTPUT OVP: TL432 AT 57.4 V -> U9 -> LM5046 OVP PIN',
           'LED string from VO1 (independent of VB12); 30 V zener keeps the TL432 cathode < 36 V')
    # ---- L: barrier parts, mechanics ----------------------------------------------------------------------------
    for ref, y in (('C63', 64), ('C64', 70)):
        c = part(S, 'Device:C', ref, '1n Y2', (34, y), key='Y 1n', fp='pcb:C_1808_HV', rot=90,
                 rp=(0, -1.6, 'C'), vp=(0, 1.6, 'C'))
        S.w('PGND', c['1'], (30, y)); gnd(S, 'PGND', (30, y), drop=1)
        S.w('SGND', c['2'], (38, y)); gnd(S, 'SGND', (38, y), drop=1)
    flag(S, (40, 70)); S.w('SGND', (38, 70), (40, 70))
    for i, x in enumerate((60, 66, 72, 78)):
        part(S, 'Mechanical:MountingHole', f'H{i + 1}', 'M3', (x, 66), hand=True,
             fp='MountingHole:MountingHole_3.2mm_M3', fields={'MPN': 'M3 NPTH (no part)', 'JLC_Class': '-'},
             rp=(0, -2.2, 'C'), vp=(0, 2.4, 'C'))
    S.rect(20, 56, 100, 78, 'L  ISOLATION BARRIER Y-CAPS, MOUNTING HOLES',
           '2 x 1 nF X1/Y2 PGND-SGND; NPTH M3 holes with copper keep-out (heatsink screws)')
    return S


SHEETS = [sheet_input, sheet_bridge, sheet_secondary, sheet_feedback]


def build(outdir):
    sheets = [f() for f in SHEETS]
    ok = True
    for S in sheets:
        for e in S.finalize():
            print(f'[{S.name}] {e}'); ok = False
    os.makedirs(outdir, exist_ok=True)
    pages = {S.name: i + 2 for i, S in enumerate(sheets)}
    pos = {'input': ((12, 20), (36, 14)), 'bridge': ((60, 20), (36, 14)), 'secondary': ((12, 46), (36, 14)),
           'feedback': ((60, 46), (36, 14))}
    bx = {S.name: G.SheetBox(S, pos[S.name][0], pos[S.name][1], pages[S.name]) for S in sheets}
    RT = G.Sheet('root', 'pcb.kicad_sch', 'root')
    for e in RT.finalize():
        print(f'[root] {e}'); ok = False
    for S in sheets:
        G.write_sub(S, ROOT_UUID, os.path.join(outdir, S.fname), DATE, REV)
    RT.text('48V_Supply2: isolated 24 V (20-32 V) -> 53 V / 4.8 A (240 W) phase-shifted full bridge, LM5046, 208 kHz/leg,\n'
            'Coilcraft PL300-103L planar transformer used in reverse (2:7), full-bridge synchronous rectifier (4 x 150 V),\n'
            'peak-current mode via 1:100 CT, CJ431 + LTV-217 feedback. Plan: ../PLAN.md, values: ../calc/CALCULATIONS.md',
            (12, 6), size=1.5, color=BLUE)
    RT.text('Sheets: 2 input + primary 12 V bias | 3 LM5046, bridge, T1, CT | 4 SR + drivers, clamp, output filter, '
            'secondary 12 V bias | 5 feedback, output OVP, Y caps, holes.\n'
            'Inter-sheet nets: global labels (SR1, SR2, SEC_A, SEC_B) and power symbols (VIN, VCC12, REF5, PGND | VO1, '
            'VOUT, VB12, SGND).\n'
            'PGND and SGND are separate nets: only T1, U5, U6 (UCC21222), U8, U9 (opto) and C63, C64 (Y caps) cross the '
            'barrier.\n'
            'Fields: LCSC, MPN, JLC_Class (B/P/E/hand), Mouser. Assembly = hand -> excluded from BOM/CPL '
            '(T1, L3, J1, J2: consigned or hand-soldered).',
            (12, 64), size=1.27, color=BLUE)
    root = G.HEAD(ROOT_UUID, 'A4') + [G.title_block('48V_Supply2 - isolated 24 V to 53 V / 240 W PSFB', DATE, REV,
                                                   ('LM5046 PSFB, PL300-103L, sync. rectifier, TL431 + opto',)),
                                      ['lib_symbols']]
    root += RT.body('/' + ROOT_UUID)
    root += [bx[S.name].sexpr(ROOT_UUID) for S in sheets]
    root.append(['sheet_instances', ['path', G.q('/'), ['page', G.q('1')]]])
    root.append(['embedded_fonts', 'no'])
    open(os.path.join(outdir, 'pcb.kicad_sch'), 'w').write(G.dump(root) + '\n')
    intent = collections.defaultdict(set)
    for S in sheets:
        for net, pins in S.intent_pins.items():
            for ref, pin in pins:
                if ref.startswith('#'):
                    continue
                sym = next(s for s in S.syms if s.ref == ref and pin in s.pins)
                k = G.key(sym.pins[pin])
                for n2, p2 in sym.pins.items():
                    if G.key(p2) == k:
                        intent[net].add(f'{ref}.{n2}')
    jdir = HERE if os.path.abspath(outdir) == PCB else outdir
    json.dump({k: sorted(v) for k, v in intent.items()}, open(os.path.join(jdir, 'intent.json'), 'w'), indent=1)
    seen = set(); plist = []
    for p in PARTS:
        if p['ref'] not in seen:
            seen.add(p['ref']); plist.append(p)
    json.dump(plist, open(os.path.join(jdir, 'parts.json'), 'w'), indent=1)
    return ok, sheets


if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else PCB
    ok, _ = build(out)
    print('OK' if ok else 'ERRORS')
