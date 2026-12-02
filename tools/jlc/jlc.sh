#!/bin/sh
# usage: jlc.sh "query" ...   -> top results from the JLC parts mirror (class B/P/E, stock, price)
for q in "$@"; do
  echo "== $q"
  curl -s "https://jlcsearch.tscircuit.com/api/search?q=$(printf %s "$q" | sed 's/ /%20/g;s/µ/u/g')&limit=8" | /usr/bin/python3 -c "
import json,sys
try: d=json.load(sys.stdin)
except Exception as e: print('  ERR',e); sys.exit()
for c in d.get('components',[]):
    cls='B' if c.get('is_basic') else ('P' if c.get('is_preferred') else 'E')
    print(f\"  C{c.get('lcsc')} {cls} {c.get('mfr')} | {c.get('package')} | st {c.get('stock')} | \${c.get('price')} | {(c.get('description') or '')[:70]}\")
"
done
