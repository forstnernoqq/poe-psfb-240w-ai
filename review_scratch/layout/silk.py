import pcbnew, collections
b=pcbnew.LoadBoard('b.kicad_pcb')
c=collections.Counter()
for d in b.GetDrawings():
    ly=b.GetLayerName(d.GetLayer())
    if 'Silk' in ly:
        t=d.GetShownText(False) if hasattr(d,'GetShownText') and d.GetClass().endswith('TEXT') else ''
        print('board',ly,d.GetClass(),repr(t)[:40],round(d.GetPosition().x/1e6-100,1),round(d.GetPosition().y/1e6-100,1))
for fp in b.GetFootprints():
    for it in list(fp.GraphicalItems())+[fp.Reference(),fp.Value()]:
        ly=b.GetLayerName(it.GetLayer())
        if 'Silk' in ly and it.IsVisible() if hasattr(it,'IsVisible') else 'Silk' in ly:
            c[(fp.GetReference(),ly,it.GetClass())]+=1
for k,v in sorted(c.items()): print(k,v)
