"""Tiny SVG helper for the wxmt_v4 plan diagrams (no dependencies).

All diagrams use a white card background so they stay readable in light and dark editor themes.
"""
import html

FONT = "'DejaVu Sans','Segoe UI',Helvetica,Arial,sans-serif"
C = {
    "ink": "#1f2937", "muted": "#4b5563", "faint": "#9ca3af", "grid": "#e5e7eb",
    "pwr": "#c2410c", "pwr_bg": "#fff1e6",
    "ana": "#15803d", "ana_bg": "#e9f7ee",
    "dig": "#1d4ed8", "dig_bg": "#e8efff",
    "ext": "#475569", "ext_bg": "#f1f5f9",
    "hand": "#7c3aed", "hand_bg": "#f3edff",
    "gnd": "#374151", "warn": "#b91c1c",
}
MARKERS = ["ink", "pwr", "ana", "dig", "ext", "gnd", "muted", "warn"]


def esc(s):
    return html.escape(str(s), quote=True)


class Svg:
    def __init__(self, w, h, title=""):
        self.w, self.h, self.title = w, h, title
        self.el = []

    # ---- primitives -------------------------------------------------------
    def raw(self, s):
        self.el.append(s)

    def text(self, x, y, s, size=12, anchor="start", weight="normal", fill=None, italic=False,
             rotate=None, family=None):
        fill = C.get(fill, fill) if fill else C["ink"]
        tr = f' transform="rotate({rotate} {x:.1f} {y:.1f})"' if rotate is not None else ""
        st = ' font-style="italic"' if italic else ""
        fam = family or FONT
        self.el.append(
            f'<text x="{x:.1f}" y="{y:.1f}" font-family="{fam}" font-size="{size}" '
            f'text-anchor="{anchor}" font-weight="{weight}" fill="{fill}"{st}{tr}>{esc(s)}</text>')

    def rect(self, x, y, w, h, stroke="ink", fill="none", sw=1.5, rx=6, dash=None, opacity=None):
        stroke = C.get(stroke, stroke)
        fill = C.get(fill, fill)
        d = f' stroke-dasharray="{dash}"' if dash else ""
        o = f' fill-opacity="{opacity}"' if opacity is not None else ""
        self.el.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{rx}" '
                       f'fill="{fill}"{o} stroke="{stroke}" stroke-width="{sw}"{d}/>')

    def circle(self, x, y, r, stroke="ink", fill="none", sw=1.5, dash=None):
        stroke = C.get(stroke, stroke)
        fill = C.get(fill, fill)
        d = f' stroke-dasharray="{dash}"' if dash else ""
        self.el.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{fill}" stroke="{stroke}" '
                       f'stroke-width="{sw}"{d}/>')

    def line(self, pts, stroke="ink", sw=1.5, dash=None, arrow=False, arrow_start=False, cap="round"):
        col = stroke
        stroke = C.get(stroke, stroke)
        p = " ".join(f"{x:.1f},{y:.1f}" for x, y in pts)
        d = f' stroke-dasharray="{dash}"' if dash else ""
        m = f' marker-end="url(#a-{col})"' if arrow else ""
        ms = f' marker-start="url(#s-{col})"' if arrow_start else ""
        self.el.append(f'<polyline points="{p}" fill="none" stroke="{stroke}" stroke-width="{sw}" '
                       f'stroke-linecap="{cap}" stroke-linejoin="round"{d}{m}{ms}/>')

    def path(self, d, stroke="ink", fill="none", sw=1.5, dash=None):
        stroke = C.get(stroke, stroke)
        fill = C.get(fill, fill)
        ds = f' stroke-dasharray="{dash}"' if dash else ""
        self.el.append(f'<path d="{d}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"{ds} '
                       f'stroke-linejoin="round"/>')

    def dot(self, x, y, r=3.2, col="ink"):
        self.circle(x, y, r, stroke=col, fill=col, sw=0)

    # ---- composites -------------------------------------------------------
    def box(self, x, y, w, h, title, lines=(), kind="dig", hand=False, ts=12.5, ls=11, rx=7):
        stroke = "hand" if hand else kind
        self.rect(x, y, w, h, stroke=stroke, fill=kind + "_bg", sw=1.6, rx=rx, dash="6 3" if hand else None)
        lh = ls * 1.38
        H = ts * 1.25 + len(lines) * lh
        top = y + (h - H) / 2
        self.text(x + w / 2, top + ts, title, ts, "middle", "bold")
        for i, l in enumerate(lines):
            self.text(x + w / 2, top + ts * 1.25 + i * lh + ls * 1.05, l, ls, "middle", fill="muted")

    def legend_item(self, x, y, kind, label):
        """kind: ('line', colour, dash, width) or ('box', fill, stroke, dash)."""
        if kind[0] == "line":
            _, col, dash, w = kind
            self.line([(x, y), (x + 34, y)], col, w, dash=dash)
            self.text(x + 42, y + 4, label, 11.5, fill="muted")
        else:
            _, fill, stroke, dash = kind
            self.rect(x, y - 9, 30, 18, stroke=stroke, fill=fill, sw=1.5, rx=4, dash=dash)
            self.text(x + 38, y + 4, label, 11.5, fill="muted")

    # ---- output -----------------------------------------------------------
    def save(self, path):
        defs = []
        for m in MARKERS:
            col = C[m]
            defs.append(f'<marker id="a-{m}" viewBox="0 0 10 10" refX="9" refY="5" markerUnits="userSpaceOnUse" '
                        f'markerWidth="10" markerHeight="10" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="{col}"/></marker>')
            defs.append(f'<marker id="s-{m}" viewBox="0 0 10 10" refX="1" refY="5" markerUnits="userSpaceOnUse" '
                        f'markerWidth="10" markerHeight="10" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="{col}"/></marker>')
        hatch = ('<pattern id="hatch" width="6" height="6" patternUnits="userSpaceOnUse" '
                 'patternTransform="rotate(45)"><line x1="0" y1="0" x2="0" y2="6" stroke="#7c3aed" '
                 'stroke-width="1.2" stroke-opacity="0.45"/></pattern>')
        head = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.w}" height="{self.h}" '
                f'viewBox="0 0 {self.w} {self.h}">\n<title>{esc(self.title)}</title>\n'
                f'<defs>{"".join(defs)}{hatch}</defs>\n'
                f'<rect x="0" y="0" width="{self.w}" height="{self.h}" rx="10" fill="#ffffff"/>\n')
        with open(path, "w", encoding="utf-8") as f:
            f.write(head + "\n".join(self.el) + "\n</svg>\n")


# ---- schematic symbols (axis-aligned) ---------------------------------------

def res(s, x1, y1, x2, y2, col="ink", L=30, W=11):
    """IEC resistor between two points (horizontal or vertical)."""
    col_ = col
    if x1 == x2:  # vertical
        my = (y1 + y2) / 2
        s.line([(x1, y1), (x1, my - L / 2)], col_)
        s.rect(x1 - W / 2, my - L / 2, W, L, stroke=col_, fill="#ffffff", sw=1.5, rx=1)
        s.line([(x1, my + L / 2), (x1, y2)], col_)
    else:
        mx = (x1 + x2) / 2
        s.line([(x1, y1), (mx - L / 2, y1)], col_)
        s.rect(mx - L / 2, y1 - W / 2, L, W, stroke=col_, fill="#ffffff", sw=1.5, rx=1)
        s.line([(mx + L / 2, y1), (x2, y2)], col_)


def cap(s, x1, y1, x2, y2, col="ink", P=18, G=6):
    if x1 == x2:
        my = (y1 + y2) / 2
        s.line([(x1, y1), (x1, my - G / 2)], col)
        s.line([(x1 - P / 2, my - G / 2), (x1 + P / 2, my - G / 2)], col, 2.2, cap="butt")
        s.line([(x1 - P / 2, my + G / 2), (x1 + P / 2, my + G / 2)], col, 2.2, cap="butt")
        s.line([(x1, my + G / 2), (x1, y2)], col)
    else:
        mx = (x1 + x2) / 2
        s.line([(x1, y1), (mx - G / 2, y1)], col)
        s.line([(mx - G / 2, y1 - P / 2), (mx - G / 2, y1 + P / 2)], col, 2.2, cap="butt")
        s.line([(mx + G / 2, y1 - P / 2), (mx + G / 2, y1 + P / 2)], col, 2.2, cap="butt")
        s.line([(mx + G / 2, y1), (x2, y2)], col)


def ind(s, x1, y, x2, col="ink", n=4):
    """Horizontal inductor (humps)."""
    w = (x2 - x1) / (n + 1)
    st = x1 + w / 2
    s.line([(x1, y), (st, y)], col)
    r = (x2 - x1 - w) / n / 2
    d = f"M{st:.1f},{y:.1f} " + " ".join(f"a{r:.1f},{r:.1f} 0 0 1 {2*r:.1f},0" for _ in range(n))
    s.path(d, stroke=col, sw=1.6)
    s.line([(x2 - w / 2, y), (x2, y)], col)


def gnd(s, x, y, col="gnd"):
    s.line([(x, y), (x, y + 8)], col)
    s.line([(x - 9, y + 8), (x + 9, y + 8)], col, 1.8, cap="butt")
    s.line([(x - 5.5, y + 12), (x + 5.5, y + 12)], col, 1.8, cap="butt")
    s.line([(x - 2, y + 16), (x + 2, y + 16)], col, 1.8, cap="butt")


def zener_v(s, x, y1, y2, col="ink"):
    """Vertical zener, cathode at y1 (top), anode at y2."""
    my = (y1 + y2) / 2
    s.line([(x, y1), (x, my - 7)], col)
    s.path(f"M{x-8:.1f},{my+7:.1f} L{x+8:.1f},{my+7:.1f} L{x:.1f},{my-7:.1f} Z", stroke=col, fill="#ffffff")
    s.line([(x - 8, my - 10), (x - 8, my - 7), (x + 8, my - 7), (x + 8, my - 4)], col, 1.8)
    s.line([(x, my + 7), (x, y2)], col)


def mosfet(s, cx, cy, kind="N", rot=0, col="ink"):
    """Enhancement MOSFET. Local pins: top (10,-30), bottom (10,30), gate (-30,0).
    N: source = bottom. P: source = top. rot in degrees (SVG rotate)."""
    c = C.get(col, col)
    parts = [
        "M-30,0 L-14,0", "M-14,-14 L-14,14",
        "M-8,-16 L-8,-7", "M-8,-4 L-8,4", "M-8,7 L-8,16",
        "M-8,-12 L10,-12 L10,-30", "M-8,12 L10,12 L10,30", "M-8,0 L10,0",
        "M10,0 L10,12" if kind == "N" else "M10,0 L10,-12",
    ]
    arrow = "M-8,0 L-1,-3.5 L-1,3.5 Z" if kind == "N" else "M3,0 L-4,-3.5 L-4,3.5 Z"
    g = [f'<g transform="translate({cx} {cy}) rotate({rot})">']
    for p in parts:
        g.append(f'<path d="{p}" fill="none" stroke="{c}" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/>')
    g.append(f'<path d="{arrow}" fill="{c}" stroke="none"/>')
    g.append(f'<circle cx="1" cy="0" r="21" fill="none" stroke="{c}" stroke-width="1" stroke-opacity="0.35"/>')
    g.append("</g>")
    s.raw("".join(g))


# ---- helpers added for reuse across projects ---------------------------------

def text_w(s, size):
    """Rough width of a DejaVu Sans string in px (about 0.6 x font size per char). Use it to avoid collisions."""
    return len(str(s)) * size * 0.6


def tag(s, x, y, text, col="ink", anchor="middle", fs=10.5):
    """Bold label on a white rounded background (readable on top of lines, zones or copper)."""
    w = text_w(text, fs) + 8
    x0 = x - w / 2 if anchor == "middle" else (x - w if anchor == "end" else x)
    s.rect(x0, y - fs - 1, w, fs + 6, stroke=col, fill="#ffffff", sw=1, rx=3)
    s.text(x0 + w / 2, y + 1, text, fs, "middle", "bold", fill=col)


def dim(s, x1, y1, x2, y2, label, col="muted", fs=11, offset=14):
    """Dimension line with arrows at both ends and a centred label (horizontal or vertical)."""
    s.line([(x1, y1), (x2, y2)], col, 1.1, arrow=True, arrow_start=True)
    if y1 == y2:
        s.text((x1 + x2) / 2, y1 + offset, label, fs, "middle", "bold", fill=col)
    else:
        s.text(x1 - offset + 4, (y1 + y2) / 2, label, fs, "middle", "bold", fill=col, rotate=-90)


def connector_face(s, cx, cy, layout, male, title="", sub="", labels=None, colors=None,
                   r_body=56, r_pins=28, notch_deg=180, notch=True):
    """Circular connector view (Binder / M8 / M12 / DIN style).

    layout: {pin_number: angle_deg clockwise from 12 o'clock} for THIS view.
    male: True draws filled pins, False draws rings (socket contacts).
    labels/colors: {pin_number: text / colour}. notch_deg: notch position, clockwise from 12 o'clock.
    Mirror a layout for the other side with mirror_layout(); see references/datasheets_and_pinouts.md.
    """
    import math
    labels = labels or {}
    colors = colors or {}
    if title:
        s.text(cx, cy - r_body - 36, title, 11.5, "middle", "bold")
    if sub:
        s.text(cx, cy - r_body - 22, sub, 10, "middle", fill="muted")
    s.circle(cx, cy, r_body, stroke="ink", fill="#f3f4f6", sw=2)
    s.circle(cx, cy, r_body - 10, stroke="faint", fill="#ffffff", sw=1)
    if notch:
        a = math.radians(notch_deg)
        nx, ny = cx + (r_body - 8) * math.sin(a), cy - (r_body - 8) * math.cos(a)
        s.raw(f'<rect x="{-9}" y="{-6.5}" width="18" height="13" rx="2" fill="#fee2e2" stroke="{C["warn"]}" '
              f'stroke-width="1.6" transform="translate({nx:.1f} {ny:.1f}) rotate({notch_deg})"/>')
    for n, ang in layout.items():
        a = math.radians(ang)
        ca, sa = math.sin(a), -math.cos(a)
        px, py = cx + r_pins * ca, cy + r_pins * sa
        col = colors.get(n, C["ink"])
        if male:
            s.circle(px, py, 10, stroke="#111827", fill=col, sw=1)
            s.text(px, py + 4.5, str(n), 12, "middle", "bold", fill="#ffffff")
        else:
            s.circle(px, py, 10, stroke=col, fill="#ffffff", sw=2.4)
            s.text(px, py + 4.5, str(n), 12, "middle", "bold", fill=col)
        if n in labels:
            lx, ly = cx + (r_body + 14) * ca, cy + (r_body + 8) * sa + 4
            anc = "middle" if abs(ca) < 0.2 else ("start" if ca > 0 else "end")
            s.text(lx, ly, labels[n], 10.5, anc, "bold", fill=col)


def mirror_layout(layout):
    """Mirror a face layout left-right (face view <-> solder-side view; male face <-> female face)."""
    return {n: (360 - a) % 360 for n, a in layout.items()}


def pin_row(s, cx, cy, pins, pitch=30, title="", sub=""):
    """Straight pin-row connector (terminal block, header). pins: list of (number, label, colour[, sublabel])."""
    n = len(pins)
    x0 = cx - n * pitch / 2
    if title:
        s.text(cx, cy - 50, title, 11.5, "middle", "bold")
    if sub:
        s.text(cx, cy - 36, sub, 10, "middle", fill="muted")
    s.rect(x0 - 8, cy - 30, n * pitch + 16, 52, stroke="ink", fill="#d1fae5", sw=1.6, rx=4)
    for i, p in enumerate(pins):
        num, lab, col = p[0], p[1], C.get(p[2], p[2])
        xx = x0 + i * pitch + pitch / 2
        s.rect(xx - 11, cy - 22, 22, 26, stroke="#111827", fill="#ffffff", sw=1, rx=2)
        s.circle(xx, cy - 9, 7, stroke="#111827", fill=col, sw=1)
        s.text(xx, cy - 5, str(num), 10, "middle", "bold", fill="#ffffff")
        s.text(xx, cy + 38, lab, 10, "middle", "bold", fill=col)
        if len(p) > 3:
            s.text(xx, cy + 52, p[3], 9.5, "middle", fill="muted")
