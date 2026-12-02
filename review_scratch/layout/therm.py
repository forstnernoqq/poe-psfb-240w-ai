import pcbnew, math, collections
b=pcbnew.LoadBoard('b.kicad_pcb')
MM=1e6
def short(n): return n.split('/')[-1]
vias=[t for t in b.GetTracks() if t.GetClass()=='PCB_VIA']
for ref in ['Q1','Q2','Q3','Q4','Q5','Q6','Q7','Q8','Q9','T1','L3','L4','J1','J2','D10','R40','R41','R58','U1','U3','U7','C42']:
    fp=b.FindFootprintByReference(ref)
    out=[]
    nets=collections.OrderedDict()
    for p in fp.Pads():
        n=short(p.GetNetname())
        if not n: continue
        nets.setdefault(n,[]).append(p)
    for n,ps in nets.items():
        # bounding box of pads of this net
        bb=None
        for p in ps:
            pb=p.GetBoundingBox()
            bb=pb if bb is None else (bb.Merge(pb) or bb)
        cnt={1:0,2:0,3:0,'in':0}; drills=collections.Counter()
        for v in vias:
            if short(v.GetNetname())!=n: continue
            pos=v.GetPosition()
            dx=max(bb.GetLeft()-pos.x,0,pos.x-bb.GetRight()); dy=max(bb.GetTop()-pos.y,0,pos.y-bb.GetBottom())
            d=math.hypot(dx,dy)/MM
            if d==0: cnt['in']+=1
            for r in (1,2,3):
                if d<=r: cnt[r]+=1
            if d<=3: drills[round(v.GetDrillValue()/MM,2)]+=1
        out.append(f"{n}: in-bbox {cnt['in']}, <=1mm {cnt[1]}, <=2mm {cnt[2]}, <=3mm {cnt[3]} {dict(drills)}")
    print(ref, ' | '.join(out))
