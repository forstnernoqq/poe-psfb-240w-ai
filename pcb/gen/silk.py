"""silk.py: silkscreen of the 48V_Supply2 board (re-runnable, after gen/pours.py).

Usage (from pcb/, KiCad closed):  kpy gen/silk.py in.kicad_pcb out.kicad_pcb
User preference: no reference designators on silk (they move to F.Fab, visible there), only connector names,
+/- at the connectors, pin-1 marks (from the footprints), test-point names, the isolation barrier (dashed lines
inside both edges of the 3 mm strip, PRI / SEC, 1500 VAC) and the board name. Every label is placed at the first
candidate position whose box keeps 0.2 mm from other silk, pads (mask openings), holes and the board edge; the
bottom side (no parts) carries the large barrier marking, the board name and the connector labels again.
Footprint silk that would print on another part's pad or pin-1 mark moves to F.Fab.
"""
import sys, os, math
import pcbnew

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import placement as PL

MM = pcbnew.FromMM
T = pcbnew.ToMM
O = 100.0
KEEP = []
W, H, G0, G1 = PL.W, PL.H, PL.GAP_X0, PL.GAP_X1
FS, BS = pcbnew.F_SilkS, pcbnew.B_SilkS
GC = (G0 + G1) / 2
DASH, SPACE, INSET = 1.2, 0.8, 0.45          # barrier dashes: inside the strip, clear of the T1 pin pads

# (text, layer, size, angle, target centre, search radius): placed at the free spot nearest to the target
LABELS = [
    ('20-32V IN', FS, 1.2, 0, (8.5, 19.6), 3.0),                     # J1 XT60 (+/- marks from the footprint)
    ('53V 4.8A OUT', FS, 1.0, 90, (99.9, 59.5), 2.5),                 # J2 XT30
    ('PRI', FS, 1.2, 0, (51.5, 77.6), 3.0),
    ('SEC', FS, 1.2, 0, (62.5, 77.6), 3.0),
    ('PRI', FS, 1.2, 0, (51.0, 24.4), 2.5),
    ('SEC', FS, 1.2, 0, (63.0, 24.4), 2.5),
    # bottom side (mirrored, no parts): barrier, board name, connectors, mounting note
    ('ISOLATION 1500 VAC', BS, 1.2, 90, (GC, 40.0), 1.0),
    ('PRI', BS, 1.5, 0, (50.5, 40.0), 4.0),
    ('SEC', BS, 1.5, 0, (63.5, 40.0), 4.0),
    ('48V_Supply2 rev A', BS, 1.5, 0, (84.0, 72.0), 8.0),
    ('PoE++ PSE 53V 240W', BS, 1.2, 0, (84.0, 75.0), 8.0),
    ('M3 NPTH: WASHER MAX 7mm', BS, 1.0, 0, (42.0, 9.5), 5.0),
    ('20-32V IN', BS, 1.2, 0, (8.5, 19.6), 3.0),
    ('+', BS, 1.4, 0, (17.0, 5.8), 1.5),                             # J1.2 VIN_RAW
    ('-', BS, 1.4, 0, (17.0, 13.0), 1.5),                            # J1.1 PGND
    ('53V OUT', BS, 1.2, 90, (99.9, 59.5), 2.5),
    ('+', BS, 1.4, 0, (106.6, 62.0), 1.5),                           # J2.2 VOUT
    ('-', BS, 1.4, 0, (106.6, 57.0), 1.5),                           # J2.1 SGND
]
MARGIN = 0.15


def P(x, y):
    return pcbnew.VECTOR2I(MM(O + x), MM(O + y))


def bbox(item):
    bb = item.GetBoundingBox()
    return (T(bb.GetLeft()) - O, T(bb.GetTop()) - O, T(bb.GetRight()) - O, T(bb.GetBottom()) - O)


def tbox(t):
    """tight box of a text (stroke geometry, what DRC checks), not the padded GetBoundingBox()."""
    bb = t.GetEffectiveShape().BBox()
    return (T(bb.GetLeft()) - O, T(bb.GetTop()) - O, T(bb.GetRight()) - O, T(bb.GetBottom()) - O)


def hit(a, b, m):
    return not (a[2] + m <= b[0] or b[2] + m <= a[0] or a[3] + m <= b[1] or b[3] + m <= a[1])


class Space:
    """occupied boxes per silk layer: footprint silk, board silk, pads with mask openings, holes, edge."""

    def __init__(self, b):
        self.occ = {FS: [], BS: []}
        for fp in b.GetFootprints():
            for g in list(fp.GraphicalItems()) + [fp.Reference(), fp.Value()]:
                if g.GetLayer() in self.occ and (not hasattr(g, 'IsVisible') or g.IsVisible()):
                    self.occ[g.GetLayer()].append(bbox(g))
            for p in fp.Pads():
                bb = bbox(p)
                if p.HasHole() or p.IsOnLayer(pcbnew.F_Mask):
                    self.occ[FS].append(bb)
                if p.HasHole() or p.IsOnLayer(pcbnew.B_Mask):
                    self.occ[BS].append(bb)
        for d in b.GetDrawings():
            if d.GetLayer() in self.occ:
                self.occ[d.GetLayer()].append(bbox(d))
        # vias are tented and tracks are under the mask: silk may cross them (JLC prints over tented vias)
        for h in ('H1', 'H2', 'H3', 'H4'):                 # M3 washer area (copper keep-out r = 4)
            hx, hy = PL.P[h][0], PL.P[h][1]
            for l in self.occ:
                self.occ[l].append((hx - 3.6, hy - 3.6, hx + 3.6, hy + 3.6))

    def free(self, layer, box, m=MARGIN):
        if box[0] < 0.4 or box[1] < 0.4 or box[2] > W - 0.4 or box[3] > H - 0.4:
            return False
        return not any(hit(box, o, m) for o in self.occ[layer])

    def take(self, layer, box):
        self.occ[layer].append(box)


def make_text(b, s, layer, size, angle, x, y):
    t = pcbnew.PCB_TEXT(b)
    KEEP.append(t)
    t.SetText(s); t.SetLayer(layer)
    t.SetTextSize(pcbnew.VECTOR2I(MM(size), MM(size))); t.SetTextThickness(MM(max(0.15, size * 0.15)))
    t.SetHorizJustify(pcbnew.GR_TEXT_H_ALIGN_CENTER); t.SetVertJustify(pcbnew.GR_TEXT_V_ALIGN_CENTER)
    t.SetTextAngleDegrees(angle)
    t.SetPosition(P(x, y))
    if layer == BS:
        t.SetMirrored(True)
    return t


def labels(b, sp):
    for s, layer, size, angle, (tx, ty), rad in LABELS:
        cands = sorted((math.hypot(i * 0.2, j * 0.2), tx + i * 0.2, ty + j * 0.2)
                       for i in range(-int(rad / 0.2), int(rad / 0.2) + 1) for j in range(-int(rad / 0.2), int(rad / 0.2) + 1)
                       if math.hypot(i * 0.2, j * 0.2) <= rad)
        t = make_text(b, s, layer, size, angle, tx, ty)
        x0, y0, x1, y1 = tbox(t)
        done = False
        for d, x, y in cands:
            box = (x0 + x - tx, y0 + y - ty, x1 + x - tx, y1 + y - ty)
            if sp.free(layer, box, MARGIN):
                t.SetPosition(P(x, y)); b.Add(t); sp.take(layer, box); done = True
                break
        if not done:
            print('  label does not fit:', s, b.GetLayerName(layer))


def barrier(b, sp):
    n = 0
    for layer in (FS, BS):
        for x in (G0 + INSET, G1 - INSET):
            y = 0.6
            while y + DASH < H - 0.6:
                box = (x - 0.1, y - 0.1, x + 0.1, y + DASH + 0.1)
                if sp.free(layer, box, 0.15):
                    s = pcbnew.PCB_SHAPE(b, pcbnew.SHAPE_T_SEGMENT)
                    KEEP.append(s)
                    s.SetStart(P(x, y)); s.SetEnd(P(x, y + DASH)); s.SetLayer(layer); s.SetWidth(MM(0.2))
                    b.Add(s); sp.take(layer, box); n += 1
                y += DASH + SPACE
    print('barrier dashes:', n)


def refs_to_fab(b):
    for fp in b.GetFootprints():
        r = fp.Reference()
        r.SetLayer(pcbnew.B_Fab if fp.IsFlipped() else pcbnew.F_Fab)
        r.SetVisible(True)
        r.SetTextSize(pcbnew.VECTOR2I(MM(0.8), MM(0.8))); r.SetTextThickness(MM(0.12))
        r.SetPosition(fp.GetPosition())


def clip_silk(b, m=0.15):
    """footprint silk that would print on another part's pad, or overlaps another part's silk: moved to F.Fab
    (kept on the fab drawing; removing items from footprints crashes SWIG). Pin-1 / polarity polygons are kept."""
    pads = [(fp.GetReference(), bbox(p)) for fp in b.GetFootprints() for p in fp.Pads() if p.IsOnLayer(pcbnew.F_Mask)]
    silk = [(fp.GetReference(), g) for fp in b.GetFootprints() for g in fp.GraphicalItems()
            if g.GetLayer() == FS and g.GetClass() == 'PCB_SHAPE']
    n = 0
    for ref, g in silk:
        gb = bbox(g)
        bad = any(r != ref and hit(gb, q, m) for r, q in pads)
        bad = bad or gb[0] < 0.2 or gb[1] < 0.2 or gb[2] > W - 0.2 or gb[3] > H - 0.2     # off the board (J1 / J2)
        if not bad and g.GetShapeStr() != 'Polygon':
            bad = any(r != ref and h.GetLayer() == FS and h.GetShapeStr() == 'Polygon' and hit(gb, bbox(h), m)
                      for r, h in silk)
        if bad:
            g.SetLayer(pcbnew.F_Fab); n += 1
    print('footprint silk moved to Fab:', n)


def main(src, dst):
    b = pcbnew.LoadBoard(src)
    KEEP.append(b)
    for d in list(b.GetDrawings()):                      # re-runnable: drop earlier board silk
        if d.GetLayer() in (FS, BS):
            b.RemoveNative(d)
    refs_to_fab(b)
    clip_silk(b)
    sp = Space(b)
    labels(b, sp)
    barrier(b, sp)
    pcbnew.SaveBoard(dst, b)
    print('wrote', dst)


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
