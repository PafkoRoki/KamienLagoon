# ul. Zolcinska: istniejaca jezdnia poza terenem (os z OpenStreetMap, sprawdzona z lidarem i dzialka 684) + polaczenia z ulicami koncepcji
import json,pickle,numpy as np
from pyproj import Transformer
from shapely.geometry import LineString,Point,box
from shapely.ops import linemerge,nearest_points,substring
t=Transformer.from_crs(4326,2180,always_xy=True)
W={w['id']:[tuple(np.subtract(t.transform(p['lon'],p['lat']),(222950,687925))) for p in w['geometry']] for w in json.load(open('osm.json',encoding='utf-8'))['elements']}
D=pickle.load(open('ulice3.pkl','rb')); C,S=D['C'],D['S']; world=box(-700,-675,700,675)
def lagodz(l):                                  # zaokraglenie zalaman (Chaikin)
    c=np.array(l.coords)
    for _ in range(3): c=np.vstack([c[:1],np.stack([c[:-1]*.75+c[1:]*.25,c[:-1]*.25+c[1:]*.75],1).reshape(-1,2),c[-1:]])
    return LineString(c).simplify(.05)
os_=lagodz(linemerge([LineString(W[i]) for i in(764261985,254169652,764261984)])).intersection(world)
if os_.coords[0][0]<os_.coords[-1][0]: os_=os_.reverse()        # od wschodu
twarde=C['jezdnia'].union(C['kraweznik']).union(C['chodnik'])
droga=os_.buffer(2.5,cap_style='flat').intersection(world)
lacz=[]
def koniec(p):                                  # srodek zakonczenia ulicy koncepcji przy punkcie p
    g=C['jezdnia'].intersection(Point(p).buffer(14)); a=nearest_points(os_,g)[1]; e=C['jezdnia'].intersection(a.buffer(7)); return np.array(e.centroid.coords[0]),a
for p in [(112,-60),(-219,262)]:
    e,a=koniec(p); g=C['jezdnia'].intersection(Point(e).buffer(30)); m=np.array(g.centroid.coords[0]); u=(e-m)/np.linalg.norm(e-m)
    ray=LineString([e,e+u*60]); hit=ray.intersection(os_); h=np.array((hit if hit.geom_type=='Point' else hit.geoms[0] if not hit.is_empty else nearest_points(os_,Point(e))[0]).coords[0]) if not hit.is_empty else np.array(nearest_points(os_,Point(e))[0].coords[0])
    print('koniec ulicy',e.round(1),'-> Zolcinska',h.round(1),'odcinek %.0f m'%np.linalg.norm(h-e)); lacz.append(LineString([e,h]).buffer(3,cap_style='flat'))
from shapely.ops import unary_union
L=unary_union(lacz); K=L.union(droga); L=K.buffer(6,quad_segs=6).buffer(-6,quad_segs=6).union(K).difference(droga)
L=L.intersection(unary_union(lacz).buffer(14)).difference(twarde).simplify(.02); droga=droga.difference(twarde)
z=pickle.load(open('zol_dz.pkl','rb')); dz=z['320703_4.0001.684'].union(z['320703_4.0001.680']); n=os_.intersection(box(-700,-675,700,417)); 
o=os_.intersection(box(*S.bounds)); print('os w dzialkach drogowych na dlugosci terenu: %.0f%%'%(100*o.intersection(dz).length/o.length),'dlugosc %.0f m'%n.length,'laczniki m2',round(L.area),L.geom_type)
pickle.dump(dict(droga=droga,lacznik=L,os=os_,nazwa=n),open('zolcinska.pkl','wb'))
