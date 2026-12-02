import json, sys, urllib.request, urllib.parse
for q in sys.argv[1:]:
    url = 'https://jlcsearch.tscircuit.com/api/search?' + urllib.parse.urlencode({'q': q, 'limit': 8})
    try:
        d = json.load(urllib.request.urlopen(url, timeout=30))
    except Exception as e:
        print('==', q, 'ERR', e); continue
    print('==', q)
    for c in d.get('components', []):
        cls = 'B' if c.get('is_basic') else ('P' if c.get('is_preferred') else 'E')
        print(f"  C{c.get('lcsc')} {cls} {c.get('mfr')} | {c.get('package')} | st {c.get('stock')} | ${c.get('price')} | {(c.get('description') or '')[:80]}")
