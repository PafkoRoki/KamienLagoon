# Falowiec parametryczny: os z linii brzegu, wysokosc z wiatru i slonca, trzy zasady elewacji. -> fal/fal.json (siatki), fal/liczby.json
import json,pickle,math,numpy as np,shapely
from shapely.geometry import *; from shapely.ops import unary_union,substring
from scipy.interpolate import splprep,splev; from scipy import ndimage as ndi
K=np.load('klimat.npz'); SN=json.load(open('scena_nowa.json')); B=json.load(open('scena2.json'))['buildings'][75]; D=pickle.load(open('ulice5.pkl','rb')); T=np.load('teren_proj.npy')
Z4=[Polygon(z['poly']) for z in SN['zones'] if z['id']=='4UMW'][0]; stary=unary_union([Polygon(p).buffer(0) for p in B['floors'][0]['slab']]); st_p=Polygon(B['floors'][2]['slab'][0])
lat,zim=K['T'][:,2],K['T'][:,3]; A=K['A']; per=lambda v,a:np.interp(np.asarray(a)%360,np.r_[A,360],np.r_[v,v[0]])
kw=np.arange(16)*22.5; wia=lambda a:sum(f*np.maximum(0,np.cos(np.radians(np.asarray(a)-w))) for f,w in zip(K['silny' if 'silny' in K else 'silne'] if 0 else K['silny'],kw))
W0=wia(np.arange(0,360,5)).max(); wn=lambda a:wia(a)/W0; gl=lambda a:(per(lat,a)-lat.min())/(lat.max()-lat.min()); gz=lambda a:per(zim,a)/zim.max()
# --- os: punkty koncepcji wygladzone tak, by biegla rownolegle do brzegu
c=np.array([(-103,-152),(-124,-179),(-141,-214),(-147,-254),(-138,-293),(-115,-326),(-83,-350),(-44,-362),(-6,-359),(21,-343),(34,-318)],float); tck,_=splprep(c.T,s=30,k=4); q=np.array(splev(np.linspace(0,1,900),tck)).T; os_=LineString(q); L=os_.length
d1=np.gradient(q,axis=0); d2=np.gradient(d1,axis=0); kr=np.abs(d1[:,0]*d2[:,1]-d1[:,1]*d2[:,0])/np.linalg.norm(d1,axis=1)**3; print('os m %.0f, najmniejszy promien %.0f m'%(L,1/kr[20:-20].max()))
W=7.9; s=np.linspace(0,L,900); t=np.gradient(q,axis=0); t/=np.linalg.norm(t,axis=1)[:,None]; zewn=np.c_[t[:,1],-t[:,0]]; zewn*=np.sign(((q-np.array([-55,-255]))*zewn).sum(1))[:,None]; az=np.degrees(np.arctan2(zewn[:,0],zewn[:,1]))%360
# --- wysokosc: oslona od wiatru podnosi, slonce zimowe dla dziedzinca obniza; konce schodza tarasami
oc=wn(az)-gz(az); oc=ndi.gaussian_filter1d((oc-oc.min())/(oc.max()-oc.min()),40); kon=np.clip(np.minimum(s+6,L-s+6)/62,0,1); n=2+kon**.8*(2.2+2.6*oc); print('kondygnacje wzdluz osi',[(round(s[i]),round(az[i]),round(oc[i],2),int(n[i])) for i in range(0,900,75)])
Z=[1.5,5.6]+[5.6+3.05*i for i in range(1,6)]; pietra=[]
for k in range(2,7):
    i=np.where(n>=k-.001)[0] if k>2 else np.arange(900); i=np.arange(i.min(),i.max()+1); g=substring(os_,s[i[0]]+W,s[i[-1]]-W).buffer(W,quad_segs=24); pietra.append(g)
# --- cokol uslugowy: w strone wody do granicy strefy, ze stalym odsunieciem i lagodnymi naroznikami; przejscie do kladki zostaje
wolno=Z4.buffer(-3).difference(unary_union([D['R'][k] for k in('trawnik','kora','plac','ogrod')]).buffer(2)); dg=[]
for x,u in zip(q[::6],zewn[::6]): l=LineString([x,x+u*60]).intersection(wolno); l=min(getattr(l,'geoms',[l]),key=lambda g:g.distance(Point(x))); dg.append(l.length)
bum=np.sin(np.pi*np.clip((s[::6]-55)/(L-55-45),0,1))**.6; dg=np.minimum(np.array(dg),W+1.2+18*bum); dg=ndi.gaussian_filter1d(ndi.minimum_filter1d(dg,17),6); obr=np.r_[q[::6]+zewn[::6]*dg[:,None],(q[::6]-zewn[::6]*4)[::-1]]; cok=Polygon(obr).buffer(0).union(substring(os_,W,L-W).buffer(W+.6)).buffer(5).buffer(-5).buffer(-3).buffer(3).intersection(Z4.buffer(-1))
kl=LineString([(.18744*y-27.418,y) for y in(-300,-410)]).buffer(5.5); czc=[g.buffer(-3.5).buffer(3.5) for g in cok.difference(kl).geoms if g.area>50]
zaj=unary_union([D['R'][k] for k in('deska','plac','ogrod','trawnik','kora','piasek')]+[D['C']['jezdnia'],D['C']['chodnik'].difference(stary.buffer(8))]+[D['C']['podworze']])
for k_,w_ in dict(D['R'],jezdnia=D['C']['jezdnia'],chodnik=D['C']['chodnik']).items():
    a_=cok.intersection(w_).area
    if a_>1: print('  koliduje',k_,round(a_),[round(v) for v in cok.intersection(w_).bounds])
print('kolizja z terenem rekreacyjnym m2',round(cok.intersection(zaj).area,1),'poza strefa',round(cok.difference(Z4).area,1))
pn=[g.area for g in pietra]; print('pietra m2',[round(a) for a in pn],'razem',round(sum(pn)),'bylo',round(st_p.area*4),'| cokol',round(sum(g.area for g in czc)),'bylo',round(sum(Polygon(p).area for p in B['floors'][0]['slab'])),'wys nad ter. %.1f'%(Z[6]+.9-1.5))
# ================= siatki
class Mz:
    def __init__(s): s.d={}
    def add(s,m,v,f): a=s.d.setdefault(m,[[],[]]); n=len(a[0]); a[0]+=[[round(float(x),3) for x in p] for p in v]; a[1]+=[[int(i)+n for i in q] for q in f]
    def pas(s,m,p,q,zp,zq,zam=True):            # pas miedzy dwoma pierscieniami o tej samej liczbie punktow
        n=len(p); zp=np.broadcast_to(zp,n); zq=np.broadcast_to(zq,n); s.add(m,[*np.c_[p,zp],*np.c_[q,zq]],[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n if zam else n-1)])
    def dekiel(s,m,p,z): s.add(m,np.c_[p,np.full(len(p),z)],[list(range(len(p)))])
def ring(g,kr=1.):
    r=shapely.geometry.polygon.orient(g).exterior; m=round(r.length/kr); p=np.array([r.interpolate(i/m,normalized=True).coords[0] for i in range(m)]); tt=np.roll(p,-1,0)-np.roll(p,1,0); tt=ndi.gaussian_filter1d(tt,1.5,axis=0,mode='wrap'); tt/=np.linalg.norm(tt,axis=1)[:,None]; return p,np.c_[tt[:,1],-tt[:,0]]
azn=lambda n:np.degrees(np.arctan2(n[:,0],n[:,1]))%360
def rdz(p): return np.array([os_.project(Point(a)) for a in p])
wsp=Mz()
for g in czc:
    p,nn=ring(g); wsp.pas('szklo',p,p,Z[0]-1.6,Z[1]-.4); wsp.pas('bialy',p+nn*1.5,p+nn*1.7,Z[1]-.42,Z[1]+.12); wsp.pas('drewno',p,p+nn*1.5,Z[1]-.42,Z[1]-.42); wsp.pas('bialy',p+nn*1.7,p+nn*1.1,Z[1]+.12,Z[1]+.12); wsp.dekiel('zielen',p+nn*1.1,Z[1]+.13)
    m=ring(g,3.)[0:2]; [wsp.add('bialy',[(*(a+k*b),z) for z in(Z[0]-.4,Z[1]-.42) for a,b in((x+u*.9,.0),) for k in(0,)] or [],[]) for x,u in zip(*m)] if 0 else None
def okno_slonca():      # polozenia slonca maj-wrzesien i paz-kwiecien, z waga energii bezposredniej
    al,az_,dn,mo=K['alt'],K['az'],K['dn'],K['mo']; o=[]
    for ms in((5,6,7,8,9),(10,11,12,1,2,3)):
        m=np.isin(mo,ms)&(dn>20)&(al>.03); H,x,y=np.histogram2d(az_[m],np.degrees(al[m]),bins=(np.arange(0,361,10),np.arange(0,66,5)),weights=dn[m]); i,j=np.where(H>0); o.append((np.radians(x[i]+5),np.radians(y[j]+2.5),H[i,j]/1000/10))
    return o
SL=okno_slonca(); wyn={}
def bilans(az_,cien):                           # udzial energii bezposredniej zatrzymanej na szybie; cien(profil, dAz)->ulamek
    o=[]
    for a,al,e in SL:
        da=(a[None]-np.radians(az_)[:,None]+np.pi)%(2*np.pi)-np.pi; pad=e*np.cos(al)*np.maximum(0,np.cos(da)); pr=np.tan(al)/np.maximum(np.cos(da),.05); c=np.clip(cien(pr,da),0,1); o+=[(pad*c).sum()/pad.sum()]
    return [round(100*x) for x in o]
W_={k:Mz() for k in 'ABCD'}; H=2.45; AZ,DA,FN,CL=[],[],[],[]
okno=[]                                                  # przeswity [obrys, kondygnacje] od strony mariny
for a_,b_,k_ in((112,130,(1,2)),): i,j=np.searchsorted(s,[a_,b_]); okno.append((Polygon([q[i]-zewn[i]*14,q[i]+zewn[i]*14,q[j]+zewn[j]*14,q[j]-zewn[j]*14]),k_))
def czesci(kk,g):
    w=[o for o,k in okno if kk in k]; h=g.difference(unary_union(w).buffer(1.6)) if w else g
    return [x.buffer(-.8,quad_segs=8).buffer(.8,quad_segs=8) for x in getattr(h,'geoms',[h])]
for o_,k_ in okno:                                       # strop nad przeswitem
    pl_=pietra[k_[-1]].intersection(o_.buffer(2.)).buffer(0); r_=np.array(shapely.geometry.polygon.orient(pl_.simplify(.02)).exterior.coords)[:-1]; zz_=Z[k_[-1]+2]
    for v_ in W_: W_[v_].pas('bialy',r_,r_,zz_-.34,zz_+.02); W_[v_].dekiel('bialy',r_,zz_+.02); W_[v_].dekiel('bialy',r_[::-1],zz_-.34)
for kk,g in [(k_,x) for k_,g_ in enumerate(pietra) for x in czesci(k_,g_)]:
    z0,z1=Z[kk+1],Z[kk+2]; wyz=pietra[kk+1] if kk<4 else None; p,nn=ring(g); a=azn(nn); G,Wi,sx=gl(a),wn(a),rdz(p); n_=len(p)
    morze=((p-np.array([-55,-255]))*nn).sum(1)>0; ost=kk==4
    for v,M in W_.items():
        M.pas('szklo',p,p,z0+.1,z1-.3)
        for i in range(0,n_,3): x,u=p[i],nn[i]; w=np.array([-u[1],u[0]])*.04; M.add('rama',[(*(x+u*.05-w),z0+.1),(*(x+u*.05+w),z0+.1),(*(x+u*.05+w),z1-.3),(*(x+u*.05-w),z1-.3)],[(0,1,2,3)])
    def strop(M,d,z,gr=.34,zi=True):        # plyta z wysiegiem d(s)
        o=p+nn*d[:,None]; o2=p+nn*(d-.12)[:,None]; M.pas('drewno',p,o2,z-gr,z-gr); M.pas('bialy',o2,o,z-gr,z-gr+.1); M.pas('bialy',o,o,z-gr+.1,z); M.pas('taras',o,p-nn*1.2,z+.005,z+.005); M.dekiel('zielen',p-nn*1.2,z+.03); return o
    # A: fala slonca - wysieg plyt z letniego nasloneczniania, fala przesunieta co kondygnacje
    dA=.4+.95*G+.95*np.where(morze,1,.4)*(1+np.sin(2*np.pi*sx/34+kk*.95))*(.35+.65*G); dA=ndi.gaussian_filter1d(dA,3,mode='wrap'); AZ+=[a]; DA+=[dA]
    if kk==0: strop(W_['A'],np.full(n_,.5),z0+.02)
    o=strop(W_['A'],dA,z1); W_['A'].pas('balustrada',o-nn*.06,o-nn*.06,z1,z1+1.0) if not ost else W_['A'].pas('bialy',o,o,z1,z1+.25)
    if kk==0: strop(W_['D'],np.full(n_,.5),z0+.02)
    o=strop(W_['D'],dA,z1); W_['D'].pas('balustrada',o-nn*.06,o-nn*.06,z1,z1+1.0) if not ost else W_['D'].pas('bialy',o,o,z1,z1+.25)
    # B: trzcina - pionowe lamele, gestosc i obrot z niskiego slonca wsch./zach. i wiatru
    dB=np.where(morze,1.25,.9); dB=ndi.gaussian_filter1d(dB,4,mode='wrap'); 
    if kk==0: strop(W_['B'],dB,z0+.02,.3)
    strop(W_['B'],dB,z1,.3); nis=np.abs(np.sin(np.radians(a-180)))*G; po=np.clip(.05+.85*nis+.25*Wi*G,0,1); po=ndi.gaussian_filter1d(po,4,mode='wrap'); odl=2.8-1.7*po; FN.append((a,odl,po)); r=np.cumsum(1/odl); r/=1; ile=int(r[-1]); ix=np.interp(np.arange(ile)+.5,r,np.arange(n_)); FD=np.where((nis>.42),1.,0.); FN[-1]+=(FD,)
    for v_,wys_ in(('B',dB),('D',dA)):
        for fi in ix:
            i=int(fi)%n_; h=(i+1)%n_; e_=fi-int(fi)
            if v_=='D' and FD[i]<.5: continue
            u=nn[i]*(1-e_)+nn[h]*e_; x=p[i]*(1-e_)+p[h]*e_+u*(wys_[i]*(1-e_)+wys_[h]*e_-(.18 if v_=='D' else 0)); tt=np.array([-u[1],u[0]]); str_=np.sign(math.sin(math.radians(a[i]-180)) or 1); obr=math.radians(48*po[i])*str_; dv=u*math.cos(obr)+tt*math.sin(obr); gv=np.array([-dv[1],dv[0]])*.035
            wol=ost or not wyz.buffer(3).contains(Point(x)); zz=np.linspace(z0-.02,z1+((.55+.5*math.sin(sx[i]/5.)) if wol and v_=='B' else 0),3); P=[]
            for z in zz: b=.30+.16*po[i]+.13*math.sin(2*math.pi*sx[i]/31+z*.42); P+=[(*(x-dv*b*.35+e*gv),z) for e in(-1,1)]+[(*(x+dv*b+e*gv),z) for e in(1,-1)]
            W_[v_].add('lamela',P,[(4*j+c_,4*j+(c_+1)%4,4*j+4+(c_+1)%4,4*j+4+c_) for j in(0,1) for c_ in range(4)]+[(8,9,10,11)])
    # C: wydma - gleboka siatka ram, wielkosc otworu ze slonca, glebokosc loggii z wiatru
    gC=1.25; r=shapely.geometry.polygon.orient(g).exterior; ile=round(r.length/3.5); ex=((np.arange(ile+1)+(.5 if kk%2 else 0))/ile)%1; E_=np.array([r.interpolate(e,normalized=True).coords[0] for e in ex]); ii=[int(np.linalg.norm(p-e,axis=1).argmin()) for e in E_]
    if kk==0: strop(W_['C'],np.full(n_,gC),z0+.02,.3)
    strop(W_['C'],np.full(n_,gC-.05),z1,.3)
    for j in range(ile):
        i0,i1=ii[j],ii[j+1]; a0,a1=E_[j],E_[j+1]; u0,u1=nn[i0],nn[i1]; im=i0 if (i1-i0)%n_>n_/2 else (i0+((i1-i0)%n_)//2)%n_; GG,WW=G[im],Wi[im]; fal=.5+.5*math.sin(2*math.pi*sx[im]/33+kk*1.1); ot=float(np.clip(.95-.22*GG*abs(math.sin(math.radians(a[im]-180)))-.12*GG-.10*WW*GG-.30*fal*(.3+.7*GG),.42,.93)); gl_=.35+.3*GG+.35*WW+.35*fal; prz=-math.sin(math.radians(a[im]-180))*.5*(1-ot)
        dol=.10+.35*(1-ot); gor=.12+.55*(1-ot); l0=(1-ot)/2+prz*.7; l1=(1+ot)/2+prz*.7; l0,l1=max(.03,l0),min(.97,l1); zz0,zz1=z0+.02,z1-.05
        O=[(*(a0+u0*gC),zz0),(*(a1+u1*gC),zz0),(*(a1+u1*gC),zz1),(*(a0+u0*gC),zz1)]; F0=lambda l,b:(a0+u0*b)*(1-l)+(a1+u1*b)*l; bb=gC-min(gC-.12,gl_); I=[(*F0(l0,bb),zz0+dol),(*F0(l1,bb),zz0+dol),(*F0(l1,bb),zz1-gor),(*F0(l0,bb),zz1-gor)]
        W_['C'].add('piasek',O+I,[(e,(e+1)%4,4+(e+1)%4,4+e) for e in range(4)]); CL.append((a[im],ot,min(gC-.12,gl_)*1.,gl_))
aA,dA=np.concatenate(AZ),np.concatenate(DA); b=[np.concatenate([f[i] for f in FN]) for i in range(4)]; c_=np.array(CL)
wyn['A']=bilans(aA,lambda pr,da:dA[:,None]*pr/H)
wyn['B']=bilans(b[0],lambda pr,da:1-(1-np.clip(1.15*pr/H,0,1))*(1-np.clip((.40+.16*b[2][:,None])*(np.abs(np.tan(np.clip(da,-1.45,1.45)))+.40*b[2][:,None])/b[1][:,None],0,.95)))
wyn['D']=bilans(aA,lambda pr,da:1-(1-np.clip(dA[:,None]*pr/H,0,1))*(1-b[3][:,None]*np.clip((.40+.16*b[2][:,None])*(np.abs(np.tan(np.clip(da,-1.45,1.45)))+.40*b[2][:,None])/b[1][:,None],0,.95)))
wyn['C']=bilans(c_[:,0],lambda pr,da:1-(c_[:,1][:,None]**1.)*(1-np.clip((c_[:,2][:,None]+.3)*pr/H,0,1))*(1-np.clip(c_[:,2][:,None]*np.abs(np.tan(np.clip(da,-1.45,1.45)))/3.2,0,.9)))
stp=ring(st_p); wyn['dzis']=bilans(azn(stp[1]),lambda pr,da:np.full_like(pr,.0)+.25*pr/H); print('zatrzymane slonce bezposrednie % (lato, zima)',wyn)
M=Mz(); lg=stary.buffer(.4).difference(unary_union(czc).buffer(-1)); bil=lambda u:ndi.map_coordinates(T,[675-u[:,1]-.5,u[:,0]+700-.5],order=1)
for a_ in np.arange(-175,50,7):
    for b_ in np.arange(-392,-135,7):
        h=lg.intersection(box(a_,b_,a_+7,b_+7))
        for t3 in getattr(shapely.constrained_delaunay_triangles(h),'geoms',[]) if h.area>.01 else []:
            u=np.array(t3.exterior.coords)[:3]; M.add('trawa',np.c_[u,bil(u)+.03],[(0,1,2)])
print('przeswity falowca m2',round(sum(pietra[k].intersection(o).area for o,ks in okno for k in ks)))
json.dump(dict(wsp=wsp.d,grunt=M.d,**{k:m.d for k,m in W_.items()}),open('fal/fal.json','w')); json.dump(wyn,open('fal/liczby.json','w'))
pickle.dump(dict(os=q,s=s,az=az,oc=oc,n=n,pietra=pietra,cok=czc,stary=stary,st_p=st_p,Z4=Z4,Z=Z,gl=(A,gl(A)),wn=wn(A)),open('fal/geo.pkl','wb')); print({k:{m:len(x[1]) for m,x in v.d.items()} for k,v in W_.items()})
