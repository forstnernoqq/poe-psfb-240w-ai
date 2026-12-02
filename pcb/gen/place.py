"""place.py (48V_Supply2): stage-1 board from the built (netlist-only) board: placement, outline, holes, isolation keep-out,
stack-up and the critical power copper (gen/copper.py). Re-runnable; positions come from gen/placement.py.

Usage (from pcb/, KiCad closed):
    ../tools/kicad/scripts/kpy gen/place.py scratch/l1/built.kicad_pcb route_job/stage1/stage1.kicad_pcb
The output directory must already hold stage1.kicad_pro / stage1.kicad_dru (copies of pcb.kicad_pro/.kicad_dru),
so LoadBoard picks up the net classes and the zone fill uses the real clearances (make_stage1.sh does this).
"""
import os, sys, shutil, math
import pcbnew

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import placement as PL
import copper
HOLE_KO_R = 4.0                                 # copper keep-out radius around NPTH M3 holes (screw head + washer)

KEEP = []
MM = pcbnew.FromMM
OX, OY = PL.OFFSET


def V(x, y):
    return pcbnew.VECTOR2I(MM(OX + x), MM(OY + y))


def place(board):
    fps = {fp.GetReference(): fp for fp in board.GetFootprints()}
    missing = set(fps) - set(PL.P)
    if missing:
        raise SystemExit(f'not placed: {sorted(missing)}')
    for ref, (x, y, rot) in PL.P.items():
        fp = fps[ref]
        if fp.IsFlipped():
            fp.Flip(fp.GetPosition(), pcbnew.FLIP_DIRECTION_TOP_BOTTOM)
        fp.SetOrientationDegrees(0)
        fp.SetPosition(V(x, y))
        fp.SetOrientationDegrees(rot)
        fp.SetLocked(ref in ('T1', 'L3', 'J1', 'J2', 'C63', 'C64', 'H1', 'H2', 'H3', 'H4', 'U5', 'U6', 'U8', 'U9'))
    return fps


def outline(board):
    for d in list(board.GetDrawings()):
        if d.GetLayer() == pcbnew.Edge_Cuts:
            board.RemoveNative(d)
    W, H, R = PL.W, PL.H, PL.CORNER_R
    w = MM(0.1)

    def line(a, b):
        s = pcbnew.PCB_SHAPE(board, pcbnew.SHAPE_T_SEGMENT)
        s.SetStart(V(*a)); s.SetEnd(V(*b)); s.SetLayer(pcbnew.Edge_Cuts); s.SetWidth(w)
        board.Add(s); KEEP.append(s)

    def arc(c, a0):
        s = pcbnew.PCB_SHAPE(board, pcbnew.SHAPE_T_ARC)
        pts = []
        for a in (a0, a0 + 45, a0 + 90):
            t = math.radians(a)
            pts.append(V(c[0] + R * math.cos(t), c[1] + R * math.sin(t)))
        s.SetArcGeometry(*pts); s.SetLayer(pcbnew.Edge_Cuts); s.SetWidth(w)
        board.Add(s); KEEP.append(s)
    line((R, 0), (W - R, 0)); line((W, R), (W, H - R)); line((W - R, H), (R, H)); line((0, H - R), (0, R))
    arc((W - R, R), 270); arc((W - R, H - R), 0); arc((R, H - R), 90); arc((R, R), 180)


def rule_area(board, name, pts, tracks=True, vias=True, fills=True):
    z = pcbnew.ZONE(board)
    KEEP.append(z)
    z.SetIsRuleArea(True)
    z.SetZoneName(name)
    ls = pcbnew.LSET()
    for l in (pcbnew.F_Cu, pcbnew.In1_Cu, pcbnew.In2_Cu, pcbnew.B_Cu):
        ls.AddLayer(l)
    KEEP.append(ls)
    z.SetLayerSet(ls)
    z.SetDoNotAllowTracks(tracks); z.SetDoNotAllowVias(vias); z.SetDoNotAllowZoneFills(fills)
    z.SetDoNotAllowPads(False); z.SetDoNotAllowFootprints(False)
    o = z.Outline(); o.NewOutline()
    for x, y in pts:
        o.Append(MM(OX + x), MM(OY + y))
    board.Add(z)


def hole_keepouts(board):
    for ref in ('H1', 'H2', 'H3', 'H4'):
        x, y, _ = PL.P[ref]
        pts = [(x + HOLE_KO_R * math.cos(math.radians(a)), y + HOLE_KO_R * math.sin(math.radians(a)))
               for a in range(0, 360, 15)]
        rule_area(board, f'KEEPOUT_{ref}', pts)


def keepout(board):
    """Isolation gap: 3 mm strip over the whole board height, all copper layers: no tracks, vias, zone fills."""
    z = pcbnew.ZONE(board)
    KEEP.append(z)
    z.SetIsRuleArea(True)
    z.SetZoneName('ISOLATION_GAP_3mm')
    ls = pcbnew.LSET()
    for l in (pcbnew.F_Cu, pcbnew.In1_Cu, pcbnew.In2_Cu, pcbnew.B_Cu):
        ls.AddLayer(l)
    KEEP.append(ls)
    z.SetLayerSet(ls)
    z.SetDoNotAllowTracks(True); z.SetDoNotAllowVias(True); z.SetDoNotAllowZoneFills(True)
    z.SetDoNotAllowPads(False); z.SetDoNotAllowFootprints(False)
    o = z.Outline(); o.NewOutline()
    for x, y in ((PL.GAP_X0, -1), (PL.GAP_X1, -1), (PL.GAP_X1, PL.H + 1), (PL.GAP_X0, PL.H + 1)):
        o.Append(MM(OX + x), MM(OY + y))
    board.Add(z)


STACKUP = '''		(stackup
			(layer "F.SilkS" (type "Top Silk Screen"))
			(layer "F.Paste" (type "Top Solder Paste"))
			(layer "F.Mask" (type "Top Solder Mask") (thickness 0.01))
			(layer "F.Cu" (type "copper") (thickness 0.07))
			(layer "dielectric 1" (type "prepreg") (thickness 0.2104) (material "7628") (epsilon_r 4.4) (loss_tangent 0.02))
			(layer "In1.Cu" (type "copper") (thickness 0.035))
			(layer "dielectric 2" (type "core") (thickness 0.935) (material "FR4") (epsilon_r 4.6) (loss_tangent 0.02))
			(layer "In2.Cu" (type "copper") (thickness 0.035))
			(layer "dielectric 3" (type "prepreg") (thickness 0.2104) (material "7628") (epsilon_r 4.4) (loss_tangent 0.02))
			(layer "B.Cu" (type "copper") (thickness 0.07))
			(layer "B.Mask" (type "Bottom Solder Mask") (thickness 0.01))
			(layer "B.Paste" (type "Bottom Solder Paste"))
			(layer "B.SilkS" (type "Bottom Silk Screen"))
			(copper_finish "ENIG")
			(dielectric_constraints no)
		)
'''


def patch_stackup(path):
    s = open(path).read()
    if '(stackup' in s:
        a = s.index('\t\t(stackup'); b = s.index('\n\t\t)\n', a) + 5
        s = s[:a] + s[b:]
    s = s.replace('\t(setup\n', '\t(setup\n' + STACKUP, 1)
    s = s.replace('(thickness 1.6)', '(thickness 1.6008)', 1)
    open(path, 'w').write(s)


def main(src, dst):
    if not os.path.exists(os.path.splitext(dst)[0] + '.kicad_pro'):
        raise SystemExit('copy pcb.kicad_pro / pcb.kicad_dru next to the output first')
    shutil.copy(src, dst)
    board = pcbnew.LoadBoard(dst)
    KEEP.append(board)
    board.SetCopperLayerCount(4)
    place(board)
    outline(board)
    keepout(board)
    hole_keepouts(board)
    copper.add(board, KEEP, V)
    copper.ep_vias(board, KEEP)
    copper.preroutes(board, KEEP, V)
    copper.keepouts(board, KEEP, V)
    copper.fanout_area(board, KEEP, V)
    board.BuildConnectivity()
    filler = pcbnew.ZONE_FILLER(board)
    filler.Fill(board.Zones())
    pcbnew.SaveBoard(dst, board, True)
    patch_stackup(dst)
    print('wrote', dst)


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
