# Falowiec w stylu Apple Park: ciagle giete szklo i cienkie biale daszki o zaokraglonej krawedzi na kazdym pietrze.
import pickle,numpy as np,shapely
from shapely.geometry import *; from scipy import ndimage as ndi
def falowiec(Mz,wariant):
    F=pickle.load(open('fal/geo.pkl','rb')); q,s,Z=F['os'],F['s'],F['Z']; os_=LineString(q); M=Mz()
    t=np.gradient(q,axis=0); t/=np.linalg.norm(t,axis=1)[:,None]; zw=np.c_[t[:,1],-t[:,0]]; zw*=np.sign(((q-np.array([-55,-255]))*zw).sum(1))[:,None]
    i,j=np.searchsorted(s,[112,130]); okno=Polygon([q[i]-zw[i]*14,q[i]+zw[i]*14,q[j]+zw[j]*14,q[j]-zw[j]*14])
    def ring(g,kr=1.):
        r=shapely.geometry.polygon.orient(g).exterior; m=round(r.length/kr); p=np.array([r.interpolate(e/m,normalized=True).coords[0] for e in range(m)]); tt=np.roll(p,-1,0)-np.roll(p,1,0); tt=ndi.gaussian_filter1d(tt,1.5,axis=0,mode='wrap'); tt/=np.linalg.norm(tt,axis=1)[:,None]; return p,np.c_[tt[:,1],-tt[:,0]]
    def daszek(p,nn,d,z,zielen=True,wn=1.2):               # przekroj jak skrzydlo: gruby u nasady, zaokraglony na koncu
        d=np.broadcast_to(d,len(p)); K=[(0*d,-.46),(d*.55,-.40),(d-.22,-.24),(d-.05,-.15),(d,-.05),(d-.06,.04),(d-.3,.09),(0*d-wn,.09)]
        for (a,x),(b,y) in zip(K,K[1:]): M.pas('bialy',p+nn*a[:,None],p+nn*b[:,None],z+x,z+y)
        M.dekiel('zielen' if zielen else 'bialy',p-nn*wn,z+.1)
    def tafla(p,nn,z0,z1):                                 # szklo od podlogi do sufitu, podzialy co ok. 9 m
        M.pas('szklo',p,p,z0,z1)
        for e in range(0,len(p),9): x,u=p[e],nn[e]; w=np.array([-u[1],u[0]])*.035; M.add('bialy',[(*(x+u*.05-w),z0),(*(x+u*.05+w),z0),(*(x+u*.05+w),z1),(*(x+u*.05-w),z1)],[(0,1,2,3)])
    def slupek(x,u,z0,z1,b=.035,gl=.1):                   # profil okienny
        w=np.array([-u[1],u[0]])*b; a,b_=x-u*.02,x+u*gl; M.add('bialy',[(*(a-w),z0),(*(b_-w),z0),(*(b_+w),z0),(*(a+w),z0),(*(a-w),z1),(*(b_-w),z1),(*(b_+w),z1),(*(a+w),z1)],[(0,1,5,4),(1,2,6,5),(2,3,7,6)])
    def mieszkania(p,nn,z0,z1,k):                          # przeszklenie w rytmie mieszkan: co drugi modul cofnieta loggia, przegrody miedzy tarasami
        n=len(p); m=max(4,round(n/10)); gr=[round(n*e/m) for e in range(m+1)]; off=np.zeros(n)
        for e in range(m):
            a,b=gr[e],gr[e+1]
            if (e+k)%2==0: off[a+3:min(b-1,a+8)]=1.7
        o2=np.roll(off,1)                                    # odcinek e..e+1 ma cofniecie off[e]
        for e in range(n):
            f=(e+1)%n; a,b=p[e]-nn[e]*off[e],p[f]-nn[f]*off[e]; M.add('szklo',[(*a,z0),(*b,z0),(*b,z1),(*a,z1)],[(0,1,2,3)])
            if off[e]!=o2[e]: a,b=(p[e],p[e]-nn[e]*1.7) if off[e]>o2[e] else (p[e]-nn[e]*1.7,p[e]); M.add('bialy',[(*a,z0),(*b,z0),(*b,z1),(*a,z1)],[(0,1,2,3)]); slupek(p[e],nn[e],z0,z1,.09,.12)
            elif e%2==0: slupek(p[e]-nn[e]*off[e],nn[e],z0,z1)
            if off[e]: a,b=p[e],p[f]; c,d=p[f]-nn[f]*1.75,p[e]-nn[e]*1.75; M.add('bialy',[(*a,z1-.16),(*b,z1-.16),(*c,z1-.16),(*d,z1-.16)],[(3,2,1,0)]); M.add('bialy',[(*a,z0+.09),(*b,z0+.09),(*c,z0+.09),(*d,z0+.09)],[(0,1,2,3)])
        for e in gr[:-1]:                                    # lekkie przegrody
            x,u=p[e],nn[e]; w=np.array([-u[1],u[0]])*.05; a,b=x,x+u*1.35; M.add('bialy',[(*(a-w),z0),(*(b-w),z0),(*(b+w),z0),(*(a+w),z0),(*(a-w),z1),(*(b-w),z1),(*(b+w),z1),(*(a+w),z1)],[(0,1,5,4),(1,2,6,5),(2,3,7,6)])
    def balustrada(p,nn,d,z):
        a=p+nn*(d-.38); M.pas('balustrada',a,a,z+.09,z+1.08); i_=a-nn*.05; o_=a+nn*.02; M.pas('bialy',o_,i_,z+1.1,z+1.1); M.pas('bialy',o_,o_,z+1.05,z+1.1)
    WE=[]
    def parter(p,nn,z0,z1):                                # wysoki parter uslugowy: slupki co 2 m, rygiel nad drzwiami, wejscia co ok. 45 m
        M.pas('szklo',p,p,z0,z1); n=len(p); m=max(2,round(n/45)); we=[int((e+.5)*n/m) for e in range(m)]; g=Z[0]
        for e in range(0,n,2): slupek(p[e],nn[e],z0,z1)
        a=p+nn*.05; M.pas('bialy',a,a,g+2.75,g+2.83)
        for e in we:
            x,u=p[e],nn[e]; t_=np.array([-u[1],u[0]]); P_=lambda b,o,h:(*(x+t_*b+u*o),h)
            for b0,b1,h0,h1 in((-2.1,-1.85,g-.3,g+3.05),(1.85,2.1,g-.3,g+3.05),(-2.1,2.1,g+2.8,g+3.05)):
                v=[P_(b,o,h) for h in(h0,h1) for b,o in((b0,-.1),(b0,.9),(b1,.9),(b1,-.1))]; M.add('bialy',v,[(0,4,5,1)[::-1],(1,5,6,2)[::-1],(2,6,7,3)[::-1],(4,7,6,5)[::-1],(0,1,2,3)[::-1]])
            for b in(-.03,.9,-.95): slupek(x+t_*b,u,g-.1,g+2.8,.05,.14)
            WE.append([*map(float,x),*map(float,u)])
    for g in F['cok']: p,nn=ring(g); parter(p,nn,Z[0]-1.6,Z[1]-.3); daszek(p,nn,2.3,Z[1],wn=.6); balustrada(p,nn,2.3,Z[1])
    pl=F['pietra'][2].intersection(okno.buffer(2.)).buffer(0); r=np.array(shapely.geometry.polygon.orient(pl.simplify(.02)).exterior.coords)[:-1]; M.pas('bialy',r,r,Z[4]-.4,Z[4]); M.dekiel('bialy',r,Z[4]); M.dekiel('bialy',r[::-1],Z[4]-.4)
    for k,g0 in enumerate(F['pietra']):
        h=g0.difference(okno.buffer(1.6)) if k in(1,2) else g0
        for g in [x.buffer(-.8,quad_segs=8).buffer(.8,quad_segs=8) for x in getattr(h,'geoms',[h])]:
            z0,z1=Z[k+1],Z[k+2]; p,nn=ring(g); top=k==4; sx=np.array([os_.project(Point(a)) for a in p])
            if k==0: a=p+nn*.9; M.pas('bialy',p-nn*1,a,z0-.02,z0-.02); M.pas('bialy',a,a,z0-.02,z0+.12); M.pas('bialy',a,p,z0+.12,z0+.12)
            mieszkania(p,nn,z0+.05,z1-.3,k)
            if wariant=='czysty': d=2.9 if top else 1.9
            else: morze=((p-np.array([-55,-255]))*nn).sum(1)>0; d=ndi.gaussian_filter1d(1.35+np.where(morze,1.,.35)*(1+np.sin(2*np.pi*sx/46+k*.75))+(.6 if top else 0),4,mode='wrap')
            daszek(p,nn,d,z1,zielen=not(top and wariant=='czysty'))
            if not top: balustrada(p,nn,d,z1)
            if top and wariant=='czysty':                  # panele sloneczne ulozone promieniscie wzdluz dachu
                for x in np.arange(6,os_.length-6,2.6):
                    e=int(np.searchsorted(s,x)); e=min(e,len(q)-1)
                    for o in(-3.3,0,3.3):
                        c=q[e]+zw[e]*o
                        if not g.buffer(-2.4).contains(Point(c)): continue
                        R=[c+t[e]*a*1.1+zw[e]*b*1.45 for a,b in((-1,-1),(1,-1),(1,1),(-1,1))]; M.add('panel',[(*x_,z1+.3) for x_ in R],[(0,1,2,3)]) 
    M.wejscia=WE; return M
