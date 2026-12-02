#!/usr/bin/python3
"""pick.py: choose JLC/LCSC passives from the jlcsearch mirror (curl, because urllib gets 403).
Usage: pick.py R 2700 0603 [tol]      pick.py C 1e-6 0603 minV [dielectric]
Prints: best candidates (basic > preferred > extended, then stock)."""
import json, subprocess, sys


def get(url):
    out = subprocess.run(['curl', '-s', url], capture_output=True, text=True).stdout
    return json.loads(out)


def pick(kind, val, pkg, extra=None, diel=None, n=3):
    return _pick(kind, val, pkg, extra, diel, n, True) or _pick(kind, val, pkg, extra, diel, n, False)


def _pick(kind, val, pkg, extra, diel, n, basic):
    q = '&is_basic=true' if basic else ''
    if kind == 'R':
        d = get(f'https://jlcsearch.tscircuit.com/resistors/list.json?resistance={val}&package={pkg}{q}')['resistors']
        tol = float(extra or 0.01)
        d = [c for c in d if c.get('tolerance_fraction') is not None and c['tolerance_fraction'] <= tol + 1e-9]
    else:
        d = get(f'https://jlcsearch.tscircuit.com/capacitors/list.json?capacitance={val}&package={pkg}{q}')['capacitors']
        vmin = float(extra or 0)
        d = [c for c in d if (c.get('voltage_rating') or 0) >= vmin]
        if diel:
            d = [c for c in d if (c.get('temperature_coefficient') or '').upper() in diel.upper().split('|')]
    if not basic:
        d = [c for c in d if (c.get('stock') or 0) > 200]
    d.sort(key=lambda c: (not c.get('is_basic'), not c.get('is_preferred'), -(c.get('stock') or 0)))
    return d[:n]


if __name__ == '__main__':
    a = sys.argv[1:]
    res = pick(a[0], a[1], a[2], a[3] if len(a) > 3 else None, a[4] if len(a) > 4 else None)
    for c in res:
        cls = 'B' if c.get('is_basic') else ('P' if c.get('is_preferred') else 'E')
        print(f"C{c['lcsc']} {cls} {c['mfr']} st={c['stock']} ${c.get('price1')} | {c['description'][:70]}")
