import numpy as np,json,shapely,shapely.affinity as af; from shapely.geometry import Polygon; from shapely.ops import unary_union; from pyproj import Transformer; from scipy.optimize import minimize
T=np.load('kat_tri.npy'); M=unary_union([Polygon(t[:,:2]).buffer(.02) for t in T if abs((t[1,0]-t[0,0])*(t[2,1]-t[0,1])-(t[1,1]-t[0,1])*(t[2,0]-t[0,0]))>1e-4]); print('model pole',M.area,M.bounds)
t=Transformer.from_crs(4326,2180,always_xy=True)
def L(g): x,y=t.transform([p['lon'] for p in g],[p['lat'] for p in g]); return np.c_[np.array(x)-222950,np.array(y)-687925]
O=[]
for e in json.load(open('okolica/osm.json',encoding='utf8'))['elements']:
    if 'geometry' in e: g=Polygon(L(e['geometry'])).buffer(0)
    else: g=unary_union([Polygon(L(m['geometry'])).buffer(0) for m in e['members'] if m['role']!='inner'])
    if g.area>200 and -110<g.centroid.x<-45 and -925<g.centroid.y<-855: print(e['id'],e['tags'].get('name'),round(g.area),g.bounds); O.append(g)
W=unary_union(O); print('OSM',W.area,W.bounds)
c0=M.centroid; c1=W.centroid
def P(p): return af.translate(af.rotate(af.scale(M,p[0],p[4],origin=c0),p[1],origin=c0),c1.x-c0.x+p[2],c1.y-c0.y+p[3])
# os kosciola: srodek zachodniej sciany wiezy i czubek absydy (model -> obrys OSM)
import math; a0,a1=np.array([-29.75,-1.74]),np.array([30.2,-1.74]); b0,b1=np.array([-108.8,-899.5]),np.array([-42.8,-902.5]); sx=np.hypot(*(b1-b0))/np.hypot(*(a1-a0)); ang=math.degrees(math.atan2(*(b1-b0)[::-1])); sy=.99
class best: x=np.array([sx,ang,0,0,sy]); fun=0
q=af.translate(af.rotate(af.scale(shapely.Point(a0),sx,sy,origin=c0),ang,origin=c0),c1.x-c0.x,c1.y-c0.y); best.x[2:4]=b0-np.array([q.x,q.y]); g=P(best.x); best.fun=-g.intersection(W).area/g.union(W).area
print(best.x,'IoU',-best.fun); json.dump(dict(p=list(best.x),c0=[c0.x,c0.y],c1=[c1.x,c1.y]),open('kat_fit.json','w'))
from PIL import Image,ImageDraw
im=Image.open('okolica/orto.png').convert('RGB').crop((1750,3680,1950,3870)).resize((1200,1140)); d=ImageDraw.Draw(im); pr=lambda g:[(((x+1000)*2-1750)*6,((1000-y)*2-3680)*6) for x,y in g.exterior.coords]
for g,c in((W,(255,60,60)),(P(best.x),(255,235,0))):
    for q in getattr(g,'geoms',[g]): d.line(pr(q),fill=c,width=3)
im.save('q.png')
