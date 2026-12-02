import pcbnew, json
b=pcbnew.LoadBoard('scratch/l1/built.kicad_pcb')
seen={}
out={}
for fp in b.GetFootprints():
    fid=fp.GetFPID().GetLibItemName().wx_str()
    pos=fp.GetPosition()
    cy=fp.GetCourtyard(pcbnew.F_CrtYd)
    bb=cy.BBox() if cy.OutlineCount() else fp.GetBoundingBox(False)
    pads=[(p.GetNumber(), round(pcbnew.ToMM(p.GetPosition().x-pos.x),3), round(pcbnew.ToMM(p.GetPosition().y-pos.y),3), round(pcbnew.ToMM(p.GetSize(pcbnew.F_Cu).x),2), round(pcbnew.ToMM(p.GetSize(pcbnew.F_Cu).y),2), p.GetNetname()) for p in fp.Pads()]
    out[fp.GetReference()]=dict(fp=fid, cy=[round(pcbnew.ToMM(v),3) for v in (bb.GetLeft()-pos.x,bb.GetTop()-pos.y,bb.GetRight()-pos.x,bb.GetBottom()-pos.y)], pads=pads)
    if fid not in seen:
        seen[fid]=1
        print(fid, out[fp.GetReference()]['cy'], [(p[0],p[1],p[2],p[3],p[4]) for p in pads][:14])
json.dump(out, open('scratch/l1/geom.json','w'), indent=0)
