import json, sys, hashlib
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.patches import Polygon, Circle
J, x0, y0, x1, y1, OUT = sys.argv[1], *map(float, sys.argv[2:6]), sys.argv[6]
d = json.load(open(J))
FIX = {'PGND': '#5a8f5a', 'SGND': '#5a8f5a', 'VIN': '#d04040', 'VO1': '#d04040', 'HS1': '#e0a000', 'HS2': '#e09000'}
def col(n):
    if n in FIX: return FIX[n]
    h = int(hashlib.md5(n.encode()).hexdigest()[:6], 16)
    return '#%02x%02x%02x' % (60 + (h >> 16) % 160, 60 + (h >> 8) % 160, 60 + h % 160)
fig, ax = plt.subplots(figsize=(14, 14 * (y1 - y0) / (x1 - x0)))
for n, pts, holes in d['zones']:
    ax.add_patch(Polygon(pts, closed=True, fc=col(n), ec='k', lw=0.3, alpha=0.35))
for n, xs, ys, w in d['tracks']:
    ax.plot(xs, ys, color=col(n), lw=w * 72 / 25.4 * 14 / (x1 - x0) * 25.4 / 1.0 * 0.95, solid_capstyle='round', alpha=0.9)
for n, pts in d['pads']:
    ax.add_patch(Polygon(pts, closed=True, fc=col(n), ec='k', lw=0.5))
    cx = sum(p[0] for p in pts) / len(pts); cy = sum(p[1] for p in pts) / len(pts)
    if x0 <= cx <= x1 and y0 <= cy <= y1: ax.text(cx, cy, n[:8], fontsize=5, ha='center', va='center')
for n, x, y, r in d['vias']:
    ax.add_patch(Circle((x, y), r, fc=col(n), ec='k', lw=0.6))
for r, x, y in d['refs']:
    ax.text(x, y - 0.6, r, fontsize=7, color='blue', ha='center', weight='bold')
ax.set_xlim(x0, x1); ax.set_ylim(y1, y0); ax.set_aspect('equal'); ax.grid(True, lw=0.2)
ax.set_xticks(range(int(x0), int(x1) + 1)); ax.set_yticks(range(int(y0), int(y1) + 1)); ax.tick_params(labelsize=6)
plt.tight_layout(); plt.savefig(OUT, dpi=110)
