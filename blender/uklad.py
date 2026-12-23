import sys; sys.path.insert(0,'.')
from zones import *
from shapely import affinity
from shapely.prepared import prep
from shapely.geometry import box,Point,LineString
from shapely import contains_xy
import numpy as np, json, math, random
from PIL import Image, ImageFilter, ImageDraw, ImageEnhance
from scipy import ndimage as ndi
random.seed(4); rng=np.random.default_rng(4)
E1,E2,N1,N2=222250,223650,687250,688600; E0,N0=222950,687925
nmt=np.array(Image.open('teren/nmt.tif')).astype(float)
def h_at(x,y): 
    c=np.clip((np.asarray(x)-E1).astype(int),0,1399); r=np.clip((N2-np.asarray(y)).astype(int),0,1349); return nmt[r,c]
F=lambda P:LineString(f(P))
def poly(P): return Polygon(f(P)).buffer(0)
roads1=unary_union([g for n in ('KDW',) for _,g in load(n)]+[g for n in ('UMW4','MW2','MN5') for p,g in load(n) if p['status'].startswith('Drog')])
stage2=site.difference(stage1)
road02=poly([(70,532),(92,522),(98,524),(324,425),(375,405),(398,422),(250,485),(247,503),(300,600),(347,690),(378,750),(400,787),(435,850),(475,912),(540,967),(595,1012),(650,1043),(720,1075),(800,1110),(821,1101),(800,1150),(795,1135),(573,1030),(500,973),(455,925),(432,893),(410,855),(375,800),(345,750),(300,667),(221,510),(204,506),(110,547),(105,557),(69,573)]).intersection(site)
roads=unary_union([roads1,road02.difference(stage1)])
nobuild=unary_union([poly([(775,1240),(918,1284),(888,1311),(760,1270)]),poly([(946,1055),(970,1085),(912,1282),(876,1274)]),poly([(1092,1220),(1355,1338),(1313,1418),(1050,1307)])])
B=[]
def add(zone,g,storeys,h,roof='flat',use='mw'):
    x,y=np.array(g.exterior.coords).T; hs=h_at(x,y); base=max(1.5,float(h_at([g.centroid.x],[g.centroid.y])[0]))
    B.append(dict(zone=zone,poly=[(round(a-E0,2),round(b-N0,2)) for a,b in g.exterior.coords[:-1]],n=storeys,h=h,roof=roof,use=use,base=round(base,2),ground=round(float(hs.min())-.6,2),area=g.area))
def best_rect(P,cap,ang,ratios,minw=8,maxl=60):
    if P.is_empty or P.area<60: return None
    c=P.centroid; Q=affinity.rotate(P,-ang,origin=c); pq=prep(Q); x0,y0,x1,y1=Q.bounds; best=None
    for r in ratios:
        for a in np.linspace(cap,cap*.3,12):
            w=math.sqrt(a*r); d=a/w
            if min(w,d)<minw or max(w,d)>maxl: continue
            if best and a<=best[0]: break
            for cx in np.arange(x0+w/2,x1-w/2+.1,1.5):
                hit=False
                for cy in np.arange(y0+d/2,y1-d/2+.1,1.5):
                    R=box(cx-w/2,cy-d/2,cx+w/2,cy+d/2)
                    if pq.contains(R): best=(a,affinity.rotate(R,ang,origin=c)); hit=True; break
                if hit: break
    return best and best[1]
def angle(g):
    c=list(g.minimum_rotated_rectangle.exterior.coords); e=max(zip(c,c[1:]),key=lambda s:math.dist(*s)); return math.degrees(math.atan2(e[1][1]-e[0][1],e[1][0]-e[0][0]))
def plots(n): return sorted([(p,g) for p,g in load(n) if not p['status'].startswith('Drog')],key=lambda t:-t[1].area)
R6=roads.buffer(6)
def allow(g,s=4): 
    a=g.buffer(-s).difference(R6).difference(nobuild); return max(a.geoms,key=lambda q:q.area) if a.geom_type!='Polygon' and not a.is_empty else a
# 4 U,MW: do 6 kond./24 m, 45%
for i,(p,g) in enumerate(plots('UMW4')):
    r=best_rect(allow(g),g.area*.42,angle(g),[1.4,2,2.8,.7,.5],10,70)
    if r: n=[6,5,6,4][i%4]; add('4UMW',r,n,3.6*n+1,use='u')
# 2 MW,U etap I: 5 kond. do 60% pow. zabudowy, reszta 2 kond.
tmp=[(g,best_rect(allow(g),g.area*.42,angle(g),[1.3,1.8,2.5,.75,.5],9,48)) for p,g in plots('MW2')]; tmp=[t for t in tmp if t[1]]
tot=sum(r.area for _,r in tmp); hi=0
for i,(g,r) in enumerate(tmp):
    if i%2==0 and hi+r.area<=.58*tot: hi+=r.area; add('2MW',r,5,16.5)
    else: add('2MW',r,2,7.5,use='u')
for p,g in plots('MN5'):
    r=best_rect(allow(g,3.5),min(g.area*.19,150),angle(g),[1.3,1.6,.8,.6],7.5,18)
    if r: add('5MN',r,2,9,'gable','mn')
for p,g in plots('MR6'):
    a=allow(g,4); r=best_rect(a,min(g.area*.1,230),angle(g),[.45,.6,1.6,2.2],8,24)
    if r:
        add('6MR',r,2,9.5,'gable','mr'); a2=a.difference(r.buffer(6)); a2=max(a2.geoms,key=lambda q:q.area) if hasattr(a2,'geoms') and len(a2.geoms) else a2
        r2=best_rect(a2,140,angle(g)+90,[1.7,.6],7,20)
        if r2: add('6MR',r2,1,7.5,'gable','mr')
ks=Z['7KS']; r=best_rect(ks.buffer(-6).difference(R6),ks.area*.42,angle(ks),[2.4,3,.4,.33],20,110)
if r: add('7KS',r,3,9.5,use='ks')
# etap II: rzedy zabudowy rownolegle do drog
def rows(zone,area,line,side,offs,depth,seg,gap):
    out=[]; ok=prep(area)
    for k,o in enumerate(offs):
        c=line.offset_curve(side*o)
        if c.is_empty: continue
        for c in (c.geoms if hasattr(c,'geoms') else [c]):
            s=4+(k%2)*(seg/2)
            while s<c.length:
                L=min(seg,c.length-s)
                if L<16: break
                t=LineString([c.interpolate(q) for q in np.linspace(s,s+L,5)]); b=t.buffer(depth/2,cap_style=2,join_style=2).simplify(.3)
                b=b.intersection(area); b=max(b.geoms,key=lambda q:q.area) if hasattr(b,'geoms') and len(b.geoms) else b
                if b.geom_type=='Polygon' and b.area>.8*L*depth: out.append((k,b.simplify(.4)))
                s+=L+gap
    return out
l03w=F([(221,510),(300,667),(345,750),(375,800),(410,855),(432,893),(455,925),(500,973),(573,1030)])
l03e=F([(247,503),(300,600),(347,690),(378,750),(400,787),(435,850),(475,912),(540,967),(595,1012),(650,1043),(720,1075),(800,1110)])
l02=F([(98,524),(324,425)])
def stage(zone,segs,cap,tower=False):
    kept=[]; u=None
    for k,b in segs:
        if all(b.distance(o)>9 for _,o in kept): kept.append((k,b))
    tot=sum(b.area for _,b in kept); share=0; ts=0; zone_area=Z[zone].area
    assert tot<=cap*zone_area,(zone,tot/zone_area)
    for i,(k,b) in enumerate(kept):
        if tower and k%2==1 and i%3==0:
            t=best_rect(b.centroid.buffer(17).intersection(A3),440,angle(b),[1],18,24)
            if t and ts+t.area<=.18*tot: ts+=t.area; add(zone,t,10,37); continue
        if share+b.area<=.58*tot and (i+k)%3!=2: share+=b.area; n=5 if (i+k)%2 else 4; add(zone,b,n,3.2*n+.8)
        else: add(zone,b,2,7.2,use='u')
A2=Z['2MW'].difference(stage1.buffer(5)).intersection(site).buffer(-6).difference(R6); A3=Z['3MW'].intersection(site).buffer(-6).difference(R6); A1=Z['1MW'].intersection(site).buffer(-6).difference(R6)
side=lambda l,a: 1 if l.offset_curve(20).distance(a.centroid)<l.offset_curve(-20).distance(a.centroid) else -1
stage('2MW',rows('2MW',A2,l03w,side(l03w,A2),[14,46,78,110,142],14,42,15),.45)
stage('3MW',rows('3MW',A3,l03e,side(l03e,A3),[14,50,86,122],15,44,16),.45,True)
stage('1MW',rows('1MW',A1,l02,side(l02,A1),[14,46,78],14,36,14),.45)
lim={'1MW':(.45,20),'2MW':(.45,20),'3MW':(.45,40),'4UMW':(.45,24),'5MN':(.2,12),'6MR':(.2,12),'7KS':(.7,10)}
for z,(c,hm) in lim.items():
    L=[b for b in B if b['zone']==z]; a=sum(b['area'] for b in L); mid=sum(b['area'] for b in L if 3<=b['n']<=5); tw=sum(b['area'] for b in L if b['n']>5)
    print(z,len(L),'zabudowa %.1f%% (limit %d%%)'%(100*a/Z[z].area,c*100),'max h',max(b['h'] for b in L),'limit',hm,'| 3-5 kond. %.0f%% wieze %.0f%%'%(100*mid/a,100*tw/a)); assert a/Z[z].area<=c and max(b['h'] for b in L)<=hm
env=[]
for z,(c,hm) in lim.items():
    g=Z[z].intersection(site).buffer(-6).difference(R6).difference(nobuild)
    for q in (g.geoms if hasattr(g,'geoms') else [g]):
        q=q.simplify(.8)
        if q.area>300: env.append(dict(zone=z,h=hm,base=max(1.5,round(float(h_at([q.centroid.x],[q.centroid.y])[0]),2)),poly=[(round(a-E0,2),round(b-N0,2)) for a,b in q.exterior.coords[:-1]]))
zon=[]
for z in list(lim)+['8ZL','9ZL','10ZL']:
    g=(Z[z] if z in Z else load('ZL8')[0][1]).intersection(site); g=max(g.geoms,key=lambda q:q.area) if hasattr(g,'geoms') else g
    zon.append(dict(zone=z,area=round(Z[z].area) if z in Z else round(g.area),c=[round(g.representative_point().x-E0,1),round(g.representative_point().y-N0,1)],poly=[(round(a-E0,2),round(b-N0,2)) for a,b in g.simplify(.8).exterior.coords[:-1]]))
# --- tekstury 0.5 m/px
S=2; W,H=1400*S,1350*S
orto=Image.open('teren/orto.jpg').convert('RGB').resize((W,H),Image.LANCZOS)
o=np.asarray(orto).astype(float); lum=o.mean(2)
forest_px=np.asarray(orto.filter(ImageFilter.GaussianBlur(5))).astype(float)
o=255*np.clip((o/255-.06)*1.55,0,1)**.86; o*=np.array([1.05,1.0,.86]); o=np.clip(o,0,255)
obecny=Image.fromarray(o.astype('uint8')); obecny.save('tex_obecny.png')
def px(g): return [[((x-E1)*S,(N2-y)*S) for x,y in q.exterior.coords] for q in (g.geoms if hasattr(g,'geoms') else [g]) if q.geom_type=='Polygon']
P=obecny.copy(); d=ImageDraw.Draw(P)
def fill(g,c):
    m=Image.new('L',(W,H),0); q=ImageDraw.Draw(m)
    for a in (g.geoms if hasattr(g,'geoms') else [g]):
        if a.geom_type!='Polygon': continue
        q.polygon([((x-E1)*S,(N2-y)*S) for x,y in a.exterior.coords],fill=255)
        for i in a.interiors: q.polygon([((x-E1)*S,(N2-y)*S) for x,y in i.coords],fill=0)
    P.paste(c,(0,0),m)
dev=unary_union([Z[z] for z in lim]).intersection(site); green=site.difference(dev)
fill(dev,(160,176,122)); fill(Z['5MN'],(170,184,130)); fill(Z['6MR'],(178,186,132)); fill(Z['7KS'],(176,178,172))
wood=unary_union([Z['9ZL'],Z['10ZL'],load('ZL8')[0][1]]); fill(wood.intersection(site),(98,122,78))
fill(roads.intersection(site),(222,218,208)); fill(roads.buffer(-3.2),(150,152,150))
for n in ('UMW4','MW2','MN5','MR6'):
    for p,g in plots(n):
        for r in px(g): d.line(r,fill=(226,228,208),width=2)
for b in B:
    g=Polygon([(x+E0,y+N0) for x,y in b['poly']]); fill(g.buffer(2.5),(214,210,198))
nz=rng.normal(0,5,(H,W,1)); nz=ndi.gaussian_filter(nz,(1,1,0))*3
P=Image.fromarray(np.clip(np.asarray(P).astype(float)+nz,0,255).astype('uint8')); P.save('tex_projekt.png')
# --- drzewa
lumS=forest_px.mean(2); w0=(nmt<.02)&(lumS[::S,::S]<80); w0=ndi.binary_opening(w0,iterations=4); lab,n=ndi.label(w0); sz=ndi.sum(w0,lab,range(1,n+1)); water=ndi.binary_fill_holes(np.isin(lab,[i+1 for i,q in enumerate(sz) if q>9000]))
siteR=Image.new('L',(1400,1350),0); [ImageDraw.Draw(siteR).polygon([(x-E1,N2-y) for x,y in g.exterior.coords],fill=1) for g in ([site] if site.geom_type=='Polygon' else site.geoms)]
water&=~(np.array(siteR)>0)
dark=lumS<76
col,row=np.meshgrid(np.arange(0,1400,10),np.arange(0,1350,10)); pts=np.c_[col.ravel(),row.ravel()]+rng.uniform(-3.2,3.2,(col.size,2)); pts=pts[(pts>1).all(1)&(pts[:,0]<1398)&(pts[:,1]<1348)]
land=~ndi.binary_dilation(water,iterations=5); T0=[]
for x,y in pts:
    if dark[int(y*S),int(x*S)] and land[int(y),int(x)]: T0.append((E1+x,N2-y))
blds=unary_union([Polygon([(x+E0,y+N0) for x,y in b['poly']]).buffer(5) for b in B]+[roads.buffer(1.5)]); pb=prep(blds); pd=prep(dev.buffer(2)); pw=prep(wood)
cur=[];pro=[]
for x,y in T0:
    p=Point(x,y); t=[round(x-E0,1),round(y-N0,1),round(float(h_at([x],[y])[0]),1),round(float(rng.uniform(9,16)),1)]; cur.append(t)
    if not pd.contains(p) and not roads.contains(p) and not pw.contains(p): pro.append(t)
def scatter(area,step,hh):
    x0,y0,x1,y1=area.bounds; q=prep(area)
    for x in np.arange(x0,x1,step):
        for y in np.arange(y0,y1,step):
            p=Point(x+rng.uniform(-step*.35,step*.35),y+rng.uniform(-step*.35,step*.35))
            if q.contains(p) and not pb.contains(p): pro.append([round(p.x-E0,1),round(p.y-N0,1),round(float(max(1,h_at([p.x],[p.y])[0])),1),round(float(rng.uniform(*hh)),1)])
scatter(dev.difference(Z['7KS']),17,(5,9)); scatter(wood.difference(roads.buffer(3)),8.5,(10,16))
# aleje wzdluz drog
for q in (roads.buffer(2.2).geoms if hasattr(roads.buffer(2.2),'geoms') else [roads.buffer(2.2)]):
    L=q.exterior
    for s in np.arange(0,L.length,15):
        p=L.interpolate(s)
        if site.contains(p) and not unary_union([Polygon([(x+E0,y+N0) for x,y in b['poly']]) for b in B]).buffer(3).contains(p) and not roads.contains(p): pro.append([round(p.x-E0,1),round(p.y-N0,1),round(float(max(1.2,h_at([p.x],[p.y])[0])),1),6.5])
json.dump(dict(buildings=B,env=env,zones=zon,site=[(round(a-E0,2),round(b-N0,2)) for a,b in site.simplify(.5).exterior.coords],water=0),open('scena.json','w'))
json.dump(dict(cur=cur,pro=pro),open('drzewa.json','w'))
# teren: woda obnizona pod tafle, teren pod zabudowa do 1.5 m
sm=np.maximum(ndi.gaussian_filter(nmt,1.2),.15); big=water; m=ndi.gaussian_filter(big.astype(float),5)>.5; big=m
sd=ndi.distance_transform_edt(~m)-ndi.distance_transform_edt(m); sm=np.where(sd<0,np.maximum(sd*.12,-2.5),np.minimum(sm,.02+sd*.12))  # łagodny brzeg: teren przecina lustro wody liniowo
np.save('teren.npy',sm); print('drzewa',len(cur),len(pro),'woda %.0f%%'%(100*big.mean()),'budynki',len(B),'bryly',len(env))
Image.blend(P,P,0).crop((400,350,2300,2250)).save('pod.png')
im=P.copy(); d=ImageDraw.Draw(im)
for b in B: d.polygon([((x+E0-E1)*S,(N2-y-N0)*S) for x,y in b['poly']],fill={2:(255,255,255),1:(255,255,255),10:(200,60,60),6:(230,130,60),5:(240,200,80),4:(245,225,150),3:(150,150,220)}[b['n']],outline=(40,40,40))
for t in pro: x,y=(t[0]+E0-E1)*S,(N2-t[1]-N0)*S; d.ellipse([x-4,y-4,x+4,y+4],fill=(60,100,50))
im.crop((400,350,2350,2250)).resize((1300,1267)).save('podglad.png')
