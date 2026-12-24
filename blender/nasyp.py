# Kostki na wspolnym garazu przysypanym ziemia: skarpy od chodnika do poziomu parteru, portale wjazdowe, schody, dziedzince.
# Zawsze liczy od plikow z przed_nasypem/, wiec mozna uruchamiac wielokrotnie. -> siatki.npz, zielen.npz, detale.npz, rek.npz, fasady.json, scena2.json, scena_nowa.json, drzewa3.json
import json,pickle,math,numpy as np,shapely,warnings; warnings.filterwarnings('ignore')
from shapely.geometry import *; from shapely.ops import unary_union,nearest_points; from scipy import ndimage as ndi
Z='przed_nasypem/'; D=pickle.load(open('ulice5.pkl','rb')); C=D['C']; SC=json.load(open(Z+'scena2.json')); B=SC['buildings']; P=np.load('teren_proj.npy'); rng=np.random.default_rng(11)
SI=dict(np.load(Z+'siatki.npz')); ZI=dict(np.load(Z+'zielen.npz')); DE=dict(np.load(Z+'detale.npz')); RE=dict(np.load(Z+'rek.npz')); FA=json.load(open(Z+'fasady.json')); SN=json.load(open(Z+'scena_nowa.json')); D3=json.load(open(Z+'drzewa3.json')); SZ=np.array(json.load(open(Z+'szpalery.json')))
P1=lambda p:Polygon(p).buffer(0); cz=lambda g,a=.05:[q for q in getattr(g,'geoms',[g]) if q.geom_type=='Polygon' and q.area>a]
def bil(x,y):
    x,y=np.asarray(x,float),np.asarray(y,float); return ndi.map_coordinates(P,[675-np.atleast_1d(y)-.5,np.atleast_1d(x)+700-.5],order=1,mode='nearest').reshape(x.shape)
GAR=[i for i,b in enumerate(B) if b['name']=='garaz']; SK=7.; MI=dict(join_style='mitre')
ulica=unary_union([C[k] for k in('jezdnia','chodnik','kraweznik','obrzeze','podworze','zjazd','znaki','azyl')]).buffer(.12).buffer(-.6).buffer(.6); inne=unary_union([P1(b['floors'][0]['slab'][0]) for b in B if b['name'] not in('garaz','blok')]).buffer(3)
Q={}
for i in GAR:
    g=P1(B[i]['floors'][0]['slab'][0]); k=[j for j,b in enumerate(B) if b['name']=='blok' and P1(b['floors'][0]['slab'][0]).intersection(g).area>50]; ko=unary_union([P1(B[j]['floors'][0]['slab'][0]) for j in k]); Q[i]=dict(k=k,ko=ko,a=g.union(ko),top=B[i]['floors'][0]['z1']+.1)
for i in GAR:
    q=Q[i]; o=unary_union([Q[j]['a'] for j in GAR if j!=i]); z=q['a'].buffer(13).difference(ulica).difference(inne).difference(o.buffer(3)); z=z.buffer(-.5).buffer(.5); q['z']=max(cz(z),key=lambda e:e.area).simplify(.05); q['z']=Polygon(q['z'].exterior); q['br']=q['z'].exterior
ST=unary_union([Q[i]['z'] for i in GAR]); shapely.prepare(ST)
def H(i,x,y):                                            # wysokosc nasypu: rosnie od krawedzi kwartalu, na SK metrach dochodzi do parteru
    q=Q[i]; pt=shapely.points(x,y); d=np.where(shapely.contains(q['z'],pt),shapely.distance(q['br'],pt),0.); u=np.clip(d/SK,0,1); s=.45*u+.55*u*u*(3-2*u); p=bil(x,y); return p+(q['top']-p)*s
# ---- zbieranie siatek z kolorem w wierzcholkach
V,F,K=[],[],[]; n0=0
def dodaj(v,f,kol):
    global n0
    v=np.asarray(v,float); V.append(v); F.append(np.asarray(f)+n0); K.append(np.broadcast_to(np.asarray(kol,float),(len(v),3))); n0+=len(v)
def tri(g,krok=None):
    o=[]
    for q in cz(g):
        if krok:
            x0,y0,x1,y1=q.bounds; q=[e for a in np.arange(math.floor(x0/krok)*krok,x1,krok) for b in np.arange(math.floor(y0/krok)*krok,y1,krok) for e in cz(q.intersection(box(a,b,a+krok,b+krok)),.002)]
        else: q=[q]
        if not q: continue
        t=shapely.get_parts(shapely.constrained_delaunay_triangles(np.array(q))); k=shapely.get_coordinates(t).reshape(-1,4,2)[:,:3]; cr=(k[:,1,0]-k[:,0,0])*(k[:,2,1]-k[:,0,1])-(k[:,1,1]-k[:,0,1])*(k[:,2,0]-k[:,0,0]); k[cr<0]=k[cr<0][:,::-1]; o.append(k)
    u,j=np.unique(np.round(np.concatenate(o).reshape(-1,2),3),axis=0,return_inverse=True); return u,j.reshape(-1,3)
def plat(g,z,kol,krok=None):
    if not cz(g): return
    u,f=tri(g,krok); dodaj(np.c_[u,z(u) if callable(z) else np.full(len(u),z)],f,kol)
def mur(a,b,gr,z0a,z0b,z1a,z1b,kol):                      # sciana od a do b, grubosc gr na obie strony
    a,b=np.array(a),np.array(b); t=(b-a)/np.linalg.norm(b-a); n=np.array([-t[1],t[0]])*gr/2; r=[(a+n,z0a,z1a),(a-n,z0a,z1a),(b-n,z0b,z1b),(b+n,z0b,z1b)]; v=[(*p,q) for p,q,_ in r]+[(*p,q) for p,_,q in r]
    f=[(4,5,6),(4,6,7)]
    for e in range(4): w=(e+1)%4; f+=[(e,w,w+4),(e,w+4,e+4)]
    dodaj(np.repeat(np.array(v),1,0),f,kol)
def pudlo(p,z0,z1,kol):                                  # graniastoslup z wieloboku
    p=np.array(shapely.geometry.polygon.orient(Polygon(p)).exterior.coords)[:-1]; m=len(p)
    for e in range(m): w=(e+1)%m; dodaj([(*p[e],z0),(*p[w],z0),(*p[w],z1),(*p[e],z1)],[(0,1,2),(0,2,3)],kol)
    plat(Polygon(p),z1,kol)
BIAL,BET,ASF,PLY,DRE,CIE,ZIE=(.80,.79,.76),(.60,.585,.55),(.12,.125,.13),(.50,.46,.39),(.33,.22,.13),(.02,.022,.025),(.08,.17,.04)
KR,DP,TR=[],[],[]; bryly={}; pasG=[]; raport=[]
wpk=shapely.STRtree(shapely.points(DE['ulica_v'][:,:2])); drz=shapely.STRtree(shapely.points(SZ[:,:2])); skrz=unary_union([C['pierscien'].buffer(23),C['azyl'].buffer(6)]); wyc=[]
def pas(a,t,sz,l0,l1): n=np.array([-t[1],t[0]])*sz/2; return Polygon([a+t*l0+n,a+t*l0-n,a+t*l1-n,a+t*l1+n])
for i in GAR:
    q=Q[i]; z,ko,top=q['z'],q['ko'],q['top']; r=np.array(q['a'].minimum_rotated_rectangle.exterior.coords); e=[r[1]-r[0],r[2]-r[1]]; w=int(np.linalg.norm(e[1])>np.linalg.norm(e[0])); os_=e[w]/np.linalg.norm(e[w]); po=np.array([-os_[1],os_[0]]); c=np.array(q['a'].centroid.coords[0]); Lx,Ly=np.linalg.norm(e[w])/2,np.linalg.norm(e[1-w])/2
    wykop=[]; plaskie=z.buffer(-SK)
    # --- portal garazu od glownej ulicy: prosty przejazd w skarpie, sciany oporowe, zadaszone czolo
    op=[]
    for zn in(1,-1):
        t=os_*zn
        for s in np.arange(-Ly+4,Ly-3.5,.5):
            a=c+po*s; l=LineString([a+t*(Lx-18),a+t*(Lx+45)]); j=l.intersection(C['jezdnia']); m=l.intersection(z.exterior)
            if j.is_empty or m.is_empty: continue
            lj=LineString([a,a+t*200]).project(nearest_points(Point(a),j)[1]); lm=max(LineString([a,a+t*200]).project(p) for p in(getattr(m,'geoms',[m])))
            if lj-lm>16 or lj<lm: continue
            k=pas(a,t,8.,lm-SK-.6,lm+.1); 
            if k.intersects(ko.buffer(.4)): continue
            kj=pas(a,t,8.,lm-.5,lj); op.append((abs(s)*.3+LineString([a+t*lm,a+t*lj]).intersects(skrz)*60-min(12,Point(a+t*lj).distance(C['pierscien'])-33)*.0+(25 if len(wpk.query(kj,predicate='intersects')) else 0)+3*len(drz.query(kj,predicate='intersects')),s,zn,lj,lm))
    if op:
        _,s,zn,lj,lm=min(op); t=os_*zn; a=c+po*s; n=np.array([-t[1],t[0]]); lc=lm-SK-.3; f0=float(bil(*(a+t*lm))); fl=lambda u:bil(u[:,0],u[:,1])+.05
        wykop.append(pas(a,t,7.2,lc,lm+3)); bo=[a+n*3.6*h for h in(1,-1)]
        for b in bo:
            for l0 in np.arange(lc,lm-.01,1.): l1=min(l0+1,lm); h0,h1=[float(H(i,*(b+t*x)))+.22 for x in(l0,l1)]; mur(b+t*l0,b+t*l1,.35,0.,0.,h0,h1,BET)
        poz=pas(a,t,6.9,lc-6,lm+.2); plat(poz,lambda u:np.minimum(bil(u[:,0],u[:,1]),f0)+.05 if 0 else np.full(len(u),f0+.05),ASF,3.)
        # czolo: nadproze, sciany boczne i cofnieta brama z drewnianych lameli
        mur(a+t*lc-n*4.6,a+t*lc+n*4.6,.4,f0+2.75,f0+2.75,top+.45,top+.45,BIAL)
        for b in bo: mur(b+t*(lc-6),b+t*lc,.35,f0-.3,f0-.3,f0+2.9,f0+2.9,CIE)
        plat(pas(a,t,7.2,lc-6,lc),f0+2.76,CIE); V[-1]=V[-1]; F[-1]=F[-1][:,::-1]
        mur(a+t*(lc-1.2)-n*3.4,a+t*(lc-1.2)+n*3.4,.1,f0+.05,f0+.05,f0+2.75,f0+2.75,(.05,.045,.04))
        for x in np.arange(-3.2,3.25,.32): p=a+t*(lc-1.05)+n*x; mur(p-n*.09,p+n*.09,.1,f0+.12,f0+.12,f0+2.7,f0+2.7,DRE)
        pj=unary_union([pas(a,t,6.,lm-.1,lj+.3),Polygon([a+t*(lj-2)+n*3,a+t*(lj+.3)+n*4.6,a+t*(lj+.3)-n*4.6,a+t*(lj-2)-n*3])]).difference(C['jezdnia'].buffer(-.25)); pasG.append(pj.buffer(1.)); plat(pj,lambda u:bil(u[:,0],u[:,1])+.2,ASF,2.); raport.append((i,'portal',round(s,1),round(lj-lm,1)))
        q['portal']=a+t*lc; wyc.append(pas(a,t,9.,lm-1,lj+.5)); print('portal',i,'koszt',round(min(op)[0],1),'od ronda',round(Point(a+t*lj).distance(C['pierscien'])),'od azylu',round(Point(a+t*lj).distance(C['azyl'])))
    else: raport.append((i,'BRAK PORTALU'))
    # --- schody z obu dluzszych bokow, w przerwach miedzy kostkami
    gl=[]
    for zn in(1,-1):
        t=po*zn; op=[]
        for s in np.arange(-Lx+8,Lx-8,.5):
            a=c+os_*s; l=LineString([a,a+t*(Ly+30)]); m=l.intersection(z.exterior); h=l.intersection(C['chodnik'])
            if m.is_empty or h.is_empty: continue
            lm=max(l.project(p) for p in getattr(m,'geoms',[m])); lh=l.project(nearest_points(Point(a),h)[1])
            if not -.5<lh-lm<6 or pas(a,t,3.6,2,lm).intersects(ko.buffer(.5)): continue
            op.append((abs(s),s,lm,lh))
        if not op: raport.append((i,'bez schodow',zn)); continue
        _,s,lm,lh=min(op); a=c+os_*s; n=np.array([-t[1],t[0]]); z0=float(bil(*(a+t*lm)))+.05; st=round((top-z0)/.165); dl=.34; ls=lm-st*dl
        wykop.append(pas(a,t,2.9,ls,lm+1))
        for h in range(st): x1=lm-h*dl; pudlo(pas(a,t,2.5,x1-dl,x1),z0-.4+max(0,h-1)*(top-z0)/st,z0+(h+1)*(top-z0)/st,BET)
        for b in(a+n*1.35,a-n*1.35):
            for l0 in np.arange(ls,lm-.01,dl*3): l1=min(l0+dl*3,lm); sc=lambda x:z0+(lm-x)/dl*(top-z0)/st+.18; mur(b+t*l0,b+t*l1,.22,0.,0.,max(sc(l0),float(H(i,*(b+t*l0)))+.08),max(sc(l1),float(H(i,*(b+t*l1)))+.08),BIAL)
        if lh>lm: pc=pas(a,t,2.5,lm-.05,lh+.15); plat(pc,lambda u:bil(u[:,0],u[:,1])+.14,PLY,2.); pasG.append(pc.buffer(.4))
        gl.append((s,a+t*ls)); raport.append((i,'schody',st,round(s)))
    wy=unary_union(wykop); q['wy']=wy; q['osk']=None; q['tr']=z.buffer(.3).difference(inne).difference(wy).difference(ko.buffer(-.4))
    # --- dziedziniec: kregoslup wzdluz osi, odnogi do kostek i schodow
    pk=[np.array(P1(B[j]['floors'][0]['slab'][0]).centroid.coords[0]) for j in q['k']]; ss=[(p-c)@os_ for p in pk]+[s for s,_ in gl]; wsp=lambda s:c+os_*s
    yb=np.median([(p-c)@po for p in pk]); osk=LineString([wsp(min(ss)),wsp(max(ss))]); q['osk']=osk; q['pl']=[wsp(x) for x in np.linspace(min(ss),max(ss),5)[1:4:2]]; sc_=[osk.buffer(1.1)]
    for p in pk: sc_.append(LineString([p,wsp((p-c)@os_)]).buffer(.9,cap_style='flat'))
    for s,p in gl: sc_.append(LineString([p,wsp(s)]).buffer(1.25,cap_style='square'))
    pl=[Point(wsp(x)).buffer(4.2) for x in np.linspace(min(ss),max(ss),5)[1:4:2]]; dost=plaskie.buffer(.8).difference(ko.buffer(.02)).difference(wy.buffer(.2)); sc_=unary_union(sc_+pl).buffer(-.4).buffer(.4).intersection(dost.union(unary_union([pas(p-0*p,np.array([1,0]),.01,0,.01) for _,p in gl]) if gl else dost)); sc_=unary_union(cz(sc_,3))
    plat(sc_,lambda u:H(i,u[:,0],u[:,1])+.05,PLY,4.)
    for p in pl:                                         # okragla donica z drzewem i lawka dookola
        m=np.array(p.centroid.coords[0])
        if not dost.contains(p.buffer(-1)): continue
        kol=np.array(Point(m).buffer(1.7,quad_segs=5).exterior.coords); pudlo(kol,top,top+.5,BIAL); plat(Point(m).buffer(1.45,quad_segs=5),top+.52,ZIE); DP.append((*m,top+.5,rng.uniform(6.,7.5),2)); [KR.append((m[0]+math.cos(v)*.95,m[1]+math.sin(v)*.95,top+.5,rng.uniform(.6,.9),int(rng.integers(0,4)))) for v in np.arange(5)*1.257]; pudlo(np.array(Point(m).buffer(2.15,quad_segs=5).exterior.coords),top+.05,top+.42,DRE) if 0 else None
    # --- swietliki garazu
    ws=dost.buffer(-2.2).difference(sc_.buffer(1.6)); n_=0; sw=[]
    for _ in range(900):
        x0,y0,x1,y1=ws.bounds; p=Point(rng.uniform(x0,x1),rng.uniform(y0,y1))
        if n_<5 and ws.contains(p) and all(p.distance(o)>16 for o in sw): sw.append(p); n_+=1; pudlo(np.array(p.buffer(1.25,quad_segs=5).exterior.coords),top-.1,top+.45,BIAL); plat(p.buffer(1.05,quad_segs=5),top+.47,(.10,.13,.14))
    # --- zielen: drzewa na dziedzincu i skarpach, krzewy w kepach
    zaj=unary_union([sc_.buffer(1.),ko.buffer(1.),wy.buffer(1.),unary_union(sw).buffer(1.9) if sw else Polygon()]); wo=z.buffer(-1.2).difference(zaj); shapely.prepare(wo); wd=wo.difference(ko.buffer(3.2)); shapely.prepare(wd); x0,y0,x1,y1=z.bounds; dr=[]
    for x,y in rng.uniform((x0,y0),(x1,y1),(2500,2)):
        if len(dr)<z.area/330 and shapely.contains_xy(wd,x,y) and all((x-a)**2+(y-b)**2>64 for a,b in dr): dr.append((x,y)); hh=float(H(i,x,y)); DP.append((x,y,hh,rng.uniform(4.2,6.8) if hh>top-.3 else rng.uniform(5.5,8.5),int(rng.choice([0,0,2,2,3,3]))))
    ks=[]
    for x,y in rng.uniform((x0,y0),(x1,y1),(1500,2)):
        if len(ks)<z.area/150 and shapely.contains_xy(wo,x,y) and all((x-a)**2+(y-b)**2>30 for a,b in ks):
            ks.append((x,y)); ro=rng.permutation(6)[:2]; m=int(rng.integers(3,7)); pp=rng.normal(0,1.15,(m,2))+(x,y); g=MultiPoint(pp).convex_hull.buffer(.7).intersection(wo.buffer(.4)); plat(g,lambda u:H(i,u[:,0],u[:,1])+.07,np.array((.10,.20,.045))*rng.uniform(.85,1.15),2.5)
            for a,b in pp:
                if shapely.contains_xy(wo,a,b): KR.append((a,b,float(H(i,a,b))+.03,rng.uniform(.8,1.5),int(ro[rng.integers(2)])))
    # --- cokoly kostek (widoczne tylko tam, gdzie skarpa nie dochodzi do parteru) jako bryla garazu
    v,f=[],[]
    for g in cz(ko.buffer(-.06,**MI)):
        p=np.array(shapely.geometry.polygon.orient(g).exterior.coords)[:-1]; m=len(p); b=len(v); v+=[[*map(float,a),round(float(bil(*a))-.6,2)] for a in p]+[[*map(float,a),top-.05] for a in p]; f+=[[b+e,b+(e+1)%m,b+m+(e+1)%m,b+m+e] for e in range(m)]
    FA['siatki'][str(i)]={'bialy':[v,f]}; gn=plaskie.buffer(.6).union(ko).intersection(q['a']); gn=max(cz(gn.buffer(-.3).buffer(.3)),key=lambda e:e.area); B[i]['floors'][0]['slab']=[[[round(a,2),round(b,2)] for a,b in gn.simplify(.05).exterior.coords[:-1]]]; q['g']=gn
    od=shapely.length(ko.exterior if ko.geom_type=='Polygon' else unary_union([e.exterior for e in ko.geoms])); raport.append((i,'garaz m2',round(q['a'].area),'->',round(gn.area),'kwartal',round(z.area)))
wol=unary_union([Q[i]['tr'] for i in GAR]); pasG=unary_union(pasG); usu=ST.union(pasG); shapely.prepare(usu); shapely.prepare(ST)
# ---- trawnik: wyciecie kwartalow i wstawienie skarp w tej samej siatce
v,f=SI['trawnik_v'],SI['trawnik_f']; t=shapely.polygons(v[f][:,:,:2]); dz=float(np.median(v[:,2]-bil(v[:,0],v[:,1]))); pr=shapely.intersects(t,ST); ca=~pr; nv,nf=[v],[f[ca]]; k=len(v)
re=[e for g in shapely.difference(t[pr],ST) for e in cz(g,.01)]; u,g=tri(MultiPolygon(re) if 0 else unary_union(re).buffer(0),7); nv.append(np.c_[u,bil(u[:,0],u[:,1])+dz]); nf.append(g+k); k+=len(u)
for i in GAR: u,g=tri(Q[i]['tr'],2.5); nv.append(np.c_[u,H(i,u[:,0],u[:,1])+.02]); nf.append(g+k); k+=len(u); print('nasyp',i,len(g))
SI['trawnik_v'],SI['trawnik_f']=np.concatenate(nv).astype(v.dtype),np.concatenate(nf).astype(f.dtype)
def filtr(v,f,strefa): c=v[f].mean(1); return f[~shapely.contains_xy(strefa,c[:,0],c[:,1])]
for n in('opaska','obrzeze'): SI[n+'_f']=filtr(SI[n+'_v'],SI[n+'_f'],ST)
print('rabata w pasie wjazdow',len(SI['rabata_f'])); DE['ulica_f']=filtr(DE['ulica_v'],DE['ulica_f'],usu); np.savez('detale.npz',**DE)
# ---- stara zielen, wyposazenie i drzewa w kwartalach
fz=filtr(ZI['v'],ZI['f'],usu); print('zielen: trojkaty',len(ZI['f']),'->',len(fz)); ui,jj=np.unique(fz,return_inverse=True)
np.savez('zielen.npz',v=np.concatenate([ZI['v'][ui]]+V).astype(np.float32),f=np.concatenate([jj.reshape(-1,3)]+[a+len(ui) for a in F]),c=np.concatenate([ZI['c'][ui]]+K).astype(np.float32))
for nz,d,vk in(('ogrodzenia',DE,'ogrodzenia_v'),('ulica',DE,'ulica_v'),('rek',RE,'v')): w=shapely.contains_xy(ST,d[vk][:,0],d[vk][:,1]); print('w kwartalach',nz,int(w.sum())); m=np.zeros(len(w)); 
def hz(x,y):
    for i in GAR:
        if shapely.contains_xy(Q[i]['z'],x,y): return float(H(i,x,y))
    return None
def popraw(l,m,nowe):
    a=np.array(l,float).reshape(-1,m); w=shapely.contains_xy(usu,a[:,0],a[:,1]); print('usuniete',int(w.sum()),'nowe',len(nowe)); return np.r_[a[~w],np.array(nowe,float).reshape(-1,m)]
r_=lambda a,q=1:[round(float(v),q) for t in a for v in t]
a=popraw(SN['treesNew'],5,DP); SN['treesNew']=r_(a); s=popraw(SN['shrubs'],5,KR); SN['shrubs']=r_(s,2); D3['nowe']=popraw(D3['nowe'],5,DP).tolist(); D3['krzewy']=popraw(D3['krzewy'],5,KR).tolist()
e=np.array(SN['treesPlan']).reshape(-1,4); w=shapely.contains_xy(ST,e[:,0],e[:,1]); print('istniejace drzewa w kwartalach',int(w.sum())); SN['treesPlan']=r_(e[~w]); p=np.array(D3['pro']); D3['pro']=p[~shapely.contains_xy(ST,p[:,0],p[:,1])].tolist()
wyc=unary_union(wyc); ma=~shapely.contains_xy(wyc,SZ[:,0],SZ[:,1]); print('usuniete drzewa uliczne',int((~ma).sum())); json.dump(SZ[ma].tolist(),open('szpalery.json','w')); e=np.array(SN['treesStreet']).reshape(-1,4); SN['treesStreet']=r_(e[~shapely.contains_xy(wyc,e[:,0],e[:,1])],2)
json.dump(SN,open('scena_nowa.json','w'),separators=(',',':')); json.dump(D3,open('drzewa3.json','w')); json.dump(FA,open('fasady.json','w')); json.dump(SC,open('scena2.json','w')); np.savez('siatki.npz',**SI)
pickle.dump({i:{k:Q[i][k] for k in('z','ko','a','g','wy','top','osk','pl','k')} for i in GAR},open('nasyp.pkl','wb'))
for l in raport: print(*l)
print('nowe trojkaty',sum(map(len,F)),'trawnik',len(SI['trawnik_f']))
# stare panele fasad garazy: zostaja w pliku (numeracja paneli innych budynkow sie nie zmienia), ale bez wysokosci i pod ziemia
pn=np.fromfile(Z+'panele.bin','<i2').reshape(-1,6).copy(); zk=sorted((int(k),v) for k,v in FA['zak'].items()); ko_=dict(zip([k for k,_ in zk],[v for _,v in zk[1:]]+[FA['pan']])); zk=dict(zk)
for i in GAR: pn[zk[i]:ko_[i],2]=-1000; pn[zk[i]:ko_[i],3]=0; print('panele garazu',i,ko_[i]-zk[i])
pn.tofile('panele.bin')
