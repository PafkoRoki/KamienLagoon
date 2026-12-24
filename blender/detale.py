# Detale na terenie projektowanym: szpalery i zywoploty w pasach drogowych, znaki, latarnie przy przejsciach, ogrodzenia dzialek z domami.
# Po siatka.py. Zapisuje detale.npz, szpalery.json i dopisuje treesStreet do scena_nowa.json
import pickle,json,math,numpy as np,shapely
from shapely.geometry import Point,LineString,Polygon
from shapely.ops import unary_union,nearest_points
from shapely.prepared import prep
from scipy import ndimage as ndi
D=pickle.load(open('ulice5.pkl','rb')); C,Q=D['C'],D['ruch']; P=np.load('teren_proj.npy'); Jp=Q['Jp']; BU,DO=D['BU'],D['DO']
z=lambda x,y: float(ndi.map_coordinates(P,[[675-y-.5],[x+700-.5]],order=1,mode='nearest')[0])
un=lambda v:np.asarray(v,float)/np.linalg.norm(v); lv=lambda u:np.array([-u[1],u[0]])
def na(l,s): a=np.array(l.interpolate(s).coords[0]); b=np.array(l.interpolate(min(s+.8,l.length)).coords[0]); c=np.array(l.interpolate(max(s-.8,0)).coords[0]); return a,un(b-c)
class M:
    def __init__(s): s.v,s.f,s.c=[],[],[]
    def quad(s,p,k): n=len(s.v); s.v+=[tuple(map(float,q)) for q in p]; s.c+=[k]*len(p); s.f+=[(n,n+i,n+i+1) for i in range(1,len(p)-1)]
    def pryzma(s,p,z0,z1,k,top=None):      # p: obrys 2D przeciwnie do zegara; z0,z1 liczby lub listy
        n=len(p); z0=z0 if hasattr(z0,'__len__') else [z0]*n; z1=z1 if hasattr(z1,'__len__') else [z1]*n
        for i in range(n): j=(i+1)%n; s.quad([(*p[i],z0[i]),(*p[j],z0[j]),(*p[j],z1[j]),(*p[i],z1[i])],k)
        s.quad([(*q,h) for q,h in zip(p,z1)],top or k)
    def slup(s,p,r,z0,z1,k): x,y=p; s.pryzma([(x-r,y-r),(x+r,y-r),(x+r,y+r),(x-r,y+r)],z0,z1,k)
    def zapis(s): return dict(v=np.array(s.v,np.float32),f=np.array(s.f),c=np.array(s.c,np.float32))
U,O=M(),M()
SZARY,CZERW,ZOLTY,NIEB,BIAL=(.33,.34,.35),(.6,.02,.02),(.9,.62,.02),(.01,.12,.45),(.9,.9,.88)
# --- znaki pionowe
def tarcza(p,n,z0,ksz,r,k,off=0.):       # wielokat w plaszczyznie prostopadlej do n
    t=lv(n); a=[math.radians(x) for x in {'tri':(270,30,150),'kwa':(225,315,45,135),'kol':range(0,360,36)}[ksz]]; b=np.array(p)+n*(.05+off)
    U.quad([(*(b+t*math.cos(x)*r),z0+math.sin(x)*r) for x in a],k)
pz=[]
for typ,l,s,sg in Q['znP']:
    if s>l.length-1: continue
    a,u=na(l,s); w=lv(u)*(sg or 1); n=u if sg>=0 else -u
    if sg==0: p=a
    else:
        e=LineString([a,a+w*12]).difference(Jp); e=np.array(min(getattr(e,'geoms',[e]),key=lambda q:q.distance(Point(a))).coords[0]) if not e.is_empty else a+w*3
        p=e+w*(.95 if typ!='LAMPA' else .8)
        if BU.union(DO).distance(Point(p))<.3: continue
    h=z(*p); 
    if typ=='LAMPA':       # doswietlenie przejscia
        U.slup(p,.07,h,h+6,SZARY); q=p-w*1.6; t=u*.09; U.pryzma([tuple(p-t),tuple(p+t),tuple(q+t),tuple(q-t)] if t[0]*(q-p)[1]-t[1]*(q-p)[0]>0 else [tuple(p+t),tuple(p-t),tuple(q-t),tuple(q+t)],h+5.9,h+6.05,SZARY,BIAL); pz.append(tuple(p)); continue
    H={'A7C12':3.5,'A7':3.0,'D6':3.0,'C9':1.5}[typ]; U.slup(p,.035,h,h+H,SZARY); pz.append(tuple(p))
    if typ in('A7','A7C12'):
        zz=h+(3.15 if typ=='A7C12' else 2.7); tarcza(p,n,zz,'tri',.52,CZERW); tarcza(p,n,zz,'tri',.36,ZOLTY,.01)
    if typ=='A7C12': tarcza(p,n,h+2.45,'kol',.36,NIEB); [tarcza(np.array(p)+lv(n)*.17*math.cos(x),n,h+2.45+.17*math.sin(x),'tri',.09,BIAL,.01) for x in(1.57,3.67,5.76)]
    if typ=='D6': tarcza(p,n,h+2.6,'kwa',.45,NIEB); tarcza(p,n,h+2.6-.02,'tri',.0001,BIAL,.01); t=lv(n); b=p+n*.06; U.quad([(*(b-t*.24),h+2.42),(*(b+t*.24),h+2.42),(*b,h+2.86)],BIAL)
    if typ=='C9': tarcza(p,n,h+1.35,'kol',.3,NIEB); tarcza(p,n,h+1.33,'kol',.1,BIAL,.01); U.slup(p,.13,h,h+.85,ZOLTY)
    tyl={'A7C12':3.15,'A7':2.7,'D6':2.6,'C9':1.35}[typ]; tarcza(p,-n,h+tyl,{'A7C12':'tri','A7':'tri','D6':'kwa','C9':'kol'}[typ],.4 if typ!='C9' else .28,SZARY,-.06)
# --- wjazdy do parkingow wielopoziomowych: portal, brama na dwa pasy, szlabany, tablica P i strzalki
def pokaz(p,n,h,w,k):                    # wielokaty (bok, wysokosc) na plaszczyznie prostopadlej do n
    t=lv(n)
    for q in w: U.quad([(*(p+t*a),h+b) for a,b in q[::-1]],k)
for m,n,z0,dl,rondo,dc in D['wjazdy']:
    t=lv(n); h=z(*(m+n*1.5)); X=lambda a,b:tuple(m+t*a+n*b)
    def bx(a0,a1,b0,b1,h0,h1,k,top=None): U.pryzma([X(a0,b1),X(a0,b0),X(a1,b0),X(a1,b1)][::-1],h+h0,h+h1,k,top)
    CIEN,GRAF=(.012,.014,.016),(.075,.09,.095)
    U.quad([(*X(-3.3,.16),h-.02),(*X(3.3,.16),h-.02),(*X(3.3,.16),h+2.7),(*X(-3.3,.16),h+2.7)],CIEN)       # otwarta brama
    for a0,a1 in((-3.8,-3.25),(-.22,.22),(3.25,3.8)): bx(a0,a1,-.2,1.3,-.1,2.7,GRAF)
    bx(-3.8,3.8,-.2,1.3,2.7,3.75,GRAF); bx(-3.25,3.25,1.28,1.36,2.36,2.5,(.9,.62,.02))                        # nadproze i belka ograniczajaca wysokosc
    c=m+n*1.33; pokaz(c,n,h,[[(-.45,2.78),(.45,2.78),(.45,3.68),(-.45,3.68)]],NIEB); pokaz(c+n*.02,n,h,[[(-.22,2.9),(-.08,2.9),(-.08,3.56),(-.22,3.56)],[(-.08,3.44),(.2,3.44),(.2,3.56),(-.08,3.56)],[(-.08,3.16),(.2,3.16),(.2,3.28),(-.08,3.28)],[(.1,3.28),(.22,3.28),(.22,3.44),(.1,3.44)]],BIAL)
    if not rondo: bx(-.3,.3,3.2,6.2,0,.14,(.62,.61,.58)); bx(-.16,.16,4.6,4.9,.14,1.3,ZOLTY)                                 # wysepka z automatem
    s0=-3.0 if rondo else 0            # przy rondzie szlabany sa w bramie, a auta czekaja w budynku
    for s in(-1,1):                      # szlabany: slupek na wysepce, ramie nad pasem
        bx(*sorted((s*.02,s*.24)),3.9+s0,4.15+s0,0,1.15,CZERW)
        for i in range(6): bx(*sorted((s*(.24+i*.48),s*(.24+(i+1)*.48))),3.98+s0,4.07+s0,.98,1.1,CZERW if i%2 else BIAL)
    for s,kier in((1,-1),(-1,1)):        # ruch prawostronny: jadac do budynku prawy pas
        b0=(4.9 if kier<0 else 2.5) if rondo else 8.9 if kier<0 else 6.5; 
        pr=[X(s*1.75+a,b0+kier*b) for a,b in((-.09,0),(.09,0),(.09,1.5),(-.09,1.5))]; gr=[X(s*1.75+a,b0+kier*b) for a,b in((-.36,1.5),(.36,1.5),(0,2.4))]
        for w in(pr,gr): w=w if Polygon(w).exterior.is_ccw else w[::-1]; U.quad([(*q,z(*q)+.012) for q in w],BIAL)
    if rondo:                            # wyjazd na rondo: trojkaty P-13 przed jezdnia ronda, przejscie P-10 oraz znak A-7 z C-12
        for a in(-2.7,-1.9,-1.1,-.3):
            w=[X(a-.28,dl-.2),X(a+.28,dl-.2),X(a,dl-.9)]; w=w if Polygon(w).exterior.is_ccw else w[::-1]; U.quad([(*q,z(*q)+.012) for q in w],BIAL)
        for a in np.arange(-3.25,3.2,1.):
            w=[X(a,5.75),X(a+.5,5.75),X(a+.5,8.5),X(a,8.5)]; w=w if Polygon(w).exterior.is_ccw else w[::-1]; U.quad([(*q,z(*q)+.012) for q in w],BIAL)
        p=np.array(X(-3.95,5.3)); hh=z(*p); U.slup(p,.035,hh,hh+3.5,SZARY); tarcza(p,-n,hh+3.15,'tri',.52,CZERW); tarcza(p,-n,hh+3.15,'tri',.36,ZOLTY,.01); tarcza(p,-n,hh+2.45,'kol',.36,NIEB); [tarcza(p+lv(-n)*.17*math.cos(x),-n,hh+2.45+.17*math.sin(x),'tri',.09,BIAL,.01) for x in(1.57,3.67,5.76)]; tarcza(p,n,hh+3.15,'tri',.4,SZARY,-.06); pz.append(tuple(p))
    pz.append(tuple(m+n*(dl+1)))
# --- szpalery i zywoploty: srodek pasa zieleni przy jezdni
rab=C['rabata']; rp=prep(rab.buffer(-.28)); prz=shapely.MultiPoint([na(l,r)[0] for l,r,_,_ in Q['przej']]); zm=shapely.MultiPoint(pz); bud=BU.union(DO); zj=C['zjazd']; tw=unary_union([C['chodnik'],C['podworze'],Jp]); szp=[]; ziel=[(.055,.11,.03),(.075,.13,.035),(.06,.125,.04)]
for nr,(k0,k1,l) in enumerate(Q['osie']):
    for sg in(1,-1):
        S=np.arange(9,l.length-1,1.); X=[]
        for s in S:
            a,u=na(l,s); w=lv(u)*sg; g=LineString([a,a+w*9]).intersection(rab); g=[q for q in getattr(g,'geoms',[g]) if q.geom_type=='LineString' and q.length>1.0]
            if not g: X.append(None); continue
            q=min(g,key=lambda q:q.distance(Point(a))); d0=q.distance(Point(a)); ke=LineString([a,a+w*9]).intersection(Jp).length; m=min(d0+q.length/2,ke+1.6); m=max(m,ke+.95)
            X.append((a+w*m,q.length) if m<d0+q.length-.3 else None)
        ost=-99; zaj=[]
        for i,x in enumerate(X):       # drzewo co 8 m, min. 10 m od osi przejscia
            if x is None or S[i]-ost<8: continue
            p=Point(x[0])
            if prz.distance(p)<10 or zj.distance(p)<3 or bud.distance(p)<2.6 or zm.distance(p)<2.5 or D['las'].contains(p) or any(math.hypot(p.x-t[0],p.y-t[1])<5.5 for t in szp): continue
            ost=S[i]; szp.append((p.x,p.y,round(z(p.x,p.y),2),round(6.4+(len(szp)*7%5)*.16,2))); zaj.append(i)
        kol=ziel[nr%3]; run=[]
        def zywo(run):
            if len(run)<3: return
            c=np.array(run); t=np.gradient(c,axis=0); t/=np.linalg.norm(t,axis=1)[:,None]; o=np.c_[-t[:,1],t[:,0]]*.33; L,R=c+o,c-o; Z=[z(*q) for q in c]
            for i in range(len(c)-1):
                A=[L[i],L[i+1],R[i+1],R[i]]; za,zb=Z[i],Z[i+1]; h=.55; jas=tuple(min(1,q*1.5) for q in kol)
                U.quad([(*L[i],za),(*L[i+1],zb),(*L[i+1],zb+h),(*L[i],za+h)][::-1],kol); U.quad([(*R[i],za),(*R[i+1],zb),(*R[i+1],zb+h),(*R[i],za+h)],kol); U.quad([(*R[i],za+h),(*R[i+1],zb+h),(*L[i+1],zb+h),(*L[i],za+h)],jas)
            for i,s_ in((0,1),(-1,-1)): U.quad([(*L[i],Z[i]),(*R[i],Z[i]),(*R[i],Z[i]+.55),(*L[i],Z[i]+.55)][::s_],kol)
        for i,x in enumerate(X):
            ok=x is not None and rp.contains(Point(x[0])) and prz.distance(Point(x[0]))>5 and zj.distance(Point(x[0]))>1 and not any(abs(i-j)<1 for j in zaj) and zm.distance(Point(x[0]))>.8
            if ok and (not run or np.linalg.norm(x[0]-run[-1])<1.6): run.append(x[0])
            else: zywo(run); run=[x[0]] if ok else []
        zywo(run)
# --- ogrodzenia: wspolna granica = jeden plot
G=[max(getattr(g,'geoms',[g]),key=lambda q:q.area) for *_,g in Q['dz']]; lin=[]
for g in G:
    r=shapely.segmentize(g.exterior,1.); r=r if not lin else r.difference(unary_union(lin).buffer(.35)); lin+= [q for q in getattr(r,'geoms',[r]) if q.length>.6]
bra=unary_union([LineString([a-t*2.15,a+t*2.15]).buffer(.6,cap_style='flat') for _,a,t,_ in Q['bramy']]); PL,SL,BR=(.33,.27,.2),(.24,.2,.15),(.13,.09,.06); MUR=(.62,.6,.56); dl=0
def przeslo(a,b,mur=True,kol=PL):
    a,b=np.array(a),np.array(b); t=un(b-a); o=lv(t)*.09; za,zb=z(*a),z(*b)
    if mur: O.pryzma([tuple(a-o),tuple(b-o),tuple(b+o),tuple(a+o)],[za-.3,zb-.3,zb-.3,za-.3],[za+.25,zb+.25,zb+.25,za+.25],MUR)
    for h0,h1 in((.32,.66),(.72,1.06),(1.12,1.46)) if mur else ((.12,.55),(.6,1.03),(1.08,1.5)): O.quad([(*a,za+h0),(*b,zb+h0),(*b,zb+h1),(*a,za+h1)],kol)
for l in lin:
    x=l.simplify(.03).difference(bra)
    for q in getattr(x,'geoms',[x]):
        if q.geom_type!='LineString' or q.length<.3: continue
        dl+=q.length; c=list(q.coords)
        for a,b in zip(c,c[1:]):
            L_=math.dist(a,b); n=max(1,round(L_/2.5)); pt=[np.array(a)+(np.array(b)-np.array(a))*i/n for i in range(n+1)]
            for i in range(n): przeslo(pt[i],pt[i+1]); O.slup(pt[i],.05,z(*pt[i])-.2,z(*pt[i])+1.55,SL)
        O.slup(c[-1],.05,z(*c[-1])-.2,z(*c[-1])+1.55,SL)
for _,a,t,_ in Q['bramy']:
    for e in(-2.1,2.1): p=a+t*e; O.slup(p,.17,z(*p)-.2,z(*p)+1.7,MUR)
    przeslo(a-t*1.93,a+t*1.93,False,BR)
r={}; [r.update({k+'_'+q:x for q,x in m.zapis().items()}) for k,m in(('ogrodzenia',O),('ulica',U))]; np.savez('detale.npz',**r)
sc=json.load(open('scena_nowa.json')); ls=shapely.MultiPoint([t[:2] for t in szp]); pl=unary_union(lin)
t=np.array(sc['treesPlan']).reshape(-1,4); ok=[not(ls.distance(Point(a[0],a[1]))<3.5 or pl.distance(Point(a[0],a[1]))<1.3 or zm.distance(Point(a[0],a[1]))<1.5 or prz.distance(Point(a[0],a[1]))<8) for a in t]; t=t[ok]
sc['treesPlan']=[round(float(v),1) for v in t.ravel()]; sc['treesStreet']=[round(float(v),2) for q in szp for v in q]; json.dump(sc,open('scena_nowa.json','w'),separators=(',',':')); json.dump(szp,open('szpalery.json','w')); json.dump(dict(pro=t.tolist()),open('drzewa3.json','w'))
print('szpaler',len(szp),'min od osi przejscia %.1f'%min(prz.distance(Point(q[:2])) for q in szp),'od budynku %.1f'%min(bud.distance(Point(q[:2])) for q in szp),'od jezdni %.2f'%min(Jp.distance(Point(q[:2])) for q in szp),'usuniete drzewa',len(ok)-sum(ok),'plot m',round(dl),'bramy',len(Q['bramy']),'znaki+lampy',len(pz),'trojkaty',len(O.f),len(U.f))
