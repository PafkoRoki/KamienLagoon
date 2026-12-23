# Powierzchnie utwardzone ze SketchUp "ZOLCINO NEW" -> rozlaczne wielokaty (jezdnia, chodnik, parking, boiska), przyciete do dzialek
import warnings; warnings.filterwarnings('ignore')
from konc import *
from zones import Z
from pyproj import Transformer
from shapely.ops import transform
from shapely import set_precision
from shapely.geometry import LineString
import pickle
tx,ty=json.load(open('fit.json')); T6=Transformer.from_crs(2176,2180,always_xy=True); E0,N0=222950,687925
w=lambda g: affinity.translate(transform(lambda x,y,z=None:T6.transform(np.asarray(x)+tx,np.asarray(y)+ty),g),-E0,-N0)
loc=lambda g: affinity.translate(g,-E0,-N0)
def U(L,g=.04): return set_precision(unary_union([p.buffer(g,join_style=2) for p in L]).buffer(-g,join_style=2),.01) if L else Polygon()
def parts(g,a=0): return [q for q in (g.geoms if hasattr(g,'geoms') else [g]) if q.geom_type=='Polygon' and q.area>a]
S=loc(site); top=ch[69]
K=dict(jezdnia=[],chodnik=[],parking=[],pierscien=[],zielen=[],linie=[],boisko_cz=[],boisko_n=[],plac=[],bialy=[],podworze=[])
def add(k,f): K[k].append(w(pol(f)))
skip={'Component#13','Component#17','Component#9','Component#18','Component#16'}
info=collections.Counter()
for t,sk in ((10840,skip),(11427,()),(8303,skip)):
    for s in sub(t,sk):
        n=I[s]['defn']
        for f in by[s]:
            if abs(f[3])<.9 or len(f[4])<3: continue
            z=max(p[2] for p in f[4]); m=f[2]; a=pol(f).area
            if z>12.2 or a<.02: continue
            thin=4*a/max(pol(f).length,.01)
            if t==8303:
                if m=='21.0 0017_IndianRed' and a>1: add('boisko_cz',f)
                elif m=='1.00 Mirror' and a>1: add('boisko_n',f)
                elif m=='21.0 WarmGray5' and a>5: add('plac',f)
                continue
            if m in('1.00 Asfalt','2_Asphalt'): add('jezdnia',f)
            elif n in('Group#151','Group#152') and m is None and 10.75<z<11.25 and a>50: add('jezdnia',f)
            elif m=='1.00 Asfalt white':
                if thin<.7: add('linie',f); info[('linia',n,round(thin,2),round(z,2))]+=1
                elif n=='Component#10': add('pierscien',f)
                else: add('bialy',f)
            elif m=='1.00 Bruk': add('podworze' if n=='Group#150' else 'chodnik',f)
            elif n=='Group#28' and z>11: add('parking',f)

G={k:U(v) for k,v in K.items()}
road,plots=[],[]
for n in ('KDW','UMW4','MW2','MN5','MR6','KS7','ZL8'):
    for p,g in load(n): (road if p['status'].startswith('Drog') else plots).append((n,p.get('numer',n),loc(g)))
snap=lambda g:set_precision(g.buffer(0),.01)
R1=snap(unary_union([g for *_,g in road]).buffer(.05).buffer(-.05)); P1=snap(unary_union([g for *_,g in plots]).buffer(.05).buffer(-.05).difference(R1))
S=snap(S); sc=json.load(open('scena2.json'))
bud=[unary_union([Polygon(q) for f in b['floors'][:1] for q in f['slab']]).buffer(0) for b in sc['buildings'] if b['lo'] is not None]
dom=[]; ile=len(sc['houses'])
for h in json.load(open('scena2_sketchup.json'))['houses']+sc['houses']:   # najpierw obrysy z SketchUp, potem uproszczone (domy.py)
    dom.append(unary_union([Polygon([q[:2] for q in p]).buffer(.02) for m,p in h['faces'] if len(p)>2 and Polygon([q[:2] for q in p]).area>.3]).buffer(.3,join_style=2).buffer(-.3,join_style=2))
dom=[unary_union([Polygon(q.exterior) for q in parts(d,3)]).simplify(.08) for d in dom]
dom_sk,dom=dom[:ile],dom[ile:]; plac=unary_union([a.difference(b).buffer(-.7,join_style=2).buffer(.7,join_style=2) if 'taras' not in h else Polygon(h['taras']) for a,b,h in zip(dom_sk,dom,sc['houses'])])   # po tarasach i zjazdach zostaje nawierzchnia
BU=snap(unary_union(bud)); DO=snap(unary_union(dom)); print('wierzcholki',len(__import__('shapely').get_coordinates(BU)),len(__import__('shapely').get_coordinates(DO)),flush=True)
tarcza=unary_union([Polygon(q.exterior) for q in parts(G['pierscien'],50)]); wyspa=unary_union([q.centroid.buffer(6.2,quad_segs=12) for q in parts(tarcza)]); tarcza=unary_union([q.centroid.buffer(8.6,quad_segs=12) for q in parts(tarcza)])
print('ronda',[(round(q.centroid.x),round(q.centroid.y),round((q.area/3.1416)**.5,1)) for q in parts(tarcza)])
C={}
J=U([G['jezdnia'],G['linie']],.2).difference(G['bialy']).difference(tarcza)
J=J.buffer(-.4,quad_segs=4).buffer(.4,quad_segs=4).simplify(.02)
J=J.union(LineString([(66.5,-119.5),(79.5,-126)]).buffer(2.7,cap_style=2).difference(tarcza))   # w SketchUp brakuje 3 m jezdni miedzy rondem a ulica do domow
raw=G['chodnik']; ax=lambda y:.18744*y-27.418; raw=raw.union(LineString([(ax(-349),-349),(ax(-395),-395)]).buffer(1.3,cap_style=2))   # dojscie do kladki
Jall=J
def cut(g,mn=1.): return unary_union([q for q in parts(snap(g).buffer(-.05).buffer(.05),mn)])
zones1=P1.buffer(.02)
J=J.union(tarcza).buffer(5,quad_segs=6).buffer(-5,quad_segs=6).union(J).difference(tarcza).simplify(.02)   # luki R=5 m na skrzyzowaniach
J=cut(J.intersection(S).difference(zones1).difference(BU),4)
J=J.union(tarcza.buffer(.01).intersection(J.buffer(.0)))
KR=.18
kraw=J.buffer(KR,quad_segs=3).difference(J).difference(tarcza).intersection(S)
used=unary_union([J,tarcza,kraw]); C['jezdnia']=J
C['pierscien']=tarcza.difference(wyspa.buffer(KR)); C['wyspa']=wyspa; kraw=unary_union([kraw,wyspa.buffer(KR).difference(wyspa)])
ch_=cut(unary_union([raw,G['bialy']]).intersection(S).difference(used).difference(zones1.difference(LineString([(ax(-349),-349),(ax(-395),-395)]).buffer(1.3,cap_style=2))).difference(BU).difference(DO)); C['chodnik']=ch_; used=used.union(ch_)
b_n=cut(G['boisko_n'].difference(used)); b_c=cut(G['boisko_cz'].difference(b_n).difference(used)); C['boisko_n']=b_n; C['boisko_cz']=b_c; used=unary_union([used,b_n,b_c])
pd=cut(G['podworze'].union(plac).intersection(P1).difference(used).difference(DO.buffer(.1))); C['podworze']=pd; used=used.union(pd)
op=cut(unary_union([BU.buffer(1.5,join_style=2),DO.buffer(.6,join_style=2)]).intersection(S).difference(used).difference(BU).difference(DO),.5); C['opaska']=op; used=used.union(op)
# granice dzialek: waskie obrzeze
gr=unary_union([g.exterior.buffer(.12,cap_style=2,join_style=2) for n,_,g in plots if n!='ZL8']).intersection(P1.buffer(.05)); gr=cut(gr.difference(used).difference(BU).difference(DO),.2); C['obrzeze']=gr
C['kraweznik']=snap(kraw.difference(BU)); used=unary_union([used,gr,C['kraweznik']])
las=unary_union([Z['9ZL'],Z['10ZL']]); las=unary_union([loc(las)]+[g for n,_,g in plots if n=='ZL8']).intersection(S)
C['trawa']=snap(S.difference(used).difference(BU.buffer(-.4)).difference(DO.buffer(-.4)))
# oznakowanie
lin=[]
from shapely.ops import substring; from shapely.prepared import prep
for p in K['linie']:   # os jezdni to dwa paski po 15 cm: oba dziele tak samo
    for q in parts(p,1):
        c=list(q.exterior.coords)[:-1]; n=len(c); i,j=max(((a,b) for a in range(n) for b in range(a)),key=lambda t:math.dist(c[t[0]],c[t[1]])); l=LineString(c[j:i+1]) if i>j else None
        if l is None: continue
        l=max((l.offset_curve(o) for o in (.075,-.075)),key=lambda t:t.intersection(q).length)
        if l.geom_type!='LineString': continue
        if l.coords[0]>l.coords[-1]: l=l.reverse()
        s=1.
        while s+3<l.length: lin.append(substring(l,s,s+3).buffer(.1,cap_style=2)); s+=6
ov=[q for q in parts(raw.intersection(Jall),3) if q.area<7]; pas=[]
done=set()
for i,a in enumerate(ov):
    if i in done: continue
    c=[(a.centroid.distance(b.centroid),k) for k,b in enumerate(ov) if k!=i and k not in done and 3<a.centroid.distance(b.centroid)<11]
    if not c: continue
    k=min(c)[1]; done|={i,k}; p,q=np.array(a.centroid.coords[0]),np.array(ov[k].centroid.coords[0]); u=(q-p)/np.linalg.norm(q-p); v=np.array([-u[1],u[0]]); m=(p+q)/2
    for t in np.arange(-6,6.1,1.0): pas.append(Polygon([tuple(m+u*(t+a_)+v*b_) for a_,b_ in((-.25,-1.3),(.25,-1.3),(.25,1.3),(-.25,1.3))]))
JC=prep(J.buffer(.02)); pas=[q for q in pas if JC.contains(q)]
JB=J.buffer(-.1); print('kreski',len(lin),'pasy',len(pas),flush=True)
C['znaki']=snap(unary_union(lin).intersection(JB).difference(unary_union(pas).buffer(1) if pas else Polygon()).union(unary_union(pas)))
C['trawa_las']=C['trawa'].intersection(las); C['trawa']=C['trawa'].difference(las)
for k,g in C.items(): print(k,round(g.area),len(parts(g)))
cov=unary_union([v for k,v in C.items() if k!='znaki']).union(BU).union(DO); print('teren',round(S.area),'dziury',round(S.difference(cov.buffer(.02)).area,1)); ks=[k for k in C if k!='znaki']; print('nakladki',[(a,b,round(C[a].intersection(C[b]).area,1)) for i,a in enumerate(ks) for b in ks[:i] if C[a].intersection(C[b]).area>1])
for n,k,g in road: print('dz. drogowa',n,k,round(g.area),{c:round(100*C[c].intersection(g).area/g.area) for c in C if C[c].intersection(g).area>9})
print('jezdnie+chodniki na dzialkach budowlanych',round(J.union(ch_).intersection(P1).area,1),'| poza dz. drogowymi w etapie I (poza granica planu etapu II) - ulice etapu II',round(J.difference(R1).area))
pickle.dump(dict(C=C,S=S,BU=BU,DO=DO,bud=bud,dom=dom,dom_sk=dom_sk,road=road,plots=plots,las=las),open('ulice2.pkl','wb'))
from rys import rys
kol=dict(trawa=(200,215,165),trawa_las=(110,150,90),jezdnia=(95,97,100),pierscien=(225,205,150),wyspa=(120,170,90),chodnik=(235,215,190),boisko_n=(80,140,200),boisko_cz=(200,90,80),podworze=(215,200,170),opaska=(225,225,220),obrzeze=(150,110,70),kraweznik=(255,255,255),znaki=(255,255,255))
A=[(C[k],kol[k]) for k in kol]+[(BU,(170,170,180)),(DO,(190,120,100))]
rys(A,[(S,(0,0,0),2)]+[(g,(220,0,0),1) for *_,g in road],'u2.png'); rys(A,[(g,(220,0,0),1) for *_,g in road],'u2a.png',(-20,-300,230,-100),7); rys(A,[],'u2b.png',(-330,-60,-150,130),8)
