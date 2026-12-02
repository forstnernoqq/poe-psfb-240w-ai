import pcbnew
b=pcbnew.LoadBoard('b.kicad_pcb')
for z in list(b.Zones()):
    if not z.GetIsRuleArea(): b.RemoveNative(z)
keep=[]
def trk(net,x1,y1,x2,y2,layer,w=0.2):
    t=pcbnew.PCB_TRACK(b); t.SetStart(pcbnew.VECTOR2I(pcbnew.FromMM(x1),pcbnew.FromMM(y1))); t.SetEnd(pcbnew.VECTOR2I(pcbnew.FromMM(x2),pcbnew.FromMM(y2)))
    t.SetWidth(pcbnew.FromMM(w)); t.SetLayer(layer); t.SetNet(b.FindNet(net)); b.Add(t); keep.append(t)
trk('SGND',105,140,105,145,pcbnew.In1_Cu)
trk('PGND',106,140,106,145,pcbnew.In1_Cu)       # 0.8 mm gap P vs S
trk('/PSFB controller, full bridge, T1, current sense/HS1',105,150,105,155,pcbnew.In1_Cu)
trk('PGND',105.55,150,105.55,155,pcbnew.In1_Cu)    # 0.35 mm gap: switching rule 0.4
trk('VIN',108,150,108,155,pcbnew.In1_Cu)
trk('PGND',108.45,150,108.45,155,pcbnew.In1_Cu)    # 0.25 mm gap: P_PWR rule 0.3
b.Save('t.kicad_pcb')
