"""netclasses.py (48V_Supply2): write pcb.kicad_pro (design rules + net classes) from the schematic netlist. Re-runnable.

Usage (host python3, from pcb/):  python3 gen/netclasses.py scratch/l1/pcb.xml
Classification:
  * side of every pin: by the symbol's sheet (power/ctrl = primary, sec/fb = secondary), with the barrier parts
    split per pin (T1 7-12, U4/U5 1-2, C18/C19 2 = secondary);
  * a net whose pins are on both sides is an ERROR (isolation broken in the schematic);
  * power class by PLAN net name (P_PWR / S_PWR lists), everything else = P_SIG / S_SIG by side.
Patterns are the exact net names (as KiCad names them on the board); every net must land in a class, otherwise
the script prints ERROR and exits 1. Prints the net -> class table.
"""
import json, os, sys
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
PCB = os.path.dirname(HERE)
PRO = os.path.join(PCB, 'pcb.kicad_pro')

P_PWR = {'VIN_RAW', 'VIN_F', 'VIN', 'HS1', 'HS2', 'T1P_B'}
S_PWR = {'SEC_A', 'SEC_B', 'VRECT', 'VO1', 'VOUT', 'CLMP', 'CLMP_M1', 'CLMP_M2', 'CLMP_M3', 'SNB_A', 'SNB_B'}
P_GND = {'PGND'}
S_GND = {'SGND'}
SEC_SHEETS = {'secondary.kicad_sch', 'feedback.kicad_sch'}
PRI_SHEETS = {'input.kicad_sch', 'bridge.kicad_sch'}
# barrier parts: pins on the secondary side
SPLIT = {'T1': {'2', '3', '4', '5'}, 'U5': {'9', '10', '11', '12', '13', '14', '15', '16'},
         'U6': {'9', '10', '11', '12', '13', '14', '15', '16'}, 'U8': {'1', '2'}, 'U9': {'1', '2'},
         'C63': {'2'}, 'C64': {'2'}}
# primary-side parts drawn on a secondary sheet (UCC21222 input RC + VCCI decoupling)
PRI_REFS = {'R26', 'R27', 'R30', 'R31', 'C32', 'C33', 'C36', 'C37'}

CLASSES = {  # name: (track, clearance, via_dia, via_drill, colour)
    'Default': (0.15, 0.2, 0.45, 0.2, 'rgba(0, 0, 0, 0.000)'),     # only no-net items (T1 clamp tabs, holes)
    'P_PWR': (1.0, 0.2, 0.6, 0.3, 'rgba(208, 64, 0, 0.700)'),
    'P_SIG': (0.2, 0.2, 0.45, 0.2, 'rgba(240, 160, 80, 0.700)'),
    'S_PWR': (1.0, 0.2, 0.6, 0.3, 'rgba(0, 128, 0, 0.700)'),
    'S_SIG': (0.2, 0.2, 0.45, 0.2, 'rgba(100, 190, 100, 0.700)'),
    'P_GND': (1.0, 0.2, 0.6, 0.3, 'rgba(120, 60, 0, 0.700)'),
    'S_GND': (1.0, 0.2, 0.6, 0.3, 'rgba(0, 90, 60, 0.700)'),
}


def base(name):
    return name.rsplit('/', 1)[-1]


def classify(xml_path):
    root = ET.parse(xml_path).getroot()
    sheet = {}
    for c in root.find('components'):
        props = {p.get('name'): p.get('value') for p in c.findall('property')}
        sheet[c.get('ref')] = props.get('Sheetfile', '')
    table, errors = {}, []
    for n in root.find('nets'):
        name = n.get('name')
        sides = set()
        for node in n.findall('node'):
            ref, pin = node.get('ref'), node.get('pin')
            if ref in PRI_REFS:
                sides.add('P')
            elif ref in SPLIT:
                sides.add('S' if pin in SPLIT[ref] else 'P')
            elif sheet.get(ref) in SEC_SHEETS:
                sides.add('S')
            elif sheet.get(ref) in PRI_SHEETS:
                sides.add('P')
            else:
                errors.append(f'{name}: pin {ref}.{pin} on unknown sheet {sheet.get(ref)}')
        if len(sides) != 1:
            errors.append(f'{name}: pins on sides {sides} -> isolation error / unclassified')
            continue
        side = sides.pop()
        b = base(name)
        if b in P_GND:
            cls = 'P_GND'
        elif b in S_GND:
            cls = 'S_GND'
        elif b in P_PWR:
            cls = 'P_PWR'
        elif b in S_PWR:
            cls = 'S_PWR'
        else:
            cls = side + '_SIG'
        if (b in P_PWR | P_GND and side != 'P') or (b in S_PWR | S_GND and side != 'S'):
            errors.append(f'{name}: power-name side mismatch ({side})')
        table[name] = cls
    return table, errors


def write_pro(table):
    tmpl = os.path.join(HERE, 'kicad_pro_template.json')
    d = json.load(open(PRO if os.path.getsize(PRO) > 200 else tmpl))
    ds = d['board']['design_settings']
    ds['rules'].update({
        'min_clearance': 0.15, 'min_connection': 0.0, 'min_copper_edge_clearance': 0.3,
        'min_hole_clearance': 0.2, 'min_hole_to_hole': 0.25, 'min_through_hole_diameter': 0.2,
        'min_track_width': 0.15, 'min_via_annular_width': 0.125, 'min_via_diameter': 0.45,
        'min_silk_clearance': 0.15, 'min_text_height': 1.0, 'min_text_thickness': 0.15,
        'solder_mask_to_copper_clearance': 0.0, 'min_microvia_diameter': 0.2, 'min_microvia_drill': 0.1,
    })
    ds['track_widths'] = [0.0, 0.2, 0.3, 0.5, 1.0, 1.5, 2.0, 3.0]
    ds['via_dimensions'] = [{'diameter': 0.0, 'drill': 0.0}, {'diameter': 0.45, 'drill': 0.2},
                            {'diameter': 0.6, 'drill': 0.3}]
    dfl = ds['defaults']
    dfl.update({'silk_text_size_h': 1.0, 'silk_text_size_v': 1.0, 'silk_text_thickness': 0.15,
                'silk_line_width': 0.15})
    cls_list = []
    for name, (tw, cl, vd, vdr, col) in CLASSES.items():
        cls_list.append({
            'bus_width': 12, 'clearance': cl, 'diff_pair_gap': 0.25, 'diff_pair_via_gap': 0.25,
            'diff_pair_width': 0.2, 'line_style': 0, 'microvia_diameter': 0.3, 'microvia_drill': 0.1,
            'name': name, 'pcb_color': col, 'priority': 2147483647 if name == 'Default' else len(cls_list),
            'schematic_color': 'rgba(0, 0, 0, 0.000)', 'track_width': tw, 'tuning_profile': '',
            'via_diameter': vd, 'via_drill': vdr, 'wire_width': 6})
    ns = d['net_settings']
    ns['classes'] = cls_list
    ns['netclass_assignments'] = {}
    # KiCad's netlist escapes '/' in auto net names (pin names like OVP/OTP) as {slash}
    ns['netclass_patterns'] = [{'netclass': c, 'pattern': (n.replace('/', '{slash}') if n.startswith('Net-(') else n)}
                               for n, c in sorted(table.items(), key=lambda t: (t[1], t[0]))]
    d.setdefault('meta', {})['filename'] = 'pcb.kicad_pro'
    json.dump(d, open(PRO, 'w'), indent=2)


if __name__ == '__main__':
    table, errors = classify(sys.argv[1])
    for cls in ('P_PWR', 'P_GND', 'P_SIG', 'S_PWR', 'S_GND', 'S_SIG'):
        print(f'{cls:6s}', ' '.join(sorted(n for n, c in table.items() if c == cls)))
    for e in errors:
        print('ERROR', e)
    if errors:
        sys.exit(1)
    write_pro(table)
    print(f'wrote {PRO}: {len(table)} nets classified, 0 in Default')
