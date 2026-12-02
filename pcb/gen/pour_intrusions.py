import pcbnew, sys, collections
b = pcbnew.LoadBoard(sys.argv[1]); T = pcbnew.ToMM
res = collections.defaultdict(list)
zs = [z for z in b.Zones() if z.GetZoneName().startswith('PWR')]
for t in b.GetTracks():
    for z in zs:
        if t.GetNetCode() == z.GetNetCode(): continue
        o = z.Outline()
        if t.GetClass() == 'PCB_VIA':
            if o.Contains(t.GetPosition()): res[z.GetZoneName()].append(('via', t.GetNetname()[-12:], round(T(t.GetPosition().x) - 100, 1), round(T(t.GetPosition().y) - 100, 1)))
        elif z.IsOnLayer(t.GetLayer()):
            sh = t.GetEffectiveShape()
            if o.Collide(sh) if hasattr(o, 'Collide') else False:
                res[z.GetZoneName()].append(('trk', t.GetNetname()[-12:], round(T(t.GetStart().x) - 100, 1), round(T(t.GetStart().y) - 100, 1)))
for k, v in res.items(): print(k, len(v), v[:8])
