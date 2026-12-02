"""build_board.py: create pcb.kicad_pcb from the schematic netlist without the KiCad GUI (an offline "F8").

Usage (from pcb/):
    ../tools/kicad/scripts/kcli sch export netlist --format kicadxml -o scratch/l1/pcb.xml pcb.kicad_sch
    ../tools/kicad/scripts/kpy gen/build_board.py scratch/l1/pcb.xml out.kicad_pcb

What it does per schematic symbol:
  - loads the footprint from the project library (fp-lib-table: pcb -> pcb.pretty) or the stock library;
  - sets Reference, Value, every user field of the symbol (LCSC, MPN, Assembly, JLC_Class, Mouser, ...);
  - DNP / exclude-from-BOM / exclude-from-position-files from the netlist properties;
  - Path = /<sheet uuid>/<symbol uuid>, Sheetname, Sheetfile (so DRC schematic parity matches);
  - pad nets from the netlist <nets> section.
The board is 4 layers; stack-up, rules and outline are applied afterwards (setup_board.py, place.py).
Footprints are parked in a grid; place.py positions them.
"""
import os, sys
import xml.etree.ElementTree as ET
import pcbnew

HERE = os.path.dirname(os.path.abspath(__file__))
PCB = os.path.dirname(HERE)
STOCK = '/app/extensions/Library/footprints'          # Flatpak stock footprint libraries
PROJECT_LIBS = {'pcb': os.path.join(PCB, 'pcb.pretty')}  # from fp-lib-table (${KIPRJMOD}/pcb.pretty)

KEEP = []  # SWIG: keep every object added to the board alive

SKIP_FIELDS = {'Sheetname', 'Sheetfile', 'ki_keywords', 'ki_fp_filters', 'Footprint', 'Datasheet', 'Description',
               'dnp', 'exclude_from_bom', 'exclude_from_pos_files', 'exclude_from_board', 'exclude_from_sim'}


def lib_path(nick):
    if nick in PROJECT_LIBS:
        return PROJECT_LIBS[nick]
    p = os.path.join(STOCK, nick + '.pretty')
    if not os.path.isdir(p):
        raise SystemExit(f'footprint library {nick} not found')
    return p


def main(xml_path, out_path):
    root = ET.parse(xml_path).getroot()
    board = pcbnew.CreateEmptyBoard()
    KEEP.append(board)
    board.SetCopperLayerCount(4)

    # nets first
    pinnet = {}
    netitems = {}
    for n in root.find('nets'):
        name = n.get('name')
        ni = pcbnew.NETINFO_ITEM(board, name)
        board.Add(ni)
        KEEP.append(ni)
        netitems[name] = ni
        for node in n.findall('node'):
            pinnet[(node.get('ref'), node.get('pin'))] = name

    comps = list(root.find('components'))
    col = 0
    for i, c in enumerate(comps):
        ref = c.get('ref')
        nick, name = c.find('footprint').text.split(':', 1)
        fp = pcbnew.FootprintLoad(lib_path(nick), name)
        if fp is None:
            raise SystemExit(f'{ref}: cannot load {nick}:{name}')
        KEEP.append(fp)
        fp.SetFPID(pcbnew.LIB_ID(nick, name))
        fp.SetReference(ref)
        fp.SetValue(c.find('value').text or '')
        props = {p.get('name'): p.get('value') for p in c.findall('property')}
        for k, v in props.items():
            if k in SKIP_FIELDS:
                continue
            fp.SetField(k, v or '')
            f = fp.GetField(k)
            if f is not None:
                f.SetVisible(False)
                f.SetLayer(pcbnew.F_Fab)
        ds = c.find('datasheet')
        if ds is not None and ds.text and ds.text != '~':
            fp.GetField('Datasheet').SetText(ds.text) if fp.HasField('Datasheet') else None
        desc = c.find('description')
        if desc is not None and desc.text and fp.HasField('Description'):
            fp.GetField('Description').SetText(desc.text)
        fp.SetDNP('dnp' in props)
        fp.SetExcludedFromBOM('exclude_from_bom' in props)
        fp.SetExcludedFromPosFiles('exclude_from_pos_files' in props)
        sp = c.find('sheetpath').get('tstamps')           # '/<sheet uuid>/'
        path = sp + c.find('tstamps').text.split()[0]
        fp.SetPath(pcbnew.KIID_PATH(path))
        fp.SetSheetname(props.get('Sheetname', ''))
        fp.SetSheetfile(props.get('Sheetfile', ''))
        # user preference: no reference designators on silk (keep them on F.Fab)
        fp.Reference().SetVisible(False)
        fp.Value().SetVisible(False)
        # park in a grid (place.py moves everything)
        fp.SetPosition(pcbnew.VECTOR2I_MM(150 + (i % 12) * 12, 20 + (i // 12) * 12))
        board.Add(fp)
        for pad in fp.Pads():
            num = pad.GetNumber()
            net = pinnet.get((ref, num))
            if net is not None:
                pad.SetNet(netitems[net])
            elif num and pad.GetAttribute() != pcbnew.PAD_ATTRIB_NPTH:
                print(f'note: {ref} pad {num} has no net in the netlist')
    # check every netlist pin found a pad
    pads = {(fp.GetReference(), p.GetNumber()) for fp in board.GetFootprints() for p in fp.Pads()}
    missing = [k for k in pinnet if k not in pads]
    if missing:
        raise SystemExit(f'netlist pins without a pad: {missing}')
    io = pcbnew.PCB_IO_KICAD_SEXPR()
    io.SaveBoard(out_path, board)
    print(f'wrote {out_path}: {len(comps)} footprints, {len(netitems)} nets')


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
