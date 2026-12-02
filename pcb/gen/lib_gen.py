"""lib_gen.py: writes ../pcb.kicad_sym (KiCad library format 20251024) for the 48V_Supply2 project.

Symbols:
  power:  PGND, SGND (grounds), VIN, VCC12 (primary 12 V bias), VB12 (secondary 12 V bias), VO1, VOUT, REF5
  LM5046SQ        WQFN-28 (RSG) + EP (pin 29)
  PL300_Reverse   Coilcraft PL300-103L used in reverse (7-9 = 2T primary, N1 || N2 = 7T secondary)
  PA1005          Pulse current-sense transformer 1:100
  UCC21222D       isolated dual gate driver, SOIC-16
  LM74700         ideal diode controller, SOT-23-6
  Q_NMOS_TDSON8   N-MOSFET, pads 1-3 S, 4 G, 5 D (Infineon PG-TDSON-8)
  LTV-217_2U      opto split in LED (unit A) and transistor (unit B); LTV-217 pinout 1 A, 2 K, 3 E, 4 C
  CJ431           TL431 in SOT-23 with JCET pinout (1 REF, 2 K, 3 A)
Run: /usr/bin/python3 lib_gen.py
"""
import os, re

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(os.path.dirname(HERE), 'pcb.kicad_sym')
STOCK = '/var/lib/flatpak/runtime/org.kicad.KiCad.Library.Symbols/x86_64/stable/active/files/symbols'


def font(size=1.27, extra=''):
    return f'(effects (font (size {size} {size})){extra})'


def prop(name, value, x=0, y=0, hide=False, just=''):
    h = ' (hide yes)' if hide else ''
    j = f' (justify {just})' if just else ''
    return (f'\t\t(property "{name}" "{value}" (at {x} {y} 0) (show_name no) (do_not_autoplace no){h} '
            f'{font(1.27, j)})\n')


def pin(etype, num, name, x, y, ang, length=2.54, hide=False, shape='line'):
    h = ' (hide yes)' if hide else ''
    return (f'\t\t\t(pin {etype} {shape} (at {x} {y} {ang}) (length {length}){h} '
            f'(name "{name}" {font()}) (number "{num}" {font()}))\n')


def poly(pts, width=0, fill='none'):
    p = ' '.join(f'(xy {x} {y})' for x, y in pts)
    return f'\t\t\t(polyline (pts {p}) (stroke (width {width}) (type default)) (fill (type {fill})))\n'


def rect(x1, y1, x2, y2, width=0.254, fill='background'):
    return (f'\t\t\t(rectangle (start {x1} {y1}) (end {x2} {y2}) (stroke (width {width}) (type default)) '
            f'(fill (type {fill})))\n')


def arc(s, m, e, width=0):
    return (f'\t\t\t(arc (start {s[0]} {s[1]}) (mid {m[0]} {m[1]}) (end {e[0]} {e[1]}) '
            f'(stroke (width {width}) (type default)) (fill (type none)))\n')


def circle(x, y, r, fill='outline', width=0):
    return (f'\t\t\t(circle (center {x} {y}) (radius {r}) (stroke (width {width}) (type default)) '
            f'(fill (type {fill})))\n')


def text(s, x, y, size=1.27):
    return f'\t\t\t(text "{s}" (at {x} {y} 0) {font(size)})\n'


def symbol(name, props, units, power=False, pin_names_hide=False, pin_numbers_hide=False, offset=0.508,
           in_bom=True, on_board=True):
    """units: list of (unit, body) with unit 0 = common graphics; body = string of graphic+pin items."""
    s = f'\t(symbol "{name}"\n'
    if power:
        s += '\t\t(power global)\n'
    if pin_numbers_hide:
        s += '\t\t(pin_numbers (hide yes))\n'
    s += f'\t\t(pin_names (offset {offset}){" (hide yes)" if pin_names_hide else ""})\n'
    s += (f'\t\t(exclude_from_sim no) (in_bom {"yes" if in_bom else "no"}) (on_board {"yes" if on_board else "no"}) '
          f'(in_pos_files yes) (duplicate_pin_numbers_are_jumpers no)\n')
    s += ''.join(props)
    for u, body in units:
        s += f'\t\t(symbol "{name}_{u}_1"\n{body}\t\t)\n'
    s += '\t\t(embedded_fonts no)\n\t)\n'
    return s


def std_props(ref, value, fp='', ds='', desc='', kw='', ref_at=(0, 0), val_at=(0, 0), ref_just='', val_just=''):
    return [prop('Reference', ref, *ref_at, just=ref_just), prop('Value', value, *val_at, just=val_just),
            prop('Footprint', fp, hide=True), prop('Datasheet', ds, hide=True), prop('Description', desc, hide=True),
            prop('ki_keywords', kw, hide=True)]


# ------------------------------------------------------------------ power symbols
def pwr_gnd(name, style):
    """Ground-type symbol pointing down. style 'pgnd' (filled bars) or 'sgnd' (open triangle)."""
    if style == 'pgnd':
        g = (poly([(0, 0), (0, -1.27)]) + poly([(-1.905, -1.27), (1.905, -1.27)], 0.254) +
             poly([(-1.143, -1.905), (1.143, -1.905)], 0.254) + poly([(-0.381, -2.54), (0.381, -2.54)], 0.254))
    else:
        g = poly([(0, 0), (0, -1.27), (1.27, -1.27), (0, -2.54), (-1.27, -1.27), (0, -1.27)])
    props = std_props('#PWR', name, desc=f'Power symbol: global net {name}', kw='global power',
                      ref_at=(0, -6.35), val_at=(0, -4.064))
    props[0] = prop('Reference', '#PWR', 0, -6.35, hide=True)
    return symbol(name, props, [(0, g), (1, pin('power_in', '1', '', 0, 0, 270, 0))], power=True,
                  pin_names_hide=True, pin_numbers_hide=True, offset=0)


def pwr_up(name):
    g = poly([(-0.762, 1.27), (0, 2.54)]) + poly([(0, 2.54), (0.762, 1.27)]) + poly([(0, 0), (0, 2.54)])
    props = std_props('#PWR', name, desc=f'Power symbol: global net {name}', kw='global power',
                      ref_at=(0, -3.81), val_at=(0, 3.556))
    props[0] = prop('Reference', '#PWR', 0, -3.81, hide=True)
    return symbol(name, props, [(0, g), (1, pin('power_in', '1', '', 0, 0, 90, 0))], power=True,
                  pin_names_hide=True, pin_numbers_hide=True, offset=0)



U = 2.54


# ------------------------------------------------------------------ LM5046 (WQFN-28 RSG, EP = pin 29)
def lm5046():
    """Left: VIN, UVLO, OVP, RAMP, CS, SLOPE, COMP, REF. Right: VCC, BST1, HO1, HS1, LO1, BST2, HO2, HS2, LO2, SR1,
    SR2. Bottom: RT, RD1, RD2, RES, SS, SSSR, SSOFF, AGND, PGND, EP."""
    b = rect(-9 * U, 13 * U, 9 * U, -12 * U)
    for n, nm, t, y in (('24', 'VIN', 'power_in', 11), ('25', 'UVLO', 'input', 9), ('26', 'OVP/OTP', 'input', 7),
                        ('27', 'RAMP', 'input', 4), ('28', 'CS', 'input', 2), ('1', 'SLOPE', 'output', 0),
                        ('2', 'COMP', 'input', -3), ('3', 'REF', 'power_out', -6)):
        b += pin(t, n, nm, -10 * U, y * U, 0)
    for n, nm, t, y in (('17', 'VCC', 'power_in', 11), ('21', 'BST1', 'passive', 9), ('22', 'HO1', 'output', 8),
                        ('23', 'HS1', 'passive', 7), ('19', 'LO1', 'output', 5), ('14', 'BST2', 'passive', 3),
                        ('13', 'HO2', 'output', 2), ('12', 'HS2', 'passive', 1), ('16', 'LO2', 'output', -1),
                        ('20', 'SR1', 'output', -4), ('15', 'SR2', 'output', -6)):
        b += pin(t, n, nm, 10 * U, y * U, 180)
    for n, nm, t, x in (('4', 'RT', 'passive', -8), ('6', 'RD1', 'passive', -6), ('7', 'RD2', 'passive', -4),
                        ('8', 'RES', 'passive', -2), ('9', 'SS', 'passive', 0), ('10', 'SSSR', 'passive', 2),
                        ('11', 'SSOFF', 'input', 4), ('5', 'AGND', 'power_in', 6), ('18', 'PGND', 'power_in', 7),
                        ('29', 'EP', 'passive', 8)):
        b += pin(t, n, nm, x * U, -13 * U, 90)
    props = std_props('U', 'LM5046SQ', 'Package_DFN_QFN:QFN-28-1EP_5x5mm_P0.5mm_EP3.1x3.1mm',
                      'https://www.ti.com/lit/ds/symlink/lm5046.pdf',
                      'LM5046 phase-shifted full-bridge PWM controller with integrated 2 A bridge drivers and SR outputs, '
                      'WQFN-28 (RSG) 5x5, EP = pin 29', 'PSFB controller', ref_at=(-9 * U, 15 * U),
                      val_at=(-9 * U, 13.5 * U + 1.0), ref_just='left', val_just='left')
    props[1] = prop('Value', 'LM5046SQ', -9 * U + 0, 13 * U + 0.8, just='left')
    return symbol('LM5046SQ', props, [(1, b)])


# ------------------------------------------------------------------ T1 Coilcraft PL300 used in reverse
def t1_pl300():
    """Left (our primary, 24 V side): the tapped 4 x 1T winding, pins 7 (dot), 8, 9, 10, 11.
    Right (our secondary, 53 V side): N1 2 (dot) - 4, N2 3 (dot) - 5. Pins 1/6 (aux) not fitted."""
    b = rect(-6 * U, 6 * U, 6 * U, -6 * U, 0.254, 'background')
    # left coil (pins 7..11 bottom..top), coil at x = -2U bulging right
    ys = {'7': -4, '8': -2, '9': 0, '10': 2, '11': 4}
    for n, y in ys.items():
        b += poly([(-7 * U, y * U), (-2 * U, y * U)])
    for i in range(8):
        y0 = 4 * U - i * U
        b += arc((-2 * U, y0), (-2 * U + 0.9, y0 - U / 2), (-2 * U, y0 - U))
    # right coils: N1 2 (y 4) .. 4 (y 1), N2 3 (y -1) .. 5 (y -4)
    for n, y in (('2', 4), ('4', 1), ('3', -1), ('5', -4)):
        b += poly([(7 * U, y * U), (2 * U, y * U)])
    for top, bot in ((4, 1), (-1, -4)):
        steps = 3
        for i in range(steps):
            y0 = top * U - i * U
            b += arc((2 * U, y0), (2 * U - 0.9, y0 - U / 2), (2 * U, y0 - U))
    for x in (-0.4, 0.4):
        b += poly([(x, 5.5 * U), (x, -5.5 * U)], 0.254)
    # dots: pin 7 (bottom of the left chain) and pins 2 / 3 (top of N1 / N2)
    b += circle(-3.2, -3.6 * U, 0.4, 'outline')
    b += circle(3.2, 3.6 * U, 0.4, 'outline')
    b += circle(3.2, -1.4 * U, 0.4, 'outline')
    b += text('4x1T', -3.6 * U, 5.2 * U, 1.0) + text('N1 7T', 3.6 * U, 5.2 * U, 1.0)
    b += text('N2 7T', 3.6 * U, -5.2 * U, 1.0)
    for n, y in ys.items():
        b += pin('passive', n, n, -9 * U, y * U, 0)
    for n, y in (('2', 4), ('4', 1), ('3', -1), ('5', -4)):
        b += pin('passive', n, n, 9 * U, y * U, 180)
    props = std_props('T', 'PL300-103L', 'pcb:Coilcraft_PL300', 'https://www.coilcraft.com/pdfs/pl300.pdf',
                      'Coilcraft PL300-103L planar transformer used in reverse: 24 V primary = 2T of the tapped 4x1T '
                      'winding (pins 7-9, dot 7); 53 V secondary = N1 (2-4) || N2 (3-5), 7T, dots 2/3; 1500 Vrms',
                      'transformer planar', ref_at=(-6 * U, 7 * U), val_at=(-6 * U, -7 * U), ref_just='left',
                      val_just='left')
    return symbol('PL300_Reverse', props, [(1, b)], pin_names_hide=True, offset=0.254)


# ------------------------------------------------------------------ CT Pulse PA1005
def ct_pa1005():
    """Primary 8 (dot) -> 7 (1 turn, left), secondary 1 (dot) -> 3 (right). Pins 2, 4, 5, 6 mechanical."""
    b = rect(-3 * U, 3 * U, 3 * U, -3 * U, 0.254, 'background')
    b += poly([(-4 * U, 2 * U), (-1.5 * U, 2 * U), (-1.5 * U, -2 * U), (-4 * U, -2 * U)], 0.254)
    for i in range(4):
        y0 = 2 * U - i * U
        b += arc((1.5 * U, y0), (1.5 * U - 0.9, y0 - U / 2), (1.5 * U, y0 - U))
    b += poly([(4 * U, 2 * U), (1.5 * U, 2 * U)]) + poly([(4 * U, -2 * U), (1.5 * U, -2 * U)])
    b += poly([(-0.3, 2.5 * U), (-0.3, -2.5 * U)], 0.254) + poly([(0.3, 2.5 * U), (0.3, -2.5 * U)], 0.254)
    b += circle(-2.5 * U, 1.3 * U, 0.35, 'outline') + circle(2.2 * U, 1.3 * U, 0.35, 'outline')
    b += text('1:100', 0, -3.6 * U, 1.0)
    b += pin('passive', '8', 'P1', -5 * U, 2 * U, 0) + pin('passive', '7', 'P2', -5 * U, -2 * U, 0)
    b += pin('passive', '1', 'S1', 5 * U, 2 * U, 180) + pin('passive', '3', 'S3', 5 * U, -2 * U, 180)
    for n, x in (('2', -1), ('4', 0), ('5', 1), ('6', 2)):
        b += pin('no_connect', n, 'NC', x * U, -4 * U, 90, length=1.27, hide=True)
    props = std_props('T', 'PA1005.100NLT', 'pcb:Pulse_PA1005', 'https://productfinder.pulseelectronics.com/api/open/part-attachments/datasheet/PA1005.100NL',
                      'Current-sense transformer 1:100, 20 A, SMD: primary 8 (dot) - 7, secondary 1 (dot) - 3; '
                      'pins 2, 4, 5, 6 mechanical', 'current sense transformer', ref_at=(-3 * U, 4 * U),
                      val_at=(-3 * U, -5 * U), ref_just='left', val_just='left')
    return symbol('PA1005', props, [(1, b)], pin_names_hide=True, offset=0.254)


# ------------------------------------------------------------------ UCC21222 isolated dual driver
def ucc21222():
    b = rect(-7 * U, 10 * U, 7 * U, -10 * U)
    b += poly([(0, 10 * U), (0, -10 * U)], 0.254)       # isolation line
    for n, nm, t, y, hide in (('1', 'INA', 'input', 8, False), ('2', 'INB', 'input', 6, False),
                              ('3', 'VCCI', 'power_in', 2, False), ('8', 'VCCI', 'passive', 2, True),
                              ('5', 'DIS', 'input', -2, False), ('6', 'DT', 'input', -4, False),
                              ('7', 'NC', 'no_connect', -6, False), ('4', 'GND', 'power_in', -8, False)):
        b += pin(t, n, nm, -8 * U, y * U, 0, hide=hide)
    for n, nm, t, y in (('16', 'VDDA', 'power_in', 8), ('15', 'OUTA', 'output', 6), ('14', 'VSSA', 'passive', 4),
                        ('13', 'NC', 'no_connect', 1), ('12', 'NC', 'no_connect', -1), ('11', 'VDDB', 'power_in', -4),
                        ('10', 'OUTB', 'output', -6), ('9', 'VSSB', 'power_in', -8)):
        b += pin(t, n, nm, 8 * U, y * U, 180)
    props = std_props('U', 'UCC21222D', 'Package_SO:SOIC-16_3.9x9.9mm_P1.27mm',
                      'https://www.ti.com/lit/ds/symlink/ucc21222.pdf',
                      'UCC21222 4 A/6 A isolated dual-channel gate driver, 3 kVrms, SOIC-16 D; DT open/VCCI = outputs '
                      'may overlap', 'isolated gate driver', ref_at=(-7 * U, 11 * U), val_at=(-7 * U, -11 * U),
                      ref_just='left', val_just='left')
    return symbol('UCC21222D', props, [(1, b)])


# ------------------------------------------------------------------ LM74700 ideal diode controller
def lm74700():
    b = rect(-4 * U, 3 * U, 4 * U, -3 * U)
    b += pin('input', '6', 'ANODE', -5 * U, 2 * U, 0) + pin('input', '3', 'EN', -5 * U, 0, 0)
    b += pin('passive', '1', 'VCAP', -5 * U, -2 * U, 0)
    b += pin('input', '4', 'CATHODE', 5 * U, 2 * U, 180) + pin('output', '5', 'GATE', 5 * U, 0, 180)
    b += pin('power_in', '2', 'GND', 0, -4 * U, 90)
    props = std_props('U', 'LM74700QDBVRQ1', 'Package_TO_SOT_SMD:SOT-23-6',
                      'https://www.ti.com/lit/ds/symlink/lm74700-q1.pdf',
                      'LM74700-Q1 ideal diode controller 3.2-65 V, SOT-23-6 (1 VCAP, 2 GND, 3 EN, 4 CATHODE, 5 GATE, '
                      '6 ANODE)', 'ideal diode reverse polarity', ref_at=(-4 * U, 4 * U), val_at=(-4 * U, -5 * U),
                      ref_just='left', val_just='left')
    return symbol('LM74700', props, [(1, b)])


# ------------------------------------------------------------------ N-MOSFET in PG-TDSON-8 (S 1-3, G 4, D 5)
def q_tdson():
    b = poly([(-0.762, 1.905), (-0.762, -1.905)], 0.254)                 # gate plate
    b += poly([(-1.27, 0), (-2.54, 0)])                                   # gate lead (pin end at -2.54? via pin)
    b += poly([(-0.254, 2.159), (-0.254, 1.143)], 0.254) + poly([(-0.254, 0.508), (-0.254, -0.508)], 0.254)
    b += poly([(-0.254, -1.143), (-0.254, -2.159)], 0.254)
    b += poly([(-0.254, 1.651), (2.54, 1.651), (2.54, 2.54)])              # drain
    b += poly([(-0.254, -1.651), (2.54, -1.651), (2.54, -2.54)])           # source
    b += poly([(-0.254, 0), (2.54, 0), (2.54, -1.651)])                    # body to source
    b += poly([(0.254, 0), (1.27, 0.381), (1.27, -0.381), (0.254, 0)], 0, 'outline')
    b += poly([(-0.762, 0), (-1.27, 0)])
    b += pin('passive', '5', 'D', 2.54, 5.08, 270, 2.54)
    b += pin('input', '4', 'G', -5.08, 0, 0, 3.81)
    b += pin('passive', '1', 'S', 2.54, -5.08, 90, 2.54)
    b += pin('passive', '2', 'S', 2.54, -5.08, 90, 2.54, hide=True)
    b += pin('passive', '3', 'S', 2.54, -5.08, 90, 2.54, hide=True)
    props = std_props('Q', 'Q_NMOS', 'Package_SON:Infineon_PG-TDSON-8_6.15x5.15mm', '',
                      'N-channel MOSFET, Infineon PG-TDSON-8 (SuperSO8): pads 1-3 source, 4 gate, 5 drain',
                      'nmos mosfet', ref_at=(3.81, 1.27), val_at=(3.81, -1.27), ref_just='left', val_just='left')
    return symbol('Q_NMOS_TDSON8', props, [(1, b)], pin_names_hide=True, pin_numbers_hide=True, offset=0)


# ------------------------------------------------------------------ split opto
def opto2():
    u1 = rect(-5.08, 3.81, 0, -3.81)
    u1 += poly([(-5.08, 2.54), (-2.54, 2.54), (-2.54, -0.762)])
    u1 += poly([(-3.175, -0.635), (-1.905, -0.635)], 0.254)
    u1 += poly([(-2.54, -0.635), (-2.54, -2.54), (-5.08, -2.54)])
    u1 += poly([(-2.54, -0.635), (-3.175, 0.635), (-1.905, 0.635), (-2.54, -0.635)], 0.254)
    u1 += poly([(-1.524, 0.508), (-0.254, 0.508), (-0.635, 0.381), (-0.635, 0.635), (-0.254, 0.508)])
    u1 += poly([(-1.524, -0.508), (-0.254, -0.508), (-0.635, -0.635), (-0.635, -0.381), (-0.254, -0.508)])
    u1 += pin('passive', '1', 'A', -7.62, 2.54, 0)
    u1 += pin('passive', '2', 'K', -7.62, -2.54, 0)
    u2 = rect(0, 3.81, 5.08, -3.81)
    u2 += poly([(0.508, 0.508), (1.778, 0.508), (1.397, 0.381), (1.397, 0.635), (1.778, 0.508)])
    u2 += poly([(0.508, -0.508), (1.778, -0.508), (1.397, -0.635), (1.397, -0.381), (1.778, -0.508)])
    u2 += poly([(2.54, 1.905), (2.54, -1.905)], 0.508)
    u2 += poly([(2.54, 0.635), (4.445, 2.54)])
    u2 += poly([(3.048, -1.651), (3.556, -1.143), (4.064, -2.159), (3.048, -1.651)], 0, 'outline')
    u2 += poly([(4.445, 2.54), (5.08, 2.54)])
    u2 += poly([(4.445, -2.54), (2.54, -0.635)])
    u2 += poly([(4.445, -2.54), (5.08, -2.54)])
    u2 += pin('passive', '4', 'C', 7.62, 2.54, 180)
    u2 += pin('passive', '3', 'E', 7.62, -2.54, 180)
    props = std_props('U', 'LTV-217', 'Package_SO:SOP-4_4.4x2.6mm_P1.27mm',
                      'https://optoelectronics.liteon.com/upload/download/DS-70-96-0016/LTV-8X7%20series.pdf',
                      'Optocoupler 5 kV, SMDIP-4, drawn in two units: A = LED (secondary side), '
                      'B = transistor (primary side)', 'opto optocoupler isolation', ref_at=(-2.54, 5.08),
                      val_at=(-2.54, -5.08))
    props.append(prop('ki_fp_filters', 'SOP*4*', hide=True))
    props.append('\t\t(property "ki_locked" "" (at 0 0 0) (show_name no) (do_not_autoplace no) (hide yes) '
                 '(effects (font (size 1.27 1.27))))\n')
    return symbol('LTV-217_2U', props, [(1, u1), (2, u2)], pin_names_hide=True, pin_numbers_hide=False,
                  offset=1.016)


# ------------------------------------------------------------------ CJ431 (copy TL432DBZ graphics)
def cj431():
    t = open(f'{STOCK}/Reference_Voltage.kicad_sym', encoding='utf-8').read()
    m = re.search(r'\n\t\(symbol "TL432DBZ"\s', t)
    i = m.start() + 1; d = 0; j = i; ins = False
    while True:
        c = t[j]
        if c == '"' and t[j - 1] != '\\':
            ins = not ins
        elif not ins:
            if c == '(':
                d += 1
            elif c == ')':
                d -= 1
                if d == 0:
                    break
        j += 1
    s = t[i:j + 1]
    assert '(extends' not in s, 'TL432DBZ extends another symbol; resolve first'
    s = s.replace('"TL432DBZ', '"CJ431')
    s = re.sub(r'\(property "Value" "[^"]*"', '(property "Value" "CJ431"', s)
    s = re.sub(r'\(property "Datasheet" "[^"]*"', '(property "Datasheet" "https://www.lcsc.com/datasheet/C3113.pdf"', s)
    s = re.sub(r'\(property "Description" "[^"]*"',
               '(property "Description" "JCET CJ431 shunt reference SOT-23: pin 1 REF, pin 2 K, pin 3 A '
               '(TL432 pin order)"', s)
    return s + '\n'



def main():
    body = ''.join([pwr_gnd('PGND', 'pgnd'), pwr_gnd('SGND', 'sgnd'), pwr_up('VIN'), pwr_up('VCC12'),
                    pwr_up('VB12'), pwr_up('VO1'), pwr_up('VOUT'), pwr_up('REF5'), pwr_up('V5P'),
                    lm5046(), t1_pl300(), ct_pa1005(), ucc21222(), lm74700(), q_tdson(), opto2(), cj431()])
    txt = ('(kicad_symbol_lib\n\t(version 20251024)\n\t(generator "kicad_symbol_editor")\n'
           '\t(generator_version "10.0")\n' + body + ')\n')
    open(OUT, 'w', encoding='utf-8').write(txt)
    print('wrote', OUT)


if __name__ == '__main__':
    main()
