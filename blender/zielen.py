# Zielen: istniejaca (las, zadrzewienia, trzciny) osobno od projektowanej (drzewa ozdobne, rabaty, dachy zielone, zywoploty dzialek z domami).
# Po rekobj.py. Zapisuje zielen.npz (siatka z kolorami), a drzewa, krzewy i trzciny do scena_nowa.json i drzewa3.json
import pickle,json,math,numpy as np,shapely
from shapely.geometry import Point,LineString,Polygon,box
from shapely.ops import unary_union
from shapely.prepared import prep
from scipy import ndimage as ndi
from scipy.spatial import cKDTree
D=pickle.load(open('ulice5.pkl','rb')); C,R,S,Q,LAS=D['C'],D['R'],D['S'],D['ruch'],D['las']; BUD=D['BU'].union(D['DO']); P=np.load('teren_proj.npy'); T0=np.load('teren.npy'); sc=json.load(open('scena_nowa.json')); B=json.load(open('scena2.json'))['buildings']; rng=np.random.default_rng(12)
bil=lambda A,x,y: ndi.map_coordinates(A,[675-np.asarray(y,float)-.5,np.asarray(x,float)+700-.5],order=1,mode='nearest')
f=lambda g,a=0:[q for q in getattr(g,'geoms',[g]) if q.geom_type=='Polygon' and q.area>a]
szum=[ndi.gaussian_filter(rng.normal(size=(1350,1400)),s) for s in(1.6,4,9)]; szum=[a/a.std() for a in szum]
V,F,K=[],[],[]; n=0
def dodaj(v,t,k):
    global n; V.append(np.asarray(v,float)); F.append(np.asarray(t,int)+n); K.append(np.clip(k,0,1)*np.ones((len(v),3))); n+=len(v)
def plat(g,z,kol,o=3.):                       # powierzchnia pocieta na oczka o; kolor liczony w wierzcholkach
    for q in f(g,.05):
        x0,y0,x1,y1=q.bounds; X=np.arange(math.floor(x0/o)*o,x1+o,o); Y=np.arange(math.floor(y0/o)*o,y1+o,o); c=np.array([box(a,b,a+o,b+o) for a in X for b in Y]); c=c[shapely.intersects(c,q)]
        pc=shapely.get_parts(shapely.intersection(c,q)); pc=pc[(shapely.get_type_id(pc)==3)&(shapely.area(pc)>.004)]; t=shapely.get_parts(shapely.constrained_delaunay_triangles(pc)); t=t[shapely.area(t)>1e-4]
        k=shapely.get_coordinates(t).reshape(-1,4,2)[:,:3]; cr=(k[:,1,0]-k[:,0,0])*(k[:,2,1]-k[:,0,1])-(k[:,1,1]-k[:,0,1])*(k[:,2,0]-k[:,0,0]); k[cr<0]=k[cr<0][:,::-1]
        u,i=np.unique(np.round(k.reshape(-1,2),2),axis=0,return_inverse=True); dodaj(np.c_[u,z(u) if callable(z) else np.full(len(u),z)],i.reshape(-1,3),kol(u) if callable(kol) else np.tile(kol,(len(u),1)))
def scianka(r,z0,z1,k,zew=True):               # pionowa scianka wzdluz pierscienia
    c=np.array(r.coords); c=c if r.is_ccw==zew else c[::-1]; m=len(c); v=np.r_[np.c_[c,np.full(m,z0)],np.c_[c,np.full(m,z1)]]; dodaj(v,[t for i in range(m-1) for t in((i,i+1,m+i+1),(i,m+i+1,m+i))],k)
KR=[]                                          # krzewy: x,y,z,srednica,rodzaj (odcien zieleni 0-5; 4 to trawa ozdobna)
DP=[]                                          # drzewa projektowane: x,y,z,h,rodzaj (0 kulista,1 kolumnowa,2 rozlozysta,3 brzoza)
def losuj(g,odst,ile=9999):                    # punkty co najmniej odst od siebie
    out=[]
    if g.is_empty: return out
    x0,y0,x1,y1=g.bounds; pg=prep(g)
    for x,y in rng.uniform((x0,y0),(x1,y1),(int(min(4000,6*(x1-x0)*(y1-y0)/odst**2)),2)):
        if len(out)>=ile: break
        if pg.contains(Point(x,y)) and all((x-a)**2+(y-b)**2>odst**2 for a,b in out): out.append((x,y))
    return out
def blob(x,y,r,e=.75):
    a=np.arange(0,2*math.pi,.45); fi=rng.uniform(0,3); w=r*(1+.13*np.sin(2*a+fi)+.09*np.sin(3*a+2*fi)); X,Y=w*np.cos(a),w*e*np.sin(a); return Polygon(np.c_[x+X*math.cos(fi)-Y*math.sin(fi),y+X*math.sin(fi)+Y*math.cos(fi)])
# ================= dachy zielone nad parkingami i cokolami
SED=np.array([(.13,.24,.05),(.22,.34,.07),(.27,.40,.10),(.07,.16,.04)])   # rozchodniki w czterech odcieniach zieleni
def sedum(u):
    a,b,c=(bil(s,u[:,0],u[:,1]) for s in szum); w=np.stack([np.ones(len(u))*.9,np.clip(b+.3,0,2),np.clip(c-.3,0,2)*.6,np.clip(b*.6-c*.9-.9,0,2)*.6],1)**1.5; w/=w.sum(1)[:,None]; return (w@SED)*(1+.09*a)[:,None]
ZW,PLY,GLE,BIAL=(.42,.40,.36),(.50,.46,.39),(.08,.17,.04),(.80,.79,.76); pow_=0; nadb=lambda b,k:unary_union([Polygon(p).buffer(0) for p in b['floors'][k]['slab']])
for i,b in enumerate(B):
    if not(b['green0'] or b['zone']=='7KS'): continue
    r=nadb(b,-1); zt=b['floors'][-1]['z1']+.12; na=[g for j,y in enumerate(B) if j!=i and y['floors'][-1]['z1']>zt+1 and (g:=nadb(y,0)).intersects(r)]; bu=unary_union(na).buffer(.02) if na else Polygon()
    for q in f(r):                              # attyka
        w=q.buffer(-.35,join_style='mitre'); a=q.difference(w).difference(bu)
        plat(a,zt+.55,BIAL,9)
        for g in f(a): scianka(g.exterior,zt-.02,zt+.55,BIAL); [scianka(h,zt,zt+.55,BIAL,False) for h in g.interiors]
    wol=r.buffer(-.35,join_style='mitre').difference(bu); zwir=wol.difference(r.buffer(-1.)); sr=wol.difference(zwir)
    if b['zone']=='7KS':                        # niedostepny dach ekstensywny: szerokie pasy roslin i zwirowe przejscia serwisowe
        q=np.array(r.minimum_rotated_rectangle.exterior.coords); e=max((q[1]-q[0],q[2]-q[1]),key=np.linalg.norm); L_=np.linalg.norm(e); e/=L_; w=np.array([-e[1],e[0]]); m=np.array(r.centroid.coords[0]); sz=unary_union([LineString([m+e*s-w*60,m+e*s+w*60]).buffer(.4) for s in(-L_/6,L_/6)]+[LineString([m-e*60,m+e*60]).buffer(.4)]).intersection(sr); kl=Polygon()
    else:
        sz=bu.buffer(1.7).intersection(sr); ce=[np.array(g.centroid.coords[0]) for g in na]; pol=[0]; res=list(range(1,len(ce)))
        while res: k,l=min(((k,l) for k in pol for l in res),key=lambda t:np.linalg.norm(ce[t[0]]-ce[t[1]])); sz=sz.union(LineString([ce[k],ce[l]]).buffer(.9)); pol.append(l); res.remove(l)
        if b['name']=='podium': g=r.buffer(-6.5).simplify(.2); sz=unary_union([sz]+[q.exterior.buffer(.85) for q in f(g,100)])
        sz=sz.intersection(sr); kl=unary_union([blob(x,y,rng.uniform(2.6,4.6)) for x,y in losuj(sr.difference(sz.buffer(1.5)).buffer(-1.6),9.5)]).intersection(sr.difference(sz.buffer(.35))) if True else 0
    veg=sr.difference(sz).difference(kl); plat(zwir,zt+.05,ZW,9); plat(sz,zt+.09,PLY,9); plat(veg,zt+.12,sedum); pow_+=veg.area+kl.area
    for g in f(kl,2):                           # wyzsze klomby z krzewami i malymi drzewami
        plat(g,zt+.42,lambda u:np.array(GLE)*(1+.12*bil(szum[0],u[:,0],u[:,1]))[:,None],2); scianka(g.exterior,zt+.1,zt+.42,(.50,.46,.39)); rodz=rng.permutation([0,1,2,3,4,5])[:3]
        for x,y in losuj(g.buffer(-.55),1.25): KR.append((x,y,zt+.4,rng.uniform(.9,1.6),rodz[int(rng.integers(3))]))
        if g.area>17 and g.centroid.distance(bu)>3.2: DP.append((*g.centroid.coords[0],zt+.42,rng.uniform(3.4,4.8),int(rng.choice([0,2,2,3]))))
print('dachy zielone: rosliny m2',round(pow_))
# ================= zywoploty przy plotach dzialek z domami
G=[max(f(g),key=lambda q:q.area) for *_,g in Q['dz']]; bra=[(np.array(a),np.array(t)) for _,a,t,_ in Q['bramy']]; wj=unary_union([LineString([a-t*2.7,a+t*2.7]).buffer(2.2,cap_style='flat') for a,t in bra]); zak=unary_union([D['DO'].buffer(.9),D['BU'].buffer(.9),C['podworze'].buffer(.55),C['opaska'].buffer(.5),C['chodnik'].buffer(.5),wj]); bm=shapely.MultiPoint([a for a,_ in bra]); ul=unary_union([Q['Jp'],C['chodnik']])
KZ=[(.12,.23,.045),(.16,.28,.06),(.09,.19,.055),(.15,.26,.05)]; ZY=[]; dl=0
for nr,g in enumerate(G):
    l=g.buffer(-.78,join_style='mitre').exterior.difference(zak); l=l.difference(unary_union(ZY).buffer(1.75)) if ZY else l; l=shapely.ops.linemerge(l) if l.geom_type=='MultiLineString' else l; kol=np.array(KZ[nr%4])
    for q in list(getattr(l,'geoms',[l])):
        if q.geom_type!='LineString' or q.length<1.5: continue
        ZY.append(q); dl+=q.length; zam=q.is_ring; m=max(2,round(q.length/.9)); c=np.array([q.interpolate(t/m,normalized=True).coords[0] for t in range(m+1)]); t=np.gradient(c,axis=0); t/=np.maximum(np.linalg.norm(t,axis=1),1e-6)[:,None]; w=np.c_[-t[:,1],t[:,0]]; z0=bil(P,c[:,0],c[:,1]); pt=shapely.points(c)
        h=np.where(shapely.distance(pt,ul)<3.2,1.6,1.95); h=np.where(shapely.distance(pt,bm)<6,1.0,h); h=ndi.uniform_filter1d(h,3)+rng.uniform(-.07,.07,len(c)); s=.47+rng.uniform(-.045,.045,(len(c),2))
        pr=[(1.,0,.0,.5),(1.08,0,.55,.85),(.86,0,1.,1.45),(-.86,1,1.,1.45),(-1.08,1,.55,.85),(-1.,1,0.,.5)]      # przekroj: szerokosc, strona, wysokosc, jasnosc
        v=np.stack([np.c_[c+w*(a*s[:,j])[:,None],z0-.05+h*e] for a,j,e,_ in pr],1); ja=np.array([p[3] for p in pr]); k=kol*ja[None,:,None]*(1+rng.uniform(-.13,.13,(len(c),6)))[...,None]; T=[]
        for i in range(len(c)-1):
            for j in range(5): a,b_=6*i+j,6*(i+1)+j; T+=[(a,a+1,b_+1),(a,b_+1,b_)]
        for o,e in((0,1),(6*(len(c)-1),-1)): T+=[(o,o+j,o+j+1)[::e] for j in range(1,5)]
        dodaj(v.reshape(-1,3),T,k.reshape(-1,3))
zy=unary_union(ZY); print('zywoploty m',round(dl),'min od domu %.2f'%zy.distance(D['DO']),'od wjazdu %.1f'%zy.distance(bm))
# ================= drzewa istniejace i projektowane
now=np.array(sc['treesNow']).reshape(-1,4); pl=np.array(sc['treesPlan']).reshape(-1,4); pt=shapely.points(pl[:,:2]); d,_=cKDTree(now[:,:2]).query(pl[:,:2]); wS=shapely.contains(S,pt); wL=shapely.contains(LAS,pt); dach=pl[:,2]>bil(P,pl[:,0],pl[:,1])+2
twarde=unary_union([C[k] for k in('jezdnia','chodnik','kraweznik','pierscien','podworze','opaska','zjazd')]).buffer(1.2); ZO=pickle.load(open('zolcinska.pkl','rb')); twarde=twarde.union(unary_union([g for k,g in R.items() if k not in('laka','linie','trawnik')]).buffer(2.)).union(ZO['droga'].buffer(1.2)).union(ZO['lacznik'].buffer(1.5)).union(BUD.buffer(2.5)).union(zy.buffer(1.6)).union(unary_union([g.exterior for g in G]).buffer(1.3))
np_=shapely.points(now[:,:2]); ok=shapely.contains(LAS,np_)&~shapely.contains(twarde,np_); wl=now[ok].copy(); wl[:,2]=bil(P,wl[:,0],wl[:,1])      # w lesie dokladnie te drzewa, ktore rosna dzis
zost=(d<.3)&~wL&~dach&~shapely.contains(zy.buffer(1.6),pt); IST=np.r_[pl[~wS],pl[zost&wS],wl]; pro=pl[wS&~wL&~zost&~dach]; pro=pro[shapely.distance(zy,shapely.points(pro[:,:2]))>1.7]
wd=unary_union(G)
for x,y,z,h in pro:
    p=Point(x,y); s=float(bil(szum[2],[x],[y])[0]); ogr=wd.contains(p); DP.append((x,y,z,min(h,5.5) if ogr else h*1.12,int(rng.choice([0,2,2,3])) if ogr else (1 if BUD.distance(p)<4.5 else 2 if s>.9 else 3 if s<-.6 else 0)))
print('las: drzew dzis',int(shapely.contains(LAS,np_).sum()),'zostaje',len(wl),'| istniejace w koncepcji',len(IST),'projektowane',len(DP),'w tym na dachach',sum(q[2]>bil(P,[q[0]],[q[1]])[0]+2 for q in DP))
# dolesienie: puste miejsca w granicach lasu uzupelnia mlody drzewostan (projektowany)
wt=cKDTree(IST[:,:2]); luki=[q for q in losuj(LAS.difference(twarde.buffer(.8)).buffer(-1.5),6.5) if wt.query(q)[0]>7.5]; DP+=[(x,y,float(bil(P,[x],[y])[0]),rng.uniform(6,9.5),int(rng.choice([0,0,3]))) for x,y in luki]; print('dolesienie',len(luki))
# ================= rabaty projektowane na trawnikach
wolne=C['trawa'].difference(twarde.buffer(-.4)).difference(LAS).difference(zy.buffer(1)); rab=[]; dpt=[q for q in DP if not LAS.contains(Point(q[:2])) and q[2]<bil(P,[q[0]],[q[1]])[0]+2]
for x,y,*_ in dpt:
    if rng.random()<.62: rab.append(blob(x+rng.uniform(-.6,.6),y+rng.uniform(-.6,.6),rng.uniform(1.8,3.1)))
pas=BUD.buffer(4.3).difference(BUD.buffer(2.9)).difference(wd); rab+= [g for g in f(pas.intersection(C['trawa']).difference(twarde.buffer(-1.)),1) ]    # pas bylin wzdluz elewacji
rb=unary_union(rab).intersection(wolne.union(pas.intersection(C['trawa']))).buffer(-.12).buffer(.12); rb=unary_union(f(rb,2))
plat(rb,lambda u:bil(P,u[:,0],u[:,1])+.07,lambda u:np.array((.10,.20,.045))*(1+.15*bil(szum[0],u[:,0],u[:,1]))[:,None],7)
for g in f(rb): 
    rodz=rng.permutation(6)[:3]
    for x,y in losuj(g.buffer(-.35),1.7 if g.area<60 else 2.1): KR.append((x,y,float(bil(P,[x],[y])[0])+.04,rng.uniform(.8,1.5),rodz[int(rng.integers(3))]))
print('rabaty m2',round(rb.area),'krzewy',len(KR))
# ================= podszyt lasu i trzciny nad zalewem (istniejace, widoczne takze dzis)
pods=losuj(LAS.difference(twarde).buffer(-1),6.5,900); KI=[(x,y,float(bil(P,[x],[y])[0]),rng.uniform(1.3,2.6),6) for x,y in pods]
brzeg=ndi.distance_transform_edt(ndi.binary_opening(T0>.05,iterations=2)); yy,xx=np.where((T0>.05)&(T0<.8)&(brzeg<16)); x=xx-700+rng.uniform(0,1,len(xx)); y=675-yy-rng.uniform(0,1,len(xx)); d=bil(szum[2],x,y); D1=S.buffer(170); kl_=LineString([(.18744*q-27.418,q) for q in(-380,-675)]).buffer(3); mo=json.load(open('marina.json')); mo=unary_union([Polygon(p).buffer(1.5) for p,*_ in mo['plyty']])
ok=np.where((d>-.4)&(rng.random(len(x))<.3))[0]; p=shapely.points(x[ok],y[ok]); m=shapely.contains(D1,p)&~shapely.contains(S.buffer(5),p)&~shapely.contains(kl_.union(mo),p); ok=ok[m]; ok=rng.permutation(ok)[:2600]; TR=np.c_[x[ok],y[ok],bil(T0,x[ok],y[ok])-.05,rng.uniform(1.9,3.2,len(ok))]
print('podszyt',len(KI),'trzciny',len(TR))
KR+=[tuple(q) for q in json.load(open('fasady.json'))['krzewy']]      # ogrody na tarasach falowca
r=lambda a,q=1:[round(float(v),q) for t in a for v in t]
sc.update(treesPlan=r(IST),treesNew=r(DP),shrubs=r(KR,2),undergrowth=r(KI),reeds=r(TR,2)); json.dump(sc,open('scena_nowa.json','w'),separators=(',',':')); json.dump(dict(pro=IST.tolist(),nowe=[list(map(float,q)) for q in DP],krzewy=[list(map(float,q)) for q in KR+KI]),open('drzewa3.json','w'))
np.savez('zielen.npz',v=np.concatenate(V).astype(np.float32),f=np.concatenate(F),c=np.concatenate(K).astype(np.float32)); print('trojkaty',sum(map(len,F)),'wierzcholki',n)
