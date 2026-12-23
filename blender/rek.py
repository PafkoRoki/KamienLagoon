# Trzy warianty zagospodarowania terenow rekreacyjnych, w skali na terenie koncepcji
from rek_baza import *
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.path import Path; from matplotlib.patches import PathPatch,Circle
from scipy.interpolate import splprep,splev
plt.rcParams['font.family']='Arial'
nl=lambda k:rdz[k].difference(las.buffer(1))
Rk=dict(boiska=nl('sport'),polana=max(f(nl('las').intersection(box(-165,-10,-95,72))),key=lambda q:q.area),dziedziniec=max(f(rdz['dziedz'].intersection(box(-130,-245,0,-160))),key=lambda q:q.area),park=rdz['park'].intersection(box(-130,-350,90,-245)),skwer=nl('skwer'))
Rk={k:unary_union(f(g)) for k,g in Rk.items()}; print({k:round(g.area) for k,g in Rk.items()})
def blob(x,y,a,b,rot=0,seed=1,n=9,zm=.16):
    r=np.random.default_rng(seed); t=np.linspace(0,2*np.pi,n,endpoint=False); m=1+r.uniform(-zm,zm,n); X=np.c_[np.cos(t)*a*m,np.sin(t)*b*m]; X=np.vstack([X,X[:1]]); s=splprep(X.T,s=0,per=True)[0]; g=Polygon(np.array(splev(np.linspace(0,1,90),s)).T); return affinity.translate(affinity.rotate(g,rot,origin=(0,0)),x,y)
def krzywa(P,zamk=False):
    P=np.array(P+[P[0]] if zamk else P,float); s=splprep(P.T,s=0,per=zamk,k=min(3,len(P)-1))[0]; return LineString(np.array(splev(np.linspace(0,1,160),s)).T)
def wpasuj(w,h,reg,p,zaj,katy=range(0,180,4)):
    best=None; x0,y0,x1,y1=reg.bounds; R=box(-w/2,-h/2,w/2,h/2); wolne=reg.difference(unary_union(zaj).buffer(1.5)) if zaj else reg
    if wolne.is_empty: return None
    pw=shapely.prepared.prep(wolne.buffer(.05))
    for x in np.arange(x0,x1,1.5):
        for y in np.arange(y0,y1,1.5):
            d=math.hypot(x-p[0],y-p[1])
            if best and d>=best[0] or not pw.contains(Point(x,y)): continue
            for k in katy:
                g=affinity.translate(affinity.rotate(R,k,origin=(0,0)),x,y)
                if pw.contains(g): best=(d,x,y,k); break
    return best
PL=[]
class Plan:
    def __init__(s,tyt,pod,plik,kol):
        s.fig=plt.figure(figsize=(17,15.2),dpi=100,facecolor='#f3f3f0'); s.ax=s.fig.add_axes([.012,.012,.60,.976]); s.ax.set_xlim(-188,102); s.ax.set_ylim(-352,92); s.ax.set_aspect('equal'); s.ax.axis('off'); s.t=tyt; s.pod=pod; s.plik=plik; s.kol=kol; s.leg=[]; s.zaj=[]; s.n=0; s.stat={}
        s.w(box(-400,-500,400,400),'#e9ece0',0); s.w(D['S'],'#cfdcae',1); s.w(C['trawa_las'].union(C['boisko_cz'].intersection(las)),'#a9c08a',1.1); s.w(Jp,'#8b8f91',2); s.w(C['pierscien'],'#b5745a',2.1); s.w(C['wyspa'],'#d8d4c8',2.1); s.w(C['chodnik'].union(C['azyl']),'#e6dccb',2); s.w(C['opaska'],'#dedbd2',2); s.w(C['rabata'],'#9fb873',2); s.w(BU,'#ffffff',3,'#b9bcb8',1); s.w(D['DO'],'#ffffff',3,'#b9bcb8',1); s.w(C['podworze'],'#e0d3bb',2)
        rng=np.random.default_rng(5); L=C['trawa_las']; s.dw=[]
        for x,y in rng.uniform((-188,-260),(102,92),(900,2)):
            if L.buffer(-3).contains(Point(x,y)) and all(math.hypot(x-a,y-b)>6.5 for a,b in s.dw): s.dw.append((x,y))
        s.sciezki=[]
    def w(s,g,c,z,ec='none',lw=0,**k):
        for q in f(g) if g.geom_type!='LineString' else []:
            v,cd=[],[]
            for r in [q.exterior]+list(q.interiors): c_=np.array(r.coords); v.append(c_); cd+= [Path.MOVETO]+[Path.LINETO]*(len(c_)-2)+[Path.CLOSEPOLY]
            s.ax.add_patch(PathPatch(Path(np.concatenate(v),cd),fc=c,ec=ec,lw=lw,zorder=z,**k))
    def l(s,g,c,lw,z,**k):
        for q in getattr(g,'geoms',[g]): 
            if q.geom_type in('LineString','LinearRing'): a=np.array(q.coords); s.ax.plot(a[:,0],a[:,1],color=c,lw=lw,zorder=z,solid_capstyle='round',**k)
    def nr(s,x,y,opis,wym=''):
        s.n+=1; s.leg.append((s.n,opis,wym)); s.ax.add_patch(Circle((x,y),4.4,fc='#102a32',ec='white',lw=1.6,zorder=30)); s.ax.text(x,y-.15,str(s.n),color='white',ha='center',va='center',fontsize=13,fontweight='bold',zorder=31)
    def sciezka(s,P,b=2.5,z=5,c='#efe4cb',zamk=False,reg=None):
        g=krzywa(P,zamk); q=g.buffer(b/2,cap_style='flat').difference(BU.buffer(.3)).difference(Jp); q=q if reg is None else q.intersection(reg); s.w(q,c,z); s.sciezki.append(q); return g
    def boisko(s,typ,reg,p,opis=None,licz=True,katy=range(0,180,4)):
        W,H,w,h,c1,c2,op={'wielo':(40,22,36,18,'#b3614f','#4d7a56','Boisko wielofunkcyjne: piłka nożna, koszykówka, siatkówka'),'wielo_m':(32,19,28,15,'#5b8f86','#3f7770','Boisko wielofunkcyjne'),'trawa':(40,22,36,18,'#b8d67f','#a9cb6c','Trawiaste boisko do gry'),'padel':(22,12,20,10,'#5e87a8','#3f6d94','Kort do padla'),'plaza':(22,14,16,8,'#ecd9a4','#f3e6c0','Boisko do siatkówki plażowej'),'3x3':(17,13,15,11,'#c98457','#b86f42','Boisko do koszykówki 3x3')}[typ]
        b=wpasuj(W,H,reg,p,s.zaj,katy); 
        if not b: print('  NIE MIESCI SIE',s.t,typ); return False
        _,x,y,k=b; T_=lambda g:affinity.translate(affinity.rotate(g,k,origin=(0,0)),x,y); r=lambda a,b,c,d:box(a,b,c,d); o=T_(box(-W/2,-H/2,W/2,H/2)); s.zaj.append(o); s.w(o,c1,8); s.w(T_(box(-w/2,-h/2,w/2,h/2)),c2,9,'white',1.3)
        if typ!='padel': s.l(T_(LineString([(0,-h/2),(0,h/2)])),'white',1.2 if typ!='plaza' else 2,10)
        else: s.l(T_(LineString([(0,-5),(0,5)])),'white',2,10); s.l(T_(LineString([(-7,-5),(-7,5)])),'white',1,10); s.l(T_(LineString([(7,-5),(7,5)])),'white',1,10); s.l(T_(LineString([(-7,0),(7,0)])),'white',1,10)
        if typ in('wielo','wielo_m','trawa','3x3'):
            s.l(T_(Point(0,0).buffer(h*.13)).exterior if typ!='3x3' else T_(LineString([(-w/2,-2.4),(-w/2+5.8,-2.4),(-w/2+5.8,2.4),(-w/2,2.4)])),'white',1,10)
            if typ!='3x3': [s.l(T_(Point(e*w/2,0).buffer(h*.28)).exterior.intersection(T_(box(-w/2,-h/2,w/2,h/2))),'white',1,10) for e in(-1,1)]
        s.stat['sport']=s.stat.get('sport',0)+o.area
        if licz: s.nr(x,y,opis or op,'%d × %d m'%(w,h))
        return x,y,k
    def pole(s,g,reg,c,opis=None,rodz=None,z=6,ec='none',lw=0,wym=True,pkt=None):
        g=g.intersection(reg); g=g.difference(unary_union(s.zaj).buffer(1.2)) if s.zaj else g; g=max(f(g),key=lambda q:q.area); s.w(g,c,z,ec,lw)
        if rodz=='zabaw': PL.append((s.t[0][-1],opis,g))
        if rodz: s.stat[rodz]=s.stat.get(rodz,0)+g.area; s.zaj.append(g)
        if opis: p=pkt or shapely.maximum_inscribed_circle(g).coords[0]; s.nr(p[0],p[1],opis,'ok. %d m²'%(round(g.area/10)*10) if wym else '')
        return g
    def drzewa(s,P,r=2.8,c='#7f9f56'):
        for x,y in P: s.ax.add_patch(Circle((x+.9,y-.9),r,fc='#5b6b48',alpha=.25,zorder=11,lw=0)); s.ax.add_patch(Circle((x,y),r,fc=c,ec='#6b8a48',lw=.6,zorder=12,alpha=.95))
    def obsadz(s,reg,n,seed,r=2.6,c='#7f9f56'):
        rng=np.random.default_rng(seed); z=unary_union(s.zaj+s.sciezki).buffer(r+.4); x0,y0,x1,y1=reg.bounds; P=[]
        g=reg.buffer(-r).difference(z)
        for _ in range(6000):
            if len(P)>=n: break
            x,y=rng.uniform((x0,y0),(x1,y1))
            if g.contains(Point(x,y)) and all(math.hypot(x-a,y-b)>r*2.3 for a,b in P): P.append((x,y))
        s.drzewa(P,r,c)
    def krop(s,g,n,c,r,seed,z=9):
        rng=np.random.default_rng(seed); x0,y0,x1,y1=g.bounds; i=0; gg=g.buffer(-r)
        for x,y in rng.uniform((x0,y0),(x1,y1),(4000,2)):
            if i>=n: break
            if gg.contains(Point(x,y)): s.ax.add_patch(Circle((x,y),r,fc=c,zorder=z,lw=0)); i+=1
    def zapisz(s,ins,opisy):
        z=unary_union(s.sciezki+s.zaj).buffer(1.5); s.drzewa([p for p in s.dw if not z.contains(Point(p))],3.1,'#86a565')
        T_=s.fig.text; X=.632; T_(X,.968,s.t[0],fontsize=17,color=s.kol,fontweight='bold',va='top'); T_(X,.945,s.t[1],fontsize=33,color='#102a32',fontweight='bold',va='top')
        import textwrap; y=.897
        for ln in textwrap.wrap(s.pod,54): T_(X,y,ln,fontsize=14.5,color='#33505a',va='top'); y-=.0205
        y-=.016
        for n,o,wy in s.leg:
            L=textwrap.wrap(o,41); s.fig.text(X+.011,y-.0085,str(n),fontsize=12.5,color='white',fontweight='bold',ha='center',va='center',bbox=dict(boxstyle='circle,pad=.32',fc='#102a32',ec='none'))
            for i,ln in enumerate(L): T_(X+.032,y-.0195*i,ln,fontsize=14.5,color='#102a32',va='top')
            T_(.985,y,wy,fontsize=13.5,color='#33505a',va='top',ha='right'); y-=.0195*len(L)+.0135
        y-=.008; T_(X,y,'Inspiracja',fontsize=14.5,fontweight='bold',color=s.kol,va='top'); y-=.0225
        for ln in textwrap.wrap(ins,54): T_(X,y,ln,fontsize=13.5,color='#33505a',va='top'); y-=.0195
        print(s.t[1],{k:round(v) for k,v in s.stat.items()},'legenda konczy sie na %.2f'%y)
        a=s.ax; a.plot([-180,-130],[-345,-345],color='#102a32',lw=3,zorder=40); a.text(-155,-342.5,'50 m',ha='center',fontsize=13,color='#102a32',zorder=40); a.annotate('N',(-172,-318),(-172,-334),ha='center',fontsize=15,fontweight='bold',color='#102a32',arrowprops=dict(arrowstyle='-|>',color='#102a32',lw=2),zorder=40)
        for x,y_,t,ro in((-8,47,'las',0),(80,-167,'parking',0)): a.text(x,y_,t,fontsize=13,color='#4c6142',style='italic',ha='center',zorder=25,rotation=ro)
        s.fig.savefig(s.plik,facecolor=s.fig.get_facecolor())
PETLA=[(-98,46),(-60,32),(-22,-2),(12,-38),(42,-68),(62,-78),(50,-48),(18,-14),(-18,22),(-60,58),(-100,84),(-122,78)]
LASg=T['las']
PROM=[(-118,-258),(-117,-276),(-103,-293),(-88,-314),(-60,-336),(-38,-343),(-12,-338),(8,-325),(22,-304),(40,-299),(62,-322),(74,-318)]
E_=max(f(rdz['park'].intersection(box(18,-345,90,-285))),key=lambda q:q.area); ew=shapely.maximum_inscribed_circle(E_); EX,EY=ew.coords[0]; ER=ew.length; G_=max(f(rdz['dziedz'].intersection(box(-75,-245,0,-160))),key=lambda q:q.area); gw=shapely.maximum_inscribed_circle(G_); GX,GY=gw.coords[0]; GR=gw.length; print('wschod',round(EX),round(EY),round(ER,1),'dziedziniec',round(GX),round(GY),round(GR,1),[round(v) for v in G_.bounds])
def wspolne_dojscia(p):
    p.sciezka([(-108,-172),(-92,-184),(-70,-196),(-50,-206)],2.5); 
# ================= A
def A():
    p=Plan(('WARIANT A','Aktywny półwysep'),'Sport dla mieszkańców i gości mariny. Najwięcej boisk i atrakcji, które mogą też zarabiać.','rek-A.png','#c0563c')
    p.boisko('wielo',Rk['boiska'],(-65,-42)); p.boisko('padel',Rk['boiska'],(-22,-75),'Kort do padla'); p.boisko('3x3',Rk['boiska'],(-98,-15)); 
    g=p.pole(blob(-131,42,17,20,20,3),Rk['polana'],'#d8b98d','Pumptrack: tor z muldami dla rowerów i hulajnóg','sport'); c=g.centroid; 
    for r,lw in((.74,9),(.36,7)): p.l(affinity.scale(g.exterior,r,r,origin=c),'#6e7376',lw,9); 
    p.pole(blob(-125,9,14,10,-30,8),Rk['polana'],'#e8a35c','Park wspinaczkowy i drążki do ćwiczeń','zabaw')
    p.boisko('plaza',Rk['dziedziniec'],(-95,-200)); pz=p.pole(blob(GX,GY,GR*1.45,GR*.95,-22,4,9,.07),Rk['dziedziniec'],'#f0c46c','Plac zabaw „Port”: statek, liny, zjeżdżalnie','zabaw'); p.krop(pz,9,'#c0563c',1.1,3)
    p.pole(blob(-85,-291,24,15,-35,5),Rk['park'],'#bfdc8a','Polana do gier i imprez plenerowych','ziel'); m=p.pole(blob(-6,-314,12,9,0,6),Rk['park'],'#f0c46c','Plac zabaw dla młodszych dzieci','zabaw'); p.krop(m,6,'#3f7770',1.,2)
    p.pole(blob(EX,EY,ER*1.1,ER*.98,0,9,9,.05),Rk['park'],'#b9a5cf','Siłownia plenerowa i stoły do tenisa','sport')
    p.sciezka(PROM,3,reg=T['park']); 
    g=p.sciezka(PETLA,2.5,zamk=True,c='#d9a37c',reg=LASg); p.nr(-18,24,'Leśna pętla biegowa, naturalna nawierzchnia','%d m'%(round(g.length/10)*10))
    p.pole(blob(24,-107,12,7,-22,3),T['skwer'].buffer(-3),'#e3d8c0','Skwer z ławkami i stojakami na rowery','odpocz')
    for k,n in(('park',26),('dziedziniec',9),('polana',7),('boiska',5)): p.obsadz(T['park'].intersection(Rk[k].buffer(6)) if k in('park','dziedziniec') else Rk[k].buffer(6).difference(ul.buffer(2)).difference(las),n,3)
    p.zapisz('BaNanna Park w Kopenhadze (NORD Architects): sport, wspinaczka i odpoczynek w jednym, małym parku.',None)
# ================= B
def B():
    p=Plan(('WARIANT B','Las i wydma'),'Naturalne place zabaw z drewna, piasku i wody. Najbliżej charakteru półwyspu, najmniej budowania.','rek-B.png','#5f7f3a')
    g=p.pole(blob(-131,32,19,27,18,12),Rk['polana'],'#eddcab','Leśny plac zabaw: wydmy, kłody, wiklinowe szałasy','zabaw')
    for x,y,a in((-136,46,7),(-126,30,8),(-134,16,6)): p.w(blob(x,y,a,a*.7,30,int(a)).intersection(g),'#e0c885',7); p.w(blob(x,y,a*.55,a*.38,30,int(a)).intersection(g),'#f6ebc8',7.1)
    p.krop(g,12,'#8a6238',.9,4)
    p.boisko('trawa',Rk['boiska'],(-60,-45)); g=p.pole(blob(-24,-76,12,8,-30,2),Rk['boiska'],'#b9cf8a','Pagórki do zabawy i zjeżdżalnia terenowa','zabaw'); p.w(affinity.scale(g,.6,.6),'#cadd9f',7); p.w(affinity.scale(g,.28,.28),'#dbe9b8',7.1)
    p.pole(blob(-36,-66,6,5.5,-30,7,9,.03),Rk['boiska'],'#cdb78f','Krąg ogniskowy z ławami z bali','odpocz')
    g=p.pole(blob(GX,GY,GR*1.7,GR*.98,-22,6,9,.05),Rk['dziedziniec'],'#f1e2b6','Plac wodny: strumyk, piasek, pompy i tamy','zabaw'); s_=krzywa([(GX-16,GY+8),(GX-8,GY+1),(GX,GY+3),(GX+7,GY-5),(GX+16,GY-5)]).buffer(1.5).intersection(g); p.w(s_,'#6fa9bd',8); p.krop(g.difference(s_.buffer(1)),8,'#8f8d86',.9,8)
    a=T['park'].intersection(box(-140,-352,90,-246)); g=p.pole(blob(-83,-292,33,19,-35,21),Rk['park'],'#d6d38c','Łąka kwietna i trawy wydmowe, koszona dwa razy w roku','ziel'); p.krop(g,70,'#e9c5cf',.55,1); p.krop(g,60,'#f5f0c0',.5,2); p.krop(g,45,'#9d8fc0',.5,5)
    p.sciezka(PROM,2.6,7.5,'#b98e5f',reg=a); p.nr(-62,-331,'Drewniana promenada przez park','3 m')
    g=p.pole(blob(-6,-309,13,9,0,4),Rk['park'],'#eddcab','Piaskowy plac zabaw dla najmłodszych','zabaw'); p.krop(g,5,'#8a6238',.9,4)
    p.pole(blob(EX,EY,ER*1.1,ER*.98,0,14,9,.05),Rk['park'],'#cdb78f','Polana piknikowa z hamakami','odpocz')
    g=p.sciezka(PETLA,2.2,zamk=True,c='#b98e5f',reg=LASg); p.nr(-18,24,'Leśna ścieżka z przystankami przyrodniczymi','%d m'%(round(g.length/10)*10))
    for t in(.08,.25,.42,.6,.78): q=g.interpolate(t,normalized=True); p.w(q.buffer(3),'#8a6238',7); p.w(q.buffer(1.8),'#e6d2a5',7.1)
    p.pole(blob(24,-107,12,6,-22,3),T['skwer'].buffer(-3),'#8fb7a6','Ogród deszczowy, zbiera wodę z ulic','ziel')
    for k,n in(('park',44),('dziedziniec',14),('polana',12),('boiska',14)): p.obsadz(T['park'].intersection(Rk[k].buffer(6)) if k in('park','dziedziniec') else Rk[k].buffer(6).difference(ul.buffer(2)).difference(las),n,5,2.4,'#8ba35c')
    p.zapisz('Leśny plac zabaw Zandspoor w wydmach Schoorl w Holandii: drewno, zabawa w wodzie, wolno schodzić ze ścieżek.',None)
# ================= C
def CC():
    p=Plan(('WARIANT C','Ogrody zalewu'),'Elegancki park do spacerów i spotkań dla wszystkich pokoleń. Najspokojniejszy pod oknami apartamentów.','rek-C.png','#4a6f8f')
    a=T['park'].intersection(box(-140,-352,90,-246))
    g=p.pole(blob(-85,-291,23,15,-35,1,9,.02),Rk['park'],'#c4e08f','Wielki trawnik na koncerty i pikniki','ziel'); r_=g.buffer(3.2).difference(g).intersection(a); p.w(r_,'#efe4cb',7); p.sciezki.append(r_)
    p.sciezka(PROM[2:],3.2,reg=a)
    g=p.pole(blob(-6,-311,11,10,0,2,9,.02),Rk['park'],'#dfd8c8','Plac z fontanną posadzkową','odpocz'); c=g.centroid; [p.w(c.buffer(r),k,8+i) for i,(r,k) in enumerate(((6.2,'#9cc3d1'),(4.4,'#c4dde5'),(1.4,'#6fa9bd')))]
    g=p.pole(blob(EX,EY,ER*1.1,ER*.98,0,2,9,.05),Rk['park'],'#b7a6c9','Ogród zapachów: lawenda, zioła, trawy','ziel'); p.krop(g,60,'#7e6aa3',.8,2)
    g=p.pole(blob(GX,GY,GR*1.45,GR*.95,-22,2,9,.05),Rk['dziedziniec'],'#f0d28e','Integracyjny plac zabaw, także dla dzieci na wózkach','zabaw'); p.krop(g,9,'#4a6f8f',1.1,3)
    g=p.pole(blob(-96,-200,10,8,-22,3,9,.03),Rk['dziedziniec'],'#ddd2bb','Bule, szachy i pergola dla seniorów','odpocz'); p.w(affinity.rotate(box(-3.5,-7,-.5,5),0).buffer(0) if False else affinity.translate(affinity.rotate(box(-6.5,-1.7,6.5,1.7),-22,origin=(0,0)),g.centroid.x,g.centroid.y+3),'#efe6d3',8,'#b7a888',1)
    p.boisko('wielo_m',Rk['boiska'],(-60,-45)); g=p.pole(blob(-94,-18,13,8,-35,5),Rk['boiska'],'#f0c46c','Plac zabaw dla starszych dzieci','zabaw'); p.krop(g,6,'#c0563c',1.1,3); p.pole(blob(-25,-76,12,8,-30,5),Rk['boiska'],'#cdb78f','Altany piknikowe z grillem','odpocz')
    reg=Rk['polana']; u=reg.minimum_rotated_rectangle; n=0; g0=p.pole(blob(-131,43,17,20,20,7),reg,'#dccfae','Ogródki sąsiedzkie w podniesionych skrzyniach','ziel')
    for i in range(-5,6):
        for j in range(-6,7):
            q=affinity.translate(affinity.rotate(box(-2,-.8,2,.8),58,origin=(0,0)),*(np.array([-131,43])+np.array([math.cos(math.radians(58)),math.sin(math.radians(58))])*i*5.4+np.array([-math.sin(math.radians(58)),math.cos(math.radians(58))])*j*3.2))
            if g0.buffer(-.8).contains(q): p.w(q,('#8fae5a','#b5c46a','#7d9c4c')[(i+j)%3],8,'#8a6238',1)
    p.pole(blob(-124,8,15,11,-30,11),reg,'#c9d6a2','Wybieg dla psów','odpocz')
    g=p.sciezka(PETLA,2.5,zamk=True,reg=LASg); p.nr(-18,24,'Leśna aleja spacerowa z ławkami','%d m'%(round(g.length/10)*10))
    p.pole(blob(24,-107,12,7,-22,3),T['skwer'].buffer(-3),'#e3d8c0','Skwer kawiarniany pod drzewami','odpocz')
    for k,n in(('park',40),('dziedziniec',12),('polana',7),('boiska',9)): p.obsadz(T['park'].intersection(Rk[k].buffer(6)) if k in('park','dziedziniec') else Rk[k].buffer(6).difference(ul.buffer(2)).difference(las),n,8)
    p.zapisz('Parki nabrzeżne z ogrodami i trawnikiem na wydarzenia, np. Hunter’s Point South w Nowym Jorku.',None)
if __name__=='__main__': 
    A(); B(); CC()
    sc=json.load(open('scena2.json')); bry=[(unary_union([Polygon(q) for q in x['floors'][0]['slab']]).buffer(0),x['floors'][-1]['z1']-2.5) for x in sc['buildings']]
    # rownonoc, szer. 53,97: zacienienie miedzy 10 a 16 (czas sloneczny)
    fi=math.radians(53.97)
    for w_,o,g in PL:
        x0,y0,x1,y1=g.bounds; P_=[Point(x,y) for x in np.arange(x0,x1,2.5) for y in np.arange(y0,y1,2.5) if g.contains(Point(x,y))]; h=np.zeros(len(P_))
        for t in np.arange(10.125,16,.25):
            H=math.radians(15*(t-12)); al=math.asin(math.cos(fi)*math.cos(H)); d=np.array([-math.sin(H),-math.sin(fi)*math.cos(H)]); d/=np.linalg.norm(d)
            for i,p in enumerate(P_):
                l=LineString([p,(p.x+d[0]*160,p.y+d[1]*160)]); c=any(l.intersects(b) and (hh-0)>l.intersection(b).distance(p)*math.tan(al) for b,hh in bry); h[i]+=0 if c else .25
        print(w_,o[:38],'| min. 2 h slonca na %d%% (wymog 50%%)'%(100*(h>=2).mean()),'| do ulicy %.1f do budynku %.1f'%(g.distance(ul),g.distance(BU)),'| m2',round(g.area))
