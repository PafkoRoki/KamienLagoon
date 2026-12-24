# Powierzchnie z ulice.py -> siatki 3D ulozone na terenie + tekstura samych trawnikow + drzewa bez kolizji z ulicami
import json,pickle,shapely,numpy as np,warnings; warnings.filterwarnings('ignore')
from shapely.geometry import Polygon,box,Point
from shapely.prepared import prep
from shapely import affinity
from shapely.ops import unary_union
from scipy import ndimage as ndi
from PIL import Image,ImageDraw
D=pickle.load(open('ulice5.pkl','rb')); C,S,BU,DO=D['C'],D['S'],D['BU'],D['DO']; T0=np.load('teren.npy'); sc=json.load(open('scena2.json'))
def parts(g,a=0): return [q for q in (g.geoms if hasattr(g,'geoms') else [g]) if q.geom_type=='Polygon' and q.area>a]
def raster(g):
    m=Image.new('L',(1400,1350),0); d=ImageDraw.Draw(m)
    for q in parts(g):
        d.polygon([(x+700,675-y) for x,y in q.exterior.coords],fill=1)
        for i in q.interiors: d.polygon([(x+700,675-y) for x,y in i.coords],fill=0)
    return np.array(m)>0
# --- niwelacja: gladki teren pod zabudowa, przy granicy dzialek schodzi do istniejacego
G=np.maximum(ndi.gaussian_filter(T0,3),1.5); ins=raster(S)
for b in sc['buildings']:
    if b['lo'] is not None: G[raster(Polygon(b['floors'][0]['slab'][0]).buffer(1.5))]=b['floors'][0]['z0']-.05
for h,g in zip(json.load(open('scena2_sketchup.json'))['houses'],D['dom_sk']):
    z=sorted(p[2] for _,f in h['faces'] for p in f); lo=[q for q in z if q>z[0]+.3]; G[raster(g.buffer(1.5))]=lo[0] if lo and lo[0]<z[0]+3 and lo[0]>=1.4 else G[raster(g)].mean()
# niweleta ulic: wygladzona wzdluz pasa drogowego, z lagodnym przejsciem w trawniki
jz=raster(unary_union([C['jezdnia'],C['pierscien'],C['wyspa']])); pas=jz.astype(float); G=ndi.gaussian_filter(G,3); N=G.copy()
for _ in range(6): N=ndi.gaussian_filter(N*pas,11)/np.maximum(ndi.gaussian_filter(pas,11),1e-6)
wj=np.clip(1-(ndi.distance_transform_edt(~jz)-3)/9,0,1); wj=wj*wj*(3-2*wj); G=G*(1-wj)+N*wj; wg=np.clip(ndi.distance_transform_edt(ins)/12,0,1); las=raster(D['las']); wg=wg*np.maximum(ndi.gaussian_filter((~las).astype(float),4),wj)
P=T0*(1-wg)+G*wg; R=D['R']
# boiska i place: poziome plyty z lagodnym przejsciem w teren
for g in [q for k in(('sport_zc','sport_z'),('sport_nc','sport_n'),('sport_pc','sport_p'),('plac','woda_z','kora','piasek')) for q in parts(unary_union([R[a] for a in k]).buffer(.05),30)]:
    m=raster(g.buffer(1)); w=np.clip(1-ndi.distance_transform_edt(~m)/4,0,1); P=P*(1-w)+P[m].mean()*w
np.save('teren_proj.npy',P)
gy,gx=np.gradient(ndi.gaussian_filter(P,2)); sl=100*np.hypot(gx,gy)[raster(C['jezdnia'])]; yy,xx=np.where(raster(C['jezdnia'])); k=np.argsort(-sl)[:400:80]; print('najstromsze',[(int(xx[i]-700),int(675-yy[i]),round(sl[i],1)) for i in k]); print('spadki jezdni w proc.: srednio %.1f, 95%% powierzchni do %.1f, max %.1f'%(sl.mean(),np.percentile(sl,95),sl.max()))
def bil(A,x,y): return ndi.map_coordinates(A,[675-np.asarray(y)-.5,np.asarray(x)+700-.5],order=1,mode='nearest')
# --- oczka 7 m wspolne dla wszystkich warstw, wiec krawedzie sie schodza
X=np.append(np.arange(-700,700,7),700.); Y=np.append(np.arange(-675,675,7),675.)
cells=np.array([box(a,b,c,d) for a,c in zip(X,X[1:]) for b,d in zip(Y,Y[1:])]); tree=shapely.STRtree(cells)
def tris(g):
    out=[]
    for q in parts(g,.01):
        c=cells[tree.query(q,predicate='intersects')]; pc=shapely.get_parts(shapely.intersection(c,q)); pc=pc[(shapely.get_type_id(pc)==3)&(shapely.area(pc)>.002)]
        t=shapely.get_parts(shapely.constrained_delaunay_triangles(pc)); t=t[shapely.area(t)>1e-4]
        k=shapely.get_coordinates(t).reshape(-1,4,2)[:,:3]
        cr=(k[:,1,0]-k[:,0,0])*(k[:,2,1]-k[:,0,1])-(k[:,1,1]-k[:,0,1])*(k[:,2,0]-k[:,0,0]); k[cr<0]=k[cr<0][:,::-1]; out.append(k)
    return np.concatenate(out).reshape(-1,2)
def mesh(g,A,dz):
    p=np.round(tris(g),2); u,i=np.unique(p,axis=0,return_inverse=True); return np.c_[u,bil(A,u[:,0],u[:,1])+dz],i.reshape(-1,3)
def skirt(g,A,z1,z0):
    v,f=[],[]
    for q in parts(g,.01):
        for r in [q.exterior]+list(q.interiors):
            c=np.array(shapely.segmentize(r,7).coords)
            if not r.is_ccw if r is q.exterior else r.is_ccw: c=c[::-1]
            h=bil(A,c[:,0],c[:,1]); k=len(v)
            for (x,y),z in zip(c,h): v+=[(x,y,z+z1),(x,y,z+z0)]
            for i in range(len(c)-1): a=k+2*i; f+=[(a,a+1,a+3),(a,a+3,a+2)]
    return np.array(v),np.array(f)
def join(*m):
    v,f,n=[],[],0
    for a,b in m: v.append(a); f.append(b+n); n+=len(a)
    return np.concatenate(v),np.concatenate(f)
ZO=pickle.load(open('zolcinska.pkl','rb')); ZD,ZL=ZO['droga'],ZO['lacznik']   # ul. Zolcinska i polaczenia
lawn=C['trawa'].union(C['trawa_las']).difference(ZD).difference(ZL); M={}
M['trawnik']=join(mesh(lawn,P,0),skirt(S,P,0,-.8))
M['jezdnia']=mesh(C['jezdnia'],P,-.12); M['lacznik']=mesh(ZL,P,-.06); M['zolcinska']=mesh(ZD,P,0)
M['zjazd']=join(mesh(C['zjazd'],P,-.02),skirt(C['zjazd'],P,-.02,-.16))
M['znaki']=mesh(C['znaki'],P,-.09)
M['kraweznik']=join(mesh(C['kraweznik'],P,.03),skirt(C['kraweznik'],P,.03,-.16))
M['chodnik']=join(mesh(C['chodnik'],P,0),mesh(C['azyl'],P,-.1)); M['opaska']=mesh(C['opaska'],P,0); M['podworze']=mesh(C['podworze'],P,0)
M['pierscien']=join(mesh(C['pierscien'],P,-.02),skirt(C['pierscien'],P,-.02,-.14)); M['wyspa']=mesh(C['wyspa'],P,.03)
M['faktura']=join(mesh(C['faktura'],P,.012),mesh(C['fakt_azyl'],P,-.085)); M['rabata']=mesh(C['rabata'],P,.03)
M['obrzeze']=join(mesh(C['obrzeze'],P,.06),skirt(C['obrzeze'],P,.06,-.05))
RK=dict(linie=(.88,.88,.85),woda_z=(.2,.45,.55),deska=(.4,.25,.13),sport_zc=(.075,.2,.1),sport_z=(.4,.17,.1),sport_nc=(.07,.17,.29),sport_n=(.16,.28,.4),sport_pc=(.5,.17,.07),sport_p=(.6,.3,.15),plac=(.62,.56,.46),piasek=(.74,.59,.36),ogrod=(.15,.24,.07),trawnik=(.3,.44,.12),kora=(.42,.31,.18),sciezka=(.55,.45,.3),laka=(.24,.36,.10))   # kolory liniowe
rv,rf,rc,n=[],[],[],0
for k,g in R.items():
    if g.is_empty: continue
    a,b=mesh(g.difference(R['linie']) if k.startswith('sport') else g,P,.05 if k=='deska' else .03); a,b=(join((a,b),skirt(g,P,.05,-.1)) if k=='deska' else (a,b)); rv.append(a); rf.append(b+n); n+=len(a); rc.append(np.tile(RK[k],(len(a),1))*(1+np.random.default_rng(1).uniform(-.05,.05,(len(a),1))*(k in('piasek','trawnik','laka','kora'))))
M['rekreacja_teren']=(np.concatenate(rv),np.concatenate(rf)); np.save('rek_kol.npy',np.concatenate(rc))
world=box(-700,-675,700,675); M['teren']=mesh(world.difference(S).difference(ZD).difference(ZL),T0,0); M['teren_srodek']=mesh(S.difference(ZD),T0,0); M['teren_lacznik']=mesh(ZL.difference(S),T0,0)
np.savez('siatki.npz',**{k+'_'+a:x for k,m in M.items() for a,x in zip('vf',m)})
print({k:len(m[1]) for k,m in M.items()},'razem',sum(len(m[1]) for m in M.values()))
# --- tekstura: tylko zielen, dzialki lekko roznia sie odcieniem
import os,shutil
if not os.path.exists('tex_projekt_stara.png'): shutil.copy('tex_projekt.png','tex_projekt_stara.png')
im=Image.open('tex_projekt_stara.png').convert('RGB'); Q=2; rng=np.random.default_rng(3)
def fill(g,c):
    m=Image.new('L',im.size,0); d=ImageDraw.Draw(m)
    for q in parts(g):
        d.polygon([((x+700)*Q,(675-y)*Q) for x,y in q.exterior.coords],fill=255)
        for i in q.interiors: d.polygon([((x+700)*Q,(675-y)*Q) for x,y in i.coords],fill=0)
    im.paste(tuple(int(v) for v in c),(0,0),m); return m
from ulice_strefy import dev
hard=S.difference(lawn); area=dev.union(hard.buffer(2)).intersection(S).difference(D['las'].difference(hard.buffer(1)))
stare=box(-125,-112,5,12).intersection(D['las']).intersection(S)
base=np.array([138,170,88])   # swiezy trawnik projektowany; las zostaje na ciemniejszej ortofotomapie
mk=np.array(fill(area,base))
for n,k,g in D['plots']:
    if n!='ZL8': fill(g.intersection(area),base+rng.uniform(-9,9)+rng.uniform(-3,3,3))
for *_,g in D['road']: fill(g.intersection(area),base*.93)
mk=np.maximum(mk,np.array(fill(stare,base*np.array([.8,.86,.74])))); a=np.asarray(im).astype(float); nz=sum(ndi.gaussian_filter(rng.normal(size=mk.shape),s)*s*k for s,k in((.8,7),(3,9),(14,10)))[...,None]*np.array([1,1,.8]); las_=np.array(Image.fromarray(raster(D['las'].intersection(S)).astype('uint8')*255).resize(im.size)); lw=ndi.gaussian_filter((las_>0).astype(float),4)[...,None]*(mk[...,None]==0); a=a*(1-lw*(1-np.array([.72,.70,.70]))); a=np.where(mk[...,None]>0,a+nz,a)
im=Image.fromarray(np.clip(a,0,255).astype('uint8')); im.save('tex_projekt.png')
# --- drzewa: na nowym terenie i poza nawierzchniami
R=r'E:\RDB.page\1.00 WEB PAFKO\KamienLagoon\src\assets\model\scena.json'; js=json.load(open('scena_strona.json')) if os.path.exists('scena_strona.json') else json.load(open(R)); json.dump(js,open('scena_strona.json','w'))
hz=prep(unary:=shapely.unary_union([C[k] for k in('jezdnia','chodnik','kraweznik','pierscien','podworze','opaska','rabata','zjazd')]).buffer(1.2)); pS=prep(S); out=[]; rm=0; mv=0
t=np.array(js['treesPlan']).reshape(-1,4)
for (x,y,z,h),gp,g0 in zip(t,bil(P,t[:,0],t[:,1]),bil(T0,t[:,0],t[:,1])):
    if pS.contains(Point(x,y)):
        if z<max(g0,1.5)+2:
            if hz.contains(Point(x,y)): rm+=1; continue
            z=round(float(gp),1); mv+=1
    out+=[x,y,z,h]
# drzewa z jezdni ul. Zolcinskiej: istniejaca droga we wszystkich widokach, polaczenia tylko w koncepcji
zd=prep(ZD.buffer(1.2)); zl=prep(ZL.buffer(1.5)); n0=len(out); q=np.array(out).reshape(-1,4); out=[v for b in q if not(zd.contains(Point(b[0],b[1])) or zl.contains(Point(b[0],b[1]))) for v in b]
tn=np.array(js['treesNow']).reshape(-1,4); js['treesNow']=[round(float(v),1) for b in tn if not zd.contains(Point(b[0],b[1])) for v in b]; print('drzewa z Zolcinskiej: koncepcja',(n0-len(out))//4,'obecnie',len(tn)-len(js['treesNow'])//4)
js['road']=[[round(x,1),round(y,1),round(float(bil(P,[x],[y])[0]),1)] for x,y in shapely.segmentize(ZO['nazwa'],12).coords]
js['treesPlan']=[round(float(v),1) for v in out]; json.dump(js,open('scena_nowa.json','w'),separators=(',',':')); json.dump(dict(pro=np.array(out).reshape(-1,4).tolist()),open('drzewa3.json','w')); print('drzewa usuniete z nawierzchni',rm,'przestawione na nowy teren',mv)
