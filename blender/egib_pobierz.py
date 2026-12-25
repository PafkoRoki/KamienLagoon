import urllib.request,time,json,pickle,os; from concurrent.futures import ThreadPoolExecutor; from shapely import wkt; from shapely.geometry import box,Point; from shapely.ops import unary_union; import numpy as np
S=os.path.dirname(os.path.abspath(__file__))+'/'; import sys; from shapely.geometry import Polygon
C=Polygon(json.load(open(S+'scena2.json'))['site']).envelope.centroid; B=C.buffer(720); D=pickle.load(open(S+'egib.pkl','rb')) if os.path.exists(S+'egib.pkl') else {}   # kolo jak zasieg modelu 3D
def q(p):
    for k in range(4):
        try:
            t=urllib.request.urlopen(f"https://uldk.gugik.gov.pl/?request=GetParcelByXY&xy={p[0]+222950:.2f},{p[1]+687925:.2f},2180&result=id,geom_wkt&srid=2180",timeout=20).read().decode().strip().split('\n')
            if t[0].strip()!='0': return None,None
            i,g=t[1].split('|',1); return i,wkt.loads(g.split(';')[-1])
        except Exception: time.sleep(1+k)
    return None,None
from shapely.affinity import translate
U=unary_union([g.buffer(.01) for g in D.values()]) if D else None; nul=[]
for step in(60,30,18,10):
    pts=[(x,y) for x in np.arange(B.bounds[0],B.bounds[2],step) for y in np.arange(B.bounds[1],B.bounds[3],step) if B.contains(Point(x,y))]
    rest=[p for p in pts if (U is None or not U.contains(Point(p))) and all(abs(p[0]-a)+abs(p[1]-b)>step*.6 for a,b in nul)]
    print(step,len(rest),flush=True)
    for i in range(0,len(rest),24):
        part=[p for p in rest[i:i+24] if U is None or not U.contains(Point(p))]
        with ThreadPoolExecutor(6) as e: R=list(e.map(q,part))
        for p,(k,g) in zip(part,R):
            if k: D[k]=translate(g,-222950,-687925)
            else: nul.append(p)
        U=unary_union([g.buffer(.01) for g in D.values()])
    print('dzialek',len(D),'pokrycie',round(U.intersection(B).area/B.area,3),'puste',len(nul),flush=True); pickle.dump(D,open(S+'egib.pkl','wb'))
    if len(nul)>400: break
print(sorted({k.split('.')[1] for k in D}))
