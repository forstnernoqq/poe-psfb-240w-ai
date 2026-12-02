import pcbnew
b=pcbnew.LoadBoard('t.kicad_pcb')
for t in b.GetTracks():
    p=t.GetStart()
    if 104e6<p.x<109e6 and 139e6<p.y<156e6 and t.GetLayer()==pcbnew.In1_Cu: print(t.GetNetname(), t.GetNetClassName() if hasattr(t,'GetNetClassName') else '', p.x/1e6,p.y/1e6)
