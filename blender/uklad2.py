# Koncepcja z modelu SketchUp "ZOLCINO NEW" -> scena dla Blendera i strony
from konc import *
from zones import Z,site as _s
from shapely.prepared import prep
from shapely.geometry import Point
from scipy import ndimage as ndi
from PIL import Image,ImageDraw,ImageFilter
rng=np.random.default_rng(4)
E1,E2,N1,N2=222250,223650,687250,688600; E0,N0=222950,687925
nmt=np.array(Image.open('teren/nmt.tif')).astype(float)
def h_at(x,y): return nmt[np.clip((N2-np.asarray(y)).astype(int),0,1349),np.clip((np.asarray(x)-E1).astype(int),0,1399)]
tx,ty=json.load(open('fit.json')); T6=Transformer.from_crs(2176,2180,always_xy=True)
from shapely.ops import transform
import warnings; warnings.filterwarnings('ignore')
w=lambda g: transform(lambda x,y,z=None:T6.transform(np.asarray(x)+tx,np.asarray(y)+ty),g)
G0=10.68
def horiz(ids): return [(max(p[2] for p in f[4]),pol(f),f) for s in ids for f in by[s] if abs(f[3])>.95 and len(f[4])>2]
def level(H,top,lo=.4,hi=.2,mn=40):
    u=unary_union([p for z,p,_ in H if top-lo<=z<=top+hi and p.area>1]).buffer(.15,join_style=2).buffer(-.15,join_style=2).buffer(-.8,join_style=2).buffer(.8,join_style=2)
    return [Polygon(q.exterior).simplify(.12) for q in (u.geoms if hasattr(u,'geoms') else [u]) if q.geom_type=='Polygon' and q.area>mn]
U=[]   # budynki: strefa, kondygnacje [(z0,z1,[polygony])]
def unit(name,floors,use='mw',group=None,green0=False): U.append(dict(name=name,floors=floors,use=use,group=group or name+str(len(U)),green0=green0))
def floors(H,z0,tops,**k):
    out=[]; L=[level(H,t,**k) for t in tops]
    for j in range(len(L)-2,-1,-1):
        if not L[j]: L[j]=L[j+1]   # jednolita bryła bez stropów: piętra jak na górze
    for t,P in zip(tops,L):
        if P: out.append((z0,t,P))
        z0=t
    return out
top=ch[69]; houses=[]
for t in top:
    n=t['defn']; i=t['id']
    if n in('Group#83','Group#90','Group#108','Group#109'):
        bl=[c for c in ch[i] if c['defn'].startswith('Blok 2')]
        ids=list(sub(i))
        for q in level(horiz(ids),13.8,lo=.45,hi=.3,mn=400): unit('garaz',[(G0,13.8,[q])],'ks',group=n+str(round(q.centroid.x)),green0=True)
        for c in bl: unit('blok',floors(horiz(sub(c['id'])),13.8,[16.9,20.0,23.1,26.2,29.3]),group='B'+n)
    elif n=='Bloki L': unit('L',floors(horiz(sub(i)),G0,[13.9,17.0,20.1,23.2,26.3,29.4]))
    elif n=='Component#4': b=t['bb'][2]; unit('wieza',floors(horiz(sub(i)),b,[b+3*k for k in range(1,16)]),'mw')
    elif n=='Group#122':
        H=horiz([s for c in ch[i] if c['defn']=='Group#26' for s in sub(c['id'])])
        for q in level(H,15.0,mn=300): unit('podium',[(G0,15.0,[q])],'u',green0=True)
        up=floors(H,15.0,[18.0,21.1,24.2,27.3,30.3]); 
        for q in up[0][2]: unit('rzad',[(a,b,[p for p in P if p.intersects(q)]) for a,b,P in up])
    elif n=='Group#250':
        for c in ch[i]:
            if c['bb'][5]-c['bb'][2]<10: continue
            o=.1 if c['defn'] in('Group#252','Group#29') else .4; o=0 if c['defn'] in('Group#252','Group#29') else .4
            unit('tarasy',floors(horiz(sub(c['id'])),G0,[13.7+o+3*k for k in range(6)]),'u' if c['defn']=='Group#29' else 'mw')
    elif n=='Group#130': P130=level(horiz(sub(i)),14.8)
    elif n=='Group#283':
        fl=floors([h for c in ch[i] if c['defn']=='Parking' for h in horiz(sub(c['id']))],G0,[13.7,16.5,19.4],hi=.3,mn=200)
        for q in fl[0][2]: unit('parking',[(a,b,[p for p in P if p.intersection(q).area>100]) for a,b,P in fl],'ks')
    elif n in('Bliźniak','Bliźniak mały','Gospodarczy'): houses.append(t)
c7=sorted([t for t in top if t['defn']=='Component#7'],key=lambda t:t['bb'][2]); fl=[(G0,14.8,P130)]
for c in c7: z=c['bb'][2]; fl.append((z,z+3,level(horiz(sub(c['id'])),z+3)))
unit('luk',[f for f in fl if f[2]],'u')
# --- strefa, posadowienie
def zone_of(p): return max(Z,key=lambda k:Z[k].intersection(p).area if not k.endswith('ZL') else 0)
base={}
for u in U:
    u['wp']=[(a,b,[w(q) for q in P]) for a,b,P in u['floors']]; u['fp']=unary_union([q for _,_,P in u['wp'] for q in P]); u['zone']=zone_of(u['fp'])
pod=[u for u in U if u['floors'][0][0]<=G0+.01]
def ground(p):
    x0,y0,x1,y1=p.bounds; xs,ys=np.meshgrid(np.arange(x0,x1,3),np.arange(y0,y1,3)); q=prep(p); v=[float(h_at([a],[b])[0]) for a,b in zip(xs.ravel(),ys.ravel()) if q.contains(Point(a,b))]
    return (np.percentile(v,70),min(v)) if v else (1.5,0)
for u in pod: hi,lo=ground(u['fp']); u['base']=max(1.5,hi); u['lo']=lo-.6
for u in U:
    if 'base' in u: continue
    c=max(pod,key=lambda p:p['fp'].intersection(u['fp']).area)
    if c['fp'].intersection(u['fp']).area>10: u['base']=c['base']; u['lo']=None
    else: hi,lo=ground(u['fp']); u['base']=max(1.5,hi); u['lo']=lo-.6
ex=lambda p:[(round(a-E0,2),round(b-N0,2)) for a,b in p.exterior.coords[:-1]]
def ins(p,d):
    q=p.buffer(-d,join_style=2); q=q.geoms if hasattr(q,'geoms') else [q]; return [ex(a) for a in q if a.area>8]
B=[]
for u in U:
    fl=[dict(z0=round(a-G0+u['base'],2),z1=round(b-G0+u['base'],2),slab=[ex(q) for q in P],glass=[g for q in P for g in ins(q,1.1 if u['use']!='ks' else .7)],roof=[g for q in P for g in ins(q,2.4)]) for a,b,P in u['wp']]
    B.append(dict(zone=u['zone'],use=u['use'],name=u['name'],green0=u['green0'],lo=u['lo'] if u['lo'] is None else round(u['lo'],2),floors=fl))
# --- domy: prawdziwa geometria z SketchUp (bez detali < 1.2 m2)
HM=[]; hfp=[]
def a3(P):
    n=np.zeros(3)
    for a,b in zip(P,P[1:]+P[:1]): n+=np.cross(a,b)
    return np.linalg.norm(n)/2
for t in houses:
    fs=[f for s in sub(t['id']) for f in by[s] if len(f[4])>2 and a3(f[4])>1.2 and max(p[2] for p in f[4])>11.3]
    fp=w(unary_union([pol(f) for f in fs if abs(f[3])>.3 and max(p[2] for p in f[4])>13]).buffer(.05)); fp=max(fp.geoms,key=lambda q:q.area) if hasattr(fp,'geoms') else fp
    hi,lo=ground(fp); b=max(1.5,hi); z=zone_of(fp); hfp.append((z,t['defn'],fp,max(p[2] for f in fs for p in f[4])-G0)); out=[]
    for f in fs:
        x,y=T6.transform([p[0]+tx for p in f[4]],[p[1]+ty for p in f[4]])
        out.append([1 if .15<abs(f[3])<.95 or (abs(f[3])>=.95 and min(p[2] for p in f[4])>14) else 0,[(round(a-E0,2),round(c-N0,2),round(max(p[2]-G0+b,lo-.4) if p[2]>11.2 else lo-.4,2)) for a,c,p in zip(x,y,f[4])]])
    HM.append(dict(zone=z,faces=out))
# --- zgodnosc z planem
lim={'1MW':(45,20,5),'2MW':(45,20,5),'3MW':(45,40,10),'4UMW':(45,24,6),'5MN':(20,12,3),'6MR':(20,12,3),'7KS':(70,10,3)}
rep={}
for z,(c,hm,nm) in lim.items():
    us=[u for u in U if u['zone']==z]; fp=unary_union([u['fp'] for u in U]+[q[2] for q in hfp]).intersection(Z[z]).area
    ng=lambda u:len(u['floors'])+(1 if u['name'] in('blok','rzad') else 0)+(1 if u['name']=='wieza' and u['lo'] is None else 0)
    H=[(round(u['floors'][-1][1]-G0,1),ng(u),u['name']) for u in us]+[(round(q[3],1),2,q[1]) for q in hfp if q[0]==z]
    rep[z]=dict(cov=round(100*fp/Z[z].area,1),fp=round(fp),h=max([h[0] for h in H],default=0),n=max([h[1] for h in H],default=0)); print(z,rep[z],'limit',(c,hm,nm),collections.Counter(H).most_common(6))
    if z in('3MW','4UMW'):
        for lo_,hi_ in((1,2),(3,5),(6,99)): print('    ',lo_,'-',hi_,'kond.',round(sum(u['fp'].area for u in us if lo_<=ng(u)<=hi_)))
print('PUM/PC brutto wg kondygnacji',round(sum(q.area for u in U for _,_,P in u['wp'] for q in P if u['use']!='ks')))
for u in U:
    bad=[k for k in Z if k.endswith('ZL') and u['fp'].intersection(Z[k]).area>20]
    out=u['fp'].difference(site).area
    if bad or out>5: print('uwaga',u['name'],u['zone'],'w lesie' if bad else '','poza terenem %.0f'%out)
# --- tekstura
S=2; W,H_=1400*S,1350*S
P=Image.open('tex_obecny.png').convert('RGB'); 
def fill(gs,c):
    m=Image.new('L',(W,H_),0); q=ImageDraw.Draw(m)
    for a in gs:
        for g in (a.geoms if hasattr(a,'geoms') else [a]):
            if g.geom_type=='Polygon' and not g.is_empty:
                q.polygon([((x-E1)*S,(N2-y)*S) for x,y in g.exterior.coords],fill=255)
                for i in g.interiors: q.polygon([((x-E1)*S,(N2-y)*S) for x,y in i.coords],fill=0)
    P.paste(c,(0,0),m)
AS=(142,144,143);PV=(218,212,200);GR=(152,172,112);GD=(112,138,82)
pal={'1.00 Asfalt':AS,'2_Asphalt':AS,'1.00 Asfalt white':(238,238,234),'1.00 Bruk':PV,'1.00 Sand':(224,210,170),'1.00 Sand 2':(224,210,170),'1.4 Boarding':(178,140,98),'2.0 Grass 7.0':(136,160,96),'2.00 Leavs':GD,'2.00 Grass 5.0':GR,'2.00 Grass 4.0':(160,178,120),'2.00 Grass 1.0':(168,182,124),'2.00 Grass 2.0':(140,162,102),'2.00 Grass 3.0':(150,160,108),'21.0 0017_IndianRed':(184,108,92),'21.0 WarmGray5':(176,172,164),'1.00 Mirror':(110,160,190),'5.0 Grass pas 1':GR}
strefa=site; dev=unary_union([Z[z] for z in lim]).intersection(site)
fill([dev],GR); L=[]; hard=[]; soft=[]; molo=[]
for t in (11427,136,8303,11602,10840)+tuple(t['id'] for t in top if t['defn'] in('Bliźniak','Bliźniak mały','Component#1','Component#2','Component#3','Group#250')):
    nm=I[t]['defn']; tree={'Component#13','Component#17','Component#9','Component#18'}
    for s in sub(t,tree):
        for f in by[s]:
            z=max(p[2] for p in f[4])
            if abs(f[3])<.8 or z>12.2 or len(f[4])<3: continue
            c=pal.get(f[2])
            if f[2] is None: c={'Group#17':AS,'Group#18':(170,184,128),'Group#122':(206,202,190),'Group#254':(196,190,178)}.get(nm)
            if nm=='Group#283' or c is None: continue
            p=pol(f)
            if p.area<.4: continue
            if f[2] is None and nm=='Group#17' and p.area<420 and 4*math.pi*p.area/p.length**2>.9: c=GR
            L.append((z,p,c,nm,f[2]))
for z,p,c,nm,m in sorted(L,key=lambda t:t[0]):
    q=w(p); 
    if nm in('Group#17','Group#250') and m in(None,'1.00 Bruk','1.4 Boarding'):
        o=q.difference(site.buffer(.3)); o=[a for a in (o.geoms if hasattr(o,'geoms') else [o]) if a.geom_type=='Polygon' and a.area>6]; molo+=o
    q=q.intersection(site.buffer(12) if nm=='Group#17' else site); fill([q],c)
    if c in(AS,PV,(184,108,92),(176,172,164),(110,160,190),(196,190,178)): hard.append(q)
    if m=='2.00 Leavs' and nm=='Group#17': soft.append(q)
wood=unary_union([Z['9ZL'],Z['10ZL'],load('ZL8')[0][1]]); fill([wood.intersection(site).difference(unary_union(hard).buffer(.5))],(98,122,78))
for z in('5MN','6MR'):
    d=ImageDraw.Draw(P)
    for p_,g in load({'5MN':'MN5','6MR':'MR6'}[z]):
        if not p_['status'].startswith('Drog'): d.line([((x-E1)*S,(N2-y)*S) for x,y in g.exterior.coords],fill=(226,228,208),width=2)
for u in pod: fill([u['fp'].buffer(1.5)],PV)
nz=ndi.gaussian_filter(rng.normal(0,5,(H_,W,1)),(1,1,0))*3; P=Image.fromarray(np.clip(np.asarray(P).astype(float)+nz,0,255).astype('uint8')); P.save('tex_projekt.png')
molo=unary_union(molo).buffer(.2).buffer(-.2); molo=[ex(g.simplify(.1)) for g in (molo.geoms if hasattr(molo,'geoms') else [molo]) if g.area>12]
# --- drzewa
old=json.load(open('drzewa.json')); cur=old['cur']; allb=unary_union([u['fp'] for u in U]+[q[2] for q in hfp]).buffer(4); H1=unary_union(hard).buffer(.8); no=prep(unary_union([allb,H1])); pd=prep(dev.buffer(2)); pw=prep(wood); pro=[]
for x,y,z,h in cur:
    p=Point(x+E0,y+N0)
    if not pd.contains(p) and not pw.contains(p) and not no.contains(p): pro.append([x,y,z,h])
def scatter(area,step,hh,zz=None,ob=True):
    if area.is_empty: return
    x0,y0,x1,y1=area.bounds; q=prep(area)
    for x in np.arange(x0,x1,step):
        for y in np.arange(y0,y1,step):
            p=Point(x+rng.uniform(-.35,.35)*step,y+rng.uniform(-.35,.35)*step)
            if q.contains(p) and not (ob and no.contains(p)): pro.append([round(p.x-E0,1),round(p.y-N0,1),round(float(max(1,h_at([p.x],[p.y])[0])) if zz is None else zz,1),round(float(rng.uniform(*hh)),1)])
scatter(wood.difference(H1),8.5,(10,16)); scatter(dev.difference(Z['7KS']),15,(5,9))
scatter(unary_union(soft).buffer(.3).intersection(site).difference(wood),6.5,(5,7),ob=False) if soft else None
for u in U:
    if u['green0']:
        o=unary_union([v['fp'] for v in U if v is not u and v['fp'].intersects(u['fp'])]).buffer(3.5); scatter(u['fp'].buffer(-3).difference(o),11,(3.2,5),u['base']+u['floors'][0][1]-G0,ob=False)
S0=json.load(open('scena.json')); json.dump(dict(buildings=B,houses=HM,piers=molo,env=S0['env'],zones=S0['zones'],site=S0['site']),open('scena2.json','w')); json.dump(dict(cur=cur,pro=pro),open('drzewa2.json','w')); json.dump(rep,open('zgodnosc.json','w'))
print('budynki',len(U),collections.Counter(u['name'] for u in U),'domy',len(HM),'scian',sum(len(h['faces']) for h in HM),'molo',len(molo),'drzewa',len(pro))
P.crop((400,350,2350,2350)).resize((1200,1231)).save('podglad.png')
