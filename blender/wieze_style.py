# Elewacje wiezowcow do wyboru. Bryla i wyciecia bez zmian, narozniki ostre.
import math,numpy as np
from shapely.geometry import *; from shapely.ops import unary_union
from style import prost,rama,los,MI
def wieza(M,S,C,Gl,Z,styl,fn,i):                         # S,C: obrys i wyciecie kazdej kondygnacji, Z: (z0,z1), fn: narzedzia z fasady.py
    kr,boki,czesci,plyty,szklo=fn; n=len(S); P=[S[k].difference(C[k]) for k in range(n)]
    def mod(L,w): m=max(1,round(L/w)); return m,L/m
    PL=[]
    for k in range(n):                                    # obrys pietra: dla klifow lamany w ostre wykusze
        o=[]
        for q in czesci(P[k]):
            p=kr(q); L,T,N=boki(p); r=[]
            for j in range(len(p)):
                r.append(p[j])
                if styl=='klify' and 0<k<n-1 and L[j]>6:
                    m,w=mod(L[j]-1.2,5.2); lew=(k//3+i)%2
                    for e in range(m): x=.6+w*e; r+=[p[j]+T[j]*x,p[j]+T[j]*(x+w*(.26 if lew else .74))+N[j]*1.5]
                    r.append(p[j]+T[j]*(L[j]-.6))
            o.append(np.array(r))
        PL.append(o)
    OB=[unary_union([Polygon(r).buffer(0) for r in o]) for o in PL]
    for k in range(n):
        z0,z1=Z[k]; top=k==n-1; gr=.3
        if styl!='klify' or k in(0,n-1): szklo(M,Gl[k].difference(C[k].buffer(1.,**MI)),z0+.05,z1-gr+.02,5.2 if styl=='daszki' else 3.)
        g=OB[k] if top else OB[k].union(OB[k+1])
        if styl=='daszki':                                # cienkie, ostre daszki: gorna krawedz wysunieta, spod podciety
            g0=P[k] if top else P[k].union(P[k+1]); d=2.1 if top else 1.25
            for q in czesci(g0):
                a=kr(q); b=kr(q.buffer(d,**MI)); plyty(M,q,z1-.3,z1)
                if len(a)==len(b): h=[int(np.argmin(np.linalg.norm(a-x,axis=1))) for x in b]; a=a[h]; M.pas('bialy',a,b,z1-.3,z1-.1); M.pas('bialy',b,b,z1-.1,z1); M.pas('bialy',b,a,z1,z1)
                else: plyty(M,q.buffer(d,**MI),z1-.16,z1)
        else:
            g_=g if styl!='siatka' or top else g.buffer(-.3,**MI)
            if styl=='ramy' and not top: g_=g.buffer(-.25,**MI)
            plyty(M,g_.buffer(-.02,**MI).buffer(.02,**MI),z1-gr,z1)
        if top:
            for q in czesci(g): p=kr(q); w=kr(max(czesci(q.buffer(-.35,**MI)),key=lambda e:e.area)); M.pas('bialy',p,p,z1,z1+.6); M.pas('bialy',w,w,z1,z1+.6)
        elif styl!='klify':
            for q in czesci(g): w=kr(max(czesci(q.buffer(-.32,**MI)),key=lambda e:e.area)); M.pas('balustrada',w,w,z1,z1+1.)
        if styl=='klify' and 0<k<n-1:
            for r in PL[k]:
                L,T,N=boki(r)
                for j in range(len(r)):
                    pelna=1.1<L[j]<2.9 and Polygon(r).exterior.length>0 and any(np.linalg.norm(T[j]-T[(j+s)%len(r)])>.3 for s in(-1,1))
                    prost(M,'bialy' if pelna or L[j]<.8 else 'szklo',r[j],T[j],N[j],0,L[j],z0,z1-gr,0)
                    if not pelna and L[j]>3:
                        for u in(.02,.5,.98): prost(M,'bialy',r[j],T[j],N[j],L[j]*u-.05,L[j]*u+.05,z0,z1-gr,.04)
    if styl=='siatka':                                    # skosna siatka: rombowe pola na trzy kondygnacje
        for k in range(n):
            z0,z1=Z[k]
            for q in czesci(P[k]):
                p=kr(q); L,T,N=boki(p)
                for j in range(len(p)):
                    if L[j]<5: continue
                    m,w=mod(L[j],7.2); f0,f1=(k%3)/3,(k%3+1)/3; od=(k//3)%2; a,t,nn=p[j],T[j],N[j]; b=.24
                    for e in range(m):
                        for s in(0,1):                    # w kolejnych pasach romby sie zamykaja
                            u0,u1=((.5*f0,.5*f1) if s==0 else (1-.5*f0,1-.5*f1)); u0,u1=(.5-u0,.5-u1) if od and s==0 else (1.5-u0,1.5-u1) if od else (u0,u1)
                            x0,x1=(e+u0)*w,(e+u1)*w; v=lambda x,z,d:(*(a+t*x+nn*d),z)
                            for y0,y1,d0,d1 in((-b,b,.2,.2),(-b,-b,-.3,.2),(b,b,.2,-.3)): M.add('bialy',[v(x0+y0,z0,d0),v(x0+y1,z0,d1),v(x1+y1,z1,d1),v(x1+y0,z1,d0)],[(0,1,2,3)])
    if styl=='ramy':                                      # glebokie ramy na dwie kondygnacje, co pas przesuniete o pol modulu
        for k in range(1,n-1,2):
            h=min(k+1,n-1); z0,z1=Z[k][0]-.12,Z[h][1]+.0
            for q in czesci(S[k].difference(unary_union([C[k],C[h]]))):
                p=kr(q); L,T,N=boki(p); od=((k-1)//2)%2
                for j in range(len(p)):
                    if L[j]<4: continue
                    m,w=mod(L[j],6.4); X=[0]+[(e+.5)*w for e in range(m)]+[L[j]] if od else [e*w for e in range(m+1)]
                    for e,(x0,x1) in enumerate(zip(X,X[1:])):
                        d=(.95,.45)[(e+(k//2))%2]; b=.26; x0+=.03; x1-=.03; o=(x0+b,x1-b,z0+b,z1-b); a,t,nn=p[j],T[j],N[j]; rama(M,'bialy',a,t,nn,x0,x1,z0,z1,-.3,d,False); rama(M,'bialy',a,t,nn,*o,-1.,d,True)
                        for s in((x0,o[0],z0,z1),(o[1],x1,z0,z1),(o[0],o[1],z0,o[2]),(o[0],o[1],o[3],z1)): prost(M,'bialy',a,t,nn,*s,d)
