"""fixclear.py board drc.json : narrow tracks that miss the clearance by < 0.03 mm (Freerouting rounding)."""
import pcbnew, json, sys, re
b = pcbnew.LoadBoard(sys.argv[1]); d = json.load(open(sys.argv[2])); T = pcbnew.ToMM; MM = pcbnew.FromMM
n = 0
for v in d['violations']:
    if v['type'] != 'clearance': continue
    m = re.search(r'clearance ([\d,\.]+) mm; actual ([\d,\.]+) mm', v['description'])
    if not m: continue
    need, act = float(m.group(1).replace(',', '.')), float(m.group(2).replace(',', '.'))
    if need - act > 0.03: continue
    for it in v['items']:
        if not it['description'].startswith('Track'): continue
        x, y = it['pos']['x'], it['pos']['y']
        for t in b.GetTracks():
            if t.GetClass() != 'PCB_TRACK': continue
            s = t.GetStart()
            if abs(T(s.x) - x) < 0.005 and abs(T(s.y) - y) < 0.005 or abs(T(t.GetEnd().x) - x) < 0.005 and abs(T(t.GetEnd().y) - y) < 0.005:
                w = T(t.GetWidth()); nw = max(0.15, w - 2 * (need - act) - 0.01)
                if nw < w: t.SetWidth(MM(nw)); n += 1
pcbnew.SaveBoard(sys.argv[1], b); print('narrowed', n)
