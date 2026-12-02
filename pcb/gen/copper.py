"""copper.py: plane and pour zones of the 48V_Supply2 board (called by place.py and pours.py).

Coordinates: board mm (origin = board top-left), same as gen/placement.py.
  In1   PGND (primary, x < gap) | SGND (secondary, x > gap): solid reference / return planes
  In2   VIN (primary) | VO1 (secondary): distribution planes (1 oz, wide)
  B.Cu  PGND | SGND heat-spreading pours (priority 0), sit on the gap pad / heatsink
  F.Cu  PGND | SGND background fill (priority 0)
The isolation rule area (place.keepout) removes all fills in the 3 mm strip; hole keep-outs remove copper
around the NPTH screws.
F.Cu power pours (HS1, HS2, SEC_A, ...) are added after routing by pours.py (POWER list below).
"""
import pcbnew
import placement as PL

MM = pcbnew.FromMM
F, I1, I2, B = pcbnew.F_Cu, pcbnew.In1_Cu, pcbnew.In2_Cu, pcbnew.B_Cu
W, H, G0, G1 = PL.W, PL.H, PL.GAP_X0, PL.GAP_X1
E = 0.6                  # planes / fills inset from the board edge (power copper to edge >= 0.5 mm)

PRI_RECT = [(E, E), (G0, E), (G0, H - E), (E, H - E)]
SEC_RECT = [(G1, E), (W - E, E), (W - E, H - E), (G1, H - E)]

PLANES = [
    # (net, layer, priority, pts, solid pad connection)
    ('PGND', I1, 0, PRI_RECT, True), ('SGND', I1, 0, SEC_RECT, True),
    ('VIN', I2, 0, PRI_RECT, True), ('VO1', I2, 0, SEC_RECT, True),
    ('PGND', B, 0, PRI_RECT, True), ('SGND', B, 0, SEC_RECT, True),
    ('PGND', F, 0, PRI_RECT, True), ('SGND', F, 0, SEC_RECT, True),
]


def find_net(board, name):
    for n, ni in board.GetNetsByName().items():
        if str(n) == name or str(n).endswith('/' + name):
            return ni
    raise KeyError(name)


def zone(board, KEEP, V, net, layer, prio, pts, solid=True, clearance=None, min_w=0.25, name=None):
    z = pcbnew.ZONE(board)
    KEEP.append(z)
    z.SetLayer(layer)
    z.SetNet(find_net(board, net))
    z.SetAssignedPriority(prio)
    z.SetPadConnection(pcbnew.ZONE_CONNECTION_FULL if solid else pcbnew.ZONE_CONNECTION_THERMAL)
    z.SetThermalReliefGap(MM(0.4)); z.SetThermalReliefSpokeWidth(MM(0.6))
    z.SetMinThickness(MM(min_w))
    if clearance is not None:
        z.SetLocalClearance(MM(clearance))
    z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS)
    if name:
        z.SetZoneName(name)
    o = z.Outline(); o.NewOutline()
    for x, y in pts:
        p = V(x, y)
        o.Append(p.x, p.y)
    board.Add(z)
    return z


# F.Cu power pours (priority 2-6, solid): coordinates from the pad boxes of placement v4 (see LAYOUT_NOTES.md).
# Switching nodes keep 0.4 mm from other nets, P/S_PWR 0.3 mm.
POWER = [
    ('VIN_RAW', 5, [(10.7, 3.4), (21.9, 3.4), (21.9, 8.1), (10.7, 8.1)]),
    ('VIN_F', 5, [(18.1, 13.3), (21.9, 13.3), (21.9, 6.7), (27.5, 6.7), (27.5, 10.6), (24.3, 10.6), (24.3, 19.0),
                  (19.85, 19.0), (19.85, 17.2), (18.1, 17.2)]),
    ('VIN', 4, [(4.4, 22.3), (18.4, 22.3), (18.4, 19.2), (23.7, 19.2), (23.7, 20.4), (27.3, 20.4), (27.3, 24.3),
                (35.6, 24.3), (35.6, 29.7), (4.4, 29.7)]),
    # left-edge VIN strip: upper VIN pour -> C2 (+) -> leg-2 pour. Leg 2 must not depend on the In2 plane alone (In2
    # carries signals under the bridge); 3.4 mm of 2 oz on F plus the B.Cu copy.
    ('VIN', 5, [(0.6, 22.3), (4.6, 22.3), (4.6, 29.7), (4.0, 29.7), (4.0, 35.9), (7.7, 35.9), (7.7, 41.6), (4.0, 41.6),
                (4.0, 51.2), (9.6, 51.2), (9.6, 53.75), (0.6, 53.75)]),
    # leg-2 VIN pour (C8-C11, Q3 drain): fed only from the In2 VIN plane, so it reaches up to y 49.4 for two via rows
    ('VIN', 4, [(9.4, 51.2), (16.2, 51.2), (16.2, 49.4), (24.3, 49.4), (24.3, 47.4), (29.8, 47.4), (29.8, 53.75),
                (9.4, 53.75)]),
    ('PGND', 3, [(4.4, 30.0), (31.95, 30.0), (31.95, 35.2), (29.6, 35.2), (29.6, 33.2), (7.5, 33.2), (7.5, 34.3),
                 (4.4, 34.3)]),
    ('PGND', 3, [(9.4, 54.9), (26.0, 54.9), (26.0, 58.2), (9.4, 58.2)]),
    ('HS1', 6, [(36.0, 25.85), (38.2, 25.85), (38.2, 26.6), (40.5, 26.6), (40.5, 22.0), (41.4, 22.0), (41.4, 30.3),
                (46.2, 30.3), (46.2, 34.1), (38.0, 34.1), (38.0, 36.6),
                (32.2, 36.6), (32.2, 31.4), (36.0, 31.4)]),
    ('HS2', 6, [(30.2, 48.9), (35.4, 48.9), (35.4, 47.1), (39.0, 47.1), (39.0, 50.3), (33.5, 50.3), (33.5, 53.3),
                (31.7, 53.3), (31.7, 59.6), (30.2, 59.6)]),
    ('T1P_B', 6, [(35.4, 38.3), (46.2, 38.3), (46.2, 41.75), (39.85, 41.75), (39.85, 44.9), (35.4, 44.9)]),
    ('SEC_B', 6, [(67.9, 24.4), (79.8, 24.4), (79.8, 29.6), (76.0, 29.6), (76.0, 35.15), (72.5, 35.15),
                  (72.5, 39.8), (67.9, 39.8)]),
    ('SEC_A', 6, [(67.9, 40.2), (72.5, 40.2), (72.5, 43.5), (76.0, 43.5), (76.0, 47.15), (72.5, 47.15),
                  (72.5, 51.05), (79.8, 51.05), (79.8, 55.6), (67.9, 55.6)]),
    ('VRECT', 6, [(76.4, 29.8), (84.0, 29.8), (84.0, 27.8), (91.4, 27.8), (91.4, 22.2), (97.5, 22.2),
                  (97.5, 31.4), (85.1, 31.4), (85.1, 48.6), (76.4, 48.6)]),
    ('SGND', 3, [(81.8, 23.0), (83.6, 23.0), (83.6, 27.4), (81.8, 27.4)]),
    ('SGND', 3, [(81.8, 51.6), (85.0, 51.6), (85.0, 56.4), (81.8, 56.4)]),
    ('VO1', 4, [(98.0, 22.2), (110.6, 22.2), (110.6, 37.0), (92.8, 37.0), (92.8, 31.8), (98.0, 31.8)]),
    # L4 input: room around L4 pad 1 for a via field to the In2 VO1 plane (all 4.8 A pass here)
    ('VO1', 4, [(89.5, 51.7), (101.1, 51.7), (101.1, 58.8), (89.5, 58.8)]),
    ('VOUT', 4, [(89.6, 59.2), (109.0, 59.2), (109.0, 79.3), (106.6, 79.3), (106.6, 69.8), (91.8, 69.8),
                 (91.8, 75.2), (86.6, 75.2), (86.6, 71.8), (89.6, 71.8)]),
]


def add(board, KEEP, V):
    for net, layer, prio, pts, solid in PLANES:
        zone(board, KEEP, V, net, layer, prio, pts, solid)
    for net, prio, pts in POWER:
        zone(board, KEEP, V, net, F, prio, pts, True, name=f'PWR_{net}')


def ep_vias(b, KEEP):
    """Exposed pads: thermal vias (0.6/0.3, unplugged, JLC standard) and the IC ground pins tied to the EP on F.Cu.
    Added in stage 1 so the autorouter sees them."""
    MMi = pcbnew.FromMM
    for ref, epn, xs, ys, gpins in (('U1', '29', (-0.65, 0.65), (-0.65, 0.65), ('5', '18')),
                                    ('U3', '9', (-0.6, 0.6), (-1.0, 0.0, 1.0), ()),
                                    ('U7', '9', (-0.6, 0.6), (-1.0, 0.0, 1.0), ())):
        fp = b.FindFootprintByReference(ref)
        ep = [p for p in fp.Pads() if p.GetNumber() == epn][0]
        c = ep.GetPosition(); hw = ep.GetSize().x // 2
        for dx in xs:
            for dy in ys:
                v = pcbnew.PCB_VIA(b); KEEP.append(v)
                v.SetPosition(pcbnew.VECTOR2I(c.x + MMi(dx), c.y + MMi(dy))); v.SetWidth(MMi(0.6)); v.SetDrill(MMi(0.3))
                v.SetNet(ep.GetNet()); v.SetLocked(True); b.Add(v)
        for pn in gpins:          # pin straight into the EP (horizontal stub, the pin faces the EP edge)
            p = [q for q in fp.Pads() if q.GetNumber() == pn][0]
            s = p.GetPosition()
            ex = c.x - hw + MMi(0.3) if s.x < c.x else c.x + hw - MMi(0.3)
            t = pcbnew.PCB_TRACK(b); KEEP.append(t)
            t.SetStart(s); t.SetEnd(pcbnew.VECTOR2I(ex, s.y)); t.SetWidth(MMi(0.25)); t.SetLayer(F); t.SetNet(p.GetNet())
            t.SetLocked(True); b.Add(t)


# Pre-routed escapes at the LM5046 (0.5 mm pitch): the Kelvin returns HS1 / HS2 leave the pin straight out to a
# 0.45/0.2 via; the autorouter then routes everything else around them and finishes HS1 / HS2 to the bridge.
PREROUTES = [
    # (net, [(x, y), ...] board mm, width, via (dia, drill) at the last point or None)
    ('HS1', [(21.0, 39.62), (21.0, 39.0), (21.6, 38.4)], 0.2, (0.45, 0.2)),
    ('Net-(U1-VIN)', [(20.5, 39.62), (20.5, 36.3), (23.4, 36.3), (23.4, 36.425)], 0.2, None),   # VIN pin -> R7 / C19
    ('VIN', [(21.425, 34.4), (22.4, 34.4), (23.4, 34.775)], 0.3, None),                       # ladder top + R7 -> VIN
    ('VIN', [(22.4, 34.4), (22.4, 35.15)], 0.3, (0.45, 0.2)),
    ('HS2', [(20.5, 44.38), (20.5, 45.55)], 0.2, (0.45, 0.2)),
    # HS1 Kelvin on In2 from the escape via to a via in the HS1 pour beside the Q1 source pins (F / B are walled in by
    # the VIN / PGND pours between the controller and Q1)
    ('HS1', [(21.6, 38.4), (21.2, 38.0), (21.2, 28.6), (25.2, 24.6), (36.0, 24.6), (37.6, 26.2),
             (37.6, 26.6)], 0.3, (0.45, 0.2), 'In2'),
    # HS2 Kelvin on In2 from the escape via to a via in the HS2 pour beside the Q3 source pins
    ('HS2', [(20.5, 45.55), (21.3, 46.35), (29.0, 46.35), (31.6, 48.95), (31.6, 49.5)], 0.3, (0.45, 0.2), 'In2'),
    ('HS2', [(27.725, 46.3), (28.6, 46.35)], 0.3, (0.45, 0.2)),        # R23 (Q3 G-S) -> HS2 Kelvin on In2
    # SR driver references: VSSA pins / bootstrap caps -> switch-node pours
    # (VSSA pin 14 sits between OUTA and the NC pins, the bootstrap cap's VSSA pad faces away: VSSA goes under on B)
    ('SEC_A', [(59.47, 59.09), (60.7, 59.09)], 0.3, (0.45, 0.2)),
    ('SEC_A', [(60.7, 59.09), (64.9, 59.09), (66.9, 57.4)], 0.3, None, 'B'),
    ('SEC_A', [(66.0, 57.82), (66.9, 57.4)], 0.3, (0.45, 0.2)),
    ('SEC_B', [(65.4, 14.575), (66.6, 14.575), (66.6, 24.0), (68.2, 24.8)], 0.4, None),
    ('SEC_B', [(59.47, 17.09), (60.7, 17.09)], 0.3, (0.45, 0.2)),
    ('SEC_B', [(60.7, 17.09), (65.1, 17.09), (66.6, 15.6)], 0.3, (0.45, 0.2), 'B'),
    # LM74700 VIN_F (pin 6) into the VIN_F pour
    ('VIN_F', [(16.64, 19.55), (17.2, 18.99), (17.2, 17.6), (18.3, 17.0)], 0.3, None),
    ('VCC', [(22.38, 42.5), (24.4, 42.575)], 0.25, None),            # LM5046 VCC pin -> C26 (VCC pad faces the pin)
    # plane connections the router would otherwise wall in
    ('PGND', [(54.5, 19.0)], 0.3, (0.45, 0.2)),        # UCC21222 U6 GND/DIS pins, fenced in by V5P
    ('PGND', [(54.5, 61.0)], 0.3, (0.45, 0.2)),        # same for U5
    ('PGND', [(24.4, 39.475), (25.35, 39.2)], 0.3, (0.45, 0.2)),     # C25 (VCC cap) ground -> In1
    ('VO1', [(73.95, 7.17), (72.55, 7.17)], 0.3, (0.45, 0.2)),
    # RCD clamp: D10 -> C42 -> R40 -> R41 -> R58 -> VO1 on F (2 mm links spread the resistor heat)
    ('CLMP', [(87.4, 32.6), (86.12, 33.9), (86.12, 34.65)], 0.8, None),
    ('CLMP', [(86.12, 34.65), (86.12, 36.0), (87.4, 37.3), (87.4, 39.24)], 0.8, None),
    ('SGND', [(89.08, 34.65), (90.35, 34.65)], 0.6, (0.6, 0.3)),
    ('Net-(R40-Pad2)', [(87.4, 45.16), (87.4, 47.04)], 2.0, None),
    ('Net-(R41-Pad2)', [(87.4, 52.96), (87.4, 54.84)], 2.0, None),
    ('VO1', [(87.4, 60.76), (87.4, 62.5)], 1.0, (0.6, 0.3)),      # U7 VIN pin -> In2 VO1
]


def preroutes(b, KEEP, V):
    MMi = pcbnew.FromMM
    for net, pts, w, via, *lay in PREROUTES:
        ni = find_net(b, net)
        L = {'In2': I2, 'B': B}.get(lay[0], F) if lay else F
        for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
            t = pcbnew.PCB_TRACK(b); KEEP.append(t)
            t.SetStart(V(x0, y0)); t.SetEnd(V(x1, y1)); t.SetWidth(MMi(w)); t.SetLayer(L); t.SetNet(ni)
            t.SetLocked(True); b.Add(t)
        if via:
            v = pcbnew.PCB_VIA(b); KEEP.append(v)
            v.SetPosition(V(*pts[-1])); v.SetWidth(MMi(via[0])); v.SetDrill(MMi(via[1])); v.SetNet(ni)
            v.SetLocked(True); b.Add(v)


# F.Cu copper-free area under the T1 ferrite core (the conductive core sits 0.23 mm above the board and spans the
# barrier): only the pin rows keep copper. B.Cu: 1.5 mm copper-free frame along the edge (bare aluminium heatsink).
NOFILL_F = [[(46.6, 26.6), (67.4, 26.6), (67.4, 53.4), (46.6, 53.4)]]
# LM5046 fan-out: named rule area (no restrictions) where the switch-node noise rules do not apply (pcb.kicad_dru)
# no fill at all (F and B) in the sliver between the VIN, PGND and HS1 pours next to Q2
NOFILL_FB = [[(31.95, 29.8), (36.1, 29.8), (36.1, 31.5), (31.95, 31.5)]]
U1_FANOUT = [(16.4, 38.2), (23.6, 38.2), (23.6, 46.0), (16.4, 46.0)]
NOCU_B = [[(0, 0), (114, 0), (114, 1.5), (0, 1.5)], [(0, 78.5), (114, 78.5), (114, 80), (0, 80)],
          [(0, 0), (1.5, 0), (1.5, 80), (0, 80)], [(112.5, 0), (114, 0), (114, 80), (112.5, 80)]]


def keepouts(board, KEEP, V):
    for pts in NOFILL_FB:
        k = pcbnew.ZONE(board); KEEP.append(k)
        k.SetIsRuleArea(True); k.SetDoNotAllowZoneFills(True)
        for f in (k.SetDoNotAllowTracks, k.SetDoNotAllowVias, k.SetDoNotAllowPads, k.SetDoNotAllowFootprints):
            f(False)
        ls = pcbnew.LSET(); ls.AddLayer(F); ls.AddLayer(B); k.SetLayerSet(ls); k.SetZoneName('KO_SLIVER')
        o = k.Outline(); o.NewOutline()
        for x, y in pts:
            p = V(x, y); o.Append(p.x, p.y)
        board.Add(k)
    for pts in NOFILL_F + NOCU_B:
        k = pcbnew.ZONE(board); KEEP.append(k)
        k.SetIsRuleArea(True); k.SetDoNotAllowZoneFills(True)
        k.SetDoNotAllowTracks(pts not in NOFILL_F); k.SetDoNotAllowVias(pts not in NOFILL_F)
        k.SetDoNotAllowPads(False); k.SetDoNotAllowFootprints(False)
        k.SetLayer(F if pts in NOFILL_F else B)
        k.SetZoneName('KO_T1CORE' if pts in NOFILL_F else 'KO_BEDGE')
        o = k.Outline(); o.NewOutline()
        for x, y in pts:
            p = V(x, y); o.Append(p.x, p.y)
        board.Add(k)


def fanout_area(board, KEEP, V):
    k = pcbnew.ZONE(board); KEEP.append(k)
    k.SetIsRuleArea(True)
    for f in (k.SetDoNotAllowTracks, k.SetDoNotAllowVias, k.SetDoNotAllowPads, k.SetDoNotAllowFootprints,
              k.SetDoNotAllowZoneFills):
        f(False)
    lset = pcbnew.LSET(); [lset.AddLayer(l) for l in (F, I1, I2, B)]
    k.SetLayerSet(lset); k.SetZoneName('U1_FANOUT')
    o = k.Outline(); o.NewOutline()
    for x, y in U1_FANOUT:
        p = V(x, y); o.Append(p.x, p.y)
    board.Add(k)
