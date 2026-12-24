# Laka i brzeg: gatunki dobrane do wysokosci terenu nad woda, skupiska wedlug szumu. Wynik laka.json: nazwa -> [x,y,z,obrot,sx,sy,sz]
import numpy as np,pickle,json,shapely; from scipy import ndimage as ndi; from shapely.ops import unary_union; from shapely.geometry import LineString
U=pickle.load(open('ulice5.pkl','rb')); S,C,R=U['S'],U['C'],U['R']; P=np.load('teren_proj.npy'); rng=np.random.default_rng(8); FG=pickle.load(open('fal/geo.pkl','rb')); np.save('fal_os.npy',FG['os'])
z=lambda x,y:ndi.map_coordinates(P,[675-y-.5,x+700-.5],order=1,mode='nearest')
def szum(s): a=ndi.gaussian_filter(rng.normal(size=(1350,1400)),s); a=(a-a.mean())/a.std(); return lambda x,y:a[np.clip((675-y).astype(int),0,1349),np.clip((x+700).astype(int),0,1399)]
A,B_,D_=szum(9),szum(16),szum(5); twarde=unary_union([g for k,g in C.items() if hasattr(g,'area')]+[pickle.load(open('twarde.pkl','rb')),U['BU'].buffer(.8),U['DO'].buffer(.8),unary_union(FG['cok']+FG['pietra'][:1]).buffer(1.)]).difference(S.buffer(-3) if 0 else shapely.Point(0,0).buffer(.01))
print({k:round(g.area) for k,g in C.items() if hasattr(g,'area')}); C2=unary_union([C[k] for k in('jezdnia','chodnik','podworze') if k in C]+[pickle.load(open('twarde.pkl','rb')),U['BU'].buffer(.8),U['DO'].buffer(.8),unary_union(FG['cok']+FG['pietra'][:1]).buffer(1.)])
kl=lambda x,y:np.abs(x-(.18744*y-27.418))>3.4
srodek=S.buffer(-2.2); laka=R['laka'].buffer(-.6) if 'laka' in R else None; print('laka w parku',laka and round(laka.area))
def pkt(n): x,y=rng.uniform(-440,330,n),rng.uniform(-560,80,n); return x,y,z(x,y)
def wolne(x,y): return kl(x,y)&(~shapely.contains_xy(srodek,x,y)|(shapely.contains_xy(laka,x,y) if laka else False))&~shapely.contains_xy(C2,x,y)
shapely.prepare(srodek); shapely.prepare(C2); laka and shapely.prepare(laka)
O={}
def siej(n,ile,war,sx,sh,dno=0.):
    x,y,h=pkt(ile); m=war(x,y,h)&wolne(x,y); x,y,h=x[m],y[m],h[m]; q=rng.uniform(*sx,len(x)); O[n]=np.round(np.c_[x,y,np.maximum(h,-.35)-.04,rng.uniform(0,6.28,len(x)),q,q,rng.uniform(*sh,len(x))],3).tolist(); print(n,len(x))
los=lambda x:rng.random(len(x))
siej('murawa',330000,lambda x,y,h:(h>.28)&(h<2.6)&(los(x)<.45+.3*A(x,y).clip(-1,1)),(1.1,1.9),(.7,1.4))
siej('wiechlina',200000,lambda x,y,h:(h>.22)&(h<2.2)&(los(x)<.18+.25*B_(x,y).clip(-1,2)),(.9,1.6),(.7,1.3))
siej('turzyca',300000,lambda x,y,h:(h>.02)&(h<.5)&(los(x)<.5+.3*D_(x,y).clip(-1,1)),(.9,1.7),(.6,1.2))
siej('rumian',170000,lambda x,y,h:(h>.4)&(h<2.6)&(A(x,y)>.7)&(los(x)<.4),(.8,1.3),(.8,1.3))
siej('chaber',170000,lambda x,y,h:(h>.4)&(h<2.6)&(B_(x,y)<-.8)&(los(x)<.35),(.8,1.3),(.8,1.3))
siej('jaskier',170000,lambda x,y,h:(h>.3)&(h<2.6)&(D_(x,y)>1.)&(los(x)<.4),(.8,1.3),(.8,1.3))
siej('krwawnica',200000,lambda x,y,h:(h>.08)&(h<.55)&(A(x,y)<-.8)&(los(x)<.35),(.8,1.4),(.8,1.25))
siej('palka',260000,lambda x,y,h:(h>-.35)&(h<.12)&(D_(x,y)>.5)&(los(x)<.45),(.8,1.4),(.75,1.15))
siej('oczeret',260000,lambda x,y,h:(h>-.8)&(h<.05)&(B_(x,y)>-.3)&(los(x)<np.clip(.5+.7*h,.03,.5)),(.9,1.8),(.6,1.2))
json.dump(O,open('laka.json','w')); print('razem',sum(map(len,O.values())))
