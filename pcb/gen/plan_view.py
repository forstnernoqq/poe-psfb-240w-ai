"""plan_view.py: quick host-side view + courtyard overlap check of gen/placement.py (no KiCad needed).
Needs scratch/l1/geom.json (footprint courtyard bbox + pads at rot 0, written by gen/geom_dump.py).
Run: python3 gen/plan_view.py out.png
"""
import sys, os, json, importlib
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, FancyBboxPatch

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import placement as PL
importlib.reload(PL)
G = json.load(open(os.path.join(HERE, '..', 'scratch', 'l1', 'geom.json')))

PRI = ('VIN', 'PGND', 'VCC') ; SEC_ = ('SGND', 'VOUT', 'RAIL12')


import netclasses
_T, _E = netclasses.classify(os.path.join(HERE, '..', 'scratch', 'l1', 'pcb.xml'))


def side(net):
    if not net:
        return 'n'
    return 's' if _T.get(net, 'P')[0] == 'S' else 'p'


def rect(ref):
    x, y, r = PL.P[ref]
    x0, y0, x1, y1 = G[ref]['cy']
    pts = [PL.rot_pt(a, b, r) for a, b in ((x0, y0), (x1, y1), (x0, y1), (x1, y0))]
    xs = [p[0] + x for p in pts]; ys = [p[1] + y for p in pts]
    return min(xs), min(ys), max(xs), max(ys)


def pads(ref):
    x, y, r = PL.P[ref]
    out = []
    for num, px, py, w, h, net in G[ref]['pads']:
        if num == '' and 'Mounting' not in G[ref]['fp']:
            continue
        qx, qy = PL.rot_pt(px, py, r)
        if r % 180 == 90:
            w, h = h, w
        out.append((num, x + qx, y + qy, w, h, net))
    return out


def check():
    errs = []
    refs = list(PL.P)
    R = {r: rect(r) for r in refs}
    for i, a in enumerate(refs):
        ax0, ay0, ax1, ay1 = R[a]
        if ax0 < -0.4 or ay0 < -0.4 or ax1 > PL.W + 0.4 or ay1 > PL.H + 0.4:
            errs.append(f'{a} courtyard outside board {R[a]}')
        for b in refs[i + 1:]:
            bx0, by0, bx1, by1 = R[b]
            ox = min(ax1, bx1) - max(ax0, bx0); oy = min(ay1, by1) - max(ay0, by0)
            if ox > 0.001 and oy > 0.001:
                errs.append(f'overlap {a}-{b} {ox:.2f} x {oy:.2f}')
    for r in refs:
        for num, x, y, w, h, net in pads(r):
            if x + w / 2 > PL.GAP_X0 + 1e-6 and x - w / 2 < PL.GAP_X1 - 1e-6:
                errs.append(f'pad in gap {r}.{num}')
            sd = side(net)
            if sd == "s" and x - w / 2 < PL.GAP_X1 - 1e-6:
                errs.append(f'secondary pad left of gap {r}.{num} {net}')
            if sd == "p" and x + w / 2 > PL.GAP_X0 + 1e-6:
                errs.append(f'primary pad right of gap {r}.{num} {net}')
    return errs


def draw(out):
    fig, ax = plt.subplots(figsize=(16, 16 * (PL.H + 4) / (PL.W + 60)))
    ax.add_patch(FancyBboxPatch((0, 0), PL.W, PL.H, boxstyle=f'round,pad=0,rounding_size={PL.CORNER_R}',
                                fill=False, lw=1.5, ec='k'))
    ax.add_patch(Rectangle((PL.GAP_X0, 0), PL.GAP_X1 - PL.GAP_X0, PL.H, color='#ff6060', alpha=.35, zorder=5))
    for r in PL.P:
        x0, y0, x1, y1 = rect(r)
        sides = {side(p[5]) for p in pads(r)} - {'n'}
        col = '#ffe0c0' if sides == {'p'} else '#d0f0d0' if sides == {'s'} else '#e0e0ff'
        ax.add_patch(Rectangle((x0, y0), x1 - x0, y1 - y0, fc=col, ec='#666', lw=.6))
        for num, x, y, w, h, net in pads(r):
            sd = side(net)
            pc = {'p': '#d04000', 's': '#008000', 'n': '#888'}[sd]
            if net in ('VIN',): pc = '#ff0000'
            if net in ('PGND', 'SGND'): pc = '#202080'
            if net and net.split('/')[-1] in ('HS1', 'HS2', 'SEC_A', 'SEC_B', 'VRECT', 'T1P_B'): pc = '#ff00ff'
            ax.add_patch(Rectangle((x - w / 2, y - h / 2), w, h, fc=pc, ec='none', alpha=.8))
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        ax.text(cx, cy, r, ha='center', va='center', fontsize=6 if r != 'T1' else 12)
    # unplaced
    un = [r for r in G if r not in PL.P]
    ax.text(PL.W + 2, 2, 'unplaced:\n' + '\n'.join(' '.join(un[i:i + 8]) for i in range(0, len(un), 8)),
            va='top', fontsize=7, family='monospace')
    ax.set_xlim(-2, PL.W + 60); ax.set_ylim(PL.H + 2, -2); ax.set_aspect('equal')
    ax.set_xticks(range(0, int(PL.W) + 1, 5)); ax.set_yticks(range(0, int(PL.H) + 1, 5)); ax.grid(lw=.3)
    fig.savefig(out, dpi=110, bbox_inches='tight')


if __name__ == '__main__':
    e = check()
    print('\n'.join(e) if e else 'no overlaps')
    draw(sys.argv[1] if len(sys.argv) > 1 else '/tmp/plan.png')
