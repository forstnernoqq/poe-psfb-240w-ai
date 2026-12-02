# zv_dump.py board layer x0 y0 x1 y1 out.json  (board mm, origin top-left = KiCad 100/100)
import pcbnew, json, sys
B, LN, x0, y0, x1, y1, OUT = sys.argv[1], sys.argv[2], *map(float, sys.argv[3:7]), sys.argv[7]
b = pcbnew.LoadBoard(B); L = b.GetLayerID(LN); T = pcbnew.ToMM; O = 100
def inwin(xs, ys): return max(xs) >= x0 and min(xs) <= x1 and max(ys) >= y0 and min(ys) <= y1
def outl(o): return [(T(o.CPoint(k).x) - O, T(o.CPoint(k).y) - O) for k in range(o.PointCount())]
def short(n): return n.rsplit('/', 1)[-1]
res = dict(zones=[], pads=[], tracks=[], vias=[], refs=[])
for z in b.Zones():
    if z.GetIsRuleArea() or not z.IsOnLayer(L): continue
    fp = z.GetFilledPolysList(L)
    for i in range(fp.OutlineCount()):
        pts = outl(fp.Outline(i))
        if inwin([p[0] for p in pts], [p[1] for p in pts]):
            res['zones'].append((short(z.GetNetname()), pts, [outl(fp.Hole(i, h)) for h in range(fp.HoleCount(i))]))
for f in b.GetFootprints():
    q = f.GetPosition()
    if x0 <= T(q.x) - O <= x1 and y0 <= T(q.y) - O <= y1: res['refs'].append((f.GetReference(), T(q.x) - O, T(q.y) - O))
    for p in f.Pads():
        if not p.IsOnLayer(L): continue
        pts = outl(p.GetEffectivePolygon(L).Outline(0))
        if inwin([a[0] for a in pts], [a[1] for a in pts]): res['pads'].append((short(p.GetNetname()), pts))
for t in b.GetTracks():
    if t.GetClass() == 'PCB_VIA':
        q = t.GetPosition(); x, y = T(q.x) - O, T(q.y) - O
        if x0 <= x <= x1 and y0 <= y <= y1: res['vias'].append((short(t.GetNetname()), x, y, T(t.GetWidth(pcbnew.F_Cu)) / 2))
    elif t.GetLayer() == L:
        s, e = t.GetStart(), t.GetEnd(); xs = (T(s.x) - O, T(e.x) - O); ys = (T(s.y) - O, T(e.y) - O)
        if inwin(xs, ys): res['tracks'].append((short(t.GetNetname()), xs, ys, T(t.GetWidth())))
json.dump(res, open(OUT, 'w'))
