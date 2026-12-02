"""fp_gen.py: writes the 48V_Supply2 project footprints into ../pcb.pretty/ (origin = part centre, top view).

Coilcraft_PL300          PL300 planar transformer, Doc 1122-2 land pattern: pins 2-5 (dia 2.79) at x=-12.70,
                         y = -4.77/-1.59/+1.59/+4.77 (pin 1/6 aux pads omitted); pins 11..7 (dia 3.30) at x=+12.70,
                         y = -7.62/-3.81/0/+3.81/+7.62 (11 at the top). Body 29.46 x 26.67.
Coilcraft_SER2918H       SER2900 Doc 644-2: pads 1/2 5.33 x 5.59 at x=-/+5.08, y=+14.355; mounting pad 3
                         6.35 x 5.28 at (0, -7.72). Body 27.9 x 19.8 (leads to 27.94).
Pulse_PA1005             PA1005 current-sense transformer, top view: primary pads 8 (top) / 7 (bottom) 3.05 x 2.54 at
                         y=-/+2.615; small pads 1.27 x 1.27 at x=-3.68 (4, 5, 6 top->bottom) and x=+3.68 (3, 2, 1),
                         pitch 1.85; pin 1 bottom right. Body 8.38 x 7.21.
Vishay_IHLP4040DZ_LowL   IHLP-4040DZ-01 values <= 0.56 uH: pads 4.953 x 5.842 at x=+-3.6195 (12.192 overall).
Littelfuse_456_Nano2     456 series 20-30 A: pads 3.25 x 3.43 at x=+-4.675 (6.10 gap, 12.60 overall).
C_1808_HV                1808 Y2 cap with a 3.3 mm pad gap (barrier rule 3.0 mm).
Run: /usr/bin/python3 fp_gen.py
"""
import os, uuid

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(os.path.dirname(HERE), 'pcb.pretty')
NS = uuid.UUID('0b4c2a0e-48a5-4c1e-9a77-7d2f5b9e4a10')


def uid(*k):
    return str(uuid.uuid5(NS, '/'.join(map(str, k))))


def fmt(v):
    s = ('%.4f' % v).rstrip('0').rstrip('.')
    return '0' if s in ('-0', '') else s


class FP:
    def __init__(self, name, descr, tags, attr):
        self.name, self.items = name, []
        self.head = (f'(footprint "{name}"\n\t(version 20260206)\n\t(generator "pcb_fp_gen")\n\t(layer "F.Cu")\n'
                     f'\t(descr "{descr}")\n\t(tags "{tags}")\n')
        self.attr = attr
        self.n = 0

    def _u(self):
        self.n += 1
        return uid(self.name, self.n)

    def prop(self, name, value, x, y, layer, hide=False, size=1.0):
        h = '\n\t\t(hide yes)' if hide else ''
        self.items.append(f'\t(property "{name}" "{value}"\n\t\t(at {fmt(x)} {fmt(y)} 0)\n\t\t(layer "{layer}"){h}\n'
                          f'\t\t(uuid "{self._u()}")\n\t\t(effects (font (size {size} {size}) (thickness 0.15)))\n\t)\n')

    def text(self, s, x, y, layer, size=1.0):
        self.items.append(f'\t(fp_text user "{s}"\n\t\t(at {fmt(x)} {fmt(y)} 0)\n\t\t(layer "{layer}")\n'
                          f'\t\t(uuid "{self._u()}")\n\t\t(effects (font (size {size} {size}) (thickness 0.15)))\n\t)\n')

    def line(self, x1, y1, x2, y2, layer, w=0.12):
        self.items.append(f'\t(fp_line\n\t\t(start {fmt(x1)} {fmt(y1)})\n\t\t(end {fmt(x2)} {fmt(y2)})\n'
                          f'\t\t(stroke (width {w}) (type solid))\n\t\t(layer "{layer}")\n\t\t(uuid "{self._u()}")\n\t)\n')

    def rect(self, x1, y1, x2, y2, layer, w=0.1):
        self.items.append(f'\t(fp_rect\n\t\t(start {fmt(x1)} {fmt(y1)})\n\t\t(end {fmt(x2)} {fmt(y2)})\n'
                          f'\t\t(stroke (width {w}) (type solid))\n\t\t(fill no)\n\t\t(layer "{layer}")\n'
                          f'\t\t(uuid "{self._u()}")\n\t)\n')

    def circle(self, x, y, r, layer, w=0.12, fill=False):
        self.items.append(f'\t(fp_circle\n\t\t(center {fmt(x)} {fmt(y)})\n\t\t(end {fmt(x + r)} {fmt(y)})\n'
                          f'\t\t(stroke (width {w}) (type solid))\n\t\t(fill {"yes" if fill else "no"})\n'
                          f'\t\t(layer "{layer}")\n\t\t(uuid "{self._u()}")\n\t)\n')

    def tht(self, num, x, y, size, drill, shape='circle'):
        self.items.append(f'\t(pad "{num}" thru_hole {shape}\n\t\t(at {fmt(x)} {fmt(y)})\n\t\t(size {size} {size})\n'
                          f'\t\t(drill {drill})\n\t\t(layers "*.Cu" "*.Mask")\n\t\t(remove_unused_layers no)\n'
                          f'\t\t(uuid "{self._u()}")\n\t)\n')

    def smd(self, num, x, y, w, h):
        self.items.append(f'\t(pad "{num}" smd rect\n\t\t(at {fmt(x)} {fmt(y)})\n\t\t(size {fmt(w)} {fmt(h)})\n'
                          f'\t\t(layers "F.Cu" "F.Paste" "F.Mask")\n\t\t(uuid "{self._u()}")\n\t)\n')


    def smd_round(self, num, x, y, d):
        self.items.append(f'\t(pad "{num}" smd circle\n\t\t(at {fmt(x)} {fmt(y)})\n\t\t(size {fmt(d)} {fmt(d)})\n'
                          f'\t\t(layers "F.Cu" "F.Paste" "F.Mask")\n\t\t(uuid "{self._u()}")\n\t)\n')

    def write(self):
        s = self.head + ''.join(i for i in self.items if i.startswith('\t(property'))
        s += f'\t(attr {self.attr})\n\t(duplicate_pad_numbers_are_jumpers no)\n'
        s += ''.join(i for i in self.items if not i.startswith('\t(property'))
        s += '\t(embedded_fonts no)\n)\n'
        os.makedirs(OUT, exist_ok=True)
        open(os.path.join(OUT, self.name + '.kicad_mod'), 'w', encoding='utf-8').write(s)
        print('wrote', self.name)


def std(f, w, h, ref_y, val_y, courtyard=None, silk=None):
    f.prop('Reference', 'REF**', 0, ref_y, 'F.SilkS', hide=True)
    f.prop('Value', f.name, 0, val_y, 'F.Fab')
    f.prop('Datasheet', '', 0, 0, 'F.Fab', hide=True)
    f.prop('Description', '', 0, 0, 'F.Fab', hide=True)
    f.text('${REFERENCE}', 0, 0, 'F.Fab', 0.8)
    f.rect(-w / 2, -h / 2, w / 2, h / 2, 'F.Fab', 0.1)
    if courtyard:
        f.rect(*courtyard, 'F.CrtYd', 0.05)


def pl300():
    f = FP('Coilcraft_PL300', 'Coilcraft PL300 SMT planar transformer (Doc 1122-2); aux pins 1/6 omitted',
           'planar transformer PL300', 'smd')
    std(f, 29.46, 26.67, -14.6, 14.6, (-14.98, -13.6, 14.98, 13.6))
    for n, y in (('2', -4.77), ('3', -1.59), ('4', 1.59), ('5', 4.77)):
        f.smd_round(n, -12.70, y, 2.79)
    for n, y in (('11', -7.62), ('10', -3.81), ('9', 0.0), ('8', 3.81), ('7', 7.62)):
        f.smd_round(n, 12.70, y, 3.30)
    # silk: body outline clear of the pads, pin-1 corner dot (top left)
    f.line(-11.0, -13.45, 11.0, -13.45, 'F.SilkS'); f.line(-11.0, 13.45, 11.0, 13.45, 'F.SilkS')
    f.circle(-14.2, -13.0, 0.3, 'F.SilkS', fill=True)
    f.text('PL300-103L reverse: 7-9 = 2T pri', 0, -11.5, 'F.Fab', 0.8)
    f.write()


def ser2918():
    f = FP('Coilcraft_SER2918H', 'Coilcraft SER2900 series shielded inductor (Doc 644-2); pad 3 = mounting only',
           'inductor SER2918H', 'smd')
    std(f, 27.9, 19.8, -11.5, 11.5, (-14.2, -10.6, 14.2, 17.4))
    f.smd('1', -5.08, 14.355, 5.33, 5.59)
    f.smd('2', 5.08, 14.355, 5.33, 5.59)
    f.smd('3', 0.0, -7.72, 6.35, 5.28)
    for x1, y1, x2, y2 in ((-13.95, -9.9, -13.95, 9.9), (13.95, -9.9, 13.95, 9.9), (-13.95, 9.9, 13.95, 9.9),
                           (-13.95, -9.9, -3.5, -9.9), (3.5, -9.9, 13.95, -9.9)):
        f.line(x1, y1, x2, y2, 'F.SilkS')
    f.circle(-8.6, 14.355, 0.3, 'F.SilkS', fill=True)
    f.write()


def pa1005():
    f = FP('Pulse_PA1005', 'Pulse PA1005 SMT current-sense transformer, top view: 8 (top) - 7 (bottom) primary, '
           '1 (dot, bottom right) - 3 secondary, 2/4/5/6 mechanical', 'current sense transformer PA1005', 'smd')
    std(f, 8.38, 7.21, -5.0, 5.0, (-4.6, -4.4, 4.6, 4.4))
    f.smd('8', 0.0, -2.615, 3.05, 2.54)
    f.smd('7', 0.0, 2.615, 3.05, 2.54)
    for n, x, y in (('4', -3.68, -1.85), ('5', -3.68, 0.0), ('6', -3.68, 1.85),
                    ('3', 3.68, -1.85), ('2', 3.68, 0.0), ('1', 3.68, 1.85)):
        f.smd(n, x, y, 1.27, 1.27)
    for sx in (-1, 1):
        for sy in (-1, 1):
            f.line(sx * 1.8, sy * 4.05, sx * 4.35, sy * 4.05, 'F.SilkS')
    f.circle(4.9, 3.2, 0.25, 'F.SilkS', fill=True)
    f.write()


def ihlp_lowl():
    f = FP('Vishay_IHLP4040DZ_LowL', 'Vishay IHLP-4040DZ-01, land for values <= 0.56 uH (doc 34193)',
           'inductor IHLP4040', 'smd')
    std(f, 10.16, 10.16, -6.4, 6.4, (-6.35, -5.4, 6.35, 5.4))
    for n, x in (('1', -3.6195), ('2', 3.6195)):
        f.smd(n, x, 0, 4.953, 5.842)
    f.line(-1.0, -5.2, 1.0, -5.2, 'F.SilkS'); f.line(-1.0, 5.2, 1.0, 5.2, 'F.SilkS')
    f.write()


def fuse456():
    f = FP('Littelfuse_456_Nano2', 'Littelfuse NANO2 456 series 20-30 A SMD fuse, recommended pad layout',
           'fuse 456 nano2', 'smd')
    std(f, 10.08, 3.05, -2.8, 2.8, (-6.55, -2.0, 6.55, 2.0))
    for n, x in (('1', -4.675), ('2', 4.675)):
        f.smd(n, x, 0, 3.25, 3.43)
    f.line(-2.7, -1.75, 2.7, -1.75, 'F.SilkS'); f.line(-2.7, 1.75, 2.7, 1.75, 'F.SilkS')
    f.write()


def c1808_hv():
    f = FP('C_1808_HV', '1808 safety capacitor across the isolation barrier: pads 1.2 x 2.3 at +-2.25 '
           '(3.3 mm pad gap for the 3 mm PCB barrier; 1808 terminations 0.25-0.75 mm still covered)',
           'capacitor 1808 Y2 isolation', 'smd')
    std(f, 4.5, 2.0, -2.2, 2.2, (-3.1, -1.4, 3.1, 1.4))
    for n, x in (('1', -2.25), ('2', 2.25)):
        f.smd(n, x, 0, 1.2, 2.3)
    f.line(-1.4, -1.15, 1.4, -1.15, 'F.SilkS'); f.line(-1.4, 1.15, 1.4, 1.15, 'F.SilkS')
    f.write()


if __name__ == '__main__':
    for fn in (pl300, ser2918, pa1005, ihlp_lowl, fuse456, c1808_hv):
        fn()
