# RCD clamp on VRECT: resonant charging of the SR node through secondary leakage, clamp energy balance
import math
f=208e3; VO=53.0
def Ein(Vc,Vr,C):
    if Vc>=2*Vr: return 0.0
    Li2=C*(Vr**2-(Vc-Vr)**2)
    return Vc*Li2/(2*(Vc-Vr))
def solve(Vr,C,R):
    lo,hi=Vr+1e-3,2*Vr
    for _ in range(100):
        m=(lo+hi)/2
        pin=2*f*Ein(m,Vr,C); pout=m*(m-VO)/R
        if pin>pout: lo=m
        else: hi=m
    Vc=(lo+hi)/2
    return Vc, Vc*(Vc-VO)/R, (Vc-VO)**2/R
for Vin in (20,24,32,35.1):
    Vr=3.5*Vin
    for C in (0.8e-9,1.2e-9,2.0e-9):
        for R in (20e3,5e3,2e3):
            Vc,pin,ploss=solve(Vr,C,R)
            print(f"Vin {Vin:5.1f} Vr {Vr:6.1f} C {C*1e9:.1f}n R {R/1e3:4.0f}k -> Vclamp {Vc:6.1f} V, P into clamp {pin:5.2f} W, loss in R {ploss:5.2f} W")
