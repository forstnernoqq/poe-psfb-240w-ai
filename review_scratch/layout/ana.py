import pcbnew, math, re, collections
b=pcbnew.LoadBoard('b.kicad_pcb')
MM=1e6
def mm(v): return v/MM
def short(n): return n.split('/')[-1]
L={'F':pcbnew.F_Cu,'In1':pcbnew.In1_Cu,'In2':pcbnew.In2_Cu,'B':pcbnew.B_Cu}
LN={v:k for k,v in L.items()}
zones=[z for z in b.Zones() if not z.GetIsRuleArea()]
fills=collections.defaultdict(list)  # (layer, shortnet) -> [polyset]
for z in zones:
    for ly in z.GetLayerSet().Seq():
        if ly in LN:
            fills[(LN[ly],short(z.GetNetname()))].append(z.GetFilledPolysList(ly))
SW_P=['HS1','HS2','T1P_B','U3_SW']
SW_S=['SEC_A','SEC_B','VRECT','CLMP','U7_SW']
SW=SW_P+SW_S
def inside(layer,net,x,y):
    v=pcbnew.VECTOR2I(int(x),int(y))
    return any(p.Contains(v) for p in fills.get((layer,net),[]))
def dist_to(layer,net,x,y):
    v=pcbnew.VECTOR2I(int(x),int(y))
    d=[math.sqrt(p.SquaredDistance(v)) for p in fills.get((layer,net),[]) if p.OutlineCount()]
    return min(d)/MM if d else 99
tracks=[t for t in b.GetTracks() if t.GetClass()=='PCB_TRACK']
vias=[t for t in b.GetTracks() if t.GetClass()=='PCB_VIA']
SENS=['COMP','Net-(U1-CS)','CS_RAW','RAMP','Net-(U9B-E)','Net-(U1-OVP{slash}OTP)','Net-(U1-UVLO)','Net-(U1-RT)','Net-(U1-RD1)','Net-(U1-RD2)','Net-(U1-SS)','Net-(U1-SSSR)','Net-(U1-RES)','REF5','U3_FB','U7_FB','Net-(U10-REF)','Net-(U10-K)','Net-(U11-REF)','Net-(U8A-A)','Net-(U8B-C)','Net-(U9A-A)','Net-(D12-K)','SR1','SR2','Net-(U5-INA)','Net-(U5-INB)','Net-(U6-INA)','Net-(U6-INB)','VCC12','VB12','V5P','HO1','LO1','HO2','LO2','BST1','BST2','G5','G6','G7','G8','Net-(U1-VIN)','Net-(C56-Pad1)','Net-(C15-Pad1)']
print('== 1. sensitive tracks: length on In2 under B.Cu switch-node fill / on B under In2? / F within 0.6 mm of F switch fill')
res=collections.defaultdict(lambda: collections.Counter())
where=collections.defaultdict(list)
for t in tracks:
    n=short(t.GetNetname())
    if n not in SENS: continue
    ly=LN.get(t.GetLayer())
    s=t.GetStart(); e=t.GetEnd(); ln=math.hypot(e.x-s.x,e.y-s.y); k=max(1,int(ln/(0.25*MM)))
    for i in range(k):
        x=s.x+(e.x-s.x)*(i+.5)/k; y=s.y+(e.y-s.y)*(i+.5)/k; seg=ln/k/MM
        for sw in SW:
            if sw==n: continue
            hit=False
            if ly=='In2' and inside('B',sw,x,y): hit='under B.'+sw
            elif ly=='B' and dist_to('B',sw,x,y)-t.GetWidth()/2/MM<0.8: hit='B beside B.'+sw
            elif ly=='F' and dist_to('F',sw,x,y)-t.GetWidth()/2/MM<0.8: hit='F beside F.'+sw
            elif ly=='In2' and dist_to('In2',sw,x,y)<0.8: hit='In2 beside In2.'+sw
            if hit:
                res[n][hit]+=seg; where[(n,hit)].append((round(mm(x)-100,1),round(mm(y)-100,1)))
for n in res:
    for h,v in res[n].items():
        w=where[(n,h)]; print(f'  {n:24s} {h:22s} {v:5.1f} mm  board x {min(p[0] for p in w)}..{max(p[0] for p in w)} y {min(p[1] for p in w)}..{max(p[1] for p in w)}')
# switching tracks on In2 (HS1/HS2/U3_SW/U7_SW etc) neighbour signals
print('== 1b. In2 tracks of switch nets')
for t in tracks:
    n=short(t.GetNetname())
    if n in SW and LN.get(t.GetLayer())!='F':
        s=t.GetStart(); e=t.GetEnd()
        print('  ',n,LN.get(t.GetLayer()),round(mm(t.GetWidth()),2),(round(mm(s.x)-100,2),round(mm(s.y)-100,2)),(round(mm(e.x)-100,2),round(mm(e.y)-100,2)))
print('== 2. power-net tracks (width, layer, board coords)')
PW=['VIN','VIN_F','VIN_RAW','PGND','SGND','VO1','VOUT','SEC_A','SEC_B','VRECT','CLMP','HS1','HS2','T1P_B','SNB_A','SNB_B']
for t in tracks:
    n=short(t.GetNetname())
    if n in PW:
        s=t.GetStart(); e=t.GetEnd()
        print(f'  {n:6s} {LN.get(t.GetLayer()):3s} w{mm(t.GetWidth()):.2f} len{mm(t.GetLength()):5.2f} ({mm(s.x)-100:.2f},{mm(s.y)-100:.2f})->({mm(e.x)-100:.2f},{mm(e.y)-100:.2f})')
print('== 3. vias by net/size and positions for selected nets')
vc=collections.defaultdict(list)
for v in vias:
    vc[short(v.GetNetname())].append((round(mm(v.GetPosition().x)-100,2),round(mm(v.GetPosition().y)-100,2),round(mm(v.GetWidth(pcbnew.F_Cu)),2),round(mm(v.GetDrillValue()),2)))
for n in ['VO1','VOUT','CLMP','HS1','HS2','T1P_B','SEC_A','SEC_B','VIN_F','VIN_RAW','SNB_B']:
    print('  ',n,len(vc[n]),sorted(vc[n])[:80])
print('== 4. vias inside SMD pads (via-in-pad) per footprint')
vip=collections.Counter(); vipnet={}
for fp in b.GetFootprints():
    for p in fp.Pads():
        if p.GetAttribute()!=pcbnew.PAD_ATTRIB_SMD: continue
        if not p.IsOnLayer(pcbnew.F_Cu): continue
        sh=p.GetEffectivePolygon(pcbnew.F_Cu) if hasattr(p,'GetEffectivePolygon') else None
        for v in vias:
            if v.GetNetCode()!=p.GetNetCode(): continue
            if p.HitTest(v.GetPosition()):
                vip[(fp.GetReference(),p.GetNumber(),short(p.GetNetname()))]+=1
for k,c in sorted(vip.items()): print('  ',k,c)
print('== 5. min copper distance to mounting hole centres per layer')
for fp in b.GetFootprints():
    r=fp.GetReference()
    if not r.startswith('H'): continue
    c=fp.GetPosition()
    for ln,ly in L.items():
        best=(99,'')
        for (l2,n),ps in fills.items():
            if l2!=ln: continue
            for p in ps:
                if p.OutlineCount()==0: continue
                d=math.sqrt(p.SquaredDistance(c))/MM
                if d<best[0]: best=(d,n)
        for t in tracks+vias:
            if t.IsOnLayer(ly):
                d=math.sqrt(t.GetEffectiveShape(ly).SquaredDistance(c) if hasattr(t.GetEffectiveShape(ly),'SquaredDistance') else 1e18)/MM
                if d<best[0]: best=(d,short(t.GetNetname())+'(trk/via)')
        print(f'  {r} ({mm(c.x)-100:.1f},{mm(c.y)-100:.1f}) {ln:3s} nearest copper {best[0]:.2f} mm from centre, net {best[1]}')
print('== 6. F.Cu fill area under T1 core estimate (x 145.8..168.2, y 126.7..153.3 KiCad)')
import itertools
area=collections.Counter()
step=0.25
x=145.8
while x<168.2:
    y=126.7
    while y<153.3:
        for (ln,n),ps in fills.items():
            if ln=='F' and inside('F',n,x*MM,y*MM): area[n]+=step*step
        y+=step
    x+=step
print('  ',{k:round(v,1) for k,v in area.items()})
# nearest primary and secondary F copper to strip centre under core
