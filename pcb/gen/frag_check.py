import sys; sys.path.insert(0,'gen')
import pcbnew, post
from post import *
b=pcbnew.LoadBoard(sys.argv[1])  # frag_check.py board: ground-fill fragments without a via
g=post.Geo(b)
vias=[(n,x,y) for n,x,y,r in g.vias]
for z in b.Zones():
    if z.GetIsRuleArea() or base(z.GetNetname()) not in ('PGND','SGND'): continue
    for layer in (F,B):
        if not z.IsOnLayer(layer): continue
        fp=z.GetFilledPolysList(layer)
        for i in range(fp.OutlineCount()):
            one=pcbnew.SHAPE_POLY_SET(); one.AddOutline(fp.Outline(i))
            bb=one.BBox(); x0,y0,x1,y1=T(bb.GetLeft())-O,T(bb.GetTop())-O,T(bb.GetRight())-O,T(bb.GetBottom())-O
            if any(base(n)==base(z.GetNetname()) and one.Contains(V(x,y)) for n,x,y in vias): continue
            pads=[f.GetReference()+'.'+p.GetNumber() for f in b.GetFootprints() for p in f.Pads() if base(p.GetNetname())==base(z.GetNetname()) and p.IsOnLayer(layer) and one.Collide(p.GetPosition(), MM(0.05))]
            print(z.GetZoneName() or '-', z.GetNetname(), b.GetLayerName(layer), round(x0,1),round(y0,1),round(x1,1),round(y1,1), pads)
