"""router_copy.py in.kicad_pcb out.kicad_pcb out.dsn : Freerouting input from the stage-1 board.

- removes all copper zones (planes / pours are added after routing), keeps rule areas (isolation strip, hole
  keep-outs) so the router respects them;
- In1 / In2 become power layers (no routing on them);
- relaxes clearances for the router copy only: P_PWR / S_PWR / grounds 0.25 mm, signals 0.2 mm (the real classes
  and the 3 mm isolation rule stay in pcb.kicad_pro / pcb.kicad_dru);
- exports the DSN and strips the plane nets (PGND, SGND, VIN, VO1): their pads are connected by planes + vias.
"""
import sys, re, json, os
import pcbnew

src, dst, dsn = sys.argv[1:4]
b = pcbnew.LoadBoard(src)
KEEP = [b]
for z in list(b.Zones()):
    if z.GetIsRuleArea() and not (z.GetDoNotAllowTracks() or z.GetDoNotAllowVias()):
        b.RemoveNative(z); continue    # named / fill-only areas (U1_FANOUT, KO_T1CORE) are not router obstacles
    if not z.GetIsRuleArea() and not z.GetZoneName().startswith('PWR_'):
        b.RemoveNative(z)          # planes and background fills go; F.Cu power pours stay (DSN 'plane' areas)
# Freerouting lets other nets cross DSN 'plane' areas (it cut the HS2 switch node with BST2 / REF5): every F.Cu
# power pour also becomes a track + via keep-out on F and B (the B.Cu copies are added by post.py). Pads of the pour
# net inside it are connected by the pour itself; gate / Kelvin pads sit outside the pour outlines.
lset = pcbnew.LSET(); lset.AddLayer(pcbnew.F_Cu); lset.AddLayer(pcbnew.B_Cu)
for z in list(b.Zones()):
    if z.GetIsRuleArea() or not z.GetZoneName().startswith('PWR_'):
        continue
    k = pcbnew.ZONE(b); KEEP.append(k)
    k.SetIsRuleArea(True); k.SetDoNotAllowTracks(True); k.SetDoNotAllowVias(True)
    k.SetDoNotAllowPads(False); k.SetDoNotAllowFootprints(False); k.SetDoNotAllowZoneFills(False)
    k.SetLayerSet(lset); k.SetZoneName('KO_' + z.GetZoneName())
    o = z.Outline().Outline(0); ko = k.Outline(); ko.NewOutline()
    for i in range(o.PointCount()):
        ko.Append(o.CPoint(i).x, o.CPoint(i).y)
    b.Add(k)
# noisy pre-routed vias (Kelvin / VSSA): 0.45 mm keep-out squares so the router keeps the 0.4 mm switch-node spacing
NOISYN = ('HS1', 'HS2', 'T1P_B', 'SEC_A', 'SEC_B', 'VRECT', 'CLMP')
lall = pcbnew.LSET(); [lall.AddLayer(l) for l in (pcbnew.F_Cu, pcbnew.In1_Cu, pcbnew.In2_Cu, pcbnew.B_Cu)]
for t in list(b.GetTracks()):
    if t.GetClass() == 'PCB_VIA' and t.IsLocked() and t.GetNetname().rsplit('/', 1)[-1] in NOISYN:
        q = t.GetPosition()
        if 116.4 < pcbnew.ToMM(q.x) < 123.6 and 138.2 < pcbnew.ToMM(q.y) < 146.0:
            continue                     # inside the LM5046 fan-out area
        k = pcbnew.ZONE(b); KEEP.append(k)
        k.SetIsRuleArea(True); k.SetDoNotAllowTracks(True); k.SetDoNotAllowVias(True)
        k.SetDoNotAllowPads(False); k.SetDoNotAllowFootprints(False); k.SetDoNotAllowZoneFills(False)
        k.SetLayerSet(lall); k.SetZoneName('KO_NOISYVIA')
        p = t.GetPosition(); h = pcbnew.FromMM(0.45); o = k.Outline(); o.NewOutline()
        for dx, dy in ((-h, -h), (h, -h), (h, h), (-h, h)):
            o.Append(p.x + dx, p.y + dy)
        b.Add(k)
# In2 Kelvin runs (HS1 / HS2): keep-out band (track edge + 0.25 mm) on In2 so that nothing sensitive (COMP, REF5)
# is routed alongside; with the router's 0.2 mm clearance that gives the 0.4 mm of the switch-node rule
import math
l2 = pcbnew.LSET(); l2.AddLayer(pcbnew.In2_Cu)
for t in list(b.GetTracks()):
    if t.GetClass() == 'PCB_TRACK' and t.IsLocked() and t.GetLayer() == pcbnew.In2_Cu and \
            t.GetNetname().rsplit('/', 1)[-1] in NOISYN:
        s, e = t.GetStart(), t.GetEnd(); dx, dy = e.x - s.x, e.y - s.y; L = math.hypot(dx, dy)
        if L == 0:
            continue
        h = t.GetWidth() / 2 + pcbnew.FromMM(0.25); ux, uy = dx / L * h, dy / L * h
        k = pcbnew.ZONE(b); KEEP.append(k)
        k.SetIsRuleArea(True); k.SetDoNotAllowTracks(True); k.SetDoNotAllowVias(True)
        k.SetDoNotAllowPads(False); k.SetDoNotAllowFootprints(False); k.SetDoNotAllowZoneFills(False)
        k.SetLayerSet(l2); k.SetZoneName('KO_KELVIN')
        o = k.Outline(); o.NewOutline()
        for px, py in ((s.x - ux - uy, s.y - uy + ux), (e.x + ux - uy, e.y + uy + ux),
                       (e.x + ux + uy, e.y + uy - ux), (s.x - ux + uy, s.y - uy - ux)):
            o.Append(int(px), int(py))
        b.Add(k)
for l in (pcbnew.In1_Cu, pcbnew.In2_Cu):
    b.SetLayerType(l, pcbnew.LT_POWER)
b.Save(dst)
pro_src = os.path.splitext(src)[0] + '.kicad_pro'
pro_dst = os.path.splitext(dst)[0] + '.kicad_pro'
p = json.load(open(pro_src))
for c in p['net_settings']['classes']:
    c['clearance'] = float(os.environ.get('FR_CLR', '0.2'))   # LM5046 0.5 mm pitch leaves 0.25 mm gaps
    c['via_diameter'], c['via_drill'] = (0.6, 0.3) if c['name'].endswith('_PWR') else (0.45, 0.2)
    if c['name'].endswith('_PWR'):
        c['track_width'] = 0.5                     # pours carry the current; routed power links / Kelvin 0.5 mm
json.dump(p, open(pro_dst, 'w'), indent=2)
b = pcbnew.LoadBoard(dst)
print('dsn', pcbnew.ExportSpecctraDSN(b, dsn))
s = open(dsn).read()
n = 0
for net in ('PGND', 'SGND', 'VIN', 'VO1'):
    s2, k = re.subn(r'(\(net "?%s"?\s*\n?\s*\(pins )[^)]*(\))' % re.escape(net), r'\1\2', s, count=1)
    n += k
    s = s2
# Freerouting 2.5 routes on 'power' layers too, and a wire_keepout on In1 also blocks the vias. So In1 (solid
# ground) is removed from the DSN altogether: the router sees F / In2 / B, its through vias simply have no In1 pad.
def drop_layer(s, lay):
    def close(k):
        d = 0; q = False
        for m in range(k, len(s)):
            ch = s[m]
            if ch == '"' and s[m - 1] != '\\': q = not q
            elif not q and ch == '(': d += 1
            elif not q and ch == ')':
                d -= 1
                if d == 0: return m + 1
        raise ValueError
    def openers(k):
        out = []; d = 0
        for m in range(k, -1, -1):
            if s[m] == ')': d += 1
            elif s[m] == '(':
                if d == 0:
                    out.append(m)
                    if len(out) == 2: return out
                else: d -= 1
        return out
    n = 0
    while True:
        k = s.rfind(lay)
        if k < 0: break
        o1, o2 = openers(k)
        h1 = s[o1 + 1:].split(None, 1)[0]; h2 = s[o2 + 1:].split(None, 1)[0]
        if h1 == 'layer': a = o1
        elif h2 in ('shape', 'keepout', 'wire_keepout', 'via_keepout'): a = o2
        else: raise ValueError('unexpected context %s %s: %s' % (h1, h2, s[o2:o2 + 80]))
        s = s[:a] + s[close(a):]; n += 1
    return s, n
s, n_in1 = drop_layer(s, 'In1.Cu')
print('In1 references removed', n_in1)
st = s.index('(boundary')
head = s[:st].replace('(index 2)', '(index 1)').replace('(index 3)', '(index 2)').replace('(type power)', '(type signal)')
s = head + s[st:]
open(dsn, 'w').write(s)
print('stripped plane nets:', n)
