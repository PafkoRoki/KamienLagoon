# Domy jednorodzinne z SketchUp -> proste bryly: prostopadloscian z dachem dwuspadowym (blizniak = dwie takie bryly obok siebie).
# Obrys, okap i kalenica z oryginalu; bez okien, kominow, daszkow, schodow i murkow. Uruchomic przed ulice.py.
import json,os,shutil,numpy as np
from shapely.geometry import MultiPoint
if not os.path.exists('scena2_sketchup.json'): shutil.copy('scena2.json','scena2_sketchup.json')
sc=json.load(open('scena2_sketchup.json')); ile=[0,0]
for h in sc['houses']:
    F=[(m,np.array(f)) for m,f in h['faces']]; A=np.concatenate([f for _,f in F]); bl=len(F)>300
    c=np.array(MultiPoint(A[:,:2]).minimum_rotated_rectangle.exterior.coords); e=c[1]-c[0],c[2]-c[1]; u=max(e,key=np.linalg.norm); u=u/np.linalg.norm(u); v=np.array([-u[1],u[0]])
    d=np.concatenate([f for m,f in F if (f[:,2].min()>8 if bl else m and f[:,2].min()>5.2)])      # polac dachu wyznacza obrys
    a,b=d[:,:2]@u,d[:,:2]@v
    if bl: a=a[(d[:,2]>8.9)]; b=b[(d[:,2]>8.9)]
    a0,a1,b0,b1=a.min(),a.max(),b.min(),b.max(); z0=A[:,2].min(); ok,ka=(8.2,A[:,2].max()-.2) if bl else (5.55,d[:,2].max())
    out=[]
    for p,q in ([(b0,(b0+b1)/2),((b0+b1)/2,b1)] if bl else [(b0,b1)]):
        P=lambda s,t,z:[round(float(w),2) for w in (*(u*s+v*t),z)]; m=(p+q)/2
        out+=[[0,[P(a0,p,z0),P(a1,p,z0),P(a1,p,ok),P(a0,p,ok)]],[0,[P(a1,q,z0),P(a0,q,z0),P(a0,q,ok),P(a1,q,ok)]],
              [0,[P(a1,p,z0),P(a1,q,z0),P(a1,q,ok),P(a1,m,ka),P(a1,p,ok)]],[0,[P(a0,q,z0),P(a0,p,z0),P(a0,p,ok),P(a0,m,ka),P(a0,q,ok)]],
              [1,[P(a0,p,ok),P(a1,p,ok),P(a1,m,ka),P(a0,m,ka)]],[1,[P(a1,q,ok),P(a0,q,ok),P(a0,m,ka),P(a1,m,ka)]]]
    if bl:      # od ogrodu prosty taras 5 m zamiast schodow i murkow
        w=A[:,:2]@u; s0,s1=(a1,a1+5) if w.max()-a1>a0-w.min() else (a0-5,a0); h['taras']=[P(s,t,0)[:2] for s,t in((s0,b0+2),(s1,b0+2),(s1,b1-2),(s0,b1-2))]
    print(h['zone'],'blizniak' if bl else 'dom','%.1f x %.1f'%(a1-a0,b1-b0),'okap %.1f kalenica %.1f'%(ok,ka)); ile[0]+=len(F); ile[1]+=len(out); h['faces']=out
json.dump(sc,open('scena2.json','w')); print('scianek',ile)
