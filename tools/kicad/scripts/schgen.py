"""schgen.py: write a readable hierarchical KiCad 10 schematic from Python.

Coordinates are in units of 2.54 mm (100 mil), y down; half units (1.27 mm) are allowed.
Every wire, power symbol and label names the net it is meant to be on. finalize() splits wires at T points,
adds junctions and reports geometry errors (pin inside a foreign wire, wire end on a foreign net, dangling ends,
unconnected pins). intent() returns the intended netlist, which check_netlist.py compares with KiCad's.
"""
import re, uuid as _uuid, collections, math

U = 2.54
import os
STOCK = os.environ.get('KICAD_SYMBOL_DIR', '/var/lib/flatpak/runtime/org.kicad.KiCad.Library.Symbols/x86_64/stable/active/files/symbols')
PROJLIBS = {}          # lib name -> path (set by the design script)
PROJECT = 'pcb'        # project name used in instance paths

# ---------------------------------------------------------------- S-expressions
_tok = re.compile(r'\s*(?:(\()|(\))|("(?:[^"\\]|\\.)*")|([^\s()"]+))')

class Q(str):
    """A raw quoted token, quotes included."""

def parse(text):
    stack, cur, pos, n = [], [], 0, len(text)
    while pos < n:
        m = _tok.match(text, pos)
        if not m or m.end() == pos:
            break
        pos = m.end()
        if m.group(1):
            stack.append(cur); cur = []
        elif m.group(2):
            done = cur; cur = stack.pop(); cur.append(done)
        elif m.group(3) is not None:
            cur.append(Q(m.group(3)))
        else:
            cur.append(m.group(4))
    return cur[0]

def q(s):
    s = str(s).replace('\\', '\\\\').replace('"', '\\"').replace('\n', '\\n')
    return Q('"' + s + '"')

def sval(x):
    return x[1:-1] if isinstance(x, Q) else x

def kids(n, name):
    return [c for c in n if isinstance(c, list) and c and c[0] == name]

def kid(n, name):
    k = kids(n, name)
    return k[0] if k else None

def dump(n, ind=0):
    if not isinstance(n, list):
        return str(n)
    if all(not isinstance(c, list) for c in n):
        return '(' + ' '.join(str(c) for c in n) + ')'
    k = next(i for i, c in enumerate(n) if isinstance(c, list))
    head = '(' + ' '.join(str(c) for c in n[:k])
    body = ''.join('\n' + '\t' * (ind + 1) + dump(c, ind + 1) for c in n[k:])
    return head + body + '\n' + '\t' * ind + ')'

def num(v):
    s = ('%.4f' % v).rstrip('0').rstrip('.')
    return '0' if s in ('-0', '') else s

def mm(v):
    return num(v * U)

def uid():
    return q(str(_uuid.uuid4()))

NS = _uuid.UUID('6c8b2093-004e-4661-a8be-6f7d476037df')

def stable(*parts):
    """Deterministic UUID, so regenerating keeps symbol and sheet UUIDs (board links survive)."""
    return str(_uuid.uuid5(NS, '/'.join(str(x) for x in parts)))

# ---------------------------------------------------------------- libraries
_libtext = {}
_flat = {}

def _text(lib):
    if lib not in _libtext:
        path = PROJLIBS.get(lib) or f'{STOCK}/{lib}.kicad_sym'
        _libtext[lib] = open(path, encoding='utf-8').read()
    return _libtext[lib]

def _raw(lib, name):
    t = _text(lib)
    m = re.search(r'\n\t\(symbol "%s"\s' % re.escape(name), t)
    if not m:
        raise KeyError(f'{lib}:{name} not found')
    i = m.start() + 2; d = 0; j = i; ins = False
    while j < len(t):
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
    return parse(t[i:j + 1])

FLAGS = ('pin_numbers', 'pin_names', 'exclude_from_sim', 'in_bom', 'on_board', 'in_pos_files',
         'duplicate_pin_numbers_are_jumpers', 'power')

def flat(lib, name):
    """Library symbol with 'extends' resolved, named 'lib:name', sub-units named 'name_u_s'."""
    key = (lib, name)
    if key in _flat:
        return _flat[key]
    s = _raw(lib, name)
    ext = kid(s, 'extends')
    if not ext:
        node = ['symbol', q(f'{lib}:{name}')] + [c for c in s[2:]]
    else:
        pname = sval(ext[1])
        p = flat(lib, pname)
        dprops = collections.OrderedDict((sval(c[1]), c) for c in kids(s, 'property'))
        dflags = {c[0]: c for c in s[2:] if isinstance(c, list) and c[0] in FLAGS}
        node = ['symbol', q(f'{lib}:{name}')]
        last_prop = None
        for c in p[2:]:
            if isinstance(c, list) and c[0] == 'property':
                node.append(dprops.pop(sval(c[1]), c)); last_prop = len(node)
            elif isinstance(c, list) and c[0] == 'symbol':
                sub = sval(c[1])
                node.append(['symbol', q(name + sub[len(pname):])] + c[2:])
            elif isinstance(c, list) and c[0] in dflags:
                node.append(dflags.pop(c[0]))
            else:
                node.append(c)
        rest = list(dprops.values())
        if rest:
            node[last_prop:last_prop] = rest
    _flat[key] = node
    return node

def lib_pins(node):
    nm = sval(node[1]).split(':', 1)[1]
    out = []
    for sub in kids(node, 'symbol'):
        m = re.match(re.escape(nm) + r'_(\d+)_(\d+)$', sval(sub[1]))
        u, st = int(m.group(1)), int(m.group(2))
        for p in kids(sub, 'pin'):
            at = kid(p, 'at')
            hid = kid(p, 'hide')
            out.append(dict(unit=u, style=st, etype=p[1], num=sval(kid(p, 'number')[1]),
                            name=sval(kid(p, 'name')[1]), x=float(at[1]) / U, y=float(at[2]) / U,
                            hidden=bool(hid and hid[1] == 'yes') or ('hide' in p)))
    return out

def lib_props(node):
    return {sval(p[1]): p for p in kids(node, 'property')}

def xform(px, py, rot, mirror):
    x, y = px, -py
    a = math.radians(rot)
    c, s = round(math.cos(a)), round(math.sin(a))
    x, y = x * c + y * s, -x * s + y * c
    if mirror == 'x':
        y = -y
    elif mirror == 'y':
        x = -x
    return x, y

# ---------------------------------------------------------------- points
class Pt(tuple):
    """A point in units; pin points carry (ref, num)."""
    def __new__(cls, x, y, ref=None, pin=None):
        o = tuple.__new__(cls, (float(x), float(y)))
        o.ref, o.pin = ref, pin
        return o
    x = property(lambda s: s[0])
    y = property(lambda s: s[1])
    def __add__(self, d):
        return Pt(self[0] + d[0], self[1] + d[1])
    def dx(self, d):
        return Pt(self[0] + d, self[1])
    def dy(self, d):
        return Pt(self[0], self[1] + d)

def P(x, y):
    return Pt(x, y)

def key(p):
    return (round(p[0] * 2) / 2, round(p[1] * 2) / 2)

# ---------------------------------------------------------------- symbols
PASSIVE_V = ('WRT_passives:R_Spec_V', 'WRT_passives:C_Spec_V')
PASSIVE_H = ('WRT_passives:R_Spec_H', 'WRT_passives:C_Spec_H')

class Sym:
    def __init__(self, sheet, lib_id, ref, value, at, rot=0, mirror=None, unit=1, fp='', lcsc='',
                 asm='JLC', dnp=False, bom=True, pos=True, size=None, spec=None, side='R',
                 rp=None, vp=None, hide_ref=False, hide_val=False, fields=None, desc=None):
        self.sheet, self.lib_id, self.ref, self.value = sheet, lib_id, ref, value
        self.at, self.rot, self.mirror, self.unit = Pt(*at), rot, mirror, unit
        self.fp, self.lcsc, self.asm, self.dnp, self.bom, self.pos = fp, lcsc, asm, dnp, bom, pos
        self.size, self.spec, self.side = size, spec, side
        self.rp, self.vp, self.hide_ref, self.hide_val = rp, vp, hide_ref, hide_val
        self.fields = fields or {}
        self.desc = desc
        lib, name = lib_id.split(':', 1)
        self.node = flat(lib, name)
        self.allpins = lib_pins(self.node)
        self.pins = {}
        self.pinfo = {}
        for p in self.allpins:
            if p['unit'] not in (0, unit) or p['style'] not in (0, 1):
                continue
            dx, dy = xform(p['x'], p['y'], rot, mirror)
            pt = Pt(self.at[0] + dx, self.at[1] + dy, ref, p['num'])
            self.pins[p['num']] = pt
            self.pinfo[p['num']] = p
        self.byname = collections.defaultdict(list)
        for n, p in self.pinfo.items():
            self.byname[p['name']].append(n)

    def __getitem__(self, k):
        k = str(k)
        if k in self.pins:
            return self.pins[k]
        ns = self.byname.get(k)
        if not ns:
            raise KeyError(f'{self.ref}: no pin {k}')
        vis = [n for n in ns if not self.pinfo[n]['hidden']] or ns
        return self.pins[vis[0]]

    # field position helpers -------------------------------------------------
    def _field_layout(self):
        """Screen-space field layout: name -> (x_mm, y_mm, hjust 'L'|'R'|'C', size, italic, hidden)."""
        X, Y = self.at[0] * U, self.at[1] * U
        out = {}
        if self.lib_id in PASSIVE_V:
            if self.side == 'R':
                out['Reference'] = (X + 1.2, Y - 1.3, 'L'); out['Value'] = (X + 1.2, Y, 'L')
                out['Size'] = (X + 1.2, Y + 1.3, 'L'); out['Spec'] = (X + 4.8, Y + 1.3, 'L')
            else:
                out['Reference'] = (X - 1.2, Y - 1.3, 'R'); out['Value'] = (X - 1.2, Y, 'R')
                out['Size'] = (X - 4.4, Y + 1.3, 'R'); out['Spec'] = (X - 1.2, Y + 1.3, 'R')
        elif self.lib_id in PASSIVE_H:
            if self.side == 'R':   # labels above and below (default)
                out['Reference'] = (X - 2.54, Y - 1.5, 'C'); out['Value'] = (X + 2.54, Y - 1.5, 'C')
                out['Size'] = (X - 2.54, Y + 1.5, 'C'); out['Spec'] = (X + 2.54, Y + 1.5, 'C')
            elif self.side == 'U':  # all above
                out['Reference'] = (X - 2.54, Y - 2.8, 'C'); out['Value'] = (X + 2.54, Y - 2.8, 'C')
                out['Size'] = (X - 2.54, Y - 1.5, 'C'); out['Spec'] = (X + 2.54, Y - 1.5, 'C')
            else:                  # all below
                out['Reference'] = (X - 2.54, Y + 1.5, 'C'); out['Value'] = (X + 2.54, Y + 1.5, 'C')
                out['Size'] = (X - 2.54, Y + 2.8, 'C'); out['Spec'] = (X + 2.54, Y + 2.8, 'C')
        else:
            props = lib_props(self.node)
            for nm in ('Reference', 'Value'):
                pa = kid(props[nm], 'at')
                dx, dy = xform(float(pa[1]) / U, float(pa[2]) / U, self.rot, self.mirror)
                eff = kid(props[nm], 'effects'); j = kid(eff, 'justify') if eff else None
                hj = 'C'
                if j and 'left' in j:
                    hj = 'L'
                elif j and 'right' in j:
                    hj = 'R'
                if self.rot in (90, 270) and hj == 'C':
                    hj = 'L'
                out[nm] = (X + dx * U, Y + dy * U, hj)
        if self.rp:
            out['Reference'] = ((self.at[0] + self.rp[0]) * U, (self.at[1] + self.rp[1]) * U, self.rp[2])
        if self.vp:
            out['Value'] = ((self.at[0] + self.vp[0]) * U, (self.at[1] + self.vp[1]) * U, self.vp[2])
        return out

    def _stored_just(self, hj):
        """Screen justification -> stored justify, given the symbol transform (see KiCad SCH_FIELD)."""
        if hj == 'C':
            return None
        flip = False
        if self.rot == 90:
            flip = True
        elif self.rot == 180:
            flip = True
        if self.mirror == 'y':
            flip = not flip
        if flip:
            hj = 'R' if hj == 'L' else 'L'
        return 'left' if hj == 'L' else 'right'

    def prop(self, name, value, xy, hj='C', size=1.27, italic=False, hidden=False):
        ang = 90 if self.rot in (90, 270) else 0
        eff = ['effects', ['font', ['size', num(size), num(size)]] + ([['italic', 'yes']] if italic else [])]
        sj = self._stored_just(hj)
        if sj:
            eff.append(['justify', sj])
        n = ['property', q(name), q(value), ['at', num(xy[0]), num(xy[1]), str(ang)]]
        if hidden:
            n.append(['hide', 'yes'])
        n += [['show_name', 'no'], ['do_not_autoplace', 'yes'], eff]
        return n

    def sexpr(self, path):
        X, Y = self.at[0] * U, self.at[1] * U
        props = lib_props(self.node)
        lay = self._field_layout()
        is_pwr = self.ref.startswith('#')
        n = ['symbol', ['lib_id', q(self.lib_id)], ['at', num(X), num(Y), str(self.rot)]]
        if self.mirror:
            n.append(['mirror', self.mirror])
        n += [['unit', str(self.unit)], ['body_style', '1'], ['exclude_from_sim', 'no'],
              ['in_bom', 'yes' if (self.bom and not is_pwr) else 'no'],
              ['on_board', 'no' if is_pwr else 'yes'],
              ['in_pos_files', 'yes' if (self.pos and not is_pwr) else 'no'],
              ['dnp', 'yes' if self.dnp else 'no'],
              ['uuid', q(stable(self.sheet.name, self.ref, self.unit)) if not is_pwr else uid()]]
        fs = 1.0 if self.lib_id in PASSIVE_V + PASSIVE_H else 1.27
        r = lay['Reference']
        n.append(self.prop('Reference', self.ref, r[:2], r[2], fs, hidden=self.hide_ref or is_pwr))
        v = lay['Value']
        n.append(self.prop('Value', self.value, v[:2], v[2], fs, hidden=self.hide_val))
        fpv = self.fp if self.fp else (sval(props['Footprint'][2]) if 'Footprint' in props else '')
        n.append(self.prop('Footprint', fpv, (X, Y), hidden=True))
        ds = sval(props['Datasheet'][2]) if 'Datasheet' in props else ''
        n.append(self.prop('Datasheet', ds, (X, Y), hidden=True))
        de = self.desc if self.desc is not None else (sval(props['Description'][2]) if 'Description' in props else '')
        n.append(self.prop('Description', de, (X, Y), hidden=True))
        if self.lib_id in PASSIVE_V + PASSIVE_H:
            specname = 'Tolerance' if 'Tolerance' in props else 'Dielectric'
            s = lay['Size']; n.append(self.prop('Size', self.size or '', s[:2], s[2], 0.85, True))
            s = lay['Spec']; n.append(self.prop(specname, self.spec or '', s[:2], s[2], 0.85, True))
        if not is_pwr:
            if self.lcsc is not None:
                n.append(self.prop('LCSC', self.lcsc, (X, Y), hidden=True))
            n.append(self.prop('Assembly', self.asm, (X, Y), hidden=True))
        for k, val in self.fields.items():
            n.append(self.prop(k, val, (X, Y), hidden=True))
        seen = set()
        for p in self.allpins:
            if p['unit'] in (0, self.unit) and p['num'] not in seen:
                seen.add(p['num'])
                n.append(['pin', q(p['num']), ['uuid', uid()]])
        n.append(['instances', ['project', q(PROJECT), ['path', q(path), ['reference', q(self.ref)],
                                                         ['unit', str(self.unit)]]]])
        return n

# ---------------------------------------------------------------- sheet
_pwr_count = [0]
_flg_count = [0]

class Sheet:
    def __init__(self, name, fname, title, paper='A3', page=None):
        self.name, self.fname, self.title, self.paper = name, fname, title, paper
        self.syms, self.wires, self.labels, self.ncs = [], [], [], []
        self.texts, self.rects = [], []
        self.intent_pins = collections.defaultdict(set)
        self.file_uuid = stable('file', name)
        self.sheet_uuid = stable('sheet', name)  # uuid of the sheet symbol in the root
        self.errors = []
        self.pins_sheet = []                    # hierarchical labels (for root sheet pins)

    def netkey(self, net):
        return net if not net[0].islower() else f'{self.name}/{net}'

    # placement ------------------------------------------------------------
    def add(self, lib_id, ref, value, at, **kw):
        s = Sym(self, lib_id, ref, value, at, **kw)
        for x in s.pins.values():
            if abs(x[0] * 2 - round(x[0] * 2)) > 1e-6 or abs(x[1] * 2 - round(x[1] * 2)) > 1e-6:
                self.errors.append(f'{ref}.{x.pin} off grid at {x}')
        self.syms.append(s)
        return s

    def R(self, ref, value, at, size='0402', tol='1%', h=False, **kw):
        kw.setdefault('fp', f'Resistor_SMD:R_{size}_{FPSIZE[size]}Metric')
        return self.add('WRT_passives:R_Spec_H' if h else 'WRT_passives:R_Spec_V', ref, value, at,
                        size=size, spec=tol, **kw)

    def C(self, ref, value, at, size='0402', diel='X7R', h=False, **kw):
        kw.setdefault('fp', f'Capacitor_SMD:C_{size}_{FPSIZE[size]}Metric')
        return self.add('WRT_passives:C_Spec_H' if h else 'WRT_passives:C_Spec_V', ref, value, at,
                        size=size, spec=diel, **kw)

    def pw(self, name, at, rot=0, flag=False):
        """Power symbol (power:name) with its pin at 'at'. GND symbols point down, supplies up."""
        if flag:
            _flg_count[0] += 1; ref = '#FLG%02d' % _flg_count[0]
            s = Sym(self, 'power:PWR_FLAG', ref, 'PWR_FLAG', at, rot=rot, hide_val=True)
            net = None
        else:
            _pwr_count[0] += 1; ref = '#PWR%03d' % _pwr_count[0]
            vp = {90: (-2.2, 0, 'R'), 270: (2.2, 0, 'L')}.get(rot) if name != 'GND' else None
            s = Sym(self, f'power:{name}', ref, name, at, rot=rot, hide_val=(name == 'GND'), vp=vp)
            net = name
        self.syms.append(s)
        s.pwrnet = net
        if isinstance(at, Pt) and at.ref:
            self.intent_pins[self.netkey(net or '?flag')].add((at.ref, at.pin))
        return s

    def gnd(self, at):
        return self.pw('GND', at)

    # wiring ---------------------------------------------------------------
    def w(self, net, *pts):
        pts = [p if isinstance(p, Pt) else Pt(*p) for p in pts]
        for a, b in zip(pts, pts[1:]):
            if a[0] != b[0] and a[1] != b[1]:
                self.errors.append(f'{net}: diagonal wire {a} -> {b}')
            if key(a) == key(b):
                continue
            self.wires.append([Pt(*a), Pt(*b), net])
        for p in pts:
            if p.ref:
                self.intent_pins[self.netkey(net)].add((p.ref, p.pin))
        return pts[-1]

    def hv(self, net, a, b):
        """L route: horizontal first."""
        return self.w(net, a, Pt(b[0], a[1]), b)

    def vh(self, net, a, b):
        return self.w(net, a, Pt(a[0], b[1]), b)

    def nc(self, p):
        self.ncs.append(Pt(*p))
        if isinstance(p, Pt) and p.ref:
            self.intent_pins['NC'].add((p.ref, p.pin))

    def lbl(self, net, at, side='R', kind='label', shape='bidirectional', size=1.27):
        self.labels.append(dict(net=net, at=Pt(*at), side=side, kind=kind, shape=shape, size=size))
        if kind == 'hierarchical_label':
            self.pins_sheet.append((net, shape))

    def hl(self, net, at, side='R', shape='bidirectional'):
        self.lbl(net, at, side, 'hierarchical_label', shape)

    def text(self, s, at, size=1.27, just='left', bold=False, italic=False, color=None):
        self.texts.append(dict(s=s, at=Pt(*at), size=size, just=just, bold=bold, italic=italic, color=color))

    def rect(self, x1, y1, x2, y2, title=None, note=None):
        self.rects.append((x1, y1, x2, y2))
        if title:
            self.text(title, (x1 + 0.6, y1 + 1.0), size=2.0, bold=True, color=(0, 0, 194))
        if note:
            self.text(note, (x1 + 0.6, y1 + 2.2), size=1.27, color=(0, 0, 194))

    # checks ---------------------------------------------------------------
    def finalize(self):
        tips = collections.defaultdict(list)          # point -> [(sym, num)]
        for s in self.syms:
            for n, p in s.pins.items():
                tips[key(p)].append((s, n))
        # split wires at points of the same net lying inside them
        ends = collections.defaultdict(list)
        for w in self.wires:
            ends[key(w[0])].append(w); ends[key(w[1])].append(w)
        interest = set(ends) | set(tips) | {key(l['at']) for l in self.labels}
        changed = True
        while changed:
            changed = False
            for w in list(self.wires):
                a, b, net = w
                for p in interest:
                    if p in (key(a), key(b)):
                        continue
                    if on_seg(p, a, b):
                        wn = [x[2] for x in ends.get(p, [])]
                        tn = tips.get(p, [])
                        foreign_wire = [n for n in wn if self.netkey(n) != self.netkey(net)]
                        if foreign_wire:
                            self.errors.append(f'wire end of {foreign_wire[0]} at {p} lies on wire of {net}')
                            continue
                        if tn and not wn and not any(l for l in self.labels if key(l['at']) == p):
                            names = ', '.join(f'{s.ref}.{n}' for s, n in tn)
                            # a pin inside a wire: allowed only if that pin is meant to be on this net
                            ok = all((s.ref, n) in self.intent_pins[self.netkey(net)] or
                                     (getattr(s, 'pwrnet', None) and self.netkey(s.pwrnet) == self.netkey(net)) or
                                     s.lib_id == 'power:PWR_FLAG'
                                     for s, n in tn)
                            if not ok:
                                self.errors.append(f'pin {names} lies inside wire of {net} at {p}')
                                continue
                        self.wires.remove(w)
                        w1, w2 = [a, Pt(*p), net], [Pt(*p), b, net]
                        self.wires += [w1, w2]
                        ends[key(a)].remove(w); ends[key(b)].remove(w)
                        ends[key(a)].append(w1); ends[p].append(w1); ends[p].append(w2); ends[key(b)].append(w2)
                        changed = True
                        break
                if changed:
                    break
        # overlaps
        for i, w in enumerate(self.wires):
            for v in self.wires[i + 1:]:
                if overlap(w, v):
                    self.errors.append(f'overlapping wires {w} / {v}')
        # net consistency at points
        for p, ws in ends.items():
            nets = {self.netkey(w[2]) for w in ws}
            for s, n in tips.get(p, []):
                pn = getattr(s, 'pwrnet', None)
                if pn:
                    nets.add(self.netkey(pn))
            for l in self.labels:
                if key(l['at']) == p:
                    nets.add(self.netkey(l['net']) if l['kind'] == 'label' else l['net'])
                    if l['kind'] == 'sheetpin':
                        nets.discard(l['net'])
            if len(nets) > 1:
                self.errors.append(f'nets {sorted(nets)} meet at {p}')
        # junctions
        self.junctions = []
        for p in set(ends) | set(tips):
            cnt = len(ends.get(p, [])) + len(tips.get(p, []))
            if cnt >= 3 and ends.get(p):
                self.junctions.append(p)
            if len(ends.get(p, [])) >= 4:
                self.errors.append(f'4-way wire junction at {p}')
        # dangling wire ends
        lab = {key(l['at']) for l in self.labels}
        for p, ws in ends.items():
            if len(ws) == 1 and p not in tips and p not in lab:
                self.errors.append(f'dangling wire end of {ws[0][2]} at {p}')
        # labels must sit on a wire end or pin
        for l in self.labels:
            if key(l['at']) not in ends and key(l['at']) not in tips:
                self.errors.append(f'label {l["net"]} at {l["at"]} touches nothing')
        # unconnected pins
        ncs = {key(p) for p in self.ncs}
        for s in self.syms:
            for n, p in s.pins.items():
                info = s.pinfo[n]
                if info['etype'] == 'no_connect':
                    continue
                k = key(p)
                others = [t for t in tips[k] if t[0] is not s]
                if k in ends or k in ncs or others or k in lab:
                    continue
                # stacked hidden pins at the same spot as a connected visible pin
                if any(m != n and key(s.pins[m]) == k and (key(s.pins[m]) in ends) for m in s.pins):
                    continue
                self.errors.append(f'unconnected pin {s.ref}.{n} ({info["name"]}) at {p}')
        self.errors = list(dict.fromkeys(self.errors))
        return self.errors

    # output ---------------------------------------------------------------
    def body(self, path):
        out = []
        for p in self.junctions:
            out.append(['junction', ['at', mm(p[0]), mm(p[1])], ['diameter', '0'], ['color', '0', '0', '0', '0'],
                        ['uuid', uid()]])
        for p in self.ncs:
            out.append(['no_connect', ['at', mm(p[0]), mm(p[1])], ['uuid', uid()]])
        for a, b, _ in self.wires:
            out.append(['wire', ['pts', ['xy', mm(a[0]), mm(a[1])], ['xy', mm(b[0]), mm(b[1])]],
                        ['stroke', ['width', '0'], ['type', 'default']], ['uuid', uid()]])
        for l in self.labels:
            if l['kind'] == 'sheetpin':
                continue
            ang = '180' if l['side'] == 'L' else ('90' if l['side'] == 'U' else ('270' if l['side'] == 'D' else '0'))
            if l['kind'] == 'label':
                j = ['justify', 'right' if l['side'] in ('L', 'D') else 'left', 'bottom']
                out.append(['label', q(l['net']), ['at', mm(l['at'][0]), mm(l['at'][1]), ang],
                            ['effects', ['font', ['size', num(l['size']), num(l['size'])]], j], ['uuid', uid()]])
            else:
                j = ['justify', 'right' if l['side'] in ('L', 'D') else 'left']
                out.append([l['kind'], q(l['net']), ['shape', l['shape']],
                            ['at', mm(l['at'][0]), mm(l['at'][1]), ang],
                            ['effects', ['font', ['size', '1.27', '1.27']], j], ['uuid', uid()]])
        for t in self.texts:
            font = ['font', ['size', num(t['size']), num(t['size'])]]
            if t['bold']:
                font.append(['bold', 'yes'])
            if t['italic']:
                font.append(['italic', 'yes'])
            if t['color']:
                font.append(['color'] + [str(c) for c in t['color']] + ['1'])
            out.append(['text', q(t['s']), ['exclude_from_sim', 'no'], ['at', mm(t['at'][0]), mm(t['at'][1]), '0'],
                        ['effects', font, ['justify', t['just'], 'top']], ['uuid', uid()]])
        for x1, y1, x2, y2 in self.rects:
            out.append(['rectangle', ['start', mm(x1), mm(y1)], ['end', mm(x2), mm(y2)],
                        ['stroke', ['width', '0'], ['type', 'dash'], ['color', '0', '0', '194', '1']],
                        ['fill', ['type', 'none']], ['uuid', uid()]])
        for s in self.syms:
            out.append(s.sexpr(path))
        return out

    def lib_symbols(self):
        seen = collections.OrderedDict()
        for s in self.syms:
            seen.setdefault(s.lib_id, s.node)
        return ['lib_symbols'] + list(seen.values())

FPSIZE = {'0402': '1005', '0603': '1608', '0805': '2012', '1206': '3216', '1210': '3225', '2512': '6332'}

def on_seg(p, a, b):
    (x, y), (x1, y1), (x2, y2) = p, a, b
    if x1 == x2 == x:
        return min(y1, y2) < y < max(y1, y2)
    if y1 == y2 == y:
        return min(x1, x2) < x < max(x1, x2)
    return False

def overlap(w, v):
    (a1, b1, _), (a2, b2, _) = w, v
    if a1[0] == b1[0] == a2[0] == b2[0]:
        lo1, hi1 = sorted((a1[1], b1[1])); lo2, hi2 = sorted((a2[1], b2[1]))
        return min(hi1, hi2) - max(lo1, lo2) > 1e-6
    if a1[1] == b1[1] == a2[1] == b2[1]:
        lo1, hi1 = sorted((a1[0], b1[0])); lo2, hi2 = sorted((a2[0], b2[0]))
        return min(hi1, hi2) - max(lo1, lo2) > 1e-6
    return False

# ---------------------------------------------------------------- files
HEAD = lambda uuid_, paper: ['kicad_sch', ['version', '20260306'], ['generator', q('eeschema')],
                             ['generator_version', q('10.0')], ['uuid', q(uuid_)], ['paper', q(paper)]]

def title_block(title, date, rev, comments=()):
    tb = ['title_block', ['title', q(title)], ['date', q(date)], ['rev', q(rev)]]
    for i, c in enumerate(comments, 1):
        tb.append(['comment', str(i), q(c)])
    return tb

def write_sub(sheet, root_uuid, path, date, rev):
    n = HEAD(sheet.file_uuid, sheet.paper) + [title_block(sheet.title, date, rev), sheet.lib_symbols()]
    n += sheet.body(f'/{root_uuid}/{sheet.sheet_uuid}')
    n.append(['embedded_fonts', 'no'])
    open(path, 'w', encoding='utf-8').write(dump(n) + '\n')

class SheetBox:
    """A sheet symbol on the root sheet. pins: list of (name, shape, edge 'L'|'R'|'T'|'B', offset units)."""
    def __init__(self, sheet, at, size, page):
        self.sheet, self.at, self.size, self.page = sheet, Pt(*at), size, page
        self.pins = {}

    def pin(self, name, edge, off, shape=None):
        x, y = self.at
        w, h = self.size
        if edge == 'L':
            p = Pt(x, y + off)
        elif edge == 'R':
            p = Pt(x + w, y + off)
        elif edge == 'T':
            p = Pt(x + off, y)
        else:
            p = Pt(x + off, y + h)
        shp = shape or dict(self.sheet.pins_sheet).get(name)
        if shp is None:
            raise KeyError(f'{self.sheet.name}: no hierarchical label {name}')
        self.pins[name] = (p, edge, shp)
        return p

    def sexpr(self, root_uuid):
        x, y = self.at; w, h = self.size
        n = ['sheet', ['at', mm(x), mm(y)], ['size', mm(w), mm(h)], ['exclude_from_sim', 'no'], ['in_bom', 'yes'],
             ['on_board', 'yes'], ['dnp', 'no'], ['fields_autoplaced', 'yes'],
             ['stroke', ['width', '0.1524'], ['type', 'solid']], ['fill', ['color', '0', '0', '0', '0.0000']],
             ['uuid', q(self.sheet.sheet_uuid)],
             ['property', q('Sheetname'), q(self.sheet.title), ['at', mm(x), num(y * U - 0.7116), '0'],
              ['effects', ['font', ['size', '1.27', '1.27']], ['justify', 'left', 'bottom']]],
             ['property', q('Sheetfile'), q(self.sheet.fname), ['at', mm(x), num((y + h) * U + 0.5996), '0'],
              ['effects', ['font', ['size', '1.27', '1.27']], ['justify', 'left', 'top']]]]
        for name, (p, edge, shp) in self.pins.items():
            ang = {'L': '180', 'R': '0', 'T': '90', 'B': '270'}[edge]
            j = 'left' if edge in ('L', 'T') else 'right'
            n.append(['pin', q(name), shp, ['at', mm(p[0]), mm(p[1]), ang], ['uuid', uid()],
                      ['effects', ['font', ['size', '1.27', '1.27']], ['justify', j]]])
        n.append(['instances', ['project', q(PROJECT), ['path', q(f'/{root_uuid}'), ['page', q(str(self.page))]]]])
        return n
