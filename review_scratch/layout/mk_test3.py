import pcbnew,sys
src=sys.argv[1]; dst=sys.argv[2]
b=pcbnew.LoadBoard(src)
for z in list(b.Zones()):
    if not z.GetIsRuleArea(): b.RemoveNative(z)
nets={str(k):v for k,v in b.GetNetsByName().items()}
keep=[]
def trk(net,x1,y1,x2,y2,layer,w=0.2):
    t=pcbnew.PCB_TRACK(b); t.SetStart(pcbnew.VECTOR2I(pcbnew.FromMM(x1),pcbnew.FromMM(y1))); t.SetEnd(pcbnew.VECTOR2I(pcbnew.FromMM(x2),pcbnew.FromMM(y2)))
    t.SetWidth(pcbnew.FromMM(w)); t.SetLayer(layer); t.SetNet(nets[net]); b.Add(t); keep.append(t)
HS1='/PSFB controller, full bridge, T1, current sense/HS1'
trk('SGND',103,140,103,145,pcbnew.In1_Cu,0.12)
trk('PGND',104,140,104,145,pcbnew.In1_Cu)       # 0.8 mm gap P vs S
trk(HS1,103,150,103,155,pcbnew.In1_Cu)
trk('PGND',103.55,150,103.55,155,pcbnew.In1_Cu)    # 0.35 gap
trk('VIN',103,160,103,165,pcbnew.In1_Cu)
trk('PGND',103.45,160,103.45,165,pcbnew.In1_Cu)    # 0.25 gap
b.Save(dst)
