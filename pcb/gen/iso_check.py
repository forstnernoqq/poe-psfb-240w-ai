"""iso_check.py board.kicad_pcb: measured minimum distance primary (P_*) <-> secondary (S_*) copper per layer, and
no-net metal (T1 core clamp tabs, mounting holes) <-> secondary. Exact for polygons (vertex <-> polygon both ways).
Net -> side from the board's net classes (P_PWR / P_GND / P_SIG vs S_*)."""
import sys
import pcbnew

b = pcbnew.LoadBoard(sys.argv[1])
T = pcbnew.ToMM
O = 100.0
LAYERS = {'F.Cu': pcbnew.F_Cu, 'In1.Cu': pcbnew.In1_Cu, 'In2.Cu': pcbnew.In2_Cu, 'B.Cu': pcbnew.B_Cu}
KEEP = [b]
ERR = pcbnew.FromMM(0.002)


def side(item):
    try:
        c = item.GetEffectiveNetClass().GetName()
    except Exception:
        c = item.GetNetClassName()
    c = c.split(',')[0]
    if item.GetNetname() == '':
        return 'N'
    return c[0] if c[:2] in ('P_', 'S_') else '?'


def collect(layer):
    sets = {'P': pcbnew.SHAPE_POLY_SET(), 'S': pcbnew.SHAPE_POLY_SET(), 'N': pcbnew.SHAPE_POLY_SET()}
    KEEP.extend(sets.values())
    items = []
    for fp in b.GetFootprints():
        for p in fp.Pads():
            if p.IsOnLayer(layer) or (p.HasHole() and p.GetNetname() == ''):
                items.append(p)
    items += [t for t in b.GetTracks() if t.IsOnLayer(layer)]
    for it in items:
        s = side(it)
        if s in sets:
            it.TransformShapeToPolygon(sets[s], layer, 0, ERR, pcbnew.ERROR_INSIDE)
    for z in b.Zones():
        if not z.GetIsRuleArea() and z.IsOnLayer(layer):
            s = side(z)
            fp = z.GetFilledPolysList(layer)
            if s in sets and fp:
                sets[s].BooleanAdd(fp)
    for s in sets.values():
        s.Simplify()
    return sets


def mindist(A, B):
    best = (1e18, None)
    for X, Y in ((A, B), (B, A)):
        if X.OutlineCount() == 0 or Y.OutlineCount() == 0:
            return None
        for k in range(X.OutlineCount()):
            ol = X.Outline(k)
            for i in range(ol.PointCount()):
                q = ol.CPoint(i)
                d = Y.SquaredDistance(q)
                if d < best[0]:
                    best = (d, (round(T(q.x) - O, 2), round(T(q.y) - O, 2)))
    return (best[0] ** 0.5 / 1e6, best[1])


print('isolation check (mm, location in board coordinates from the top-left corner):')
for name, l in LAYERS.items():
    s = collect(l)
    ps = mindist(s['P'], s['S'])
    ns = mindist(s['N'], s['S'])
    print(f'  {name:7s} P<->S min {ps[0]:.3f} at {ps[1]}' + (f';  no-net metal<->S min {ns[0]:.3f} at {ns[1]}' if ns else ''))

# T1 core (primary by design) <-> secondary copper, and Ø7 washer at each M3 hole <-> any copper
CORE = [(-3.0, -14.26), (3.0, -14.26), (10.07, -7.0), (6.82, -3.15), (6.82, 3.15), (10.07, 7.0), (3.0, 14.26),
        (-3.0, 14.26), (-10.07, 7.0), (-6.82, 3.15), (-6.82, -3.15), (-10.07, -7.0)]      # = gen/fp_gen.py rm10()
t1 = b.FindFootprintByReference('T1')
c = t1.GetPosition()
core = pcbnew.SHAPE_POLY_SET(); KEEP.append(core); core.NewOutline()
for x, y in CORE:
    core.Append(c.x + pcbnew.FromMM(x), c.y + pcbnew.FromMM(y))
worst = None
for name, l in LAYERS.items():
    s = collect(l)
    d = mindist(core, s['S'])
    if d and (worst is None or d[0] < worst[0]):
        worst = (d[0], d[1], name)
print(f'  T1 core outline <-> secondary copper: {worst[0]:.2f} mm at {worst[1]} ({worst[2]}); accepted with insulating washer + Kapton')
for ref in ('H1', 'H2', 'H3', 'H4'):
    h = b.FindFootprintByReference(ref).GetPosition()
    best = 1e9
    for name, l in LAYERS.items():
        s = collect(l)
        for k in ('P', 'S'):
            if s[k].OutlineCount():
                best = min(best, s[k].SquaredDistance(h) ** 0.5 / 1e6)
    print(f'  {ref}: nearest copper {best:.2f} mm from the hole centre -> Ø7 washer to copper {best - 3.5:.2f} mm')
