"""check_netlist.py OUTDIR [intent.json]: export KiCad's netlist of OUTDIR/pcb.kicad_sch and compare it with OUTDIR/intent.json.
Every intended net must be exactly one KiCad net (same ref.pin set); every KiCad net with 2+ pins must be intended.
Also prints the ERC summary (errors and warnings by type)."""
import sys, os, json, subprocess, collections
import xml.etree.ElementTree as ET

KCLI = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'kcli')
out = sys.argv[1]
net_xml = os.path.join(out, 'netlist.xml')
subprocess.run([KCLI, 'sch', 'export', 'netlist', '--format', 'kicadxml', '-o', net_xml,
                os.path.join(out, 'pcb.kicad_sch')], check=True, capture_output=True)
root = ET.parse(net_xml).getroot()
knets = {}
for n in root.iter('net'):
    pins = frozenset(f"{nd.get('ref')}.{nd.get('pin')}" for nd in n.iter('node'))
    knets[n.get('name')] = pins
pin2net = {p: name for name, pins in knets.items() for p in pins}
intent = json.load(open(sys.argv[2] if len(sys.argv) > 2 else os.path.join(out, 'intent.json')))
bad = 0
seen = set()
for net, pins in sorted(intent.items()):
    if net == 'NC':
        for p in pins:
            kn = pin2net.get(p)
            if kn and len(knets[kn]) > 1:
                print(f'NC pin {p} is on {kn} with {sorted(knets[kn])}'); bad += 1
        continue
    pins = set(pins)
    names = {pin2net.get(p) for p in pins}
    if None in names:
        print(f'{net}: pins missing from KiCad netlist: {sorted(p for p in pins if p not in pin2net)}'); bad += 1
        names.discard(None)
    if len(names) > 1:
        print(f'{net}: split over KiCad nets {sorted(names)}'); bad += 1
    for kn in names:
        seen.add(kn)
        extra = knets[kn] - pins
        if extra:
            print(f'{net} (KiCad {kn}): extra pins {sorted(extra)}'); bad += 1
for kn, pins in knets.items():
    if kn not in seen and len(pins) > 1:
        print(f'KiCad net {kn} not intended: {sorted(pins)}'); bad += 1
print(f'netlist: {len(intent)} intended nets, {len(knets)} KiCad nets, {bad} differences')

erc = os.path.join(out, 'erc.json')
subprocess.run([KCLI, 'sch', 'erc', '--severity-all', '--format', 'json', '-o', erc,
                os.path.join(out, 'pcb.kicad_sch')], capture_output=True)
d = json.load(open(erc))
cnt = collections.Counter()
detail = collections.defaultdict(list)
for sh in d.get('sheets', []):
    for v in sh.get('violations', []):
        k = (v['severity'], v['type'])
        cnt[k] += 1
        items = '; '.join(i.get('description', '') for i in v.get('items', []))
        detail[k].append(f"{sh.get('path')}: {v['description']} | {items}")
for k, c in sorted(cnt.items()):
    print(f'ERC {k[0]:8} {k[1]:32} {c}')
    if len(sys.argv) > 2:
        for x in detail[k][:int(sys.argv[2])]:
            print('     ', x)
sys.exit(1 if bad else 0)
