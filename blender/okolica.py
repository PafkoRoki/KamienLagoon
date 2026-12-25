# Otoczenie modelu: kolo o promieniu 1000 m wokol srodka makiety (rdzen 1400x1350 m zostaje bez zmian).
# Wejscie: okolica/nmt.pkl (wysokosci GUGiK co 8 m), okolica/orto.png (GUGiK, 0,5 m), osm.json i pomosty.json (OpenStreetMap).
# Wynik: okolica/geo.npz -> blender okolica_glb.py -> okolica.glb; okolica.json (drzewa, lodzie); tekstury terenu i odleglosci od brzegu.
import numpy as np,json,pickle,shapely,shapely.affinity,math; from PIL import Image,ImageFilter; from scipy import ndimage as ndi; from scipy.spatial import Delaunay
from shapely.geometry import Polygon,LineString,Point,box; from shapely.ops import unary_union; from pyproj import Transformer; from scipy.interpolate import LinearNDInterpolator
R=1000; rng=np.random.default_rng(11); D='okolica/'; W=pickle.load(open(D+'nmt.pkl','rb')); T0=np.load('teren.npy'); TP=np.load('teren_proj.npy')
tr=Transformer.from_crs(4326,2180,always_xy=True)
def loc(g): x,y=tr.transform([p['lon'] for p in g],[p['lat'] for p in g]); return np.c_[np.array(x)-222950,np.array(y)-687925]
el=lambda f:json.load(open(D+f,encoding='utf8'))['elements']
site=Polygon(json.load(open('scena2.json'))['site']); kolo=Point(0,0).buffer(R,quad_segs=60); rdzen=box(-700,-675,700,675)
# --- pomosty mariny
kl=lambda y:.18744*y-27.418
pom=[]; palce=[]
for e in el('pomosty.json'):
    if e['tags'].get('man_made')!='pier': continue
    a=loc(e['geometry']); closed=len(a)>3 and np.allclose(a[0],a[-1])
    g=Polygon(a).buffer(0) if closed else LineString(a).buffer(.35 if len(a)==2 else 1.,cap_style='flat')
    c=g.centroid
    if c.y>-560: continue                                  # tylko strona miasta
    if abs(c.x-kl(c.y))<5 and g.area>300 and g.bounds[3]>-500: continue     # sama kladka jest w modelu
    if closed and g.bounds[3]>-420: continue
    pom.append(g); 
    if len(a)==2: palce.append(a)
marina=unary_union([g.buffer(14) for g in pom]).buffer(6).buffer(-6)
print('pomosty',len(pom),'palce',len(palce),[tuple(round(v) for v in g.bounds) for g in pom if g.area>150])
# --- wysokosci 1 m na calym kwadracie 2000x2000 (wiersz 0 = polnoc)
P=np.array(list(W)); H=np.array(list(W.values())); f=LinearNDInterpolator(P,H); yy,xx=np.mgrid[0:2000,0:2000]; X=xx-999.5; Y=999.5-yy
h=f(np.c_[X.ravel(),Y.ravel()]).reshape(2000,2000); h=np.where(np.isnan(h),0,h); h=ndi.gaussian_filter(h,1.5)
im=Image.open(D+'orto.png').convert('RGB'); bl=np.asarray(im.filter(ImageFilter.GaussianBlur(5))).astype(float)[::2,::2]; lum=bl.mean(2)
w=(h<.3)&(lum<92)&(bl[...,1]-bl[...,2]<2); mm=shapely.contains_xy(marina,X,Y); w|=mm&(h<.55); w=ndi.binary_opening(w,iterations=3); w=ndi.binary_closing(w,iterations=3)
s=np.s_[325:1675,300:1700]; w[s]=T0<0; w[ndi.binary_dilation(w,iterations=6)&(h<.3)&(np.abs(X)>700)]=True
lab,n=ndi.label(w); sz=ndi.sum(w,lab,range(1,n+1)); w=np.isin(lab,[i+1 for i,q in enumerate(sz) if q>4000]); lad=~w; lab,n=ndi.label(lad); sz=ndi.sum(lad,lab,range(1,n+1)); w=~np.isin(lab,[i+1 for i,q in enumerate(sz) if q>1500]); w[s]=T0<0; w[mm&(Y>-676)&(Y<-560)]=True; w|=(X>-172)&(X<70)&(Y<-675)&(Y>-745)&(ndi.gaussian_filter(h,3)<.3)     # rzesa na wodzie przy nabrzezu
def brzeg(w): return ndi.gaussian_filter(ndi.distance_transform_edt(w),1.5)
wp=w.copy(); wp[s]=TP<0; wp[s]&=(T0<0)|(TP<0)
# w widoku koncepcji woda tylko tam, gdzie byla, oraz w nowej zatoczce; projektowane zaglebienia na terenie inwestycji nie sa woda
SM=shapely.contains_xy(site.buffer(1),X,Y); wp&=~SM|w; wp[mm&(Y>-676)&(Y<-560)]=True
for a,o in((wp,'woda-glebia.webp'),(w,'woda-glebia-obecna.webp')): Image.fromarray((255*np.sqrt(np.clip(brzeg(a)/80,0,1))).astype('uint8')).resize((1000,1000),Image.LANCZOS).save(D+o,quality=90,method=6)
sd=np.where(w,-ndi.distance_transform_edt(w),ndi.distance_transform_edt(~w)); 
# zespolenie z rdzeniem: roznica wysokosci na krawedzi wygasa na 70 m
ex,ey=np.clip(X,-699.5,699.5),np.clip(Y,-674.5,674.5); dk=np.hypot(X-ex,Y-ey); er,ec=(999.5-ey).round().astype(int),(ex+999.5).round().astype(int); TK=np.zeros((2000,2000)); TK[s]=T0
dl=np.where((TK>0)&(h>.1),TK-h,0); q=np.clip(1-dk/70,0,1); h0=h; h=h+np.where(w|(dk==0),0,dl[er,ec].clip(-1.5,1.5)*q*q*(3-2*q))
Z=np.where(sd<0,np.maximum(sd*.12,-2.5),np.minimum(np.maximum(h,.15),.02+sd*(.12+.08*np.clip(dk/70,0,1)))); Z[s]=T0; Z[mm&(Y>-676)&(Y<-560)]=-2.5
np.save(D+'z.npy',Z); zf=lambda x,y:ndi.map_coordinates(Z,[999.5-np.asarray(y,float),np.asarray(x,float)+999.5],order=1,mode='nearest')
# --- siatka terenu: brzeg rdzenia punkt w punkt, dalej siatka 8 m, na skraju okrag
V=np.load('siatki.npz')['teren_v']; b=V[(np.abs(np.abs(V[:,0])-700)<.01)|(np.abs(np.abs(V[:,1])-675)<.01)]; b=b[np.unique(b[:,:2].round(2),axis=0,return_index=True)[1]]
mz=(b[:,1]<-555)&(b[:,0]<-140)&(b[:,0]>-470); b=b.copy(); b[mz,2]=np.minimum(b[mz,2],zf(b[mz,0],b[mz,1]))      # tak samo jak w model2.py
g=np.arange(-R,R+1,8.); gx,gy=(q.ravel() for q in np.meshgrid(g,g)); m=(np.hypot(gx,gy)<R-5)&~((np.abs(gx)<704)&(np.abs(gy)<679)); gx,gy=gx[m],gy[m]
gw=zf(gx,gy)<=-2.45; keep=~gw|((np.round(gx/8)%4==0)&(np.round(gy/8)%4==0)); gx,gy=gx[keep],gy[keep]     # dno zalewu rzadziej
t=np.linspace(0,2*np.pi,720,endpoint=False); ox,oy=R*np.cos(t),R*np.sin(t)
Q=np.r_[b[:,:2],np.c_[gx,gy],np.c_[ox,oy]]; q=np.r_[b[:,2],zf(gx,gy),zf(ox*.999,oy*.999)]; F=Delaunay(Q).simplices; c=Q[F].mean(1); F=F[~((np.abs(c[:,0])<700)&(np.abs(c[:,1])<675))]
a,bb,cc=Q[F[:,0]],Q[F[:,1]],Q[F[:,2]]; cr=(bb[:,0]-a[:,0])*(cc[:,1]-a[:,1])-(bb[:,1]-a[:,1])*(cc[:,0]-a[:,0]); F=F[np.abs(cr)>1e-3]; cr=cr[np.abs(cr)>1e-3]; F[cr<0]=F[cr<0][:,::-1]
O=dict(teren_v=np.c_[Q,q],teren_f=F)
k=len(t); zt=np.maximum(q[-k:],0); O['cokol_v']=np.r_[np.c_[ox,oy,zt],np.c_[ox,oy,np.full(k,-14.)]]; i=np.arange(k); j=(i+1)%k; O['cokol_f']=np.r_[np.c_[i,i+k,j+k],np.c_[i,j+k,j]]
# wspolne normalne na styku obu siatek, zeby cieniowanie nie mialo krawedzi
G=ndi.gaussian_filter(Z,3); GY,GX=np.gradient(G); sm=lambda A:ndi.map_coordinates(A,[999.5-b[:,1],b[:,0]+999.5],order=1,mode='nearest'); nn=np.c_[-sm(GX),sm(GY),np.ones(len(b))]; nn/=np.linalg.norm(nn,axis=1,keepdims=True); SEAM=np.c_[b[:,:2].round(2),nn.round(3)]
# --- budynki
class S:
    def __init__(s): s.v=[];s.f=[];s.c=[]
    def tri(s,p,c): n=len(s.v); s.v+=p; s.c+=[c]*3; s.f.append((n,n+1,n+2))
    def sciany(s,g,z0,z1,c):
        for nr,r in enumerate([g.exterior,*g.interiors]):      # obrys lewoskretnie, dziedzince odwrotnie: sciany patrza na zewnatrz
            a=np.array(r.coords)
            if r.is_ccw!=(nr==0): a=a[::-1]
            for p,q in zip(a,a[1:]): s.tri([(*p,z0),(*q,z0),(*q,z1)],c); s.tri([(*p,z0),(*q,z1),(*p,z1)],c)
    def plat(s,g,zz,c):
        for t in shapely.constrained_delaunay_triangles(g).geoms:
            a=np.array(t.exterior.coords[:3])
            if not t.exterior.is_ccw: a=a[::-1]
            s.tri([(x,y,zz(x,y)) for x,y in a],c)
KZ=2.; B=S(); SC=(.86,.84,.79); DA=(.74,.70,.64); DP=(.80,.785,.745); BU=[]
KOR=np.asarray(im).astype(float); KOR=np.clip(255*np.clip((KOR/255-.06)*1.55,0,1)**.86*np.array([1.05,1.,.86]),0,255)
def barwa(g):          # kolor dachu ze zdjecia, przygaszony; (kolor liniowy, czy czerwony)
    x0,y0,x1,y1=g.bounds; xs,ys=np.meshgrid(np.arange(x0,x1,.5),np.arange(y0,y1,.5)); m=shapely.contains_xy(g,xs,ys); c=KOR[np.clip((1000-ys[m])*2,0,3999).astype(int),np.clip((xs[m]+1000)*2,0,3999).astype(int)]
    if len(c)<8: return DA,False
    red=((c[:,0]>1.14*c[:,1])&(c[:,0]>70)).mean()>.27; l=c.mean(1); c=c[l>=np.percentile(l,45)].mean(0); b=np.array([196,142,120.]) if red else np.array([176,172,164.]); c=(.35*c+.65*b)/255; return tuple(np.round(c**2.2,3)),bool(red)
def sr(p,q,t): return p+(q-p)*t
def dwuspad(Q,z,up,cs,cd,z0=None):      # Q: prostokat, kalenica rownolegla do boku 0-1; szczyty w kolorze scian
    Q=[np.array(p) for p in Q]; a,b,c,d=Q; k0,k1=(a+d)/2,(b+c)/2; T=lambda p,h:(float(p[0]),float(p[1]),h)
    if z0 is not None: B.sciany(shapely.geometry.polygon.orient(Polygon(Q)),z0,z,cs)
    B.tri([T(a,z),T(b,z),T(k1,z+up)],cd); B.tri([T(a,z),T(k1,z+up),T(k0,z+up)],cd); B.tri([T(c,z),T(d,z),T(k0,z+up)],cd); B.tri([T(c,z),T(k0,z+up),T(k1,z+up)],cd)
    B.tri([T(b,z),T(c,z),T(k1,z+up)],cs); B.tri([T(d,z),T(a,z),T(k0,z+up)],cs)
def prost(g):          # prostokat o polu budynku, lewoskretnie, dluzszy bok pierwszy
    q=g.minimum_rotated_rectangle; k=math.sqrt(g.area/q.area); a=np.array(shapely.geometry.polygon.orient(shapely.affinity.scale(q,k,k)).exterior.coords)[:4]
    if np.hypot(*(a[1]-a[0]))<np.hypot(*(a[2]-a[1])): a=np.roll(a,-1,0)
    return a,np.hypot(*(a[1]-a[0]))/np.hypot(*(a[2]-a[1]))
def dach(g,z,kat,cap,DA=DA):
    r=shapely.maximum_inscribed_circle(g,tolerance=.2).length; d=.93*r; i=g.buffer(-d,join_style='mitre')
    while d>.8 and (i.is_empty or g.difference(i.buffer(d*1.75)).area>.02*g.area): d*=.85; i=g.buffer(-d,join_style='mitre')     # waskie skrzydla tez dostaja kalenice
    up=min(d*math.tan(math.radians(kat)),cap)
    if i.is_empty or d<.8: return B.plat(g,lambda x,y:z,DP)
    e=g.boundary; out=g.difference(i); zz=lambda x,y:z if e.distance(Point(x,y))<.02 else z+up
    for q in getattr(out,'geoms',[out]):
        if q.geom_type=='Polygon' and q.area>.05: B.plat(q,zz,DA)
    for q in getattr(i,'geoms',[i]):
        if q.geom_type=='Polygon' and q.area>.01: B.plat(q,lambda x,y:z+up,DA)
for e in el('osm.json'):
    tg=e['tags']; k=tg['building']
    if k=='roof': continue
    if 'geometry' in e: g=Polygon(loc(e['geometry'])) if len(e['geometry'])>3 else None
    else:
        rr=[loc(m['geometry']) for m in e['members'] if len(m.get('geometry',[]))>3]; ro=[m['role'] for m in e['members'] if len(m.get('geometry',[]))>3]
        g=unary_union([Polygon(a).buffer(0) for a,o in zip(rr,ro) if o!='inner']); inn=[Polygon(a).buffer(0) for a,o in zip(rr,ro) if o=='inner']; g=g.difference(unary_union(inn)) if inn else g
    if g is None: continue
    g=g.buffer(0).simplify(.25)
    for g in getattr(g,'geoms',[g]):
        if g.geom_type!='Polygon' or g.area<14 or g.intersects(site.buffer(4)): continue
        if not g.within(kolo.buffer(-.6)):            # budynek na skraju makiety: przyciety do okregu
            g=g.intersection(kolo.buffer(-.6)); g=max(getattr(g,'geoms',[g]),key=lambda q:q.area)
            if g.geom_type!='Polygon' or g.area<20: continue
        g=shapely.geometry.polygon.orient(shapely.make_valid(g)); L=tg.get('building:levels'); 
        try: L=float(L)
        except: L=1 if g.area<90 or k=='garage' else 2
        c=np.array(g.exterior.coords); z0=float(zf(c[:,0],c[:,1]).min()); z0=max(z0,.2); BU.append(g); nm=tg.get('name','')
        if e['id'] in(337617210,1008835898): KZ=z0 if 'Konkatedra' in nm else KZ; continue      # katedra z kruzgankiem: osobny model (katedra.py)
        cd,red=barwa(g); red=red or(L>=3 and g.centroid.y<-600 and wyd>1.5); cd=tuple(max(p,q) if i==0 else p for i,(p,q) in enumerate(zip(cd,(.5,0,0)))) if red else cd; A4,wyd=prost(g); pr=g.area/g.minimum_rotated_rectangle.area
        if k=='church': hs,kat,cap=9,50,10
        elif L>=4 and g.centroid.y>-600 and k in('apartments','yes') and g.area>250: hs,kat,cap=L*2.9+.6,0,0
        elif k in('garage','service','industrial','warehouse') or g.area<45: hs,kat,cap=max(2.7,L*3),0,0
        else: hs,kat,cap=max(1,math.floor(L))*3+(1. if L%1 else .3),40,5.5
        if kat and pr>.86 and wyd>1.12:
            sz=np.hypot(*(A4[2]-A4[1])); dwuspad(A4,z0+hs,min(sz/2*math.tan(math.radians(kat)),cap),SC,cd,z0-1); continue
        B.sciany(g,z0-1,z0+hs,SC)
        if kat: dach(g,z0+hs,kat,cap,cd)
        else: B.plat(g,lambda x,y:z0+hs,DP)
json.dump(KZ,open(D+'katedra_z.json','w')); print('budynki',len(BU),'trojkaty',len(B.f))
O.update(miasto_v=np.array(B.v),miasto_f=np.array(B.f),miasto_c=np.array(B.c))
# --- pomosty jako plyty
M=S(); wielkie=unary_union([g.buffer(1.) for g in pom if g.area>40]).buffer(-1.); fal=[g for g in getattr(wielkie,'geoms',[wielkie]) if g.bounds[0]<-355]; print('falochron',[(round(g.area),[round(v) for v in g.bounds]) for g in fal]); wielkie=unary_union([wielkie,unary_union([g.buffer(5,join_style=2) for g in fal]).buffer(-5,join_style=2)])      # odcinki falochronu polaczone bez szczelin
for g in list(getattr(wielkie,'geoms',[wielkie]))+[g.difference(wielkie) for g in pom if g.area<=40]:
    g=g.intersection(kolo.buffer(-2)); 
    for g in getattr(g,'geoms',[g]):
        if g.geom_type!='Polygon' or g.area<1: continue
        g=shapely.geometry.polygon.orient(g.simplify(.1)); zg=.95 if g.area>40 else .7; C=(.62,.6,.55) if g.area>40 else (.55,.48,.38); M.sciany(g,-.3 if g.area<40 else -1.,zg,C); M.plat(g,lambda x,y:zg,C)
O.update(pomosty_v=np.array(M.v),pomosty_f=np.array(M.f),pomosty_c=np.array(M.c)); np.savez(D+'geo.npz',**O)
# --- lodzie: po obu stronach palcow, tam gdzie zdjecie pokazuje jasny kadlub
raw=np.asarray(im).astype(float).mean(2); L=[]; duze=[g for g in pom if g.area>150]
for a in palce:
    if np.hypot(*a.mean(0))>R-12: continue
    d=a[1]-a[0]; ln=np.hypot(*d); u=d/ln; nrm=np.array([-u[1],u[0]])
    if min(g.distance(Point(a[0])) for g in duze)>min(g.distance(Point(a[1])) for g in duze): u=-u; a=a[::-1]      # u: od pomostu ku wodzie
    for sg in(-1,1):
        c=a[0]+u*4.6+nrm*sg*2.1; pp=[c+u*i+nrm*j for i in np.arange(-3,3.1,.75) for j in(-.8,0,.8)]; l=np.mean([raw[int(np.clip((1000-y)*2,0,3999)),int(np.clip((x+1000)*2,0,3999))] for x,y in pp])
        if l>118 and all(np.hypot(c[0]-q[1],c[1]-q[2])>2.9 for q in L) and not any(g.contains(Point(c)) for g in duze): L.append(['zagl' if rng.random()<.45 else 'motor',round(c[0],1),round(c[1],1),round(math.atan2(u[1],u[0])+(math.pi if rng.random()<.4 else 0),3),round(float(rng.uniform(.78,1.)),2),['#f6f6f2','#eef0ee','#e4e8ea','#2f4a63'][int(rng.choice(4,p=[.4,.3,.22,.08]))]])
print('lodzie',len(L))
# --- drzewa z ciemnych, zielonych plam zdjecia
drz=[]; pb=unary_union([g.buffer(3.5) for g in BU]+[marina.buffer(-8)]); shapely.prepare(pb); g=np.arange(-R,R,9.5); wd=ndi.distance_transform_edt(~w)
for x in g:
    for y in g:
        px,py=x+rng.uniform(-3.2,3.2),y+rng.uniform(-3.2,3.2)
        if np.hypot(px,py)>R-6 or (abs(px)<701 and abs(py)<676): continue
        r,cn=int(1000-py),int(px+1000)
        if lum[r,cn]<79 and wd[r,cn]>4 and not pb.contains(Point(px,py)): drz.append([px,py,float(zf([px],[py])[0]),float(rng.uniform(8,15) if py<-600 or px<600 else rng.uniform(6,12))])
print('drzewa',len(drz)); json.dump(dict(trees=[round(v,1) for q in drz for v in q],boats=L,seam=[float(v) for q in SEAM for v in q]),open(D+'okolica.json','w'),separators=(',',':'))
# --- tekstura: ta sama korekta barw co rdzen; srodek zasloniety, wiec wypelniony jednym kolorem
o=np.asarray(im).astype(float); o=255*np.clip((o/255-.06)*1.55,0,1)**.86; o*=np.array([1.05,1.,.86]); o=np.clip(o,0,255)
# przechylone obrazy dachow obok bryl: czerwien i biel w pasie 9 m od budynkow zastepuje kolor otoczenia
from PIL import ImageDraw
def woda_tlo(o,x0,y1,k):      # zdjecie dna mariny bez lodzi i pomostow: jednolity kolor wody. x0,y1: lewy gorny rog, k px/m
    H,Wd=o.shape[:2]; yy,xx=np.mgrid[0:H,0:Wd]; r=np.clip(1000-(y1-yy/k),0,1999).astype(int); c=np.clip(x0+xx/k+1000,0,1999).astype(int); m=(w&(mm|((X>-172)&(X<70)&(Y<-675)&(Y>-745))|((np.abs(X-kl(Y))<9)&(Y<-600))))[r,c]; m=ndi.gaussian_filter(m.astype(float),1.5)[...,None]
    return o*(1-m)+np.array(KW)*m
KW=np.median(o[3300:3500,900:1000].reshape(-1,3),axis=0); print('kolor wody',KW); o=woda_tlo(o,-1000,1000,2)
for n,wm,q in(('obecny',(2048,1975),82),('projekt',(2560,2469),80)):
    t=Image.open('tex_%s.png'%n).convert('RGB').resize((2800,2700)); t=woda_tlo(np.asarray(t).astype(float),-700,675,2); Image.fromarray(t.clip(0,255).astype('uint8')).resize(wm,Image.LANCZOS).save(D+'teren-%s.webp'%n,quality=q,method=6)
mk=Image.new('L',(4000,4000),0); dm=ImageDraw.Draw(mk)
for g in BU:
    for g in [g.buffer(9 if g.area>120 else 6)]: dm.polygon([((x+1000)*2,(1000-y)*2) for x,y in g.exterior.coords],fill=1)
mk=np.asarray(mk)>0; cz=ndi.gaussian_filter(o,(1.5,1.5,0)); zl=mk&((cz[...,0]>1.12*cz[...,1])|(cz.mean(2)>205)); mb=Image.new('L',(4000,4000),0); dm=ImageDraw.Draw(mb); [dm.polygon([((x+1000)*2,(1000-y)*2) for x,y in g.exterior.coords],fill=1) for g in BU]
zl=ndi.binary_dilation(zl,iterations=3)|(np.asarray(mb)>0); wg=(~zl).astype(float); den=ndi.gaussian_filter(wg,9)+1e-4; fil=np.dstack([ndi.gaussian_filter(o[...,k]*wg,9)/den for k in range(3)]); ma=ndi.gaussian_filter(zl.astype(float),1.2)[...,None]; o=o*(1-ma)+fil*ma
o=np.clip(o,0,255).astype('uint8'); o[680:3320,630:3370]=(120,124,104)
Image.fromarray(o).resize((3000,3000),Image.LANCZOS).save(D+'teren-okolica.webp',quality=76,method=6)
v=Z.copy(); Image.fromarray(np.clip((v+3)*18,0,255).astype('uint8')).resize((900,900)).save(D+'p.png')
print({k:v.shape for k,v in O.items()},'dolny koniec kladki z',[(y,round(float(zf([kl(y)],[y])[0]),2)) for y in range(-700,-750,-6)])
