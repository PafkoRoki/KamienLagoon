# Plaza w zatoczce przy kladce (miejsce wedlug Google Maps), bez pomostu. Po dodatki.py, przed laka.py i model2.py. Czyta z przed_plaza/, wiec mozna powtarzac.
import json,pickle,math,numpy as np,shapely,matplotlib.tri as mt,warnings; warnings.filterwarnings('ignore')
from scipy.interpolate import splprep,splev; from scipy import ndimage as ndi; from PIL import Image,ImageDraw
from shapely.geometry import *; from shapely.ops import unary_union
Z='przed_plaza/'; rng=np.random.default_rng(5); U=pickle.load(open('ulice5.pkl','rb')); S=U['S']; T0=np.load('teren.npy'); SI=dict(np.load(Z+'siatki.npz')); RE=dict(np.load(Z+'rek.npz')); SN=json.load(open(Z+'scena_nowa.json')); D3=json.load(open(Z+'drzewa3.json')); P=np.load(Z+'teren_proj.npy')
def gl(p,n=60): t,_=splprep(np.array(p,float).T,s=0,k=3); return list(zip(*splev(np.linspace(0,1,n),t)))
brzeg=gl([(-178,-303),(-179,-316),(-177,-328),(-173,-340),(-166,-352),(-158,-364),(-148,-372)]); tyl=gl([(-141,-366),(-145,-357),(-152,-346),(-159,-334),(-161,-320),(-168,-304)]); Lb=LineString(brzeg)
PIA=Polygon(brzeg+tyl).buffer(0).buffer(-1.5).buffer(1.5)
ZAT=Polygon(brzeg+gl([(-148,-372),(-160,-379),(-176,-375),(-190,-365),(-203,-352),(-222,-340)])+gl([(-226,-312),(-212,-305),(-198,-300),(-186,-299),(-178,-303)])).buffer(0)
WD=Polygon([(-230+a/6,-270-b/6) for a,b in[(0,80),(70,110),(120,200),(125,290),(170,360),(230,400),(290,410),(295,500),(240,515),(205,505),(160,450),(120,425),(0,470)]])
ZAT=ZAT.union(WD).buffer(2.5).buffer(-2.5).difference(PIA); ZAT=max(getattr(ZAT,'geoms',[ZAT]),key=lambda g:g.area); SC_=LineString(gl([(-99.6,-385),(-108,-381),(-119,-373.5),(-130,-364.5),(-139,-354),(-146.5,-345.5),(-153,-339),(-159.5,-337.6)],90))
PO=unary_union([PIA,ZAT]); LATA=PO.buffer(6).difference(S.buffer(.0)).difference(U['D'] if 'D' in U else Point(0,0).buffer(.001))
if LATA.geom_type!='Polygon': LATA=max(LATA.geoms,key=lambda g:g.area)
# --- 1. wyciecie laty ze starego terenu: obok zostaje, sama lata idzie do warstwy "obecnie"
tv,tf=SI['teren_v'],SI['teren_f']; tr=shapely.polygons(tv[tf][:,:,:2]); shapely.prepare(LATA); hit=shapely.intersects(LATA,tr)&(shapely.area(tr)>1e-6); loc=tf[hit]
def wys(tri3,xy):                                        # wysokosc na plaszczyznie trojkata
    A=np.c_[tri3[:,:2],np.ones(3)]; return np.c_[xy,np.ones(len(xy))]@np.linalg.solve(A,tri3[:,2])
def tnij(op):
    V=[]
    for t,p in zip(loc,tr[hit]):
        for q in getattr(op(p),'geoms',[op(p)]):
            if q.geom_type!='Polygon' or q.area<1e-4: continue
            for e in shapely.get_parts(shapely.constrained_delaunay_triangles(q)):
                k=np.array(e.exterior.coords)[:3,:2]; e1,e2=k[1]-k[0],k[2]-k[0]; c=e1[0]*e2[1]-e1[1]*e2[0]
                if abs(c)<1e-5: continue
                k=k if c>0 else k[::-1]; V.append(np.c_[k,wys(tv[t].astype(float),k)])
    v=np.concatenate(V); u,j=np.unique(np.round(v,3),axis=0,return_inverse=True); return u,j.reshape(-1,3)
def dol(n,*m):
    v,f=SI[n+'_v'],SI[n+'_f']
    for a,b in m: f=np.r_[f,b+len(v)]; v=np.r_[v,a]
    SI[n+'_v'],SI[n+'_f']=v,f
obok,lata=tnij(lambda p:p.difference(LATA)),tnij(lambda p:p.intersection(LATA)); SI['teren_f']=tf[~hit]; dol('teren',obok); dol('teren_lacznik',lata)
FT=mt.Triangulation(tv[:,0],tv[:,1],loc); IT=mt.LinearTriInterpolator(FT,tv[:,2])
bil=lambda A,x,y:ndi.map_coordinates(A,[675-np.asarray(y)-.5,np.asarray(x)+700-.5],order=1,mode='nearest')
def H(x,y):                                              # nowy teren: plytkie dno, lagodny piasek, dalej jak dzis
    x,y=np.asarray(x,float),np.asarray(y,float); h=np.asarray(IT(x,y).filled(np.nan)); h=np.where(np.isnan(h),bil(T0,x,y),h); q=shapely.points(x,y); a=shapely.contains(PIA,q); b=shapely.contains(ZAT,q); db=shapely.distance(Lb,q); dt=shapely.distance(LineString(tyl),q); u=np.clip(db/(db+dt+1e-6),0,1)
    pi=np.maximum(.03+db*.055,0)*(1-u**3)+np.maximum(h,.55)*u**3; w=-np.minimum(1.5,.02+.09*shapely.distance(ZAT.boundary,q)); out=np.where(a,pi,np.where(b,w,h))
    dp=shapely.distance(PIA,q); k=np.clip(1-dp/4,0,1); mk=~a&~b&(dp<4)&(shapely.distance(LATA.boundary,q)>.05); e=np.maximum(h,.55); return np.where(mk,h*(1-k)+np.maximum(h,np.minimum(e,.4+.3*k))*k,out)
g=2.; x0,y0,x1,y1=LATA.bounds; cz=[]
for war in(PIA,ZAT,LATA.difference(PO)):
    s=shapely.box(*np.meshgrid(np.arange(math.floor(x0/g)*g,x1,g),np.arange(math.floor(y0/g)*g,y1,g)),*np.meshgrid(np.arange(math.floor(x0/g)*g,x1,g)+g,np.arange(math.floor(y0/g)*g,y1,g)+g)).ravel(); q=shapely.get_parts(shapely.intersection(s,war)); cz+=list(q[(shapely.get_type_id(q)==3)&(shapely.area(q)>.003)])
t=shapely.get_parts(shapely.constrained_delaunay_triangles(np.array(cz))); t=t[shapely.area(t)>1e-4]; k=shapely.get_coordinates(t).reshape(-1,4,2)[:,:3]; c=(k[:,1,0]-k[:,0,0])*(k[:,2,1]-k[:,0,1])-(k[:,1,1]-k[:,0,1])*(k[:,2,0]-k[:,0,0]); k[c<0]=k[c<0][:,::-1]
u,j=np.unique(np.round(k.reshape(-1,2),2),axis=0,return_inverse=True); dol('trawnik',(np.c_[u,H(*u.T)],j.reshape(-1,3))); np.savez('siatki.npz',**SI)
# --- 2. mapy wysokosci (do wody, laki i Unreala)
yy,xx=np.mgrid[0:1350,0:1400]; X,Y=xx-700+.5,675-yy-.5; m=shapely.contains_xy(LATA,X,Y); hn=H(X[m],Y[m]); P[m]=hn; np.save('teren_proj.npy',P); TW=T0.copy(); TW[m]=hn; sd=ndi.gaussian_filter(ndi.distance_transform_edt(TW<0),1.5); Image.fromarray((255*np.sqrt(np.clip(sd/80,0,1))).astype('uint8')).resize((700,675),Image.LANCZOS).save('woda-glebia.webp',quality=90,method=6)
# --- 3. tekstura: piasek, mokry pas przy wodzie, piaszczyste dno
im=np.asarray(Image.open(Z+'tex_projekt.png').convert('RGB')).astype(float); Q=2; h,w=im.shape[:2]
def ras(g,s):
    a=Image.new('L',(w,h),0); d=ImageDraw.Draw(a)
    for q in getattr(g,'geoms',[g]): d.polygon([((x+700)*Q,(675-y)*Q) for x,y in q.exterior.coords],fill=255)
    return ndi.gaussian_filter(np.asarray(a)/255.,s)[...,None]
n=(ndi.gaussian_filter(rng.normal(size=(h,w)),.8)*7+ndi.gaussian_filter(rng.normal(size=(h,w)),4)*30)[...,None]
for g_,s,kol in((ZAT.buffer(1),1.2,(128,122,88)),(PIA.buffer(6).intersection(ZAT.union(PIA)),2.,(176,160,118)),(PIA,.7,(233,214,168)),(Lb.buffer(1.6),1.2,(196,176,132))): a=ras(g_,s); im=im*(1-a)+(np.array(kol)+n)*a
Image.fromarray(np.clip(im,0,255).astype('uint8')).save('tex_projekt.png')
# --- 4. sciezka z desek i wyposazenie
V,F,K=[],[],[]; n0=0
def bx(o,t,a0,a1,b0,b1,h0,h1,k,sk=0.):
    global n0
    t=np.array(t); nn=np.array([-t[1],t[0]]); c=[(a0,b0),(a1,b0),(a1,b1),(a0,b1)]; v=[(*(np.array(o[:2])+t*(a+(sk if z==h1 else 0))+nn*b),o[2]+z) for z in(h0,h1) for a,b in c]
    f4=[(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,6,7)]; V.append(np.array([v[i] for q in f4 for i in q])); F.append(np.array([(4*e,4*e+1+i,4*e+2+i) for e in range(5) for i in(0,1)])+n0); K.append(np.tile(k,(20,1))); n0+=20
DRE,DRC,BIA,TK,STAL=(.36,.23,.13),(.22,.14,.08),(.80,.79,.76),(.46,.075,.03),(.10,.105,.11)
wp=lambda s:np.array(SC_.interpolate(s).coords[0]); hz=lambda p:float(H([p[0]],[p[1]])[0]) if LATA.contains(Point(p)) else float(bil(P,[p[0]],[p[1]])[0]); Ls=SC_.length; ss=np.arange(0,Ls,1.); zs=ndi.gaussian_filter1d(np.array([hz(wp(s)) for s in ss]),4,mode='nearest')+.32; zs=np.minimum(zs,.12+hz(wp(0))+ss*.2+.02) if 0 else zs; kon=np.clip((Ls-ss)/6,0,1); zs=zs-(1-kon)*.24; pz=np.clip(ss/4,0,1); zs=zs*pz+(float(bil(T0,[-99.6],[-385])[0])+.1)*(1-pz)
for i,s in enumerate(ss):                                # co metr: trzy szerokie deski, co 3 m legar i slupki
    a,b=wp(s),wp(min(Ls,s+1)); L=np.linalg.norm(b-a); t=(b-a)/L
    for e in range(3): j0=rng.uniform(.88,1.1); bx((*a,zs[i]),t,e*L/3+.015,(e+1)*L/3-.015,-1.1,1.1,-.06,0,np.array(DRE)*j0)
    for e in(-1,1): bx((*a,zs[i]),t,-.02,L+.02,*sorted((e*1.04,e*1.12)),-.2,.05,DRC)
    if i%3==0:
        for e in(-1,1): bx((*a,zs[i]),t,.0,.12,*sorted((e*.9,e*1.02)),-.9,-.06,DRC)
def kosz(p,al,kol):                                      # kosz plazowy: wiklinowy bok, tkanina, otwarty ku wodzie
    t=(math.cos(al),math.sin(al)); o=(*p,hz(p)); bx(o,t,-.55,.35,-.62,.62,.0,.42,BIA); bx(o,t,-.6,-.5,-.64,.64,.0,1.55,BIA); 
    for e in(-1,1): bx(o,t,-.6,.2,*sorted((e*.64,e*.57)),.42,1.55,BIA)
    bx(o,t,-.62,.28,-.68,.68,1.5,1.6,kol); bx(o,t,-.49,-.42,-.56,.56,.42,1.45,kol)
kos=[]
for r_,(o,kr) in enumerate(((5.5,7.),(9.5,7.5))):
    l=Lb.parallel_offset(o,'left')
    for s in np.arange(5+r_*3.5,l.length-4,kr):
        p=np.array(l.interpolate(s).coords[0])+rng.uniform(-.7,.7,2)
        if PIA.buffer(-1.6).contains(Point(p)) and Point(p).distance(SC_)>3.2 and all(np.hypot(*(p-e))>4 for e in kos):
            q=np.array(Lb.interpolate(Lb.project(Point(p))).coords[0]); kosz(p,math.atan2(*(q-p)[::-1])+rng.uniform(-.2,.2),TK if len(kos)%4==1 else (.62,.55,.42)); kos.append(p)
for s in(30,52):                                         # lawki przy sciezce
    a,b=wp(s),wp(s+1); t=(b-a)/np.linalg.norm(b-a); nn=np.array([-t[1],t[0]]); p=a+nn*(1.55 if s==30 else -1.55); o=(*p,zs[s]-.1); e=1 if s==30 else -1
    bx(o,t,-.95,.95,-.24,.24,.4,.47,DRE); bx(o,t,-.95,.95,*sorted((e*.2,e*.26)),.55,.88,DRE); [bx(o,t,x-.05,x+.05,-.2,.22,-.4,.4,STAL) for x in(-.75,.75)]
np.savez('rek.npz',v=np.r_[RE['v'],np.concatenate(V)].astype(np.float32),f=np.r_[RE['f'],np.concatenate(F)+len(RE['v'])],c=np.r_[RE['c'],np.concatenate(K)].astype(np.float32))
# --- 5. zielen: puste piasek, woda i sciezka; trzciny gesto wokol zatoczki; istniejace wierzby
usu=unary_union([PO.buffer(.8),SC_.buffer(1.7)]); r=lambda a,q=1:[round(float(v),q) for v in np.asarray(a).ravel()]
def f_(k,m,q): a=np.array(SN[k]).reshape(-1,m); w=shapely.contains_xy(usu,a[:,0],a[:,1]); print(k,'usuniete',int(w.sum())); return a[~w]
TR=[]; pas=ZAT.buffer(9).difference(PO.buffer(1.2)).difference(PIA.buffer(3)).difference(SC_.buffer(3)).intersection(LATA.buffer(8))
while len(TR)<900:
    x,y=rng.uniform(pas.bounds[0],pas.bounds[2]),rng.uniform(pas.bounds[1],pas.bounds[3])
    if pas.contains(Point(x,y)) and 0<(z:=float(bil(P,[x],[y])[0]))<.6 and rng.random()<math.exp(-ZAT.distance(Point(x,y))/6): TR.append((x,y,z,rng.uniform(1.7,2.5)))
SN['reeds']=r(np.r_[f_('reeds',4,2),TR],2); SN['shrubs']=r(f_('shrubs',5,2),2); SN['undergrowth']=r(f_('undergrowth',5,1)); 
WB=[(-156,-343.5,11.),(-142.5,-360.,12.),(-146,-333,9.5),(-133.5,-371.5,10.),(-172.5,-292,9.)]; WB=[(x+(.3 if abs(round(x*3+y*7))%5==0 else 0),y,hz((x,y)),h) for x,y,h in WB]; print('wierzby od sciezki',[round(Point(a[:2]).distance(SC_),1) for a in WB],'w S',[S.contains(Point(a[:2])) for a in WB])
SN['treesPlan']=r(np.r_[f_('treesPlan',4,1),WB]); SN['treesNow']=r(np.r_[np.array(SN['treesNow']).reshape(-1,4),WB]); D3['pro']=D3['pro']+[list(w) for w in WB]; D3['krzewy']=np.array(SN['shrubs']).reshape(-1,5).tolist()
json.dump(SN,open('scena_nowa.json','w'),separators=(',',':')); json.dump(D3,open('drzewa3.json','w')); pickle.dump(pickle.load(open(Z+'twarde.pkl','rb')).union(PIA).union(SC_.buffer(1.4)),open('twarde.pkl','wb'))
pickle.dump(dict(PIA=PIA,ZAT=ZAT,SC=SC_,LATA=LATA,Lb=Lb,kos=kos),open('plaza.pkl','wb')); print('kosze',len(kos),'piasek',round(PIA.area),'nowe trojkaty',sum(map(len,F)),'lata',len(j)//3,'z sciezki',zs.min().round(2),zs.max().round(2),'lodzie w zatoczce',[l[:3] for l in json.load(open('marina.json'))['lodzie'] if PO.contains(Point(l[1:3]))])
