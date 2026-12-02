import pcbnew
b=pcbnew.LoadBoard('b.kicad_pcb')
for r in ['Q1','Q3']:
    fp=b.FindFootprintByReference(r)
    print(r, len(list(fp.Pads())), sorted((p.GetNumber(), round(p.GetSize(pcbnew.F_Cu).x/1e6,2), round(p.GetSize(pcbnew.F_Cu).y/1e6,2)) for p in fp.Pads()))
    print('  silk', sum(1 for g in fp.GraphicalItems() if 'Silk' in b.GetLayerName(g.GetLayer())), 'fab', sum(1 for g in fp.GraphicalItems() if 'Fab' in b.GetLayerName(g.GetLayer())), [ (b.GetLayerName(f.GetLayer()), f.IsVisible()) for f in (fp.Reference(), fp.Value())])
