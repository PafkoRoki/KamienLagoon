# Wspolny projekt terenow rekreacyjnych (elementy wariantow A, B, C). ulice3.pkl -> ulice4.pkl (nowe nawierzchnie), rek.pkl (obiekty), rek-plan.png
import rek; from rek import *
from shapely import set_precision
snap=lambda g:set_precision(g.buffer(0),.01)
p=Plan(('WSPÓLNY PROJEKT','Park Lagoon'),'Sport, naturalna zabawa i spokojne ogrody w jednym parku. Każda część ma swój charakter, a łączy je promenada i leśna pętla.','rek-plan.png','#c0563c')
N={}; O=[]                       # nawierzchnie, obiekty 3D
def nw(k,g): N.setdefault(k,[]).append(g); return g
def ob(typ,**k): O.append(dict(typ=typ,**k))
def kort(typ,reg,pt,opis=None,katy=range(0,180,4)):
    W,H,w,h={'wielo':(40,22,36,18),'padel':(22,12,20,10),'plaza':(22,14,16,8),'3x3':(17,13,15,11)}[typ]; x,y,k=p.boisko(typ,reg,pt,opis,katy=katy); T_=lambda g:affinity.translate(affinity.rotate(g,k,origin=(0,0)),x,y); o=T_(box(-W/2,-H/2,W/2,H/2)); i=T_(box(-w/2,-h/2,w/2,h/2))
    if typ=='plaza': nw('piasek',o)
    else: a,b={'wielo':('sport_z','sport_zc'),'padel':('sport_n','sport_nc'),'3x3':('sport_p','sport_pc')}[typ]; nw(b,i); nw(a,o.difference(i))
    ln=[i.exterior]; ln+= [T_(LineString([(0,-h/2),(0,h/2)]))] if typ not in('plaza','padel','3x3') else []
    if typ=='wielo': ln+=[T_(Point(0,0).buffer(2.4)).exterior]+[T_(Point(e*w/2,0).buffer(5)).exterior.intersection(i) for e in(-1,1)]
    if typ=='padel': ln+=[T_(LineString(q)) for q in(((-7,-5),(-7,5)),((7,-5),(7,5)),((-7,0),(7,0)))]
    if typ=='3x3': ln+=[T_(LineString([(-w/2,-2.45),(-w/2+5.8,-2.45),(-w/2+5.8,2.45),(-w/2,2.45)])),T_(Point(-w/2+1.6,0).buffer(6.75)).exterior.intersection(i)]
    nw('linie',unary_union([q.buffer(.05,cap_style='flat') for q in ln]).intersection(i)); ob(typ,x=x,y=y,k=k,w=w,h=h); return o
def el(k,g,reg,kol,opis,rodz,**a): return nw(k,p.pole(g,reg,kol,opis,rodz,**a))
P_=T['park']
# --- 1-3 sport (wariant A)

kort('wielo',Rk['boiska'],(-65,-42)); kort('3x3',Rk['boiska'],(-45,-60)); kort('padel',Rk['boiska'],(-22,-75))
# --- polana: tor rowerowy + lesny plac zabaw
g=el('kora',blob(-134,48,15,15,20,3,9,.05),Rk['polana'],'#d8b98d','Tor rowerowy z muldami (pumptrack)','sport'); r_=affinity.scale(g,.72,.72,origin=g.centroid).buffer(-1).buffer(1).simplify(.4).exterior; p.l(r_,'#6e7376',9,9); ob('pump',os=np.array(krzywa([r_.interpolate(t,normalized=True).coords[0] for t in np.arange(0,1,.1)],True).coords))
g=el('piasek',blob(-127,16,15,16,0,12,9,.06),Rk['polana'],'#eddcab','Leśny plac zabaw: wydmy, kłody, wieża i wiklinowe szałasy','zabaw'); c=g.centroid; LP=g
for i,(dx,dy,a,h) in enumerate(((-3,8,5.2,1.5),(5,-1,5.6,1.8),(-2,-9,4.4,1.2))):
    d=blob(c.x+dx,c.y+dy,a,a*.75,30*i,i+3).intersection(g.buffer(-1)); ob('wydma',g=d,h=h); p.w(d,'#e0c885',7); p.w(affinity.scale(d,.5,.5),'#f6ebc8',7.1)
ob('wieza',x=c.x-7.5,y=c.y+1,k=-30); [ob('klody',x=c.x+a,y=c.y+b,k=q) for a,b,q in((5,8,20),(6,-9,100))]; [ob('szalas',x=c.x+a,y=c.y+b) for a,b in((-8,-6),(-6,-9.5),(8.5,4.5))]; ob('ogrodzenie',g=g,brama=(c.x-14,c.y-12)); p.krop(g,9,'#8a6238',.9,4)
# --- dziedziniec: plaza, plac wodny ze statkiem, bule
kort('plaza',Rk['dziedziniec'],(-95,-200))
g=el('piasek',blob(GX,GY,GR*1.5,GR*.96,-22,6,9,.05),Rk['dziedziniec'],'#f1e2b6','Plac wodny „Port”: strumyk, pompy i drewniany statek','zabaw'); s_=krzywa([(GX-16,GY+8),(GX-8,GY+1),(GX,GY+3),(GX+7,GY-5),(GX+16,GY-5)]).buffer(1.1).intersection(g.buffer(-1.2)); s_=max(f(s_),key=lambda q:q.area); p.w(s_,'#6fa9bd',8); N['piasek'][-1]=g.difference(s_); nw('woda_z',s_); ob('statek',x=GX-3,y=GY-4.5,k=-22); ob('ogrodzenie',g=g,brama=(GX+20,GY+6)); [ob('glaz',x=GX+a,y=GY+b,r=q) for a,b,q in((5,5,.7),(6.5,3.8,.5),(-9,6,.6),(11,-1,.6),(-12,1,.5))]; p.krop(g.difference(s_.buffer(1)),7,'#8f8d86',.9,8)
sen=T['dziedz'].intersection(box(-45,-240,0,-190)).difference(BU.buffer(4)).difference(ul.buffer(4)); q=wpasuj(17,9,sen,(-28,-219),p.zaj+[g.buffer(2)]); x,y,k=q[1:]; T_=lambda g:affinity.translate(affinity.rotate(g,k,origin=(0,0)),x,y); g=T_(box(-8.5,-4.5,8.5,4.5)); g=el('plac',g,sen,'#ddd2bb','Bule, stoły do szachów i pergola','odpocz'); b=T_(box(-7.5,-3.7,5,-.7)); N['plac'][-1]=g.difference(b); nw('kora',b); p.w(b,'#e8d6ae',7); ob('pergola',x=T_(Point(-1,2)).x,y=T_(Point(-1,2)).y,k=k,w=12,h=3); [ob('stol',x=T_(Point(a,1.7)).x,y=T_(Point(a,1.7)).y,k=k) for a in(-5,-1,3)]
# --- park nad kladka
tr=p.pole(blob(-85,-290,20,13.5,-35,1,9,.02),Rk['park'],'#c4e08f','Trawnik na koncerty i pikniki, z drewnianą sceną','ziel'); nw('trawnik',tr)
la=tr.buffer(6.5).difference(tr.buffer(.0)).intersection(P_).difference(BU.buffer(3)).difference(ul.buffer(3)); p.w(la,'#d6d38c',5.5); nw('laka',la); p.stat['ziel']+=la.area; p.krop(la,70,'#e9c5cf',.5,1,6); p.krop(la,60,'#9d8fc0',.5,5,6); q=max(f(la),key=lambda q:q.area); p.nr(-99,-271.5,'Łąka kwietna i trawy wydmowe','ok. %d m²'%(round(la.area/10)*10)); p.zaj.append(la)
u=np.array([math.cos(math.radians(55)),math.sin(math.radians(55))]); sc_=affinity.translate(affinity.rotate(box(-4.5,-3,4.5,3),-35,origin=(0,0)),-76.5,-279.2); 
sc_=sc_.intersection(P_); p.w(sc_,'#b98e5f',9,'#8a6238',1); nw('deska',sc_); ob('scena',g=sc_,k=-35)
f_=el('plac',Point(-6,-311).buffer(10,16),Rk['park'],'#dfd8c8','Plac z fontanną posadzkową','odpocz'); c=f_.centroid; w_=c.buffer(5.2,12); p.w(w_,'#9cc3d1',8); p.w(c.buffer(3.4),'#c4dde5',9); N['plac'][-1]=f_.difference(w_); nw('woda_z',w_); ob('fontanna',x=c.x,y=c.y); [ob('lawka',x=c.x+8.6*math.cos(a),y=c.y+8.6*math.sin(a),k=math.degrees(a)+90) for a in(1.2,2.4,3.6,4.8,6.)]
g=el('ogrod',blob(EX,EY,ER*1.05,ER*.95,0,2,9,.05),Rk['park'],'#b7a6c9','Ogród zapachów: lawenda, zioła, trawy','ziel'); p.krop(g,55,'#7e6aa3',.8,2); ob('lawenda',g=g)
prom=krzywa(PROM); pr=prom.buffer(1.5,cap_style='flat').intersection(P_).difference(BU.buffer(.5)).difference(unary_union([f_,g])); pr=max(f(pr),key=lambda q:q.area); p.w(pr,'#b98e5f',7.5); p.sciezki.append(pr); p.nr(-62,-332.5,'Drewniana promenada z ławkami','3 m szer.'); nw('deska',pr)
for s in np.arange(14,prom.length-12,16): a=np.array(prom.interpolate(s).coords[0]); b=np.array(prom.interpolate(s+1).coords[0]); u=(b-a)/np.linalg.norm(b-a); n=np.array([-u[1],u[0]]); q=a+n*2.2; ob('lawka',x=q[0],y=q[1],k=math.degrees(math.atan2(u[1],u[0])),promenada=1)
# --- skwer kawiarniany z ogrodem deszczowym
sk=T['skwer'].buffer(-2.5); g=el('plac',blob(18,-103,10,6.5,-22,3,9,.05),sk,'#e3d8c0','Skwer kawiarniany z ogrodem deszczowym','odpocz'); c=g.centroid; ob('kiosk',x=c.x-4.5,y=c.y+1,k=68); [ob('parasol',x=c.x+a,y=c.y+b) for a,b in((2,2),(5,-1),(1.5,-2.5))]; d=blob(34,-112,7,4.5,-22,4).intersection(sk).difference(g.buffer(1)); d=max(f(d),key=lambda q:q.area); p.w(d,'#8fb7a6',6); p.zaj.append(d); nw('laka',d); ob('trawy',g=d,n=60)
# --- ogrodki i wybieg dla psow miedzy zabudowa
o8=przy(-150,-185); r8=o8.difference(ul.buffer(3)).difference(BU.buffer(3.5)); q=wpasuj(26,14,r8,(-150,-190),[],range(0,180,3)); w8=(26,14)
if not q: q=wpasuj(22,11,r8,(-150,-190),[],range(0,180,3)); w8=(22,11)
x,y,k=q[1:]; T_=lambda g:affinity.translate(affinity.rotate(g,k,origin=(0,0)),x,y); g=el('kora',T_(box(-w8[0]/2,-w8[1]/2,w8[0]/2,w8[1]/2)),r8,'#dccfae','Ogródki sąsiedzkie w skrzyniach','ziel'); 
for i in range(int(w8[0]//4)):
    for j in range(int(w8[1]//2.9)):
        a,b=-w8[0]/2+2.4+i*4,-w8[1]/2+1.7+j*2.9; s8=T_(box(a-1.5,b-.6,a+1.5,b+.6)); 
        if g.contains(s8): p.w(s8,('#8fae5a','#b5c46a','#7d9c4c')[(i+j)%3],8,'#8a6238',1); ob('skrzynia',g=s8,n=i*3+j)
gg=g; q=wpasuj(24,12,r8,(x,y),[g],range(0,180,3)) or wpasuj(18,10,r8,(x,y),[g],range(0,180,3)) or wpasuj(14,9,r8,(x,y),[g],range(0,180,3)); 
if q:
    x,y,k=q[1:]; wh=next(z for z in((24,12),(18,10),(14,9)) if wpasuj(*z,r8,(x,y),[gg],[k])); g=affinity.translate(affinity.rotate(box(-wh[0]/2,-wh[1]/2,wh[0]/2,wh[1]/2),k,origin=(0,0)),x,y); g=el('trawnik',g,r8,'#c9d6a2','Wybieg dla psów','odpocz'); ob('ogrodzenie',g=g,brama=(x+wh[0]*.5,y)); ob('psy',x=x,y=y,k=k)
# --- lesna petla: tylko scieżka i lawki
pg=krzywa(PETLA,True); q=pg.buffer(1.1).intersection(LASg).difference(Jp.buffer(1)); p.w(q,'#b98e5f',5); p.sciezki.append(q); nw('sciezka',q); p.nr(-18,24,'Leśna pętla: spacer, bieganie, przystanki przyrodnicze','%d m'%(round(pg.length/10)*10))
for i,t in enumerate((.08,.25,.42,.6,.78)): a=pg.interpolate(t,normalized=True); b=pg.interpolate(t+.004,normalized=True); u=np.array([b.x-a.x,b.y-a.y]); u/=np.linalg.norm(u); p.w(a.buffer(3),'#8a6238',7); p.w(a.buffer(1.8),'#e6d2a5',7.1); nw('sciezka',a.buffer(2.6).intersection(LASg)); ob('lawka',x=a.x-u[1]*1.9,y=a.y+u[0]*1.9,k=math.degrees(math.atan2(u[1],u[0]))); ob('tablica',x=a.x+u[1]*2,y=a.y-u[0]*2,k=math.degrees(math.atan2(u[1],u[0])))
# laczniki: krotkie dojscia od chodnikow do placow
ch=C['chodnik']; cele=[g for k in N for g in N[k] if k in('kora','piasek','plac','sport_z','sport_n','sport_p','trawnik')]; doj=[]
zajete=unary_union([g for k in N for g in N[k]])
from shapely.ops import nearest_points
for g in cele:
    if g.area<60: continue
    a,b=nearest_points(g,ch); 
    if a.distance(b)>24 or a.distance(b)<.3: continue
    l=LineString([a,b]); 
    if l.crosses(BU): continue
    l=affinity.scale(l,1.06,1.06); doj.append(l.buffer(1.1,cap_style='flat'))
doj=unary_union(doj).difference(zajete).difference(BU).difference(Jp.buffer(.3)).difference(ch); doj=doj.intersection(unary_union([C[k] for k in('trawa','rabata','trawa_las','boisko_cz','boisko_n')])).difference(las); p.w(doj,'#efe4cb',5.2); p.sciezki.append(doj); N['sciezka'].append(doj)
dr=[]; kd=p.drzewa; p.drzewa=lambda P,r=2.8,c='#7f9f56':(dr.append((P,r)),kd(P,r,c))
for k,n,rr in(('park',24,2.8),('dziedziniec',8,2.6),('polana',7,2.5),('boiska',9,2.6)): p.obsadz(P_.intersection(Rk[k].buffer(6)) if k in('park','dziedziniec') else Rk[k].buffer(6).difference(ul.buffer(2)).difference(las),n,3,rr)
nowe=[q for P,r in dr for q in P]
p.zapisz('BaNanna Park w Kopenhadze, leśny plac zabaw w wydmach Schoorl i nabrzeżny park Hunter’s Point South w Nowym Jorku.',None)
for w_,o,g in PL: print(o[:40],'do ulicy %.1f do budynku %.1f m2 %d'%(g.distance(ul),g.distance(BU),g.area))
# --- nawierzchnie do modelu: rozlaczne, wyciete z trawy
C=dict(C); pas_=unary_union([g for k in N if k!='sciezka' for g in N[k]]+[doj]).buffer(1.2); C['trawa']=C['trawa'].union(C['obrzeze'].intersection(pas_)); C['obrzeze']=snap(C['obrzeze'].difference(pas_))   # krawezniki dzialek nie przecinaja placow
wol=unary_union([C[k] for k in('trawa','trawa_las','boisko_cz','boisko_n')]); used=Polygon(); kol=['linie','woda_z','deska','sport_zc','sport_nc','sport_pc','sport_z','sport_n','sport_p','plac','piasek','ogrod','trawnik','kora','sciezka','laka']; R={}
for k in kol:
    g=unary_union(N[k]).simplify(.03)
    if k=='linie': R[k]=snap(g); continue
    g=snap(g.intersection(wol.union(C['rabata']) if k=='sciezka' else wol).difference(used)); g=unary_union([q for q in f(g) if q.area>.3]); used=used.union(g); R[k]=g
C['rabata']=snap(C['rabata'].difference(used)); re=snap(wol.difference(used)); C['trawa_las']=snap(re.intersection(las)); C['trawa']=snap(re.difference(las)); del C['boisko_cz'],C['boisko_n']
R['linie']=R['linie'].intersection(unary_union([R[k] for k in('sport_zc','sport_nc','sport_pc')]))
print({k:round(g.area) for k,g in R.items()})
S=D['S']; cov=unary_union([v for k,v in C.items() if k not in('znaki','faktura','fakt_azyl')]+[g for k,g in R.items() if k!='linie']).union(BU).union(D['DO']); print('dziury',round(S.difference(cov.buffer(.02)).area,1))
D4=dict(D); D4.update(C=C,R=R); pickle.dump(D4,open('ulice4.pkl','wb')); pickle.dump(dict(O=O,drzewa=nowe,zaj=used),open('rek.pkl','wb')); print('obiekty',len(O),'drzewa',len(nowe))
