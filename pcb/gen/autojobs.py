"""autojobs.py drc.json frags.txt out.json pass : miniroute2 jobs from the DRC unconnected list.
pass 0: F/B, window +6 mm; pass 1: F/In2/B, window +12 mm."""
import json, re, sys
d = json.load(open(sys.argv[1])); P = int(sys.argv[4])
PLANE = ('PGND', 'SGND', 'VIN', 'VO1')
def base(n): return n.rsplit('/', 1)[-1]
jobs = []; seen = set()
def ep(it):
    s = it['description']; x, y = it['pos']['x'], it['pos']['y']
    m = re.match(r'Pad (\S+) \[(.*)\] of (\S+) on (\S+)', s)
    if m: return dict(kind='pad', net=m.group(2), spec=[m.group(3), m.group(1)], x=x, y=y)
    m = re.match(r'(Track|Via|Buried via) \[(.*)\] on (\S+)', s)
    if m:
        lay = 'F' if m.group(3).startswith('F') or m.group(1) != 'Track' else ('B' if m.group(3).startswith('B') else 'In2')
        return dict(kind='pt', net=m.group(2), spec=[round(x, 3), round(y, 3), lay], x=x, y=y)
    m = re.match(r"Zone .*\[(.*)\] on", s)
    if m: return dict(kind='zone', net=m.group(1), x=x, y=y)
    return None
M = 9 if P == 0 else 14
L = ['F', 'B'] if P == 0 else ['F', 'In2', 'B']
for u in d['unconnected_items']:
    a, b = [ep(i) for i in u['items']]
    if a is None or b is None: continue
    if a['kind'] == 'zone' and b['kind'] == 'zone': continue          # fragments: handled from frags.txt
    if a['kind'] == 'zone': a, b = b, a
    net = a['net']; key = (net, tuple(a['spec']))
    if key in seen: continue
    seen.add(key)
    if b['kind'] == 'zone' and base(net) in PLANE:
        jobs.append(dict(net=net, a=a['spec'], b='via', w=0.3, win=[a['x'] - M, a['y'] - M, a['x'] + M, a['y'] + M], layers=['F']))
        continue
    xs = [a['x']] + ([b['x']] if b['kind'] != 'zone' else []); ys = [a['y']] + ([b['y']] if b['kind'] != 'zone' else [])
    m2 = M + (8 if b['kind'] == 'zone' else 0)
    w = 0.3 if base(net) in PLANE or base(net) in ('SEC_A', 'SEC_B', 'HS1', 'HS2', 'VIN_F', 'VRECT', 'VOUT') else 0.2
    if a['kind'] == 'pad' and a['spec'][0] == 'U1': w = 0.15
    jobs.append(dict(net=net, a=a['spec'], b='net', w=w, win=[min(xs) - m2, min(ys) - m2, max(xs) + m2, max(ys) + m2], layers=L))
for line in open(sys.argv[2]):
    m = re.match(r"(\S+) (\S+) (\S+) .*\[(.*)\]", line.strip())
    if not m: continue
    for pr in [p.strip(" '") for p in m.group(4).split(',') if p.strip(" '")]:
        ref, num = pr.split('.')
        jobs.append(dict(net=m.group(2), a=[ref, num], b='via', w=0.3, win=None, layers=['F'])); break
json.dump(jobs, open(sys.argv[3], 'w'), indent=0)
print(len(jobs), 'jobs')
