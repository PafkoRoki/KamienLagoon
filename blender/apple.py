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
    for g in F['cok']: p,nn=ring(g); tafla(p,nn,Z[0]-1.6,Z[1]-.3); daszek(p,nn,2.3,Z[1],wn=.6)
    pl=F['pietra'][2].intersection(okno.buffer(2.)).buffer(0); r=np.array(shapely.geometry.polygon.orient(pl.simplify(.02)).exterior.coords)[:-1]; M.pas('bialy',r,r,Z[4]-.4,Z[4]); M.dekiel('bialy',r,Z[4]); M.dekiel('bialy',r[::-1],Z[4]-.4)
    for k,g0 in enumerate(F['pietra']):
        h=g0.difference(okno.buffer(1.6)) if k in(1,2) else g0
        for g in [x.buffer(-.8,quad_segs=8).buffer(.8,quad_segs=8) for x in getattr(h,'geoms',[h])]:
            z0,z1=Z[k+1],Z[k+2]; p,nn=ring(g); top=k==4; sx=np.array([os_.project(Point(a)) for a in p])
            if k==0: a=p+nn*.9; M.pas('bialy',p-nn*1,a,z0-.02,z0-.02); M.pas('bialy',a,a,z0-.02,z0+.12); M.pas('bialy',a,p,z0+.12,z0+.12)
            tafla(p,nn,z0+.05,z1-.3)
            if wariant=='czysty': d=2.9 if top else 1.9
            else: morze=((p-np.array([-55,-255]))*nn).sum(1)>0; d=ndi.gaussian_filter1d(1.35+np.where(morze,1.,.35)*(1+np.sin(2*np.pi*sx/46+k*.75))+(.6 if top else 0),4,mode='wrap')
            daszek(p,nn,d,z1,zielen=not(top and wariant=='czysty'))
            if top and wariant=='czysty':                  # panele sloneczne ulozone promieniscie wzdluz dachu
                for x in np.arange(6,os_.length-6,2.6):
                    e=int(np.searchsorted(s,x)); e=min(e,len(q)-1)
                    for o in(-3.3,0,3.3):
                        c=q[e]+zw[e]*o
                        if not g.buffer(-2.4).contains(Point(c)): continue
                        R=[c+t[e]*a*1.1+zw[e]*b*1.45 for a,b in((-1,-1),(1,-1),(1,1),(-1,1))]; M.add('panel',[(*x_,z1+.3) for x_ in R],[(0,1,2,3)]) 
    return M
