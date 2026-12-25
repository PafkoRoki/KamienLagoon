import pickle,json,os,numpy as np,shapely; from shapely.geometry import box,Polygon; from shapely.ops import unary_union,linemerge; from pyproj import Transformer
S=os.path.dirname(os.path.abspath(__file__))+'/'; D=pickle.load(open(S+'egib.pkl','rb')); SITE=Polygon(json.load(open(S+'scena2.json'))['site']); C=SITE.envelope.centroid; R=700; B=C.buffer(R,quad_segs=64);   # kolo o srednicy modelu 3D, przy brzegu linie znikaja
T=Transformer.from_crs(2180,4326,always_xy=True)
site=Polygon(json.load(open(S+'scena2.json'))['site']); W=sorted([(k,round(g.intersection(site).area),round(g.area)) for k,g in D.items() if g.intersection(site).area>5],key=lambda a:-a[1]); print('w inwestycji',len(W),W)
geo=np.array(list(D.values())); geo=shapely.set_precision(geo,.01); L=linemerge(unary_union([g.boundary for g in geo])).intersection(B); L=linemerge(L) if L.geom_type!='LineString' else L; L=L.simplify(.08)
ll=lambda x,y:[round(v,6) for v in T.transform(x+222950,y+687925)]
P=[(0,R-150,1.)]+[(R-150+30*i,R-120+30*i,round(1-(i+1)/6,2)) for i in range(5)]; feat=[]
for a,b,o in P:
    k=C.buffer(b,quad_segs=64).difference(C.buffer(a,quad_segs=64)) if a else C.buffer(b,quad_segs=64); q=L.intersection(k); q=linemerge([e for e in getattr(q,'geoms',[q]) if e.geom_type=='LineString']); feat.append(dict(type='Feature',properties=dict(fade=o),geometry=dict(type='MultiLineString',coordinates=[[ll(*c) for c in e.coords] for e in getattr(q,'geoms',[q])])))
li=[c for f in feat for c in f['geometry']['coordinates']]
from shapely.ops import polylabel
lab=[]
for k,g in D.items():
    c=g.intersection(B); c=max(getattr(c,'geoms',[c]),key=lambda q:q.area)
    if c.area<60: continue
    p=polylabel(c.buffer(0),1.)
    if p.distance(C)>R-60: continue
    x,y=ll(p.x,p.y); lab.append([k.split(".",2)[2],y,x,round(p.distance(c.exterior),1)])
print(lab[:4],len(lab),len(li),sum(map(len,li))); json.dump(dict(lines=dict(type='FeatureCollection',features=feat),labels=lab),open('E:/RDB.page/1.00 WEB PAFKO/KamienLagoon/src/data/egib.json','w'),separators=(',',':')); print(os.path.getsize('E:/RDB.page/1.00 WEB PAFKO/KamienLagoon/src/data/egib.json'))
