import numpy as np
from PyNEC import nec_context
from moxon_calc import moxon
dim,_=moxon(433.65,1.78)
def run(f, dC=0, N=5, dims=None, extra=None):
    d=dims or dim
    A,B,C,D,E=(d[k]/1000 for k in "ABCDE"); r=0.00089
    nec=nec_context(); g=nec.get_geometry()
    g.wire(1,31,-A/2,0,0,A/2,0,0,r,1,1); g.wire(2,4,-A/2,0,0,-A/2,B,0,r,1,1); g.wire(3,4,A/2,0,0,A/2,B,0,r,1,1)
    g.wire(4,31,-A/2,E,0,A/2,E,0,r,1,1); g.wire(5,6,-A/2,E,0,-A/2,E-D,0,r,1,1); g.wire(6,6,A/2,E,0,A/2,E-D,0,r,1,1)
    if dC is not None and N:
        g.wire(7,N,-A/2,B,0,-A/2,B+C,0,0.0002,1,1); g.wire(8,N,A/2,B,0,A/2,B+C,0,0.0002,1,1)
    nec.geometry_complete(0)
    if dC is not None and N:
        for t in (7,8): nec.ld_card(0,t,1,N,0,0,max(dC,1e-7)*N*1e-12)   # N послідовних конденсаторів = dC
    nec.ex_card(0,1,16,0,1.0,0,0,0,0,0); nec.fr_card(0,1,f,0); nec.rp_card(0,1,360,0,5,0,0,90,0,1,1,0,0)
    z=nec.get_input_parameters(0).get_impedance()[0]; gn=np.array(nec.get_radiation_pattern(0).get_gain()).reshape(-1)
    return z, gn[270]-gn[90]
fs=np.arange(405,446,0.25)
def peak(**k): return fs[int(np.argmax([run(f,**k)[1] for f in fs]))]
print("без містка: пік F/B", peak(dC=None,N=0))
for N in (1,3,5,7,9):
    print(f"N={N}: dC=0 -> {peak(dC=0,N=N)}; 0.01 -> {peak(dC=0.01,N=N)}; 0.02 -> {peak(dC=0.02,N=N)}; 0.05 -> {peak(dC=0.05,N=N)}")
print("геометрична перевірка (зміна зазору C при тих самих A, E):")
for dc in (0,-1,-2,-4):
    d=dict(dim); d["C"]=dim["C"]+dc; d["B"]=dim["B"]-dc/2; d["D"]=dim["D"]-dc/2
    print(f"  C={d['C']:.1f} мм (хвости +{-dc/2} мм кожен): пік F/B {peak(dC=None,N=0,dims=d)}")
