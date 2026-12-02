"""post.py stage1.kicad_pcb routes.ses out.kicad_pcb : stage 2 of the 48V_Supply2 board.

1. import the Freerouting session into the stage-1 board (planes + F.Cu power pours already there);
2. widen tracks below 0.2 mm (2 oz outer copper);
3. B.Cu copies of the F.Cu power pours (current sharing, heat to the gap pad / heatsink);
4. via arrays: inside every same-net pour region (F.Cu power pours, F.Cu ground fill) on a grid, kept only where the
   via fits (no pad overlap, clearance to other-net copper on all layers, rule areas, holes, other vias);
5. pads of plane nets (PGND, SGND, VIN, VO1) that are still unconnected get a stub + via next to the pad;
6. refill. DRC-driven pruning is done by prune.py.
"""
import sys, os, math
import pcbnew

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import placement as PL
import copper

MM, T = pcbnew.FromMM, pcbnew.ToMM
O = 100.0
F, I1, I2, B = pcbnew.F_Cu, pcbnew.In1_Cu, pcbnew.In2_Cu, pcbnew.B_Cu
CU = (F, I1, I2, B)
KEEP = []
PLANE = {'PGND': 'P', 'SGND': 'S', 'VIN': 'P', 'VO1': 'S'}
NOISY = ('HS1', 'HS2', 'T1P_B', 'SEC_A', 'SEC_B', 'VRECT', 'CLMP')
PWRN = ('VIN_RAW', 'VIN_F', 'VIN', 'VO1', 'VOUT', 'SNB_A', 'SNB_B')


def V(x, y):
    return pcbnew.VECTOR2I(MM(O + x), MM(O + y))


def base(n):
    return n.rsplit('/', 1)[-1]


def clearance(n1, n2):
    """Copper clearance between two nets (mm), following pcb.kicad_dru / classes."""
    a, b = base(n1), base(n2)
    if a == b:
        return 0.0
    side = lambda n: 'S' if n in ('SGND', 'VO1', 'VOUT', 'SEC_A', 'SEC_B', 'VRECT', 'CLMP', 'VB12') else 'P'
    if (a in NOISY) or (b in NOISY):
        return 0.45
    if (a in PWRN) or (b in PWRN):
        return 0.35
    return 0.22


class Geo:
    def __init__(self, b):
        self.b = b
        self.items = []            # (net, layer, shape-poly, bbox)
        self.pads = []
        for fp in b.GetFootprints():
            for p in fp.Pads():
                for l in CU:
                    if p.IsOnLayer(l):
                        poly = p.GetEffectivePolygon(l)
                        KEEP.append(poly)
                        bb = p.GetBoundingBox()
                        rec = dict(net=p.GetNetname(), layer=l, poly=poly, pad=p,
                                   bb=(T(bb.GetLeft()) - O, T(bb.GetTop()) - O, T(bb.GetRight()) - O, T(bb.GetBottom()) - O),
                                   hole=p.HasHole())
                        self.pads.append(rec)
        self.tracks = []
        for t in b.GetTracks():
            if t.GetClass() == 'PCB_TRACK':
                s, e = t.GetStart(), t.GetEnd()
                self.tracks.append((t.GetNetname(), t.GetLayer(), T(s.x) - O, T(s.y) - O, T(e.x) - O, T(e.y) - O,
                                    T(t.GetWidth()) / 2))
        self.vias = [(t.GetNetname(), T(t.GetPosition().x) - O, T(t.GetPosition().y) - O, T(t.GetWidth(F)) / 2)
                     for t in b.GetTracks() if t.GetClass() == 'PCB_VIA']
        self.rule_areas = [z for z in b.Zones() if z.GetIsRuleArea() and z.GetDoNotAllowVias()]
        self.zones = [z for z in b.Zones() if not z.GetIsRuleArea()]

    def pad_conflict(self, net, x, y, r, skip=None):
        p = V(x, y)
        for rec in self.pads:
            if skip is not None and (rec['pad'] is skip or base(rec['net']) == base(net)):
                continue          # stub track samples: own pad and same-net pads are fine
            bx0, by0, bx1, by1 = rec['bb']
            if x + r + 0.6 < bx0 or x - r - 0.6 > bx1 or y + r + 0.6 < by0 or y - r - 0.6 > by1:
                continue
            need = 0.2 if base(rec['net']) == base(net) else clearance(net, rec['net'])
            d = T(rec['poly'].Distance(p))     # 0 inside
            if d < r + need:
                return True
        return False

    def track_conflict(self, net, x, y, r):
        for n, l, ax, ay, bx, by, w in self.tracks:
            if base(n) == base(net):
                continue
            if min(ax, bx) - 3 > x or max(ax, bx) + 3 < x or min(ay, by) - 3 > y or max(ay, by) + 3 < y:
                continue
            dx, dy = bx - ax, by - ay
            L2 = dx * dx + dy * dy
            t = 0 if L2 == 0 else max(0.0, min(1.0, ((x - ax) * dx + (y - ay) * dy) / L2))
            d = math.hypot(x - ax - t * dx, y - ay - t * dy)
            if d < r + w + clearance(net, n):
                return True
        return False

    def via_conflict(self, x, y, r, net):
        for n, vx, vy, vr in self.vias:
            d = math.hypot(x - vx, y - vy)
            if d < r + vr + (0.25 if base(n) == base(net) else clearance(net, n)):
                return True
        return False

    def in_rule_area(self, x, y, r):
        for z in self.rule_areas:
            for dx, dy in ((0, 0), (r + 0.3, 0), (-r - 0.3, 0), (0, r + 0.3), (0, -r - 0.3)):
                if z.Outline().Contains(V(x + dx, y + dy)):
                    return True
        return False

    def in_fill(self, net, layer, x, y, margin):
        p = V(x, y)
        for z in self.zones:
            if base(z.GetNetname()) != base(net) or not z.IsOnLayer(layer):
                continue
            if z.HitTestFilledArea(layer, p, 0):
                ok = True
                for a in range(0, 360, 45):
                    q = V(x + margin * math.cos(math.radians(a)), y + margin * math.sin(math.radians(a)))
                    if not z.HitTestFilledArea(layer, q, 0):
                        ok = False
                        break
                if ok:
                    return True
        return False

    def fits(self, net, x, y, r, need_fill=True):
        if x < 1.0 or y < 1.0 or x > PL.W - 1.0 or y > PL.H - 1.0:
            return False
        if need_fill and not self.in_fill(net, F, x, y, r + 0.05):
            return False
        if self.in_rule_area(x, y, r):
            return False
        if self.pad_conflict(net, x, y, r) or self.track_conflict(net, x, y, r) or self.via_conflict(x, y, r, net):
            return False
        return True

    def add_via(self, net, x, y, dia=0.6, drill=0.3):
        v = pcbnew.PCB_VIA(self.b)
        KEEP.append(v)
        v.SetPosition(V(x, y)); v.SetWidth(MM(dia)); v.SetDrill(MM(drill))
        v.SetNet(self.b.FindNet(net) or copper.find_net(self.b, net))
        self.b.Add(v)
        self.vias.append((net, x, y, dia / 2))
        return v


def grid_points(x0, y0, x1, y1, p):
    xs = [x0 + i * p for i in range(int((x1 - x0) / p) + 1)]
    ys = [y0 + j * p for j in range(int((y1 - y0) / p) + 1)]
    return [(round(x, 3), round(y, 3)) for y in ys for x in xs]


def bbox(pts):
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    return min(xs), min(ys), max(xs), max(ys)


def full_net_name(b, short):
    return str(copper.find_net(b, short).GetNetname())


def try_stub(b, g, p, net):
    """0.45/0.2 via next to pad p (searching outwards) with a 0.3 mm F.Cu stub; True if placed."""
    c = p.GetPosition(); cx, cy = T(c.x) - O, T(c.y) - O
    sz = p.GetBoundingBox()
    hw, hh = T(sz.GetWidth()) / 2, T(sz.GetHeight()) / 2
    done = False
    for d in (0.7, 1.0, 1.4, 1.8, 2.3):
        for a in range(0, 360, 30):
            x = cx + (hw + d) * math.cos(math.radians(a)) if abs(math.cos(math.radians(a))) > 0.5 else cx
            y = cy + (hh + d) * math.sin(math.radians(a)) if abs(math.sin(math.radians(a))) > 0.5 else cy
            if g.fits(net, x, y, 0.225, need_fill=False):
                # stub track must also be clear: check midpoints
                def other_via(px, py):
                    return any(base(n) != base(net) and math.hypot(px - vx, py - vy) < 0.15 + vr + clearance(net, n)
                               for n, vx, vy, vr in g.vias)
                ok = all(not g.track_conflict(net, cx + (x - cx) * k, cy + (y - cy) * k, 0.15) and
                         not g.pad_conflict(net, cx + (x - cx) * k, cy + (y - cy) * k, 0.15, skip=p) and
                         not other_via(cx + (x - cx) * k, cy + (y - cy) * k)
                         for k in [i / 40 for i in range(41)])
                if not ok:
                    continue
                g.add_via(net, x, y, 0.45, 0.2)
                t = pcbnew.PCB_TRACK(b); KEEP.append(t)
                t.SetStart(c); t.SetEnd(V(x, y)); t.SetWidth(MM(0.3)); t.SetLayer(F); t.SetNet(p.GetNet())
                b.Add(t)
                g.tracks.append((net, F, cx, cy, x, y, 0.15))
                done = True
                break
        if done:
            break
    return done


def stitch_fragments(b, filler, rounds=3):
    """Every filled fragment of a PGND / SGND fill on F.Cu / B.Cu gets at least one via (to the In1 plane)."""
    total = 0
    for _ in range(rounds):
        g = Geo(b)
        vias = [(n, x, y) for n, x, y, r in g.vias]
        added = 0
        for z in list(b.Zones()):
            if z.GetIsRuleArea() or base(z.GetNetname()) not in ('PGND', 'SGND'):
                continue
            net = z.GetNetname()
            for layer in (F, B):
                if not z.IsOnLayer(layer):
                    continue
                fp = z.GetFilledPolysList(layer)
                for i in range(fp.OutlineCount()):
                    one = pcbnew.SHAPE_POLY_SET(); one.AddOutline(fp.Outline(i))
                    for h in range(fp.HoleCount(i)):
                        one.AddHole(fp.Hole(i, h))
                    KEEP.append(one)
                    bb = one.BBox()
                    x0, y0, x1, y1 = T(bb.GetLeft()) - O, T(bb.GetTop()) - O, T(bb.GetRight()) - O, T(bb.GetBottom()) - O
                    if any(base(n) == base(net) and x0 <= x <= x1 and y0 <= y <= y1 and one.Contains(V(x, y))
                           for n, x, y in vias):
                        continue
                    done = False
                    step = 0.15
                    for x, y in grid_points(x0 + 0.25, y0 + 0.25, x1 - 0.25, y1 - 0.25, step):
                        if not one.Contains(V(x, y)):
                            continue
                        if not all(one.Contains(V(x + 0.3 * math.cos(math.radians(a)), y + 0.3 * math.sin(math.radians(a))))
                                   for a in range(0, 360, 45)):
                            continue
                        if g.fits(net, x, y, 0.225, need_fill=False):
                            g.add_via(net, x, y, 0.45, 0.2); vias.append((net, x, y)); added += 1; done = True
                            break
                    if not done:
                        for fpx in b.GetFootprints():
                            for p in fpx.Pads():
                                if base(p.GetNetname()) != base(net) or not p.IsOnLayer(layer) or done:
                                    continue
                                if one.Contains(p.GetPosition()) or one.Collide(p.GetPosition(), MM(0.05)):
                                    done = try_stub(b, g, p, net)
                                    if done:
                                        added += 1
                    if not done and (x1 - x0) * (y1 - y0) > 0.5:
                        print('  no via for fragment', net, b.GetLayerName(layer), round(x0, 1), round(y0, 1), round(x1, 1), round(y1, 1))
        total += added
        filler.Fill(b.Zones())
        if not added:
            break
    return total


def main(src, ses, dst):
    b = pcbnew.LoadBoard(src)
    KEEP.append(b)
    if ses != '-':
        print('import ses', pcbnew.ImportSpecctraSES(b, ses))
    for t in b.GetTracks():                      # SES vias come back as 'buried' F-B: make them plain through vias
        if t.GetClass() == 'PCB_VIA' and t.GetViaType() != pcbnew.VIATYPE_THROUGH:
            t.SetViaType(pcbnew.VIATYPE_THROUGH); t.SetLayerPair(F, B)
    # Freerouting leaves vias with tracks on one layer only (mid-route): remove them (plane nets excluded)
    ends = {}
    for t in b.GetTracks():
        if t.GetClass() == 'PCB_TRACK':
            for e in (t.GetStart(), t.GetEnd()):
                ends.setdefault((t.GetNetCode(), e.x // 1000, e.y // 1000), set()).add(t.GetLayer())
    nrm = 0
    for t in list(b.GetTracks()):
        if t.GetClass() == 'PCB_VIA' and not t.IsLocked() and base(t.GetNetname()) not in PLANE:
            p = t.GetPosition()
            ls = set()
            for dx in (-1, 0, 1):
                for dy in (-1, 0, 1):
                    ls |= ends.get((t.GetNetCode(), p.x // 1000 + dx, p.y // 1000 + dy), set())
            if len(ls) == 1:
                KEEP.append(t); b.Remove(t); nrm += 1
    print('single-layer vias removed', nrm)
    u1 = b.FindFootprintByReference('U1').GetBoundingBox(False)     # keep the router's 0.15 mm fan-out at the QFN
    u1.Inflate(MM(0.3))
    for t in b.GetTracks():
        if t.GetClass() == 'PCB_TRACK' and t.GetWidth() < MM(0.2):
            if u1.Contains(t.GetStart()) or u1.Contains(t.GetEnd()):
                t.SetWidth(max(t.GetWidth(), MM(0.15)))      # Freerouting necks down to 0.12 at the pins
                continue
            t.SetWidth(MM(0.2))
    # B.Cu copies of the power pours (below the F.Cu ones in priority order does not matter: other layer)
    for net, prio, pts in copper.POWER:
        if net in NOISY:          # no switch-node copper facing the floating heatsink (CM coupling / EMI)
            continue
        copper.zone(b, KEEP, V, net, B, prio, pts, True, name=f'PWRB_{net}')
    filler = pcbnew.ZONE_FILLER(b)
    filler.Fill(b.Zones())
    g = Geo(b)
    added = 0
    # via arrays inside the power pours (1.4 mm pitch, 0.6/0.3 vias)
    for net, prio, pts in copper.POWER:
        if net in NOISY:
            continue
        full = full_net_name(b, net)
        x0, y0, x1, y1 = bbox(pts)
        for x, y in grid_points(x0 + 0.6, y0 + 0.6, x1 - 0.6, y1 - 0.6, 1.2):
            if g.fits(full, x, y, 0.3):
                g.add_via(full, x, y); added += 1
    print('power-pour vias', added)
    # ground / plane stitching in the F.Cu background fills (2.5 mm grid, 0.45/0.2)
    n0 = added
    for net, side in (('PGND', 'P'), ('SGND', 'S')):
        full = full_net_name(b, net)
        xa, xb = (1.0, PL.GAP_X0 - 0.5) if side == 'P' else (PL.GAP_X1 + 0.5, PL.W - 1.0)
        for x, y in grid_points(xa, 1.0, xb, PL.H - 1.0, 2.5):
            if g.fits(full, x, y, 0.225):
                g.add_via(full, x, y, 0.45, 0.2); added += 1
    print('ground stitching vias', added - n0)
    filler.Fill(b.Zones())
    # unconnected plane-net pads: stub + via
    b.BuildConnectivity()
    conn = b.GetConnectivity()
    g = Geo(b)
    fixed = 0
    for fp in b.GetFootprints():
        for p in fp.Pads():
            net = p.GetNetname()
            if base(net) not in PLANE or not p.IsOnLayer(F):
                continue
            # connected to anything beyond its own footprint? check the pad's connected items count
            items = conn.GetConnectedItems(p, False)
            if any(it.GetClass() in ('PCB_VIA', 'PCB_TRACK', 'ZONE') for it in items):
                continue
            done = try_stub(b, g, p, net)
            fixed += done
            if not done:
                print('no via spot for', fp.GetReference(), p.GetNumber(), net)
    print('pad stub vias', fixed)
    filler.Fill(b.Zones())
    print('fragment vias', stitch_fragments(b, filler))
    pcbnew.SaveBoard(dst, b)
    print('wrote', dst)


if __name__ == '__main__':
    main(*sys.argv[1:4])
