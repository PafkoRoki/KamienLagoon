# Fasady i wyciecia we wszystkich budynkach poza falowcem (fal/geo.py) i domami jednorodzinnymi (czyste bryly). Bryly z koncepcji zostaja, a:
#  1) godziny slonca liczone na kazdym odcinku sciany (kwiecien-wrzesien, z cieniem sasiednich budynkow),
#  2) kanciaste wyciecia tam, gdzie naroznik ma najwiecej slonca i otwartego widoku, przejscia w dlugich budynkach,
#  3) pionowe panele: im dluzej swieci slonce, tym gesciej.
# -> fasady.json (siatki wg strefy), panele.bin (int16: x, polnoc, z, wysokosc [2 cm], glebokosc [cm], kierunek [mrad]), mapa.json, wieze.pkl
import json,pickle,math,sys,numpy as np,shapely
from shapely.geometry import *; from shapely.ops import unary_union
from style import *; TRYB=sys.argv[1] if len(sys.argv)>1 else ''; PROBKI={56:'fala',67:'lamele',20:'kostki',71:'gont'}
SC=json.load(open('scena2.json')); B=SC['buildings']; F=pickle.load(open('fal/geo.pkl','rb')); D=pickle.load(open('ulice5.pkl','rb')); rng=np.random.default_rng(5); O=shapely.geometry.polygon.orient
P1=lambda p:O(Polygon(p).buffer(0) if not Polygon(p).is_valid else Polygon(p))
czesci=lambda g:[q for q in getattr(g,'geoms',[g]) if q.geom_type=='Polygon' and q.area>1]
class Mz:
    def __init__(s): s.d={}
    def add(s,m,v,f): a=s.d.setdefault(m,[[],[]]); n=len(a[0]); a[0]+=[[round(float(x),3) for x in p] for p in v]; a[1]+=[[int(i)+n for i in q] for q in f]
    def pas(s,m,p,q,zp,zq): n=len(p); s.add(m,[*np.c_[p,np.full(n,zp)],*np.c_[q,np.full(n,zq)]],[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)])
    def dekiel(s,m,p,z,dol=False): f=list(range(len(p))); s.add(m,np.c_[p,np.full(len(p),z)],[f[::-1] if dol else f])
def kr(g): return np.array(O(g.simplify(.02)).exterior.coords)[:-1]
def boki(p): E=np.roll(p,-1,0)-p; L=np.linalg.norm(E,axis=1); T=E/L[:,None]; return L,T,np.c_[T[:,1],-T[:,0]]
# ---------------- slonce: przeslaniaja wszystkie budynki
bry=[]
for i,b in enumerate(B):
    if i==75: continue
    last=None
    for f in b['floors']:
        for p in f['slab']:
            g=P1(p)
            if last is not None and abs(g.area-last)<1: bry[-1][1]=f['z1']
            else: bry.append([g,f['z1']])
            last=g.area
bry+=[[g,z] for g,z in zip(F['pietra'],F['Z'][2:])]+[[g,F['Z'][1]] for g in F['cok']]; G_=np.array([g for g,_ in bry]); Zt=np.array([z for _,z in bry]); tree=shapely.STRtree(G_); fi=math.radians(53.97); SL=[]
for mc,w in((4,2),(5,2),(6,1),(9,1)):                    # 21 dzien miesiaca; lipiec i sierpien sa symetryczne do maja i kwietnia
    de=math.radians({4:11.8,5:20.1,6:23.44,9:0.}[mc])
    for t in np.arange(4.25,20,.5):
        h=math.radians(15*(t-12)); al=math.asin(math.sin(fi)*math.sin(de)+math.cos(fi)*math.cos(de)*math.cos(h))
        if al>math.radians(4): az=math.atan2(math.sin(h),math.cos(h)*math.sin(fi)-math.tan(de)*math.cos(fi))+math.pi; SL.append((math.sin(az),math.cos(az),math.tan(al),.5*w/6))
def godziny(x,n,z):                                      # srednia liczba godzin slonca na dobe w punktach sciany
    x,n,z=map(np.asarray,(x,n,z)); o=np.zeros(len(x)); x=x+n*.4
    for sx,sy,ta,w in SL:
        j=np.where(n[:,0]*sx+n[:,1]*sy>.05)[0]; zc=np.zeros(len(j),bool); d=np.maximum((Zt.max()-z[j])/ta,.01); a=x[j]; l=shapely.linestrings(np.stack([a,a+d[:,None]*np.array([sx,sy])],1)); q,g=tree.query(l,predicate='intersects')
        if len(q): dz=shapely.distance(shapely.points(a[q]),shapely.intersection(l[q],G_[g])); zc[q[dz<(Zt[g]-z[j][q])/ta]]=True
        o[j]+=w*~zc
    return o
otw=lambda x,n:np.mean([min([150.]+[Point(x).distance(q) for q in [LineString([x+3*n,x+150*np.array([n[0]*math.cos(a)-n[1]*math.sin(a),n[0]*math.sin(a)+n[1]*math.cos(a)])]).intersection(ALL)] if not q.is_empty]) for a in(-.5,-.25,0,.25,.5)]); ALL=unary_union([g for g in G_])
# ---------------- wyciecia
def naroznik(p,i,a,b): L,T,N=boki(p); u,w=-T[i-1],T[i]; f=lambda x,y:p[i]+u*x+w*y; return Polygon([f(-6,-6),f(a,-6),f(a,b),f(-6,b)]).union(Polygon([f(-6,-6),f(0,-6),f(0,b),f(-6,b)])).union(Polygon([f(-6,-6),f(a,-6),f(a,0),f(-6,0)])).buffer(0)
def szczelina(g,u,sz):                                   # przeswit w poprzek dlugiego budynku, u = polozenie na osi 0..1
    r=np.array(g.minimum_rotated_rectangle.exterior.coords); e=[r[1]-r[0],r[2]-r[1]]; k=int(np.linalg.norm(e[1])>np.linalg.norm(e[0])); a=e[k]; c=r[k]+a*u; b=e[1-k]*(1 if k==0 else -1); s=LineString([c-b*.5,c+b*1.5]).intersection(g); s=max(czesci_l(s),key=lambda q:q.length); m=np.array(s.interpolate(.5,normalized=True).coords[0]); p=kr(g); L,T,N=boki(p); j=int(np.argmin([LineString([p[i],p[(i+1)%len(p)]]).distance(Point(s.coords[0])) for i in range(len(p))])); t,n=T[j],N[j]; h=s.length/2+6; return Polygon([m-t*sz/2-n*h,m+t*sz/2-n*h,m+t*sz/2+n*h,m-t*sz/2+n*h])
czesci_l=lambda s:[q for q in getattr(s,'geoms',[s]) if q.geom_type=='LineString']
def ranking(g,z):                                        # narozniki wypukle od najlepszego: godziny slonca + otwarty widok
    p=kr(g); L,T,N=boki(p); o=[]
    for i in range(len(p)):
        n=N[i-1]+N[i]; n/=np.linalg.norm(n)
        if T[i-1][0]*T[i][1]-T[i-1][1]*T[i][0]<.2 or min(L[i-1],L[i])<6: continue
        o.append((godziny([p[i]+n*.3]*2,[N[i-1],N[i]],[z,z]).sum()*.5+otw(p[i],n)/25,i))
    return [i for _,i in sorted(o,reverse=True)]
WY={}
for i,b in enumerate(B):
    n=b['name']; f=b['floors']; w=[]
    if i==75 or n in('garaz','podium','parking'): WY[i]=w; continue
    g=P1(f[min(2,len(f)-1)]['slab'][0]); p=kr(g); zs=(f[1]['z0']+f[-1]['z1'])/2
    if n=='wieza': R=ranking(g,zs); v=i-52; w=[(szczelina(g,(.40,.58,.45,.60,.42)[v],9.),6+v%3,7+v%3),(naroznik(p,R[0],9.,7.),(2,3,2,3,2)[v],(4,5,4,5,4)[v]),(naroznik(p,R[1],10.,7.5),12,14)]
    elif n=='blok': R=ranking(P1(f[0]['slab'][0]),zs); L=boki(p)[0]; r=R[0]; w=[(naroznik(p,r,min(6.5,L[r-1]*.5),min(6.,L[r]*.5)),1,2)]
    elif n=='rzad': w=[(szczelina(g,.3,7.),0,1),(szczelina(g,.7,7.),0,1),(szczelina(g,.5,11.),3,4)]
    elif n=='L': R=ranking(P1(f[0]['slab'][0]),zs); w=[(naroznik(p,R[0],9.,7.),1,2)]
    elif i==66: w=[(szczelina(g,.28,8.),0,1),(szczelina(g,.72,8.),0,1),(szczelina(P1(f[4]['slab'][0]),.5,12.),3,5)]
    elif i==71:
        L,T,N=boki(p); R=ranking(g,zs); w=[(naroznik(p,R[0],9.,8.),3,5),(naroznik(p,R[1],9.,8.),1,2)]; j=int(np.argmax(L)); m=p[j]+T[j]*L[j]*.5; s=LineString([m+N[j]*.1,m-N[j]*60]).intersection(g); h=min(czesci_l(s),key=lambda q:q.distance(Point(m))).length; w.append((Polygon([m-T[j]*4.5+N[j]*6,m+T[j]*4.5+N[j]*6,m+T[j]*4.5-N[j]*(h+4),m-T[j]*4.5-N[j]*(h+4)]),0,1))
    elif n=='tarasy': w=[(szczelina(P1(f[0]['slab'][0]),.5,6.5),0,1)] if i!=70 else [(naroznik(p,ranking(g,zs)[0],8.,6.),1,2)]
    WY[i]=w
# ---------------- probki slonca: kazda sciana kazdej kondygnacji
PR=[]; X=[];Nn=[];Zz=[]
def probki(kl,p,z,krok):
    L,T,N=boki(p)
    for j in range(len(p)): m=max(1,round(L[j]/krok)); u=(np.arange(m)+.5)/m; PR.append((kl+(j,),len(X),m)); X.extend(p[j]+T[j]*L[j]*q for q in u); Nn.extend([N[j]]*m); Zz.extend([z]*m)
for i,b in enumerate(B):
    if i!=75:
        for k,f in enumerate(b['floors']):
            for c,s in enumerate(f['slab']): probki((i,k,c),kr(P1(s)),(f['z0']+f['z1'])/2,2.5 if b['name']=='wieza' else 4.)
H=godziny(X,Nn,Zz); HS={k:H[a:a+m] for k,a,m in PR}; h0,h1=np.percentile(H,8),np.percentile(H,97); print('probek',len(H),'godzin na dobe: min %.1f mediana %.1f max %.1f, skala %.1f-%.1f'%(H.min(),np.median(H),H.max(),h0,h1))
def gest(h,hi): return .16+(1.9 if hi else .95)*np.clip((h-h0)/(h1-h0),0,1)**1.35      # paneli na metr
# ---------------- siatki
out={}; PA=[]; MAP=[]; ST=[]; pole={}; drogi=unary_union([D['C'][k] for k in('zjazd','jezdnia','podworze')])
def panele(a,t,n,L,z0,z1,h,hi,omin=None,od=None,zone=None,gl=.42):
    m=len(h); u=np.linspace(0,L,max(3,int(L/.2))); hu=np.interp(u,(np.arange(m)+.5)*L/m,h); c=np.r_[0,np.cumsum((gest(hu[1:],hi)+gest(hu[:-1],hi))/2*np.diff(u))]; il=int(round(c[-1])); pol=np.interp((np.arange(il)+.5)*c[-1]/max(il,1),c,u) if il else []
    ew=abs(n[0]); kt=math.radians(40)*ew*(1 if n[0]>0 else -1); dv=n*math.cos(kt)-np.array([-n[1],n[0]])*math.sin(kt); kier=math.atan2(dv[1],dv[0])
    for x in pol:
        q=a+t*x+n*(od(x) if od else -.2)
        if omin is not None and omin.contains(Point(q)): continue
        PA.append((q[0],q[1],z0,z1-z0,gl,kier))
    ST.append((L*(z1-z0),h.mean(),il/L))
def plyty(M,g,z0,z1,gora='bialy',dol=True):
    for q in czesci(g): p=kr(q); M.pas('bialy',p,p,z0,z1); M.dekiel(gora,p,z1); dol and M.dekiel('bialy',p,z0,True)
def szklo(M,g,z0,z1,kk):
    for q in czesci(g):
        p=kr(q); M.pas('szklo',p,p,z0,z1); L,T,N=boki(p)
        for j in range(len(p)):
            m=max(1,round(L[j]/kk))
            for e in range(m): x=p[j]+T[j]*L[j]*e/m+N[j]*.05; w=T[j]*.06; M.add('bialy',[(*(x-w),z0),(*(x+w),z0),(*(x+w),z1),(*(x-w),z1)],[(0,1,2,3)])
def mapa(p,k,z0,z1,kl):
    L,T,N=boki(p)
    for j in range(len(p)):
        h=HS[kl+(j,)]; m=len(h)
        for e in range(m): a=p[j]+T[j]*L[j]*e/m+N[j]*1.15; c=p[j]+T[j]*L[j]*(e+1)/m+N[j]*1.15; MAP.append((*np.round(a,2),*np.round(c,2),round(z0,2),round(z1,2),round(float(h[e]),2)))
tri=lambda x:np.abs(((x+.5)%1)*2-1); MI=dict(join_style='mitre')
ZAK={}
for i,b in enumerate(B):
    if i==75 or (TRYB and i not in PROBKI): continue
    st=None if TRYB=='stare' else styl_budynku(i,b); ZAK[i]=len(PA); M=out.setdefault(i,Mz()); f=b['floors']; n=len(f); nm=b['name']; ga=nm in('garaz','parking','podium'); wi=nm=='wieza'; S=[unary_union([P1(p) for p in x['slab']]) for x in f]; Gl=[unary_union([P1(p) for p in x['glass']]) for x in f]; C=[unary_union([w for w,a,z in WY[i] if a<=k<=z]) if any(a<=k<=z for _,a,z in WY[i]) else Polygon() for k in range(n)]
    plyty(M,S[0],(b['lo'] if b['lo'] is not None else f[0]['z0']-.1)-.3,f[0]['z0']+.17,dol=False)
    if wi:                                                # balkony lamane w proste zalomy, narozniki stale
        p=kr(S[0]); L,T,N=boki(p); m=len(p); s0=np.r_[0,np.cumsum(L)]; ob=s0[-1]; ile=round(ob/17.5); fz=lambda x,k:ile*x/ob-k*.09+i*.31
        def zal(k):
            o=[]
            for j in range(m):
                q=[(0.,0.)]; f0,f1=fz(s0[j],k),fz(s0[j+1],k)
                for w in np.arange(np.ceil(2*f0),np.floor(2*f1)+1)/2:
                    x=(w-f0)*ob/ile
                    if 2.6<x<L[j]-2.6: q.append((x,(-.55+1.5*float(tri(w)))*(1-.2*k/14)))
                o.append(q+[(L[j],0.)])
            return o
        ZA=[zal(k) if 0<k<14 else [[(0.,0.),(l,0.)] for l in L] for k in range(n)]; OB=[Polygon([p[j]+T[j]*x+N[j]*d for j in range(m) for x,d in ZA[k][j][:-1]]) for k in range(n)]
        if st=='fala':
            ZA=[];AK=[]
            for k in range(n): hh=[HS[(i,k,0,j)] for j in range(m)]; a_,b_=fala_balkonow(p,L,N,k,i,[np.concatenate([HS[(i,q,0,j)] for q in range(1,14)]) for j in range(m)],(h0,h1)); ZA.append(a_); AK.append(b_)
            OB=[Polygon([p[j]+T[j]*x+N[j]*d for j in range(m) for x,d in ZA[k][j][:-1]]) for k in range(n)]
    if wi and not TRYB:                                   # wiezowce: glebokie ramy na dwie kondygnacje (wieze_style.py)
        from wieze_style import wieza
        wieza(M,S,C,Gl,[(x['z0'],x['z1']) for x in f],'ramy',(kr,boki,czesci,plyty,szklo),i); pole[i]=[sum(s.area for s in S),sum(s.intersection(c).area for s,c in zip(S,C))]
        for k in range(n): mapa(kr(P1(f[k]['slab'][0])),k,f[k]['z0'],f[k]['z1'],(i,k,0))
        continue
    pole[i]=[sum(s.area for s in S),sum(s.intersection(c).area for s,c in zip(S,C))]
    for k in range(n):
        z0,z1=f[k]['z0'],f[k]['z1']; ob_=OB[k] if wi else S[k]; gr=1.3 if ga and nm!='podium' else 1.0 if nm=='podium' else .22 if st in('lamele','fala') else .32
        szklo(M,Gl[k].difference(C[k].buffer(1.,**MI)) if not C[k].is_empty else Gl[k],z0+.05,z1-gr+.02,2.9 if wi else 3.6)
        if k<n-1: g=ob_.difference(C[k]).union((OB[k+1] if wi else S[k+1]).intersection(ob_.buffer(.1)).difference(C[k+1])) if not (C[k].is_empty and C[k+1].is_empty) else ob_
        else: g=ob_.difference(C[k])
        g=g.buffer(-.02,**MI).buffer(.02,**MI); g_=g; g=g.buffer(.85 if k<n-1 else 1.15,**MI) if st=='lamele' else g.buffer(-.35,**MI) if st=='kostki' and k<n-1 else g; plyty(M,g,z1-gr,z1+(.12 if ga else 0),'zielony' if b['green0'] and k==n-1 else 'bialy')
        if not ga:
            for q in czesci(g_ if st=='lamele' and k<n-1 else g):
                p=kr(q)
                if k==n-1: w=kr(max(czesci(q.buffer(-.35,**MI)),key=lambda e:e.area)); M.pas('bialy',p,p,z1,z1+.6); M.pas('bialy',w,w,z1,z1+.6); r=Polygon(p,[w]); [M.add('bialy',np.c_[np.array(t.exterior.coords)[:3],np.full(3,z1+.6)],[(0,1,2)]) for t in shapely.constrained_delaunay_triangles(r).geoms]
                else: w=kr(max(czesci(q.buffer(-.07,**MI)),key=lambda e:e.area)); M.pas('balustrada',w,w,z1,z1+1.)
        om=[] if C[k].is_empty else [C[k].buffer(.3,**MI)]
        if k==0: om.append(drogi.buffer(1.))
        if ga: om+=[Point(w[0]).buffer(6.5) for w in D['wjazdy']] if nm=='parking' and k==0 else []
        om=unary_union(om) if om else None
        if om is not None: om=om.intersection(S[k].buffer(4)); shapely.prepare(om)
        if st in('lamele','kostki','gont') and (k or st=='lamele'):
            for q in czesci(S[k].difference(C[k])):
                p=kr(q); L,T,N=boki(p); hs=[godziny([p[j]+T[j]*L[j]*(e+.5)/max(1,round(L[j]/4)) for e in range(max(1,round(L[j]/4)))],[N[j]]*max(1,round(L[j]/4)),[(z0+z1)/2]*max(1,round(L[j]/4))) for j in range(len(p))]
                if st=='lamele': lamele(M,PA,p,L,T,N,z0,z1,hs,(h0,h1),om,k,k==n-1)
                elif st=='kostki': kostki(M,p,L,T,N,z0,z1,None,k,i)
                else: gont(M,PA,p,L,T,N,z0,z1,hs,(h0,h1),None,k,i)
        for c,s in enumerate(f[k]['slab']):
            p=kr(P1(s)); L,T,N=boki(p); mapa(p,k,z0,z1,(i,k,c))
            for j in range(len(p)):
                if L[j]<.5 or st in('lamele','kostki') or (st=='gont' and k) or (st=='fala' and AK[k][j]): continue
                od=(lambda x,q=ZA[k][j]:np.interp(x,*zip(*q))-.2) if wi and 0<k<14 else None
                panele(p[j],T[j],N[j],L[j],z0+(.12 if k==0 else 0),z1-gr,HS[(i,k,c,j)],wi,om,od,gl=.46 if wi else .42)
if TRYB:
    I=list(ZAK); e=[ZAK[i] for i in I]+[len(PA)]
    json.dump({str(i):dict(siatki=out[i].d,panele=[[round(float(v),3) for v in q] for q in PA[e[j]:e[j+1]]]) for j,i in enumerate(I)},open('probki_%s.json'%TRYB,'w')); print({i:(e[j+1]-e[j],sum(len(v[0]) for v in out[i].d.values())) for j,i in enumerate(I)}); sys.exit()
PA=np.array(PA); R=np.round(PA*np.array([50,50,50,50,100,1000])).astype('<i2'); R.tofile('panele.bin'); krz=[]                                                   # krzewy na tarasach falowca
for k in range(4):
    for h in czesci(F['pietra'][k].difference(F['pietra'][k+1].buffer(2)).buffer(-1.6)):
        q=[]; x0,y0,x1,y1=h.bounds
        for _ in range(500):
            x=Point(rng.uniform(x0,x1),rng.uniform(y0,y1))
            if len(q)<h.area/16 and h.contains(x) and all(x.distance(e)>2.4 for e in q): q.append(x); krz.append([round(v,2) for v in(x.x,x.y,F['Z'][k+2],rng.uniform(.9,1.6),int(rng.choice([0,0,2,1])))])
from apple import falowiec                                # falowiec: ciagle szklo i daszki (apple.py)
json.dump(dict(krzewy=krz,falowiec=falowiec(Mz,'czysty').d,siatki={z:m.d for z,m in out.items()},pole=pole,zak=ZAK,pan=len(PA)),open('fasady.json','w')); json.dump(dict(k=[h0,h1],m=[[float(v) for v in q] for q in MAP]),open('mapa.json','w'))
pickle.dump({i:P1(B[i]['floors'][0]['slab'][0]) for i in range(52,57)},open('wieze.pkl','wb'))
t=np.array([0.,0.]); 
for nm in('wieza','blok','rzad','L','tarasy'): q=np.array([pole[i] for i,b in enumerate(B) if i!=75 and b['name']==nm]).sum(0); t+=q; print(nm,'m2 %d, wyciecia %d (%.1f%%)'%(q[0],q[1],100*q[1]/q[0]))
st=np.array(ST); print('razem %d, wyciecia %d'%tuple(t),'| paneli',len(PA),'KB',R.nbytes//1024,'| wierzcholki',sum(len(v[0]) for m in out.values() for v in m.d.values()))
