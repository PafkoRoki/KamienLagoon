import pickle,json,math,numpy as np,shapely
from shapely.geometry import *; from shapely.ops import unary_union
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt; from matplotlib.collections import LineCollection; from matplotlib.patches import Patch,PathPatch; from matplotlib.path import Path; from scipy import ndimage as ndi
plt.rcParams.update({'font.family':'Segoe UI','font.size':12,'text.color':'#102a32','axes.labelcolor':'#102a32','xtick.color':'#34525b','ytick.color':'#34525b'}); NV='#102a32'
G=pickle.load(open('fal/geo.pkl','rb')); K=np.load('klimat.npz'); LI=json.load(open('fal/liczby.json')); B=json.load(open('scena2.json'))['buildings']; D=pickle.load(open('ulice5.pkl','rb')); q,az,s=G['os'],G['az'],G['s']
def pg(ax,g,**k):
    for p in getattr(g,'geoms',[g]):
        if p.geom_type=='Polygon':
            v=[];c=[]
            for h in [p.exterior,*p.interiors]: w=list(h.coords); v+=w; c+=[1]+[2]*(len(w)-2)+[79]
            ax.add_patch(PathPatch(Path(v,c),**k))
# slonce na dziedzincu 21 marca, zacienia tylko falowiec
dz=Polygon([*(q[::15]-0),q[0]]).buffer(-9); inne=unary_union([Polygon(p).buffer(0) for i,b in enumerate(B) if i!=75 for p in b['floors'][0]['slab']]); X,Y=np.meshgrid(np.arange(-150,40,5.),np.arange(-365,-150,5.)); pt=shapely.points(X.ravel(),Y.ravel()); ok=shapely.contains(dz.difference(inne).difference(G['stary']).difference(unary_union(G['cok'])),pt); P=np.c_[X.ravel(),Y.ravel()][ok]
old=[(G['st_p'],17.6+.7-1.5)]; new=[(g,z-1.5) for g,z in zip(G['pietra'],G['Z'][2:])]
def godz(br,de):
    h=np.zeros(len(P)); fi=math.radians(53.97)
    for t in np.arange(6.25,18,.25):
        H=math.radians(15*(t-12)); al=math.asin(math.sin(fi)*math.sin(de)+math.cos(fi)*math.cos(de)*math.cos(H))
        if al<math.radians(4): continue
        a=math.atan2(math.sin(H),math.cos(H)*math.sin(fi)-math.tan(de)*math.cos(fi))+math.pi; c=np.zeros(len(P),bool)
        for g,hh in br: d=hh/math.tan(al); c|=shapely.intersects(shapely.linestrings(np.stack([P,P+d*np.array([math.sin(a),math.cos(a)])],1)),g)
        h+=.25*~c
    return h
sl={n:[godz(old,d).mean(),godz(new,d).mean()] for n,d in(('21 marca',0.),('21 grudnia',math.radians(-23.44)))}; print('godziny slonca dziedziniec (bylo, jest)',{k:[round(x,2) for x in v] for k,v in sl.items()}); json.dump(sl,open('fal/slonce.json','w'))
# ---- plansza 1
fig=plt.figure(figsize=(20,13.5),facecolor='#f3f3f1'); fig.text(.035,.95,'Skąd się bierze kształt',fontsize=32,weight='bold'); fig.text(.035,.922,'Dane pogodowe z 10 lat (2015–2024) dla Żółcina oraz ukształtowanie terenu nad Zalewem Kamieńskim',fontsize=15,color='#34525b')
th=np.radians(np.arange(16)*22.5)
def pol(r,t,op):
    ax=fig.add_axes(r,projection='polar',facecolor='#f3f3f1'); ax.set_theta_zero_location('N'); ax.set_theta_direction(-1); ax.set_xticks(np.radians(np.arange(0,360,45)),['N','NE','E','SE','S','SW','W','NW']); ax.set_yticklabels([]); ax.grid(color='#c9cfcf',lw=.7); ax.spines['polar'].set_visible(False); fig.text(r[0]-.005,r[1]+r[3]+.052,t,fontsize=16,weight='bold'); fig.text(r[0]-.005,r[1]+r[3]+.031,op,fontsize=11.5,color='#34525b'); return ax
a=pol([.05,.55,.17,.25],'1. Wiatr','Silny (od 8 m/s) wieje głównie z zachodu'); a.bar(th,K['rok'],width=.33,color='#a9c0c6',label='wszystkie wiatry'); a.bar(th,K['silny']*8,width=.2,color=NV,label='silne (skala ×8)'); a.legend(loc='lower center',bbox_to_anchor=(.5,-.27),frameon=False,ncol=2,fontsize=11)
a=pol([.05,.13,.17,.25],'2. Słońce na pionowej ścianie','Latem wschód i zachód grzeją prawie jak południe'); A=np.radians(np.r_[K['A'],360]); T=K['T']; f=lambda c:np.r_[T[:,c],T[0,c]]; a.plot(A,f(2),color='#d9822b',lw=3,label='V–IX'); a.fill(A,f(2),color='#d9822b',alpha=.15); a.plot(A,f(3),color='#3f7f95',lw=3,label='X–IV'); a.legend(loc='lower center',bbox_to_anchor=(.5,-.27),frameon=False,ncol=2,fontsize=11,title='kWh/m² w okresie')
ax=fig.add_axes([.26,.06,.40,.79],facecolor='#e9ecea'); Tn=ndi.gaussian_filter(np.load('teren.npy'),3); ax.contourf(np.arange(-700,700)+.5,674.5-np.arange(1350),Tn,levels=[-9,.3],colors=['#c3d8de']); ax.contour(np.arange(-700,700)+.5,674.5-np.arange(1350),Tn,levels=[.8],colors='#5f93a3',linewidths=2.2)
pg(ax,G['Z4'],fc='#f6f7f4',ec='#9aa7a6',lw=1); pg(ax,inne,fc='#d5d9d7',ec='none'); pg(ax,D['C']['jezdnia'],fc='#c2c6c5',ec='none'); pg(ax,unary_union(G['cok']),fc='#dfe8cf',ec='#9fb27c')
for g,c in zip(G['pietra'],('#c9d3d3','#a9babd','#82999f','#527079','#1f3f49')): pg(ax,g,fc=c,ec='white',lw=1)
g=G['st_p']; ax.plot(*g.exterior.xy,color='#c0563c',lw=1.8,ls='--'); ax.set_xlim(-225,75); ax.set_ylim(-430,-125); ax.set_anchor('N'); ax.set_aspect('equal'); ax.set_xticks([]); ax.set_yticks([]); [v.set_visible(False) for v in ax.spines.values()]
for y in(-215,-262,-309): ax.annotate('',xy=(-164,y-3),xytext=(-200,y),arrowprops=dict(arrowstyle='-|>',color=NV,lw=2.5,mutation_scale=20))
ax.text(-203,-203,'silny\nwiatr',fontsize=12.5,weight='bold')
for x in(-60,-25,10): ax.annotate('',xy=(x+4,-318),xytext=(x-4,-398),arrowprops=dict(arrowstyle='-|>',color='#d9822b',lw=2.2,mutation_scale=18,alpha=.9))
ax.text(20,-400,'niskie słońce\nzimowe',fontsize=12.5,weight='bold',color='#b5651d'); ax.text(-128,-258,'6 kond.',color='#102a32',fontsize=12,weight='bold'); ax.text(-75,-330,'4 kond.',fontsize=12,weight='bold'); fig.text(.26,.868,'3. Plan nowego falowca',fontsize=16,weight='bold')
ax.legend(handles=[Patch(fc='none',ec='#c0563c',ls='--',lw=1.8,label='obecny obrys'),Patch(fc='#dfe8cf',ec='#9fb27c',label='cokół z zielonym dachem'),Patch(fc='#1f3f49',label='najwyższa część'),Patch(fc='#5f93a3',label='krawędź suchego lądu')],loc='upper right',frameon=True,facecolor='white',edgecolor='none',fontsize=11)
# zasady
T_=[('Krawędź lądu → oś budynku','Osiem prostych odcinków zastępuje jeden łuk, który\nidzie za krawędzią suchego lądu. Najmniejszy promień osi\nto 58 m, więc długie ściany można złożyć z płaskich szyb.'),('Wiatr → wyżej od zachodu','Od strony silnych wiatrów budynek ma 6 kondygnacji\ni osłania dziedziniec. Zaokrąglone, schodzące tarasami\nkońce łagodzą opływ w porównaniu z ostrymi narożnikami.'),('Słońce → niżej od południa','Od południa schodzi do 4 kondygnacji. Dziedziniec ma\n21 marca średnio %s h słońca zamiast %s h,\na 21 grudnia %s h zamiast %s h.'%tuple(('%.1f'%v).replace('.',',') for v in(sl['21 marca'][1],sl['21 marca'][0],sl['21 grudnia'][1],sl['21 grudnia'][0]))),('Teren → miękki cokół','Usługi w parterze rozlewają się w stronę wody jak wydma.\nIch dach jest zielonym tarasem, a przejście do kładki zostaje.')]
for i,(t,o) in enumerate(T_): y=.835-i*.158; fig.text(.69,y,t,fontsize=17,weight='bold'); fig.text(.69,y-.018,o,fontsize=12.8,va='top',color='#34525b',linespacing=1.5)
pn=sum(g.area for g in G['pietra']); fig.text(.69,.185,'Powierzchnia kondygnacji',fontsize=17,weight='bold'); fig.text(.69,.167,'Piętra: ok. %s m² (obecnie %s m²)\nParter usługowy: ok. %s m² (obecnie %s m²)\nWysokość z attyką: ok. 20 m, limit planu 24 m'%tuple(f'{round(v,-2):,.0f}'.replace(',',' ') for v in(pn,G['st_p'].area*4,sum(g.area for g in G['cok']),9812)),fontsize=12.8,va='top',color='#34525b',linespacing=1.5)
fig.savefig('fal/1-skad-ksztalt.png',dpi=100); plt.close()
# ---- plansza 2: zasada dla wszystkich budynkow
fig=plt.figure(figsize=(18,13),facecolor='#f3f3f1'); fig.text(.035,.95,'Ta sama zasada dla wszystkich budynków',fontsize=30,weight='bold'); fig.text(.035,.922,'Każdy odcinek ściany dostaje osłonę zależnie od swojej orientacji, a osłonę od wiatru tam, gdzie od zachodu jest odsłonięty',fontsize=14.5,color='#34525b'); ax=fig.add_axes([.02,.02,.70,.88]); pg(ax,D['S'],fc='#e8ede2',ec='#b9c2b5'); pg(ax,D['C']['jezdnia'],fc='#d0d3d2',ec='none')
KO=dict(S='#d9822b',WE='#8a4f25',N='#6fa3b5'); poz=[(unary_union([Polygon(p).buffer(0) for p in b['floors'][-1]['slab']]),b) for i,b in enumerate(B) if i!=75 and b['name'] not in('garaz','podium','parking')]+[(G['pietra'][0],None)]; wsz=unary_union([p[0] for p in poz]); tr=shapely.STRtree([p[0] for p in poz]); dl=dict(S=0,WE=0,N=0,wiatr=0); seg={k:[] for k in KO}; wi=[]
for ig,(g,b) in enumerate(poz):
    pg(ax,g,fc='white',ec='none')
    for h in getattr(g,'geoms',[g]):
        r=shapely.segmentize(shapely.geometry.polygon.orient(h.simplify(.05)).exterior,4.); c=np.array(r.coords)
        for a_,b_ in zip(c,c[1:]):
            u=b_-a_; l=np.linalg.norm(u)
            if l<.05: continue
            n=np.array([u[1],-u[0]])/l; z=math.degrees(math.atan2(n[0],n[1]))%360; k='S' if 135<=z<=225 else 'N' if z<50 or z>310 else 'WE'; seg[k].append((a_,b_)); dl[k]+=l; m=(a_+b_)/2+n*.3
            if 215<z<325:
                o=[math.radians(w) for w in(247.5,270,292.5)]; wol=sum(not shapely.intersects(wsz,LineString([m,m+70*np.array([math.sin(w),math.cos(w)])])) for w in o)
                if wol>=2: wi.append((a_+n*3.2,b_+n*3.2)); dl['wiatr']+=l
for k,v in seg.items(): ax.add_collection(LineCollection(v,colors=KO[k],linewidths=3.4,capstyle='round'))
ax.add_collection(LineCollection(wi,colors=NV,linewidths=2.4)); ax.set_aspect('equal'); ax.axis('off'); x0,y0,x1,y1=D['S'].bounds; ax.set_xlim(x0-10,x1+10); ax.set_ylim(y0-10,y1+10); suma=sum(dl[k] for k in KO); print({k:round(100*v/suma) for k,v in dl.items()})
for i,(c,t,o) in enumerate([(KO['S'],'Południe: poziome płyty','Balkony i okapy 1,2–2,0 m. Latem słońce jest wysoko,\nwięc płyta zacienia szybę. Zimą, gdy świeci nisko,\nświatło wchodzi pod nią do mieszkania.'),(KO['WE'],'Wschód i zachód: pionowe lamele','Słońce jest nisko i okap nie wystarcza. Zatrzymują je\nlamele obrócone o kąt zależny od orientacji ściany,\nz widokiem na wodę między nimi.'),(KO['N'],'Północ: duże okna, płaska ściana','Bez osłon, bo słońca prawie tu nie ma. Liczy się\nświatło dzienne i dobra izolacja.'),(NV,'Odsłonięte od zachodu: loggie','Balkony cofnięte lub z przesuwnymi szybami, żeby\ndało się z nich korzystać przy silnym wietrze.')]):
    y=.80-i*.165; fig.patches.append(plt.Rectangle((.725,y-.115),.006,.135,transform=fig.transFigure,fc=c)); fig.text(.742,y,t,fontsize=16.5,weight='bold'); fig.text(.742,y-.016,o,fontsize=12.5,va='top',color='#34525b',linespacing=1.5)
fig.savefig('fal/3-wszystkie-budynki.png',dpi=100); plt.close()
# ---- plansza warianty
from PIL import Image
fig=plt.figure(figsize=(22,18.6),facecolor='#f3f3f1'); fig.text(.03,.968,'Cztery sposoby na elewację falowca',fontsize=34,weight='bold'); fig.text(.03,.949,'Bryła jest ta sama. Zmienia się reguła, według której elewacja reaguje na słońce i wiatr.',fontsize=17,color='#34525b')
O=dict(A=('A. Fala','Im więcej letniego słońca, tym głębszy balkon (0,4–3,2 m). Fala przesuwa się\nco piętro, więc elewacja płynie. Najwięcej widoku i zimowego słońca.'),B=('B. Trzcina','Pionowe lamele gęstnieją i obracają się tam, gdzie słońce świeci nisko.\nNawiązują do trzcin nad zalewem. Spokojny, lekki rytm.'),C=('C. Wydma','Głębokie ramy: im więcej słońca i wiatru, tym mniejszy i głębiej cofnięty otwór.\nNajlepsza osłona, ale najmniej światła i widoku.'),D=('D. Fala z trzciną (polecany)','Fala na całym budynku, lamele tylko od wschodu i zachodu. Południe zostaje\notwarte. Każda strona dostaje osłonę, której naprawdę potrzebuje.'))
for i,k in enumerate('ABCD'):
    x,y=.03+(i%2)*.485,.515-(i//2)*.468; ax=fig.add_axes([x,y+.074,.455,.342]); im=np.vstack([np.asarray(Image.open('fal/r_%s_woda.png'%k).convert('RGB'))[60:640],]); im2=np.asarray(Image.open('fal/r_%s_blisko.png'%k).convert('RGB').resize((1500,1062)))[215:785]; ax.imshow(np.vstack([im,np.full((14,1500,3),243,'uint8'),im2])); ax.axis('off'); ax.set_aspect('auto')
    fig.text(x,y+.056,O[k][0],fontsize=22,weight='bold'); fig.text(x,y+.047,O[k][1],fontsize=14,va='top',color='#34525b',linespacing=1.45); fig.text(x+.455,y+.056,'zatrzymuje słońca:  latem %d%%  ·  zimą %d%%'%tuple(LI[k]),fontsize=14,ha='right',weight='bold',color='#b5651d')
fig.text(.03,.012,'Procent bezpośredniego słońca zatrzymanego przed szybą: lato V–IX, zima X–III. Obecna elewacja: ok. %d%% i %d%%. Obliczenie uproszczone, bez cienia sąsiednich budynków.'%tuple(LI['dzis']),fontsize=13,color='#34525b'); fig.savefig('fal/2-warianty.png',dpi=90)
