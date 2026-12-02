import pcbnew
b=pcbnew.LoadBoard('b.kicad_pcb')
for r in ['J1','J2','H1','H3','C49','C50','C53','L3','L4','T1','C42','D10','Q2','Q6']:
    fp=b.FindFootprintByReference(r)
    for p in fp.Pads():
        s=p.GetSize(pcbnew.F_Cu) if hasattr(p,'GetSize') else None
        try: s=p.GetSize(pcbnew.F_Cu)
        except TypeError: s=p.GetSize()
        print(r,p.GetNumber() or '-',p.GetNetname().split('/')[-1],'attr',p.GetAttribute(),'size',round(s.x/1e6,2),round(s.y/1e6,2),'drill',round(p.GetDrillSize().x/1e6,2),round(p.GetDrillSize().y/1e6,2),'pos',round(p.GetPosition().x/1e6-100,2),round(p.GetPosition().y/1e6-100,2), 'zc', p.GetLocalZoneConnection() if hasattr(p,'GetLocalZoneConnection') else '')
