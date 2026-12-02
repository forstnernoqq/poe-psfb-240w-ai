import pcbnew, math
b=pcbnew.LoadBoard('b.kicad_pcb')
bb=b.GetBoardEdgesBoundingBox()
x0,y0,x1,y1=bb.GetLeft()/1e6,bb.GetTop()/1e6,bb.GetRight()/1e6,bb.GetBottom()/1e6
print('board',x0,y0,x1,y1)
for z in b.Zones():
    if z.GetIsRuleArea(): continue
    for ly in z.GetLayerSet().Seq():
        if ly not in (pcbnew.F_Cu,pcbnew.B_Cu,pcbnew.In1_Cu,pcbnew.In2_Cu): continue
        ps=z.GetFilledPolysList(ly)
        if ps.OutlineCount()==0: continue
        bx=ps.BBox()
        d=min(bx.GetLeft()/1e6-x0, bx.GetTop()/1e6-y0, x1-bx.GetRight()/1e6, y1-bx.GetBottom()/1e6)
        if d<1.5: print(b.GetLayerName(ly), z.GetNetname().split('/')[-1], z.GetZoneName(), 'bbox-edge min %.2f'%d, 'area %.0f'%(ps.Area()/1e12))
