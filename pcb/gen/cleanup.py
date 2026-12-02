"""cleanup.py board : final tidy-up of the routed board (in place).
- same-net vias closer than 0.45 mm: the second one is merged when their drills overlap (< 0.45 mm; track ends moved), zero-length tracks dropped;
- B.Cu pour copies (PWRB_*) whose fill touches no via of their net are removed (isolated copper);
- refill."""
import sys, math
import pcbnew
b = pcbnew.LoadBoard(sys.argv[1]); T = pcbnew.ToMM; KEEP = []
vias = [t for t in b.GetTracks() if t.GetClass() == 'PCB_VIA']
gone = set(); merged = 0
for i, a in enumerate(vias):
    if id(a) in gone: continue
    for c in vias[i + 1:]:
        if id(c) in gone or c.GetNetCode() != a.GetNetCode(): continue
        pa, pc = a.GetPosition(), c.GetPosition()
        if math.hypot(T(pa.x - pc.x), T(pa.y - pc.y)) >= 0.45: continue       # overlapping drills only
        keep, drop = (c, a) if a.IsLocked() is False and c.IsLocked() else (a, c)
        pk, pd = keep.GetPosition(), drop.GetPosition()
        for t in b.GetTracks():
            if t.GetClass() != 'PCB_TRACK' or t.GetNetCode() != a.GetNetCode(): continue
            if t.GetStart() == pd: t.SetStart(pk)
            if t.GetEnd() == pd: t.SetEnd(pk)
        KEEP.append(drop); b.Remove(drop); gone.add(id(drop)); merged += 1
        if drop is a: break
for t in list(b.GetTracks()):
    if t.GetClass() == 'PCB_TRACK' and t.GetStart() == t.GetEnd():
        KEEP.append(t); b.Remove(t)
f = pcbnew.ZONE_FILLER(b); f.Fill(b.Zones())
# dangling track stubs (rip-up leftovers): repeat until none
ndang = 0
for _ in range(10):
    b.BuildConnectivity(); conn = b.GetConnectivity(); gone_t = []
    for t in b.GetTracks():
        if t.GetClass() == 'PCB_TRACK' and not t.IsLocked() and conn.TestTrackEndpointDangling(t, False):
            gone_t.append(t)
    if not gone_t:
        break
    for t in gone_t:
        KEEP.append(t); b.Remove(t); ndang += 1
f.Fill(b.Zones())
vpos = [(t.GetNetCode(), t.GetPosition()) for t in b.GetTracks() if t.GetClass() == 'PCB_VIA']
dropped = []
for z in list(b.Zones()):
    if not z.GetZoneName().startswith('PWRB_'): continue
    if not any(n == z.GetNetCode() and z.HitTestFilledArea(pcbnew.B_Cu, p, 0) for n, p in vpos):
        dropped.append(z.GetZoneName()); KEEP.append(z); b.Remove(z)
f.Fill(b.Zones())
pcbnew.SaveBoard(sys.argv[1], b)
print('vias merged', merged, '| dangling tracks removed', ndang, '| isolated B copies removed', dropped)
