# Cztery style elewacji inspirowane wybrzezem Kanady (biale jak makieta, roznica w rytmie i glebokosci):
#  lamele - poziome lamele i okapy (niskie bloki przy marinie), fala - falujace balkony (wieze, sciany z najlepszym sloncem),
#  kostki - wysuniete moduly na przemian z loggiami (gesta zabudowa na zachodzie), gont - gladka sciana, okna nieregularne (budynek z dziedzincem)
import math,hashlib,numpy as np
from shapely.geometry import *
WIEZE=None                                               # wieze: do wyboru (na razie dotychczasowe panele)
MI=dict(join_style='mitre')
def styl_budynku(i,b):
    n=b['name']
    return WIEZE if n=='wieza' else 'kostki' if n=='blok' else 'gont' if i==71 else 'lamele' if n in('tarasy','rzad','L') else None
def los(*a): return int.from_bytes(hashlib.md5(repr(tuple(int(x) for x in a)).encode()).digest()[:4],'big')/2**32
def prost(M,m,a,t,n,x0,x1,z0,z1,d):                      # prostokat rownolegly do sciany, d = odsuniecie na zewnatrz
    if x1-x0<.01 or z1-z0<.01: return
    p,q=a+t*x0+n*d,a+t*x1+n*d; M.add(m,[(*p,z0),(*q,z0),(*q,z1),(*p,z1)],[(0,1,2,3)])
def rama(M,m,a,t,n,x0,x1,z0,z1,d0,d1,do_srodka):         # cztery boki pudelka miedzy odsunieciami d0<d1
    c=[(x0,z0),(x1,z0),(x1,z1),(x0,z1)]; v=[(*(a+t*x+n*d),z) for d in(d0,d1) for x,z in c]; f=[(i,(i+1)%4,4+(i+1)%4,4+i) for i in range(4)]
    M.add(m,v,[q if do_srodka else q[::-1] for q in f])
def poziom(PA,a,t,n,x0,x1,z,h,d): m=a+t*(x0+x1)/2+n*d; PA.append((m[0],m[1],z,h,x1-x0,math.atan2(t[1],t[0])))
def lamele(M,PA,p,L,T,N,z0,z1,hs,skala,om,k,top):
    for j in range(len(p)):
        if L[j]<2.5: continue
        m=max(1,round(L[j]/1.8)); u=(np.arange(m)+.5)/m; h=np.interp(u*len(hs[j]),np.arange(len(hs[j]))+.5,hs[j]); s=np.clip((h-skala[0])/(skala[1]-skala[0]),0,1)
        fala=.5+.5*np.sin(u*L[j]/8.5+k*1.25+j); ile=np.round(9*np.clip(s*.5+.68*fala-.05,.12,1)).astype(int)   # ile lameli od gory: slonce + rytm wzdluz fasady
        if om is not None: ile=np.array([0 if om.contains(Point(p[j]+T[j]*L[j]*x+N[j]*.1)) else q for x,q in zip(u,ile)])
        for r in range(9):
            ok=np.r_[0,ile>r,0].astype(int); on=np.where(np.diff(ok)==1)[0]; off=np.where(np.diff(ok)==-1)[0]
            for e,f in zip(on,off): poziom(PA,p[j],T[j],N[j],e*L[j]/m,f*L[j]/m,z1-.3-r*.27-.1,.13,.2)
def kostki(M,p,L,T,N,z0,z1,om,k,i):
    nr=0
    for j in range(len(p)):
        a,t,n=p[j],T[j],N[j]
        if L[j]<2.6: nr+=1; continue
        m=max(1,round(L[j]/4.3)); w=L[j]/m
        for e in range(m):
            nr+=1; x0,x1=e*w+.04,(e+1)*w-.04; c=Point(a+t*(x0+x1)/2+n*.2)
            if om is not None and om.contains(c): continue
            if (nr+k)%2==0:                                # kostka: pudelko od szyby na zewnatrz, okno na cala szerokosc
                d=(.75,1.35,1.0)[int(los(i,k,nr)*3)]; g0,g1=z0+.02,z1+.02; rama(M,'bialy',a,t,n,x0,x1,g0,g1,-1.25,d,False); o=(x0+.3,x1-.3,g0+.34,g1-.3)
                prost(M,'bialy',a,t,n,x0,o[0],g0,g1,d); prost(M,'bialy',a,t,n,o[1],x1,g0,g1,d); prost(M,'bialy',a,t,n,o[0],o[1],g0,o[2],d); prost(M,'bialy',a,t,n,o[0],o[1],o[3],g1,d)
                rama(M,'bialy',a,t,n,*o,d-.45,d,True); prost(M,'szklo',a,t,n,*o,d-.45); s=o[0]+(o[1]-o[0])*(.36 if los(nr,k,i)<.5 else .64); prost(M,'bialy',a,t,n,s-.05,s+.05,o[2],o[3],d-.41)
def gont(M,PA,p,L,T,N,z0,z1,hs,skala,om,k,i):
    for j in range(len(p)):
        a,t,n=p[j],T[j],N[j]; ok=[]; x=.9+1.6*los(i,k,j); s0=np.clip((np.mean(hs[j])-skala[0])/(skala[1]-skala[0]),0,1)
        if L[j]<.3: continue
        e=0
        while x<L[j]-1.6:                                  # okna: kwadratowe, waskie i szerokie; wiecej szkla po slonecznej stronie
            e+=1; q=los(i,k,j,e); w,h,y=((1.3,1.3,1.),(1.15,2.35,.2),(3.1,1.9,.6),(2.,2.35,.2),(3.3,2.3,.25))[0 if q<.24-.12*s0 else 1 if q<.46-.1*s0 else 2 if q<.62 else 3 if q<.8 else 4]; y+=.35*(los(e,k,j)-.5)*(h<2)
            if x+w>L[j]-.7: break
            if om is None or not om.intersects(LineString([a+t*(x-.3),a+t*(x+w+.3)])): ok.append((x,x+w,z0+y,min(z0+y+h,z1-.35),q>=.8))
            x+=w+.9+(2.6-1.3*s0)*los(j,e,i,k)
        q=0.
        for x0,x1,y0,y1,wy in ok:
            prost(M,'bialy',a,t,n,q,x0,z0,z1,0); prost(M,'bialy',a,t,n,x0,x1,z0,y0,0); prost(M,'bialy',a,t,n,x0,x1,y1,z1,0); q=x1
            if wy:                                         # wykusz: wysunieta skrzynka z cienka rama
                rama(M,'bialy',a,t,n,x0,x1,y0,y1,0,.95,False); o=(x0+.14,x1-.14,y0+.14,y1-.14); rama(M,'bialy',a,t,n,*o,.75,.95,True); prost(M,'szklo',a,t,n,*o,.75)
                for s in((x0,o[0],y0,y1),(o[1],x1,y0,y1),(o[0],o[1],y0,o[2]),(o[0],o[1],o[3],y1)): prost(M,'bialy',a,t,n,*s,.95)
                continue
            rama(M,'bialy',a,t,n,x0,x1,y0,y1,-.5,0,True); prost(M,'szklo',a,t,n,x0,x1,y0,y1,-.5)
            if x1-x0>2: prost(M,'bialy',a,t,n,x0+.85,x0+.93,y0,y1,-.38)
        prost(M,'bialy',a,t,n,q,L[j],z0,z1,0)
        for r in range(6):                                 # rzedy gontu
            z=z0+.12+r*(z1-z0)/6; q=0.
            for x0,x1,y0,y1,_ in ok+[(L[j],)*2+(-9,99,0)]:
                if y0-.06<z<y1+.02:
                    if x0-q>.15: poziom(PA,a,t,n,q,x0,z,.09,.05)
                    q=x1
def fala_balkonow(p,L,N,k,i,hs,skala):                     # sciany ze sloncem: plynna fala, narozniki wiezy zostaja ostre
    o=[]; akt=[]
    for j in range(len(p)):
        s=np.clip((np.mean(hs[j])-skala[0])/(skala[1]-skala[0]),0,1); on=s>.42 and L[j]>9; akt.append(on)
        if not on or not 0<k<14: o.append([(0.,0.),(L[j],0.)]); continue
        x=np.linspace(0,L[j],max(8,round(L[j]/.9))); br=np.clip(np.minimum(x,L[j]-x)/3.,0,1); br=br*br*(3-2*br)
        d=br*(.95+1.05*np.sin(2*math.pi*x/15.5+k*.55+i+j*1.7)*np.cos(k*.27+j)+.25*np.sin(2*math.pi*x/7.3-k*.4)); o.append([(float(a),float(max(b,-.35))) for a,b in zip(x,d)])
    return o,akt
