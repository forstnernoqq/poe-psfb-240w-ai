import pcbnew
b=pcbnew.LoadBoard('b.kicad_pcb')
keep=[]
def trk(net,x1,y1,x2,y2,layer,w=0.2):
    t=pcbnew.PCB_TRACK(b); t.SetStart(pcbnew.VECTOR2I(pcbnew.FromMM(x1),pcbnew.FromMM(y1))); t.SetEnd(pcbnew.VECTOR2I(pcbnew.FromMM(x2),pcbnew.FromMM(y2)))
    t.SetWidth(pcbnew.FromMM(w)); t.SetLayer(layer); t.SetNet(b.FindNet(net)); b.Add(t); keep.append(t)
# PGND track on In1 at x=156.0 (inside strip), y 130..131
trk('SGND',110,140,110,141,pcbnew.In2_Cu)
# HS1 track on In2 far from things? put HS1 track 0.3mm next to VIN plane region: just add short track in VIN plane on In2 at 125,125
trk('PGND',200,140,200,141,pcbnew.In2_Cu)
b.Save('t.kicad_pcb')
