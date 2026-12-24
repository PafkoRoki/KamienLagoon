# Wyposazenie terenow rekreacyjnych (rek.pkl z rekreacja.py) na terenie z siatka.py. Po detale.py. Zapisuje rek.npz, dopisuje drzewa do scena_nowa.json
import pickle,json,math,numpy as np,shapely
from shapely.geometry import Point,LineString,Polygon,box
from shapely.ops import unary_union
from shapely import affinity
from scipy import ndimage as ndi
D=pickle.load(open('ulice5.pkl','rb')); K=pickle.load(open('rek.pkl','rb')); R=D['R']; BU=D['BU'].union(D['DO']); P=np.load('teren_proj.npy'); rng=np.random.default_rng(4)
z=lambda x,y: float(ndi.map_coordinates(P,[[675-y-.5],[x+700-.5]],order=1,mode='nearest')[0])
parts=lambda g:[q for q in getattr(g,'geoms',[g]) if q.geom_type=='Polygon']
V,F,C=[],[],[]
def quad(p,k): n=len(V); V.extend(tuple(map(float,q)) for q in p); C.extend([k]*len(p)); F.extend((n,n+i,n+i+1) for i in range(1,len(p)-1))
class L:                                   # lokalny uklad obiektu: poczatek, obrot, poziom gruntu
    def __init__(s,x,y,k=0,h=None): s.x,s.y=x,y; s.c,s.s=math.cos(math.radians(k)),math.sin(math.radians(k)); s.h=z(x,y) if h is None else h
    def __call__(s,a,b,h=0): return (s.x+a*s.c-b*s.s,s.y+a*s.s+b*s.c,s.h+h)
    def bryla(s,p,h0,h1,k,top=None,q=None):  # obrys p u dolu, q u gory
        q=q or p; n=len(p)
        for i in range(n): j=(i+1)%n; quad([s(*p[i],h0),s(*p[j],h0),s(*q[j],h1),s(*q[i],h1)],k)
        quad([s(*a,h1) for a in q],top or k)
    def bx(s,a0,a1,b0,b1,h0,h1,k,top=None): s.bryla([(a0,b0),(a1,b0),(a1,b1),(a0,b1)],h0,h1,k,top)
    def slup(s,a,b,r,h0,h1,k): s.bx(a-r,a+r,b-r,b+r,h0,h1,k)
    def stozek(s,a,b,r,h0,h1,k,n=6,r1=.02,fi=0): s.bryla([(a+r*math.cos(fi+t*2*math.pi/n),b+r*math.sin(fi+t*2*math.pi/n)) for t in range(n)],h0,h1,k,None,[(a+r1*math.cos(fi+t*2*math.pi/n),b+r1*math.sin(fi+t*2*math.pi/n)) for t in range(n)])
    def belka(s,p,q,r,k):                    # skosna belka miedzy punktami lokalnymi 3D
        p,q=np.array(p,float),np.array(q,float); u=(q-p)/np.linalg.norm(q-p); w=np.cross(u,[0,0,1] if abs(u[2])<.9 else [1,0,0]); w/=np.linalg.norm(w); v=np.cross(w,u); o=[w*r+v*r,-w*r+v*r,-w*r-v*r,w*r-v*r]
        for i in range(4): j=(i+1)%4; quad([s(*(p+o[i])),s(*(p+o[j])),s(*(q+o[j])),s(*(q+o[i]))],k)
DR,DRC,DRJ=(.36,.21,.1),(.2,.11,.05),(.55,.36,.19); STAL,BIAL,CZER,ZOL,NIEB=(.3,.32,.33),(.88,.88,.85),(.6,.1,.05),(.85,.5,.05),(.03,.2,.38); PIAS=(.72,.56,.32); ZIEL=(.12,.22,.05)
def lawka(l,op=True):
    l.bx(-.9,.9,-.22,.22,.4,.48,DRJ); [l.bx(e-.05,e+.05,-.2,.2,0,.4,STAL) for e in(-.7,.7)]
    if op: l.bx(-.9,.9,.2,.26,.55,.9,DRJ)
def kosz(l,a,kier):                          # tablica i obrecz; kier: strona boiska
    l.slup(a,0,.09,0,3.3,STAL); l.belka((a,0,3.2),(a+kier*1.1,0,3.3),.06,STAL); l.bx(a+kier*1.1-.04,a+kier*1.1+.04,-.9,.9,2.9,3.95,BIAL); l.bx(*sorted((a+kier*1.2,a+kier*1.65)),-.23,.23,3.02,3.08,CZER)
def siatka_(l,a,b0,b1,H,k=STAL,ile=5):       # pilkochwyt wzdluz osi b
    n=max(1,round(abs(b1-b0)/3)); [l.slup(a,b0+(b1-b0)*i/n,.05,0,H,k) for i in range(n+1)]; [l.bx(a-.02,a+.02,*sorted((b0,b1)),h-.02,h+.02,k) for h in np.linspace(.15,H,ile)]
for o in K['O']:
    t=o['typ']; l=L(o['x'],o['y'],o.get('k',0)) if 'x' in o else None
    if t=='wielo':
        w,h=o['w']/2,o['h']/2
        for e in(-1,1):
            for b in(-1.5,1.5): l.slup(e*w,b,.05,0,2.05,BIAL)
            l.bx(e*w-.05,e*w+.05,-1.55,1.55,2,2.1,BIAL); l.bx(*sorted((e*w,e*(w+.9))),-1.5,1.5,0,.04,BIAL); [l.belka((e*w,b,2.05),(e*(w+.9),b,.05),.03,BIAL) for b in(-1.5,1.5)]; kosz(l,e*(w+1.2),-e); siatka_(l,e*(w+1.85),-h-1.6,h+1.6,4)
            for a in(-w*.62,w*.62): l.slup(a,e*(h+1.7),.08,0,8,STAL); l.bx(a-.45,a+.45,*sorted((e*(h+1.7),e*(h+1.2))),7.9,8.1,STAL)
    elif t=='3x3':
        kosz(l,-o['w']/2-.3,1); siatka_(l,-o['w']/2-.85,-6,6,3); la=L(*l(3,-6.1)[:2],o['k']+180); lawka(la,False)
    elif t=='padel':
        w,h=10,5
        for e in(-1,1):
            siatka_(l,e*w,-h,h,3.9,NIEB,4)
            n=10; [l.slup(-w+2*i,e*h,.05,0,3.9 if i in(0,1,9,10) else 2.9,NIEB) for i in range(n+1)]; [l.bx(-w,w,e*h-.02,e*h+.02,q-.02,q+.02,NIEB) for q in(.15,1.4,2.9)]
            for a in(-6,6): l.slup(a,e*(h+.5),.07,0,6,STAL); l.bx(a-.4,a+.4,*sorted((e*(h+.5),e*(h-.1))),5.9,6.1,STAL)
        l.bx(-.02,.02,-h,h,.1,.92,(.12,.13,.14)); l.bx(-.03,.03,-h,h,.86,.94,BIAL)
    elif t=='plaza':
        [l.slup(0,e*4.7,.07,0,2.6,NIEB) for e in(-1,1)]; l.bx(-.02,.02,-4.7,4.7,1.5,2.45,(.8,.78,.7)); [l.bx(-.04,.04,-4.7,4.7,q-.05,q+.05,ZOL) for q in(1.5,2.45)]; la=L(*l(4,6.6)[:2],o['k']); lawka(la); la=L(*l(-4,6.6)[:2],o['k']); lawka(la)
    elif t=='pump':
        c=np.array(LineString(o['os']).segmentize(.8).coords)[:-1]; n=len(c); u=np.roll(c,-1,0)-np.roll(c,1,0); u/=np.linalg.norm(u,axis=1)[:,None]; w=np.c_[-u[:,1],u[:,0]]; s=np.cumsum(np.r_[0,np.linalg.norm(np.diff(c,axis=0),axis=1)]); f=2*math.pi*round(s[-1]/5.2)/n; H=[.18+.42*(1-math.cos(i*f)) for i in range(n)]
        for i in range(n):
            j=(i+1)%n; q=[]
            for m in(i,j): g=z(*c[m]); q.append([(*(c[m]+w[m]*2.3),g+.02),(*(c[m]+w[m]*1.15),g+H[m]+.12),(*(c[m]-w[m]*1.15),g+H[m]+.12),(*(c[m]-w[m]*2.3),g+.02)])
            for a,kk in((0,(.34,.24,.13)),(1,(.13,.14,.15)),(2,(.34,.24,.13))): quad([q[0][a],q[1][a],q[1][a+1],q[0][a+1]],kk)
        m=c.mean(0); l=L(*m); [l.stozek(a,b,1.1,0,.9,ZIEL,7,.5) for a,b in((-2,1),(1.5,-1.5),(2,2))]
    elif t=='wydma':
        g=o['g']; c=np.array(g.centroid.coords[0]); r=np.array(g.exterior.coords)[::3]; r=r if len(r)>8 else np.array(g.exterior.coords)[:-1]; pr=[(1,.02),(.78,.38),(.52,.78),(.26,.97)]; pier=[[(*(c+(p-c)*a),z(*p)*a+z(*c)*(1-a)+o['h']*b) for p in r] for a,b in pr]; n=len(r)
        for (A,B,kk) in zip(pier,pier[1:],((.66,.5,.27),(.74,.58,.34),(.78,.63,.39))): [quad([A[i],A[(i+1)%n],B[(i+1)%n],B[i]],kk) for i in range(n)]
        quad(pier[-1],(.8,.66,.42)); l=L(*c)
        for _ in range(16): a=rng.uniform(0,6.3); q=rng.uniform(1.6,2.6); l.stozek(q*math.cos(a),q*math.sin(a),.16,o['h']*.35,o['h']*.7+rng.uniform(.5,.9),(.22,.34,.10),3,.02,a)
    elif t=='wieza':
        [l.slup(a,b,.1,0,3.6,DR) for a in(-1.2,1.2) for b in(-1.2,1.2)]; l.bx(-1.35,1.35,-1.35,1.35,1.9,2.05,DRJ); l.bryla([(-1.7,-1.7),(1.7,-1.7),(1.7,1.7),(-1.7,1.7)],3.6,4.7,CZER,None,[(-.05,-.05),(.05,-.05),(.05,.05),(-.05,.05)]); [l.bx(*q,2.35,2.75,DRJ) for q in((-1.25,1.25,1.2,1.28),(-1.25,1.25,-1.28,-1.2))]
        quad([l(1.3,-.45,2.0),l(5,-.45,.3),l(5,.45,.3),l(1.3,.45,2.0)],ZOL); [quad([l(1.3,b,2.0),l(5,b,.3),l(5,b,.6),l(1.3,b,2.35)],ZOL) for b in(-.45,.45)]; [l.belka((-3,b,.05),(-1.3,b,2),.05,DR) for b in(-1,0,1)]; [l.belka((-3+1.7*q,-1,.05+1.95*q),(-3+1.7*q,1,.05+1.95*q),.04,DR) for q in(.2,.45,.7)]
    elif t=='klody':
        for i,(a,b,q,h) in enumerate(((0,0,0,.35),(2.6,1.2,50,.55),(-2.4,1.4,-40,.45))): m=L(*l(a,b)[:2],o['k']+q); m.belka((-1.7,0,h),(1.7,0,h),.21,DR); [m.slup(e,0,.13,0,h,DRC) for e in(-1.2,1.2)]
        [l.stozek(-1.5+i*.8,-1.8-.25*(i%2),.24,0,.3+.16*i,DRJ,6,.24) for i in range(5)]
    elif t=='szalas': l.stozek(0,0,1.45,0,2.5,(.23,.25,.08),7,.25); l.bx(-.4,.4,-1.42,-1.2,0,1.15,(.06,.05,.03))
    elif t=='ogrodzenie':
        g=o['g'].buffer(.45); r=g.exterior; b=r.interpolate(r.project(Point(o['brama']))); x=r.difference(b.buffer(.8)); 
        if x.geom_type=='MultiLineString': x=shapely.ops.linemerge(x); x=x if x.geom_type=='LineString' else max(x.geoms,key=lambda q:q.length)
        n=max(4,round(x.length/2.2)); p=[x.interpolate(i/n,normalized=True).coords[0] for i in range(n+1)]
        for i in range(n+1): a=L(*p[i]); a.slup(0,0,.05,-.1,1.12,DRC)
        for a,b in zip(p,p[1:]):
            for h in(.3,.62,.95): quad([(*a,z(*a)+h),(*b,z(*b)+h),(*b,z(*b)+h+.13),(*a,z(*a)+h+.13)],DRJ)
    elif t=='statek':
        kad=[(-3.6,-1.3),(1.6,-1.45),(4.6,0),(1.6,1.45),(-3.6,1.3)]; dol=[(a*.85,b*.7) for a,b in kad]; l.bryla(dol,0,1.35,DR,DRJ,kad); [quad([l(*kad[i],1.35),l(*kad[(i+1)%5],1.35),l(*kad[(i+1)%5],1.95),l(*kad[i],1.95)],DRC if i!=4 else DRJ) for i in range(5)]; l.bx(-3.3,-1.5,-1,1,1.35,2.7,DRJ,CZER)
        l.slup(.4,0,.1,1.3,7,DR); l.bx(.25,.55,-1.9,1.9,5.6,5.72,DR); l.bx(-.35,1.15,-.6,.6,4.9,5.02,DRJ); quad([l(.45,-1.8,5.6),l(.9,-1.7,2.7),l(.9,1.7,2.7),l(.45,1.8,5.6)],(.88,.82,.68)); quad([l(.4,0,7),l(-.7,0,6.75),l(.4,0,6.5)],CZER)
        quad([l(-.6,1.35,1.6),l(-.6,4.6,.25),l(.3,4.6,.25),l(.3,1.35,1.6)],ZOL); [l.belka((4.3,0,1.9),(.4,b,5),.025,DRC) for b in(-.2,.2)]
    elif t=='glaz': l.stozek(0,0,o['r'],-.1,o['r']*.8,(.42,.41,.38),7,o['r']*.55,rng.uniform(0,1))
    elif t=='pergola':
        w,h=o['w']/2,o['h']/2; n=4
        for b in(-h,h): [l.slup(-w+2*w*i/n,b,.08,0,2.6,DR) for i in range(n+1)]; l.bx(-w-.3,w+.3,b-.06,b+.06,2.6,2.78,DR)
        [l.bx(-w+a-.05,-w+a+.05,-h-.4,h+.4,2.78,2.92,DRJ) for a in np.arange(0,2*w+.1,.8)]; [l.stozek(-w+2*w*i/n+.3,h,.4,0,2.9,(.14,.24,.06),5,.35) for i in(0,2,4)]
    elif t=='stol': l.slup(0,0,.12,0,.7,STAL); l.bx(-.5,.5,-.5,.5,.7,.78,BIAL,(.35,.33,.3)); [l.bx(a-.25,a+.25,-.2,.2,0,.45,DRJ) for a in(-.95,.95)]
    elif t=='scena':
        g=o['g']; c=g.centroid; l=L(c.x,c.y,o['k']); h=l.h
        l.bx(-4.4,4.4,-2.9,2.9,-.1,.6,DRC,DRJ); [l.slup(a,b,.11,.6,4.6 if b>0 else 5.4,STAL) for a in(-4,4) for b in(-2.5,2.5)]; A=[l(-4.8,-3.4,5.6),l(4.8,-3.4,5.6),l(4.8,3.2,4.6),l(-4.8,3.2,4.6)]; quad(A,(.86,.83,.76)); quad([(a,b,q-.18) for a,b,q in A],(.6,.56,.5)); [quad([A[i],A[(i+1)%4],(*A[(i+1)%4][:2],A[(i+1)%4][2]-.18),(*A[i][:2],A[i][2]-.18)],(.8,.77,.7)) for i in range(4)]; quad([l(-4,2.5,.6),l(4,2.5,.6),l(4,2.5,4.6),l(-4,2.5,4.6)],DR)
    elif t=='fontanna':
        l.stozek(0,0,.16,0,3.2,(.75,.87,.93),5,.05); [l.stozek(q*math.cos(a),q*math.sin(a),.11,0,hh,(.72,.86,.92),5,.03) for q,m,hh in((1.8,6,2.1),(3.7,10,1.3)) for a in np.arange(m)*2*math.pi/m]
    elif t=='lawka':
        if BU.distance(Point(o['x'],o['y']))<1 or (o.get('promenada') and unary_union([R[k] for k in('plac','ogrod')]).distance(Point(o['x'],o['y']))<.6): continue
        lawka(l)
    elif t=='tablica': [l.slup(a,0,.05,0,1.7,DR) for a in(-.5,.5)]; l.bx(-.65,.65,-.04,.04,.9,1.65,ZIEL)
    elif t=='lawenda':
        g=o['g'].buffer(-.7); x0,y0,x1,y1=g.bounds
        for i,y in enumerate(np.arange(y0+.5,y1,1.5)):
            q=LineString([(x0-1,y),(x1+1,y)]).intersection(g)
            for r in getattr(q,'geoms',[q]):
                if r.length<1: continue
                xs=np.linspace(r.coords[0][0],r.coords[-1][0],max(2,round(r.length/1.1))); [L(a,y+rng.uniform(-.1,.1)).stozek(0,0,.52,0,rng.uniform(.45,.65),((.10,.22,.07),(.15,.29,.09),(.12,.25,.06),(.19,.33,.10))[i%4],6,.34,a) for a in xs]
    elif t=='kiosk': l.bx(-2,2,-1.4,1.4,0,2.8,(.8,.77,.7),(.25,.26,.26)); l.bx(-1.5,1.5,-1.45,-1.38,1,2.1,(.1,.14,.16)); quad([l(-1.8,-1.4,2.6),l(1.8,-1.4,2.6),l(1.8,-2.7,2.2),l(-1.8,-2.7,2.2)],CZER)
    elif t=='parasol': l.slup(0,0,.04,0,2.5,STAL); l.stozek(0,0,1.5,2.15,2.8,BIAL if rng.random()<.5 else CZER,8,.05); l.stozek(0,0,.45,.68,.74,DRJ,8,.45); [l.bx(a-.2,a+.2,b-.2,b+.2,0,.45,DR) for a,b in((.85,0),(-.85,0),(0,.85))]
    elif t=='skrzynia':
        g=o['g']; c=g.centroid; h=z(c.x,c.y); r=list(shapely.geometry.polygon.orient(g).exterior.coords)[:-1]; L(0,0,0,h).bryla(r,-.1,.55,DR,(.09,.06,.03)); q=np.array(r); m=q.mean(0); u=(q[1]-q[0]); 
        for a in(-.36,-.12,.12,.36): pp=m+u*a if np.linalg.norm(u)>2 else m+(q[2]-q[1])*a; L(*pp,0,h).stozek(0,0,.4,.5,.5+.25+.12*((o['n']*7+int(a*50))%5),((.12,.25,.05),(.22,.3,.07),(.16,.32,.06),(.1,.2,.07))[(o['n']+int(a*10))%4],5,.16)
    elif t=='psy': [(l.slup(a,-.6,.05,0,1.3,ZOL),l.slup(a,.6,.05,0,1.3,ZOL),l.bx(a-.04,a+.04,-.6,.6,h-.04,h+.04,CZER)) for a,h in((-4,.5),(-1.5,.35))]; [l.bx(*q) for q in((1.2,3.2,-.5,.5,.85,.95,NIEB),)]; quad([l(1.2,-.5,.95),l(1.2,.5,.95),l(-.2,.5,0),l(-.2,-.5,0)],NIEB); quad([l(3.2,-.5,.95),l(3.2,.5,.95),l(4.6,.5,0),l(4.6,-.5,0)],NIEB); [l.slup(-3+i*.7,2.2,.03,0,1,BIAL) for i in range(6)]
# laka: kepy traw i kwiatow
def kepy(g,n,kol,h0,h1,r):
    x0,y0,x1,y1=g.bounds; i=0; g2=g.buffer(-.4)
    for x,y in rng.uniform((x0,y0),(x1,y1),(n*40,2)):
        if i>=n: break
        if g2.contains(Point(x,y)): L(x,y).stozek(0,0,r*rng.uniform(.7,1.2),0,rng.uniform(h0,h1),kol[i%len(kol)],3,.03,x); i+=1
kepy(R['laka'],950,((.20,.34,.08),(.15,.29,.07),(.26,.40,.12),(.22,.33,.08),(.30,.44,.14),(.12,.25,.06)),.4,.85,.3)
np.savez('rek.npz',v=np.array(V,np.float32),f=np.array(F),c=np.array(C,np.float32))
# drzewa: bez kolizji z nowymi placami i sciezkami, plus nowe nasadzenia
sc=json.load(open('scena_nowa.json')); t=np.array(sc['treesPlan']).reshape(-1,4); sz=unary_union([R[k] for k in('sciezka','deska')]); pl=unary_union([g for k,g in R.items() if k not in('sciezka','deska','laka')]); nowe=[(x,y,z(x,y),6+rng.uniform(0,2.2)) for x,y in K['drzewa']]
ok=np.array([sz.distance(Point(a[:2]))>2.2 and pl.distance(Point(a[:2]))>2.5 and R['laka'].distance(Point(a[:2]))>.5 for a in t]); print('drzewa usuniete',int((~ok).sum()),'nowe',len(nowe)); t=np.vstack([t[ok],np.array(nowe)])
sc['treesPlan']=[round(float(v),1) for v in t.ravel()]; json.dump(sc,open('scena_nowa.json','w'),separators=(',',':')); json.dump(dict(pro=t.tolist()),open('drzewa3.json','w')); print('trojkaty wyposazenia',len(F))
