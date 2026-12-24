# Po nasyp.py. Falowiec z loggiami (apple.py), wejscia i tarasy parterow, promenada, latarnie, lawki, dachy (nadbudowki, panele, tarasy), okna domow.
import json,pickle,math,numpy as np,shapely,warnings; warnings.filterwarnings('ignore')
from shapely.geometry import *; from shapely.ops import unary_union,nearest_points,polylabel
src=open('fasady.py',encoding='utf8').read(); exec(compile(src[:src.index('# ---------------- probki slonca')],'fasady','exec'),globals()); CIECIA=WY      # Mz, P1, kr, boki, WY z fasady.py
from scipy import ndimage as ndi
rng=np.random.default_rng(21); P=np.load('teren_proj.npy'); FA=json.load(open('fasady.json')); SC=json.load(open('scena2.json')); B=SC['buildings']; NA=pickle.load(open('nasyp.pkl','rb')); U=pickle.load(open('ulice5.pkl','rb')); C=U['C']; ZI=dict(np.load('zielen.npz')); SN=json.load(open('scena_nowa.json')); D3=json.load(open('drzewa3.json')); FG=pickle.load(open('fal/geo.pkl','rb'))
def bil(x,y): x,y=np.asarray(x,float),np.asarray(y,float); return ndi.map_coordinates(P,[675-np.atleast_1d(y)-.5,np.atleast_1d(x)+700-.5],order=1,mode='nearest').reshape(x.shape)
V,F,K=[],[],[]; n0=0; LAT=[]; TWARDE=[]; WYJ=[]
def dodaj(v,f,k):
    global n0
    V.append(np.asarray(v,float)); F.append(np.asarray(f)+n0); K.append(np.tile(np.asarray(k,float),(len(v),1))); n0+=len(v)
class Lo:                                                # lokalny uklad: poczatek x, os a wzdluz t, os b wzdluz n
    def __init__(s,x,t,h): s.x=np.array(x,float); s.t=np.array(t,float); s.n=np.array([-s.t[1],s.t[0]]); s.h=float(h)
    def p(s,a,b,h): q=s.x+s.t*a+s.n*b; return (q[0],q[1],s.h+h)
    def bx(s,a0,a1,b0,b1,h0,h1,k,M=None):
        c=[(a0,b0),(a1,b0),(a1,b1),(a0,b1)]
        v=[s.p(*q,h0) for q in c]+[s.p(*q,h1) for q in c]; f4=[(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,6,7)]
        if M is not None: M.add(k,v,f4)
        else: dodaj([v[i] for q in f4 for i in q],[(4*e,4*e+1+j,4*e+2+j) for e in range(5) for j in(0,1)],k)
    def kolo(s,a,b,r,h0,h1,k,n=8,r1=None):
        r1=r if r1 is None else r1; q=np.arange(n)*2*math.pi/n; d=[s.p(a+r*math.cos(e),b+r*math.sin(e),h0) for e in q]+[s.p(a+r1*math.cos(e),b+r1*math.sin(e),h1) for e in q]
        dodaj(d,[t for e in range(n) for t in((e,(e+1)%n,n+(e+1)%n),(e,n+(e+1)%n,n+e))]+[(n,n+e,n+e+1) for e in range(1,n-1)],k)
DRE,DRC,PLY,BET,STAL,BIA,CIE,PAR,ZIE,PLO=(.36,.23,.13),(.25,.155,.085),(.50,.46,.39),(.60,.585,.55),(.10,.105,.11),(.80,.79,.76),(.035,.04,.045),(.78,.73,.62),(.08,.17,.04),(.62,.58,.5)
def tri(g,krok):
    o=[]
    for q in czesci(g):
        x0,y0,x1,y1=q.bounds; o+=[e for a in np.arange(math.floor(x0/krok)*krok,x1,krok) for b in np.arange(math.floor(y0/krok)*krok,y1,krok) for e in getattr(q.intersection(box(a,b,a+krok,b+krok)),'geoms',[q.intersection(box(a,b,a+krok,b+krok))]) if e.geom_type=='Polygon' and e.area>.002]
    if not o: return None
    t=shapely.get_parts(shapely.constrained_delaunay_triangles(np.array(o))); k=shapely.get_coordinates(t).reshape(-1,4,2)[:,:3]; c=(k[:,1,0]-k[:,0,0])*(k[:,2,1]-k[:,0,1])-(k[:,1,1]-k[:,0,1])*(k[:,2,0]-k[:,0,0]); k[c<0]=k[c<0][:,::-1]; u,j=np.unique(np.round(k.reshape(-1,2),3),axis=0,return_inverse=True); return u,j.reshape(-1,3)
def plat(g,dz,k,krok=3.,z=None):
    r=tri(g,krok)
    if r: dodaj(np.c_[r[0],np.full(len(r[0]),z) if z is not None else bil(*r[0].T)+dz],r[1],k)
def lawka(l): l.bx(-.95,.95,-.24,.24,.4,.47,DRE); l.bx(-.95,.95,.2,.26,.55,.88,DRE); [l.bx(e-.05,e+.05,-.2,.22,0,.4,STAL) for e in(-.75,.75)]
def latarnia(x,h,H=3.6): l=Lo(x,(1,0),h); l.kolo(0,0,.055,0,H,STAL,6); l.kolo(0,0,.26,H,H+.07,STAL,8); l.kolo(0,0,.2,H-.05,H,(1.,.86,.6),8); LAT.append([float(x[0]),float(x[1]),float(h+H-.15)])
def stolik(l,a,b,par=True):
    l.kolo(a,b,.4,.7,.74,BIA,8); l.kolo(a,b,.035,0,.7,STAL,5)
    for e in(0,2.09,4.19): ca,cb=a+.75*math.cos(e),b+.75*math.sin(e); l.bx(ca-.2,ca+.2,cb-.2,cb+.2,.42,.46,DRE); l.bx(ca-.03,ca+.03,cb-.03,cb+.03,0,.42,STAL); wa,wb=ca+.19*math.cos(e),cb+.19*math.sin(e); l.bx(wa-.17,wa+.17,wb-.03,wb+.03,.46,.85,DRE)
    if par: l.kolo(a,b,.03,.74,2.5,STAL,5); l.kolo(a,b,1.55,2.3,2.75,PAR,8,.05)
def lezak(l,a,b): l.bx(a-.35,a+.35,b-.9,b+.5,.28,.36,BIA); l.bx(a-.35,a+.35,b+.5,b+.58,.3,.85,BIA)
def donica(l,a,b,L=1.8): l.bx(a-L/2,a+L/2,b-.3,b+.3,0,.55,BET); l.bx(a-L/2+.06,a+L/2-.06,b-.24,b+.24,.5,.9,ZIE); l.bx(a-L/4,a+L/3,b-.2,b+.2,.85,1.12,(.12,.23,.06))
def portal(M,x,t,n,h,W=2.8):                              # rama wejscia z daszkiem w kolorze budynku + ciemne drzwi
    l=Lo(x,t,h); s=1 if np.dot(l.n,n)>0 else -1; bb=lambda a0,a1,b0,b1,h0,h1,k,M=None: l.bx(a0,a1,*sorted((b0*s,b1*s)),h0,h1,k,M)
    for a in(-W/2-.2,W/2): bb(a,a+.2,-.6,1.1,0,2.75,'bialy',M)
    bb(-W/2-.2,W/2+.2,-.6,1.5,2.6,2.85,'bialy',M); bb(-W/2,W/2,.02,.08,.0,2.6,CIE)
    for a in(-W/2+.05,-.06,W/2-.15): bb(a,a+.1,.08,.14,.05,2.55,DRE)
    bb(-.3,-.24,.14,.2,.8,1.7,BIA); bb(.24,.3,.14,.2,.8,1.7,BIA); [ (lambda q:None)(0) ]
    return l,s
# ================= falowiec
from apple import falowiec
Mf=falowiec(Mz,'czysty'); FA['falowiec']=Mf.d; cok=unary_union(FG['cok']); fal=cok.union(FG['pietra'][0]); S=U['S']; ZAT=np.array([-55,-255])
chodn=unary_union([C['chodnik'],C['podworze']]); wszy=unary_union([P1(b['floors'][0]['slab'][0]) for i,b in enumerate(B) if i!=75]+[fal])
prom=fal.buffer(8.6).difference(fal.buffer(5.4)).intersection(S.buffer(-.3)); bay=Polygon([(-200,-150),(-200,-420),(80,-420),(80,-335),(-20,-335),(-90,-300),(-140,-190)])
prom=unary_union(czesci(prom.intersection(bay).buffer(-.6).buffer(.6))); prom=unary_union([g for g in czesci(prom) if g.area>40]); plat(prom,.13,PLO,2.); TWARDE.append(prom.buffer(.5)); print('promenada m2',round(prom.area))
os_=fal.buffer(7.).exterior; dl=np.arange(0,os_.length,7.); 
for j,s in enumerate(dl):
    x=np.array(os_.interpolate(s).coords[0]); 
    if not prom.contains(Point(x).buffer(1.2)): continue
    y=np.array(nearest_points(Point(x),fal)[1].coords[0]); n=(x-y)/np.linalg.norm(x-y); t=np.array([-n[1],n[0]]); h=float(bil(*x))+.13
    if j%2==0: latarnia(x+n*1.3,h)
    else: l=Lo(x-n*.9,t,h); l=Lo(x-n*.9,-t if np.dot(l.n,n)>0 else t,h); lawka(l)
kaw=0
for w in Mf.wejscia:                                      # dojscia i ogrodki kawiarni przy wejsciach od strony zatoki
    x,n=np.array(w[:2]),np.array(w[2:]); t=np.array([-n[1],n[0]]); q=Polygon([x+t*1.9+n*.1,x-t*1.9+n*.1,x-t*1.9+n*7.4,x+t*1.9+n*7.4]).difference(fal).intersection(S); plat(q,.12,PLO,2.); TWARDE.append(q.buffer(.4))
    if bay.contains(Point(x+n*4)):
        for z_ in(-1,1):
            g=Polygon([x+t*z_*2.6+n*.5,x+t*z_*12.5+n*.5,x+t*z_*12.5+n*5.3,x+t*z_*2.6+n*5.3]).difference(fal.buffer(.3)).intersection(S).difference(prom); g=unary_union(czesci(g.buffer(-.4).buffer(.4)))
            if g.is_empty or g.area<22: continue
            h=float(np.max(bil(*np.array(g.convex_hull.exterior.coords).T)))+.16; plat(g,0,DRE,4.,z=h); r=np.array(g.convex_hull.exterior.coords); [dodaj([(*a,h-.6),(*b,h-.6),(*b,h),(*a,h)],[(0,1,2),(0,2,3)],DRC) for a,b in((a,b) if g.convex_hull.exterior.is_ccw else (b,a) for a,b in zip(r,r[1:]))]; TWARDE.append(g.buffer(.3)); l=Lo(x,t,h)
            for a in np.arange(4.4,12,2.7):
                c=x+t*z_*a+n*2.9
                if g.contains(Point(c).buffer(1.1)): stolik(Lo(c,t,h),0,0); kaw+=1
print('stoliki przy falowcu',kaw,'wejscia',len(Mf.wejscia))
# ================= wejscia pozostalych budynkow
czem=dict(blok=1,L=2,tarasy=2,podium=3); ile={}
for i,b in enumerate(B):
    if b['name'] not in czem or i==75: continue
    g=max(czesci(P1(b['floors'][0]['slab'][0])),key=lambda q:q.area); z0=b['floors'][0]['z0']; p=kr(g); L,T,N=boki(p); wy=unary_union([w for w,a,z in CIECIA[i] if a==0]) if any(a==0 for _,a,_ in CIECIA[i]) else Polygon(); blok=b['name']=='blok'; M=Mz(); M.d=FA['siatki'].setdefault(str(i),{})
    q=next((e for e in NA.values() if i in e['k']),None) if blok else None; cel=q['osk'] if blok else chodn; op=[]
    for j in range(len(p)):
        if L[j]<5: continue
        for u in np.arange(3,L[j]-2.9,1.5):
            x=p[j]+T[j]*u; y=x+N[j]*3
            if wy.intersects(Point(x).buffer(3)) or wszy.intersects(LineString([x+N[j]*.6,x+N[j]*5]) if not blok else Point(-9999,0)): continue
            if any(Point(y).buffer(2).intersects(P1(B[e]['floors'][0]['slab'][0])) for e in (q['k'] if blok else []) if e!=i): continue
            op.append((round(Point(y).distance(cel),1)+abs(u-L[j]/2)*.12,j,float(u),x))
    if not op: continue
    wyb=[]; 
    for o in sorted(op,key=lambda e:e[0]):
        if len(wyb)<czem[b['name']] and all(np.linalg.norm(o[3]-e[3])>24 for e in wyb): wyb.append(o)
    for _,j,u,x in wyb:
        n,t=N[j],T[j]; h=z0+.1 if blok else float(bil(*(x+n*1.5)))+.1; h=max(h,z0-.35) if not blok else h; l,s=portal(M,x,t,n,h); ile[b['name']]=ile.get(b['name'],0)+1
        c=np.array(nearest_points(Point(x+n*2),cel)[1].coords[0]); d=np.linalg.norm(c-x)
        if d<30: sc=unary_union([LineString([x+n*.2,x+n*2.6]).buffer(1.5,cap_style='flat'),LineString([x+n*1.8,c]).buffer(1.)]).difference(g.buffer(.02)).difference(chodn if not blok else Polygon()).difference(C['jezdnia']); TWARDE.append(sc.buffer(.3)); plat(sc,.13,PLY,2.5,z=(q['top']+.06) if blok else None)
        for a in(-2.6,2.6): donica(l,a,.55*s,1.3)
        if not blok: lawka(Lo(x+t*4.6+n*1.1,-t if s>0 else t,float(bil(*(x+t*4.6+n*1.1)))+.02)); latarnia(x+n*3.2+t*2.,float(bil(*(x+n*3.2+t*2.))))
    if blok:                                              # drewniany taras przy scianie od dziedzinca lub na szczycie
        o=[(L[j],j) for j in range(len(p)) if L[j]>8 and j not in[e[1] for e in wyb]]; o=sorted(o,key=lambda e:Point(p[e[1]]+T[e[1]]*e[0]/2+N[e[1]]*3).distance(cel))
        for lj,j in o[:1]:
            m=p[j]+T[j]*lj/2; r=Polygon([m-T[j]*3.6+N[j]*.35,m+T[j]*3.6+N[j]*.35,m+T[j]*3.6+N[j]*3.3,m-T[j]*3.6+N[j]*3.3])
            if not q['z'].buffer(-7.2).contains(r) or r.intersects(q['wy'].buffer(.5)): continue
            l=Lo(m,T[j],q['top']); s=1 if np.dot(l.n,N[j])>0 else -1; l.bx(-3.6,3.6,*sorted((.35*s,3.3*s)),-.2,.16,DRE); TWARDE.append(r.buffer(.3)); l.h+=.16; stolik(l,-1.9,1.8*s); lezak(l,1.,1.7*s); lezak(l,2.1,1.7*s); donica(l,3.2,.7*s,.7)
    FA['siatki'][str(i)]=M.d
print('wejscia',ile)
for q in NA.values():                                     # dziedzince kostek: lawki przy donicach i niskie latarnie wzdluz sciezki
    o=np.array(q['osk'].coords); t=(o[1]-o[0])/np.linalg.norm(o[1]-o[0]); n=np.array([-t[1],t[0]])
    for c in q['pl']:
        for s in(-1,1): lawka(Lo(c+n*3.2*s,t*s,q['top']+.06))
    for k,s in enumerate(np.arange(3,q['osk'].length,11)):
        x=o[0]+t*s+n*1.5*(1 if k%2 else -1)
        if not q['ko'].buffer(.6).contains(Point(x)) and q['z'].buffer(-6.5).contains(Point(x)) and not q['wy'].buffer(.5).contains(Point(x)): latarnia(x,q['top'],3.)
# ================= dachy
ND=dict(blok=(1,4.4,3.,2.3),L=(1,5.5,3.4,2.4),rzad=(2,6.,3.6,2.4),tarasy=(2,5.5,3.4,2.4),wieza=(1,9.,5.5,2.9)); pv=0
for i,b in enumerate(B):
    if b['name'] not in ND or i==75: continue
    f=b['floors'][-1]; k=len(b['floors'])-1; w=[c for c,a,z in CIECIA[i] if a<=k<=z]; g=unary_union([P1(p) for p in f['slab']]); g=g.difference(unary_union(w).buffer(.4)) if w else g; z1=f['z1']; M=Mz(); M.d=FA['siatki'].setdefault(str(i),{}); ileN,A_,B_,H_=ND[b['name']]
    for q in sorted(czesci(g),key=lambda e:-e.area)[:2]:
        if q.area<70: continue
        p=kr(q); L,T,N=boki(p); t=T[int(np.argmax(L))]; n=np.array([-t[1],t[0]]); inn=q.buffer(-1.5); zaj=[]; m=np.array(q.centroid.coords[0]); lg=max(L); pun=[m+t*a+n*c for a in np.arange(-lg/2,lg/2+.1,1.) for c in np.arange(-14,14.1,1.)]
        cele=[m] if ileN==1 or q.area<300 else [m-t*lg*.27,m+t*lg*.27]
        for c0 in cele:
            for x in sorted(pun,key=lambda e:np.linalg.norm(e-c0)):
                r=Polygon([x+t*a*A_/2+n*c*B_/2 for a,c in((-1,-1),(1,-1),(1,1),(-1,1))])
                if inn.contains(r) and not any(r.intersects(e) for e in zaj):
                    l=Lo(x,t,z1); l.bx(-A_/2,A_/2,-B_/2,B_/2,0,H_,'bialy',M); l.bx(-A_/2-.15,A_/2+.15,-B_/2-.15,B_/2+.15,H_,H_+.14,'bialy',M)
                    for h in np.arange(.35,H_-.2,.26):                         # zaluzje czerpni
                        for s in(-1,1): l.bx(-A_/2+.4,A_/2-.4,*sorted((s*B_/2,s*(B_/2+.09))),h,h+.1,'bialy',M)
                    l.kolo(A_/2+1.,0,.28,0,1.1,BET,8); zaj.append(r.buffer(1.1)); break
        if b['name']=='wieza':                             # taras dla mieszkancow: deska, pergola, donice, lezaki
            for x in sorted(pun,key=lambda e:-np.linalg.norm(e-m)):
                r=Polygon([x+t*a*4.5+n*c*2.8 for a,c in((-1,-1),(1,-1),(1,1),(-1,1))])
                if inn.contains(r) and not any(r.intersects(e) for e in zaj):
                    l=Lo(x,t,z1); l.bx(-4.5,4.5,-2.8,2.8,.02,.14,DRE); l.h+=.14
                    for a in(-4.2,-.2): [l.bx(a-.07,a+.07,c-.07,c+.07,0,2.5,BIA) for c in(-2.4,2.4)]
                    for a in np.arange(-4.3,.1,.55): l.bx(a-.04,a+.04,-2.7,2.7,2.5,2.66,BIA)
                    stolik(l,-2.9,.9,False); stolik(l,-1.4,-1.,False); [lezak(l,a,0) for a in(1.2,2.3,3.4)]; donica(l,2.3,2.3,3.2); donica(l,-2.2,2.45,3.); zaj.append(r.buffer(.8)); break
        po=n if n[1]<0 else -n; po=po if abs(po[1])>abs(t[1]) or 1 else po; wol=q.buffer(-1.3).difference(unary_union(zaj)) if zaj else q.buffer(-1.3); shapely.prepare(wol)
        for c in np.arange(-24,24.1,2.5):
            for a in np.arange(-lg/2,lg/2,1.12):
                x=m+t*a+po*c; r=[x-t*.52-po*.85,x+t*.52-po*.85,x+t*.52+po*.85,x-t*.52+po*.85]
                if wol.contains(Polygon(r)) and (b['name']!='wieza' or a>0): r=r if Polygon(r).exterior.is_ccw else [r[1],r[0],r[3],r[2]]; M.add('panel',[(*e,z1+.45+(.24 if np.dot(e-x,po)<0 else -.24)) for e in r],[(0,1,2,3)]); pv+=1
    for k in range(len(b['floors'])-1):                   # tarasy na uskokach: stolik, lezaki, donica
        if b['name'] in('wieza','rzad'): break
        a,c=(unary_union([P1(p) for p in b['floors'][e]['slab']]) for e in(k,k+1)); w=[e for e,s0,s1 in CIECIA[i] if s0<=k<=s1]; r=a.difference(c.buffer(.6)).buffer(-1.7); r=r.difference(unary_union(w).buffer(1.)) if w else r
        for q in czesci(r):
            if q.area<4: continue
            x=np.array(polylabel(q,.5).coords[0]); l=Lo(x,boki(kr(a))[1][0],b['floors'][k]['z1']+.05); stolik(l,0,0,rng.random()<.4)
            if q.area>14: y=q.representative_point(); y=np.array(y.coords[0]); np.linalg.norm(y-x)>2 and donica(Lo(y,l.t,l.h),0,0,1.6)
    FA['siatki'][str(i)]=M.d
print('panele PV',pv)
# ================= domy: okna i drzwi w cienkich ramkach, bryla bez zmian
okn=0
for i,h in enumerate(SC['houses']):
    M=Mz()
    for m,q in h['faces']:
        if m: continue
        q=np.array(q); zd=q[:,2].min(); dol=[e for e in q if e[2]<zd+.3]; a,c=dol[0][:2],dol[1][:2]; L=np.linalg.norm(c-a); t=(c-a)/L; n=np.array([t[1],-t[0]]); sr=np.mean([e[:2] for w_,e_ in h['faces'] for e in e_],0)
        if np.dot((a+c)/2-sr,n)<0: n=-n
        gz=max(float(bil(*(a+t*L*u+n*.5))) for u in(.1,.5,.9)); gz=max(gz,zd)+.05; ok=q[:,2].max(); szc=len(q)>4; el=[]
        if szc: el=[(L/2-min(1.7,L*.3),L/2+min(1.7,L*.3),.05,2.35),(L/2-.9,L/2+.9,3.2,4.75)]
        else:
            m_=max(2,round(L/3.6)); w_=L/m_; dr=m_//2 if (n[1]>0) else -1
            for e in range(m_):
                s=(e+.5)*w_; el.append((s-.55,s+.55,.05,2.25) if e==dr else (s-.65,s+.65,.95,2.3) if n[1]>0 else (s-1.05,s+1.05,.05,2.3)); el.append((s-.6,s+.6,3.35,4.6))
        for x0,x1,z0,z1 in el:
            if gz+z1>5.45 and not szc: continue
            v=lambda x,z,d:(*(a+t*x+n*d),gz+z); r=[v(x0,z0,.03),v(x1,z0,.03),v(x1,z1,.03),v(x0,z1,.03)]; ccw=np.dot(n,[t[1],-t[0]])>0; M.add('szklo',r if ccw else r[::-1],[(0,1,2,3)]); okn+=1
            for e0,e1,g0,g1 in((x0-.09,x1+.09,z1,z1+.09),(x0-.09,x0,z0,z1),(x1,x1+.09,z0,z1),(x0-.09,x1+.09,z0-.09,z0))+((((x0+x1)/2-.03,(x0+x1)/2+.03,z0,z1),) if x1-x0>1.25 else ()):
                l=Lo(a,t,gz); s=1 if np.dot(l.n,n)>0 else -1; l.bx(e0,e1,*sorted((-.01*s,.11*s)),g0,g1,'bialy',M)
    FA['siatki'][str(len(B)+i)]=M.d
print('okna domow',okn)
# ================= zapis; rosliny znikaja z nowych nawierzchni
tw=unary_union(TWARDE); pickle.dump(tw,open('twarde.pkl','wb')); shapely.prepare(tw); r_=lambda a,q=1:[round(float(v),q) for t in a for v in t]
for k,m,d,D_ in(('treesNew',5,1,'nowe'),('shrubs',5,2,'krzewy')):
    a=np.array(SN[k]).reshape(-1,m); w=shapely.contains_xy(tw,a[:,0],a[:,1])&(a[:,2]<6.5); print(k,'usuniete',int(w.sum())); SN[k]=r_(a[~w],d); a=np.array(D3[D_]); D3[D_]=a[~(shapely.contains_xy(tw,a[:,0],a[:,1])&(a[:,2]<6.5))].tolist()
np.savez('zielen.npz',v=np.concatenate([ZI['v']]+V).astype(np.float32),f=np.concatenate([ZI['f']]+[a+len(ZI['v']) for a in F]),c=np.concatenate([ZI['c']]+K).astype(np.float32))
json.dump(FA,open('fasady.json','w')); json.dump(SN,open('scena_nowa.json','w'),separators=(',',':')); json.dump(D3,open('drzewa3.json','w')); json.dump(LAT,open('latarnie.json','w')); print('latarnie',len(LAT),'nowe trojkaty wyposazenia',sum(map(len,F)))
