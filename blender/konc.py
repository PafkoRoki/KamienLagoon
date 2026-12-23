import sys,json,math,collections; sys.path.insert(0,'.')
from geo import *
import numpy as np
from shapely.geometry import Polygon,MultiPolygon
from shapely.ops import unary_union
from shapely import affinity
from scipy.optimize import minimize
d=json.load(open('skp/inv.json',encoding='utf-8')); I=d['inv']; F=json.load(open('skp/faces.json',encoding='utf-8'))
ch=collections.defaultdict(list); by=collections.defaultdict(list)
for i in I: ch[i['parent']].append(i)
for f in F: by[f[0]].append(f)
def sub(i,skip=()):
    yield i
    for c in ch[i]:
        if c['defn'] not in skip: yield from sub(c['id'],skip)
def pol(f):
    try:
        p=Polygon([q[:2] for q in f[4]]); return p if p.is_valid else p.buffer(0)
    except Exception: return Polygon()
site=unary_union([g for _,g in load('parcels')])
def fit():
    g=unary_union([pol(f) for s in sub(11427) for f in by[s] if abs(f[3])>.9]).buffer(.05).buffer(-.05); g=max(g.geoms,key=lambda q:q.area) if hasattr(g,'geoms') else g
    c0=g.centroid; c1=site.centroid; best=None
    def ap(p,v): return affinity.translate(affinity.scale(affinity.rotate(p,v[2],origin=c0),1+v[3]/100,1+v[3]/100,origin=c0),c1.x-c0.x+v[0],c1.y-c0.y+v[1])
    for r in (-4,-3,0,3,4):
        s=minimize(lambda v:ap(g,v).symmetric_difference(site).area/site.area,[0,0,r,0],method='Nelder-Mead',options=dict(xatol=1e-3,fatol=1e-7,maxiter=900))
        if best is None or s.fun<best.fun: best=s
    return best,g,ap,c0,c1
if __name__=='__main__':
    b,g,ap,c0,c1=fit(); v=b.x; print('przesuniecie/obrot/skala%',v.round(3),'roznica %.2f%%'%(100*b.fun),'pow',round(g.area),round(site.area))
    q=ap(g,v); print('max odchylka obrysu m',round(max(site.exterior.distance(__import__('shapely').Point(p)) for p in q.exterior.coords),2))
    json.dump(dict(v=list(v),c0=[c0.x,c0.y],c1=[c1.x,c1.y]),open('fit.json','w'))
    from PIL import Image,ImageDraw
    pal={'1.00 Asfalt':(120,122,122),'1.00 Asfalt white':(240,240,240),'2_Asphalt':(100,100,102),'1.00 Bruk':(205,198,186),'1.00 Sand':(226,208,160),'1.00 Sand 2':(226,208,160),'1.4 Boarding':(170,125,80),'2.0 Grass 7.0':(120,160,80),'2.00 Leavs':(60,100,50),'2.00 Grass 5.0':(140,170,100),'2.00 Grass 4.0':(150,180,110),'2.00 Grass 1.0':(170,190,120),'2.00 Grass 2.0':(110,150,90),'2.00 Grass 3.0':(130,140,90),'21.0 0017_IndianRed':(190,90,80),'21.0 WarmGray5':(160,155,150),'1.00 Mirror':(90,150,190),'WaterPlain':(90,150,190),'Material4':(255,0,255),'Material3':(255,120,0),'5.0 Grass pas 1':(100,200,60)}
    S=2;im=Image.new('RGB',(930*S,810*S),'white');dr=ImageDraw.Draw(im); L=[]
    for t in (11427,136,8303,11602,10840):
        for s in sub(t):
            for f in by[s]:
                z=max(p[2] for p in f[4])
                if abs(f[3])>.8 and z<12.2 and len(f[4])>2: L.append((z,f))
    for t in ch[69]:
        if t['defn'] in('Group#83','Group#90','Group#108','Group#109','Bliźniak','Bliźniak mały','Component#1','Component#2','Component#3','Group#250'):
            for s in sub(t['id']):
                for f in by[s]:
                    z=max(p[2] for p in f[4])
                    if abs(f[3])>.8 and z<11.4 and f[2]: L.append((z,f))
    for z,f in sorted(L,key=lambda t:t[0]): dr.polygon([((p[0]-590)*S,(1175-p[1])*S) for p in f[4]],fill=pal.get(f[2],(255,240,250) if f[2] is None else (0,0,0)))
    im.resize((1500,1306)).save('grunt.png')
