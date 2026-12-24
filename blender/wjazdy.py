# Wjazdy do parkingow wielopoziomowych 7KS od glownej ulicy (osie 27 i 30). ulice4.pkl -> ulice5.pkl (nowa nawierzchnia 'zjazd', dane wjazdow)
import pickle,json,numpy as np,shapely
from shapely.geometry import Polygon,LineString,Point,box
from shapely.ops import unary_union
from shapely import set_precision
D=pickle.load(open('ulice4.pkl','rb')); C=dict(D['C']); Q=D['ruch']; B=json.load(open('scena2.json'))['buildings']; J=unary_union([C['jezdnia'],C['pierscien'],C['wyspa']]); snap=lambda g:set_precision(g.buffer(0),.01)
os_=unary_union([Q['osie'][27][2],Q['osie'][30][2]]); prz=shapely.MultiPoint([l.interpolate(r) for l,r,*_ in Q['przej']]); W=[]; Z=[]
for i,(a,b,t) in {72:(1,2,.5),73:(1,2,None),74:(2,3,.5)}.items():      # budynek: sciana od ulicy i polozenie wjazdu na niej
    p=np.array(B[i]['floors'][0]['slab'][0]); u=p[b]-p[a]; L=np.linalg.norm(u); u/=L; n=np.array([-u[1],u[0]]); n=n if n@(p[a]-p.mean(0))>0 else -n; rondo=t is None
    if rondo:                                # czwarty wlot ronda: os od srodka ronda prostopadle do sciany
        R0=min(getattr(C['pierscien'],'geoms',[C['pierscien']]),key=lambda q:q.distance(Point(p.mean(0)))).centroid; x=np.array(R0.coords[0]); m=p[a]+u*((x-p[a])@u); print('wjazd na rondo, polozenie na scianie %.2f'%((x-p[a])@u/L))
    else: m=p[a]+u*L*t; l=LineString([m,m+n*40]); x=l.intersection(os_); x=np.array(min(getattr(x,'geoms',[x]),key=lambda q:q.distance(Point(m))).coords[0])
    if rondo:                                # brakujacy odcinek chodnika po wschodniej stronie ronda, laczy oba istniejace konce
        pol=Polygon([x+u*30,x-u*30,x-u*30-n*30,x+u*30-n*30]); ch=J.intersection(R0.buffer(22)).buffer(2.75).difference(J).difference(C['kraweznik']).intersection(R0.buffer(14.5)).intersection(pol).intersection(unary_union([C['trawa'],C['obrzeze'],C['rabata']]))
        ch=C['chodnik'].intersection(R0.buffer(22)).union(ch).buffer(.25).buffer(-.25).intersection(pol).intersection(unary_union([ch,C['trawa'],C['obrzeze'],C['rabata']])); ch=snap(unary_union([q for q in getattr(ch,'geoms',[ch]) if q.geom_type=='Polygon' and q.area>1]))
        for k in('trawa','obrzeze','rabata'): C[k]=snap(C[k].difference(ch))
        C['chodnik']=C['chodnik'].union(ch); print('nowy chodnik m2',round(ch.area,1))
    o=LineString([m,x]); r=o.buffer(3.4,cap_style='flat'); blisko=J.intersection(Point(x).buffer(25))
    g=r.union(blisko); rr=3 if rondo else 5; g=g.buffer(rr).buffer(-rr).difference(J).intersection(o.buffer(9)); g=max(getattr(g,'geoms',[g]),key=lambda q:q.area); Z.append(g); W.append((m,n,B[i]['floors'][0]['z0'],o.difference(J).length,rondo,o.intersection(C['chodnik']).distance(Point(m)))); print(i,'wjazd od osi przejscia %.1f m'%prz.distance(Point(x)),'dlugosc zjazdu %.1f'%o.difference(J).length)
prz_r=unary_union([g for g,w in zip(Z,W) if w[4]]).difference(D['BU']); C['chodnik']=snap(C['chodnik'].difference(prz_r))     # na wlocie ronda asfalt az do jezdni, piesi maja pasy
z=unary_union(Z).difference(C['chodnik']).difference(D['BU']); z=snap(z)
for k in C:
    if k not in('jezdnia','chodnik','znaki','pierscien','wyspa','azyl'): C[k]=snap(C[k].difference(z))
ob=z.buffer(.14).difference(z).difference(J.buffer(.3)).difference(C['chodnik']).difference(D['BU']).intersection(unary_union([C['trawa'],C['rabata']])); C['trawa']=snap(C['trawa'].difference(ob)); C['rabata']=snap(C['rabata'].difference(ob)); C['obrzeze']=C['obrzeze'].union(snap(ob)); C['zjazd']=z
# nowy falowiec i wiezowce (fal/geo.py, wieze.py): wymiana obrysow; odsloniete miejsca to trawnik przy falowcu i opaska przy wiezach
F_=pickle.load(open('fal/geo.pkl','rb')); WI=pickle.load(open('wieze.pkl','rb')); st_f=unary_union([Polygon(p).buffer(0) for p in B[75]['floors'][0]['slab']]); hx=unary_union([Polygon(B[i]['floors'][0]['slab'][0]) for i in WI]); pod=unary_union([Polygon(p).buffer(0) for b in B if b['name']=='podium' for p in b['floors'][0]['slab']]); nf=unary_union(F_['cok']); nw=unary_union(list(WI.values()))
kladka=LineString([(.18744*y-27.418,y) for y in(-300,-410)]).buffer(2); BU2=snap(D['BU'].difference(st_f).difference(hx).union(pod).union(nf).union(nw)); C['opaska']=C['opaska'].difference(nf.buffer(2.2).union(st_f.buffer(1.5)).difference(st_f.buffer(-.01)).difference(kladka.buffer(4)))
puste=D['BU'].union(D['C']['opaska']).difference(BU2).difference(unary_union([v for k,v in C.items() if k not in('znaki','faktura','fakt_azyl')]+list(D['R'].values()))); op=nf.buffer(.9).union(hx.buffer(.3)).union(nw.buffer(.9))
for k in C: C[k]=snap(C[k].difference(BU2))
C['opaska']=snap(C['opaska'].union(puste.intersection(op))); C['trawa']=snap(C['trawa'].union(puste.difference(op)).difference(C['opaska'])); R_={k:v.difference(BU2) for k,v in D['R'].items()}; D=dict(D,BU=BU2,R=R_)
D=dict(D); D.update(C=C,wjazdy=W); pickle.dump(D,open('ulice5.pkl','wb')); print('zjazd m2',round(z.area))
