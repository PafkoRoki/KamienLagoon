# Marina: pomosty z ZOLCINO NEW wydluzone na wode, odnogi cumownicze i pale + lodzie low poly (ksztalty i rozstawienie)
import json,math,numpy as np
from scipy import ndimage as ndi
from shapely.geometry import Polygon,LineString,Point,box
from shapely.ops import unary_union
from PIL import Image,ImageDraw
T=np.load('teren.npy'); sc=json.load(open('scena2.json')); rng=np.random.default_rng(11)
lab,_=ndi.label(T<0); W=lab==np.argmax(np.bincount(lab.ravel())[1:])+1; SD=ndi.distance_transform_edt(W)
sd=lambda x,y: float(SD[int(np.clip(675-y,0,1349)),int(np.clip(x+700,0,1399))])
gz=lambda x,y: float(T[int(np.clip(675-y,0,1349)),int(np.clip(x+700,0,1399))])
NAD=78.                                         # tyle metrow pomostu ma stac w wodzie
PI,PALE,boats=[],[],[]                          # plyty: (wielokat,z0,z1); pale: (x,y); lodzie: [typ,x,y,kat,skala,kolor]
KAD=['#f6f6f2','#f6f6f2','#f6f6f2','#eef0ee','#1f3b52','#23566b','#a8382f','#e9dfc8']; DR=['#a8703f','#8c5a33','#3f7f86','#c9b48a']
def postaw(typ,x,y,k,s=1.,kol=None): boats.append([typ,round(x,1),round(y,1),round(k,3),round(s,2),kol or str(rng.choice(DR if typ=='wioslowa' else KAD))])
obrys=[]
for i,p in enumerate(sc['piers']):
    if i in(0,1,9): continue                    # 0 i 1 to kawalki drogi przy wjazdach, 9 to krotki lacznik na brzegu
    p=np.array(p); O=p[-1]; far=p[np.argsort(-np.hypot(*(p-O).T))[:2]]; v=p[0]-O; kr=np.linalg.norm(v); v/=kr
    u=np.array([v[1],-v[0]]); u=u if u@(O-far.mean(0))>0 else -u        # u: od brzegu w wode, v: ramie na koncu
    bieg=[t for t in np.arange(-130,60,.5) if sd(*(O+u*t+v*2))<=0 and np.linalg.norm(O+u*t-far.mean(0))<400]; brzeg=max(bieg); ext=max(0,brzeg+NAD)
    q=p.copy(); q[np.hypot(*(p-O).T)<20]+=u*ext; O2=O+u*ext
    os0=far.mean(0); wys=max([.95]+[gz(*(O+v*2+u*t))+.25 for t in np.arange(-np.linalg.norm(os0-O),brzeg,2)]); wys=min(wys,1.6)
    print(i,'przedluzenie %.0f m'%ext,'wysokosc %.2f'%wys,'koniec od brzegu %.0f m'%sd(*O2)); PI.append((q.tolist(),wys-.4,wys)); obrys.append(Polygon(q).buffer(16))
    c0=O+v*2                                    # os pomostu
    P=lambda t,o: c0+u*t+v*o                    # t wzdluz pomostu, o w bok
    for t in np.arange(brzeg+2,ext-1,7.8):
        for o in(-1.7,1.7): PALE.append(P(t,o).tolist()+[wys+.55])
    for o in(6,12): PALE.append(P(ext+.35,o-2).tolist()+[wys+.55])
    for bok in(-1,1):
        t=brzeg+13; k=0; kon=ext-(7.5 if bok>0 else 3)
        while t<kon:
            if k%2==0 and t+1<kon:              # odnoga cumownicza co dwie lodzie
                a=[P(t-.45,bok*1.9),P(t+.45,bok*1.9),P(t+.45,bok*8.4),P(t-.45,bok*8.4)]; PI.append(([list(map(float,z)) for z in a],wys-.4,wys-.08)); PALE.append(P(t,bok*8.2).tolist()+[wys+.55])
            m=t+2.75
            if m+1.6<kon and rng.random()<.84:
                gl=(t-brzeg)/NAD; typ=rng.choice(['zagl','motor','jacht','wioslowa'],p=[.55,.23,.17,.05] if gl>.35 else [.4,.38,0,.22]); s=rng.uniform(.88,1.1); s=s*.86 if typ=='jacht' else s
                dl={'zagl':9.5,'motor':6.6,'jacht':12.5,'wioslowa':4.2}[typ]*s; kie=v*bok*(1 if rng.random()<.6 else -1); x,y=P(m,bok*(2.7+dl/2)); postaw(typ,x,y,math.atan2(kie[1],kie[0]),s)
            t+=5.5; k+=1
    x,y=P(ext+2.3+.3,kr/2-1); postaw('jacht',x,y,math.atan2(v[1],v[0]),1.12,'#f6f6f2')      # wiekszy jacht burta do ramienia
prz=unary_union(obrys+[LineString([(-91.6,-342),(-153.9,-674.6)]).buffer(24)])
# --- na wodzie: zaglowki na tym samym wietrze, kilka motorowek i lodek, z dala od pomostow, kladki i portu
wolne=[]; cel=46; pr=0
while len(wolne)<cel and pr<40000:
    pr+=1; x,y=rng.uniform(-670,670),rng.uniform(-650,640); d=sd(x,y)
    if d<30 or prz.contains(Point(x,y)) or (y<-470 and x>-330 and x<330): continue
    if any(math.hypot(x-a,y-b)<48 for a,b in wolne): continue
    wolne.append((x,y)); r=rng.random()
    if r<.62: postaw('zagle',x,y,rng.choice([math.radians(200),math.radians(20)])+rng.normal(0,.16),rng.uniform(.9,1.25))
    elif r<.78: postaw('mala',x,y,rng.choice([math.radians(195),math.radians(15)])+rng.normal(0,.2),rng.uniform(.95,1.15))
    elif r<.88: postaw('motor',x,y,rng.uniform(0,6.28))
    elif r<.94: postaw('jacht',x,y,rng.uniform(0,6.28),1.1)
    else: postaw('wioslowa',x,y,rng.uniform(0,6.28))
# --- ksztalty: dziob w strone +x, linia wody z=0
BIAL,TIK,SZYB,ZAG,GRAN,CIEM=(.93,.93,.9),(.62,.42,.24),(.1,.17,.21),(.97,.96,.92),(.12,.23,.33),(.25,.25,.26)
class Ksz:
    def __init__(s): s.k=[]; s.r=[]
    def f(s,p,c=None): (s.k if c is None else s.r).append((p,c or (1,1,1)))
    def kadlub(s,L,B,fb,dr,dek):
        X=np.array([-.5,-.2,.12,.34,.5])*L; b=np.array([.76,1,.93,.6,.03])*B/2; z=np.array([.92,.9,.95,1.08,1.3])*fb; ch=b*np.array([.8,.84,.78,.6,.6]); kx=X-np.array([0,0,0,.02,.09])*L; kz=np.array([-.4,-1,-1,-.6,-.1])*dr
        for i in range(4):
            for e in(1,-1):
                A=[(X[i],e*b[i],z[i]),(X[i+1],e*b[i+1],z[i+1]),(kx[i+1],e*ch[i+1],.08),(kx[i],e*ch[i],.08)]; s.f(A[::-1] if e>0 else A)
                A=[(kx[i],e*ch[i],.08),(kx[i+1],e*ch[i+1],.08),(kx[i+1],0,kz[i+1]),(kx[i],0,kz[i])]; s.f(A[::-1] if e>0 else A)
            s.f([(X[i],-b[i]*.96,z[i]-.03),(X[i+1],-b[i+1]*.96,z[i+1]-.03),(X[i+1],b[i+1]*.96,z[i+1]-.03),(X[i],b[i]*.96,z[i]-.03)],dek)
        s.f([(X[0],b[0],z[0]),(X[0],-b[0],z[0]),(kx[0],-ch[0],.08),(kx[0],0,kz[0]),(kx[0],ch[0],.08)][::-1]); return z
    def klin(s,x0,x1,w,z0,z1,c,t0=0,t1=0,tw=1,gora=None):     # bryla zwezajaca sie ku gorze
        a=[(x0,-w/2,z0),(x1,-w/2,z0),(x1,w/2,z0),(x0,w/2,z0)]; b=[(x0+t0,-w/2*tw,z1),(x1-t1,-w/2*tw,z1),(x1-t1,w/2*tw,z1),(x0+t0,w/2*tw,z1)]
        for i in range(4): j=(i+1)%4; s.f([a[i],a[j],b[j],b[i]],c)
        s.f(b,gora or c)
def zaglowka(L,B,fb,masz,zagle,dek=TIK,kol=ZAG,kab=True):
    s=Ksz(); s.kadlub(L,B,fb,.55,dek); mx=.08*L
    if kab: s.klin(-.14*L,.27*L,B*.56,fb*.9,fb*.9+.28,SZYB,.05,.35,.92); s.klin(-.15*L,.25*L,B*.52,fb*.9+.28,fb*.9+.5,BIAL,.1,.5,.85)
    s.klin(mx-.1,mx+.1,.2,fb*.8,masz,(.8,.8,.8)); bz=fb+.95; s.klin(-.38*L,mx,.16,bz,bz+.14,(.8,.8,.8))
    if zagle:
        wyb=.09*L; a,b,c=(mx-.12,0,bz+.2),(-.38*L,wyb*.8,bz+.2),(mx-.12,0,masz-.2); m=((a[0]+b[0])/2-.02*L,wyb,(bz+masz)*.47)
        for t in((a,b,m),(b,c,m),(c,a,m)): s.f(list(t),kol)
        a,b,c=(.485*L,0,fb*1.35),(mx+.3,wyb*.9,fb+.9),(mx+.12,0,masz*.86); m=tuple(np.mean([a,b,c],0)+(0,wyb*.5,0))
        for t in((a,b,m),(b,c,m),(c,a,m)): s.f(list(t),kol if kab else ZAG)
    else: s.klin(-.37*L,mx-.15,.34,bz+.12,bz+.42,GRAN,.1,0,.5)
    return s
def jacht():
    s=Ksz(); L,B=12.5,3.9; s.kadlub(L,B,1.35,.6,TIK); s.klin(-3.6,3,2.9,1.2,1.65,BIAL,0,.4,.97); s.klin(-3.4,2.7,2.75,1.65,2.25,SZYB,.1,1.1,.9); s.klin(-4.6,1.9,2.9,2.25,2.42,BIAL,0,.2,.95)
    s.klin(-2.6,.9,2.2,2.42,2.95,BIAL,.1,.6,.88,TIK); s.klin(.1,.5,1.9,2.95,3.3,SZYB,.15,.1,.9); s.klin(-2.4,-2.1,2.1,2.95,3.9,BIAL,.4,-.4,.9); s.klin(-2.2,.2,2.1,3.9,4.02,BIAL,.1,.3,.95); return s
def motor():
    s=Ksz(); s.kadlub(6.6,2.35,.85,.4,(.86,.84,.78)); s.klin(-.4,1.5,1.7,.78,1.1,BIAL,0,.7,.85); s.klin(-.1,.55,1.6,1.1,1.6,SZYB,.2,.35,.85); s.klin(-1.5,-.9,1.5,.75,1.3,GRAN,.1,0,.95); s.klin(-3.65,-3.25,.5,.25,1.35,CIEM,0,.05,.8); return s
def wiosl():
    s=Ksz(); s.kadlub(4.2,1.5,.5,.22,(.5,.34,.2))
    for x in(-1.1,.1,1): s.klin(x-.14,x+.14,1.15,.44,.56,(.72,.52,.32))
    for e in(-1,1): s.f([(-.4,e*.5,.62),(-.25,e*.5,.62),(-1.1,e*2,.2),(-1.3,e*2,.2)],(.75,.58,.38))
    return s
TYP=dict(zagl=zaglowka(9.5,3,1.05,12.5,False),zagle=zaglowka(9.5,3,1.05,12.5,True),mala=zaglowka(4.8,1.7,.55,6.4,True,(.85,.82,.74),(.9,.45,.25),False),jacht=jacht(),motor=motor(),wioslowa=wiosl())
out={}
for n,s in TYP.items():
    for cz,F in(('kadlub',s.k),('reszta',s.r)):
        v,f,c=[],[],[]
        for p,kol in F:
            for i in range(1,len(p)-1): k=len(v); v+=[p[0],p[i],p[i+1]]; c+=[kol]*3; f.append((k,k+1,k+2))
        out[f'lodz_{n}_{cz}_v'],out[f'lodz_{n}_{cz}_f'],out[f'lodz_{n}_{cz}_c']=map(np.array,(v,f,c))
boats=[b for b in boats if sd(b[1],b[2])>=4]
np.savez('lodzie.npz',**out); json.dump(dict(plyty=PI,pale=PALE,lodzie=boats),open('marina.json','w'))
from collections import Counter; tri={n:len(s.k)+len(s.r) for n,s in TYP.items()}
print('lodzie',len(boats),Counter(b[0] for b in boats),'wolne',len(wolne),'odnogi',len(PI)-9,'pale',len(PALE)); 
zle=[b for b in boats if sd(b[1],b[2])<3]; print('za blisko brzegu',len(zle))
js=json.load(open('scena_nowa.json')); js['boats']=boats; json.dump(js,open('scena_nowa.json','w'),separators=(',',':'),ensure_ascii=False)
im=Image.open('tex_obecny.png').convert('RGB').resize((2800,2700)); d=ImageDraw.Draw(im); X=lambda x,y:((x+700)*2,(675-y)*2)
for p,*_ in PI: d.polygon([X(*q) for q in p],fill=(220,180,120))
LL=dict(zagl=9.5,zagle=9.5,mala=4.8,jacht=12.5,motor=6.6,wioslowa=4.2)
for t,x,y,k,s,c in boats:
    l=LL[t]*s/2; d.line([X(x-l*math.cos(k),y-l*math.sin(k)),X(x+l*math.cos(k),y+l*math.sin(k))],fill='yellow' if t in('zagle','mala') else 'white',width=5)
im.crop((0,500,2000,2700)).resize((1400,1540)).save('mar.png')
