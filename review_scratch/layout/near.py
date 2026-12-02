import pcbnew, math, sys
b=pcbnew.LoadBoard('b.kicad_pcb')
pts=[('C42 SGND',187.4,134.32,'SGND'),('Q8 src',180.82,127.64,'SGND'),('Q6 src',180.82,153.63,'SGND'),('Q2 src',131.18,133.37,'PGND'),('Q4 src',125.17,156.37,'PGND'),('C4 PGND',128.4,131.97,'PGND'),('C8 PGND',120.9,155.88,'PGND'),('C49 SGND',195.4,142.6,'SGND'),('U5 VDDA C34',166,159.38,'x'),('R40 pad',187.4,145.16,'x')]
vias=[t for t in b.GetTracks() if t.GetClass()=='PCB_VIA']
for name,x,y,net in pts:
    ds=sorted((math.hypot(v.GetPosition().x/1e6-x,v.GetPosition().y/1e6-y), v.GetNetname().split('/')[-1], round(v.GetDrillValue()/1e6,2)) for v in vias if v.GetNetname().split('/')[-1]==net)
    print(name, [ (round(d,2),dr) for d,n,dr in ds[:6]])
