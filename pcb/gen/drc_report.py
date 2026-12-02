"""drc_report.py drc.json : short DRC summary (counts, unconnected items, errors, parity), board mm coordinates.
Exit code 0 only when there are no errors and no unconnected items."""
import json, collections, sys
d = json.load(open(sys.argv[1]))
c = collections.Counter((v['severity'], v['type']) for v in d['violations'])
print(dict(c))
print('unconnected', len(d['unconnected_items']), 'parity', len(d.get('schematic_parity', [])))
pos = lambda i: (round(i['pos']['x'] - 100, 2), round(i['pos']['y'] - 100, 2))
for v in d['unconnected_items']:
    print(' U', [(i['description'][:60],) + pos(i) for i in v['items']])
err = [v for v in d['violations'] if v['severity'] == 'error']
for v in err:
    print(' E', v['type'], v['description'][:80], [(i['description'][:55],) + pos(i) for i in v['items']])
for v in d.get('schematic_parity', [])[:10]:
    print(' P', v['description'][:100], [i['description'][:50] for i in v['items']])
sys.exit(0 if not err and not d['unconnected_items'] else 1)
