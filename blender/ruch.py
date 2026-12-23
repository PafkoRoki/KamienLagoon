# Organizacja ruchu: mini ronda (WR-D-31-3: Dz 16-22 m, jezdnia 4,5-5 m, przejezdna wyspa brukowana 4-10 m, wyspy dzielace 2,5 m),
# przejscia 4 m (Dz.U. 2022 poz. 1518 par. 35), pasy zieleni przy jezdni, zjazdy i ogrodzenia dzialek z domami. ulice2.pkl -> ulice3.pkl
import pickle,math,numpy as np,shapely
from shapely.geometry import Point,LineString,Polygon,MultiLineString
from shapely.ops import unary_union,substring,linemerge,nearest_points
from shapely import set_precision
D=pickle.load(open('ulice2.pkl','rb')); C=dict(D['C']); S,BU,DO=D['S'],D['BU'],D['DO']
snap=lambda g:set_precision(g.buffer(0),.01)
def parts(g,a=0): return [q for q in (g.geoms if hasattr(g,'geoms') else [g]) if q.geom_type=='Polygon' and q.area>a]
def cut(g,mn=1.): return unary_union([q for q in parts(snap(g).buffer(-.05).buffer(.05),mn)])
R1=unary_union([g for *_,g in D['road']]).buffer(.05); P1=snap(unary_union([g for *_,g in D['plots']]).difference(R1)); KR=.18
J0=unary_union([C[k] for k in('jezdnia','pierscien','wyspa','kraweznik')]).buffer(.06).buffer(-.05-KR)
N=dict(A=(-332,216),B=(-299,143),C=(-268,79),D=(-235,14),E=(-201,-49),F=(-238,-78),G=(-108,-130),H=(-40,-167),I=(-73,-73),J=(-123,-24),K=(-80,18),L=(7,-73),M=(63,-118),N=(32,-199),O=(3,-281),P=(115,-152),Q=(192,-207),R=(74,-290),S=(135,-304),T=(-171,50))
RONDA=dict(A=10,B=10,C=10,D=10,L=10,M=10,E=9,G=9,H=9,N=9)      # promien zewnetrzny
un=lambda v:np.asarray(v,float)/np.linalg.norm(v); lv=lambda u:np.array([-u[1],u[0]])
def przekroj(q,u,g,h=9):
    a=LineString([q-lv(u)*h,q+lv(u)*h]).intersection(g); L=[s for s in getattr(a,'geoms',[a]) if s.geom_type=='LineString' and s.length>1]
    return min(L,key=lambda s:s.distance(Point(q))) if L else None
def ramiona(p,r=13):
    a=Point(p).buffer(r,64).exterior.intersection(J0); a=linemerge(a) if a.geom_type=='MultiLineString' else a
    return [un(np.array(s.interpolate(.5,normalized=True).coords[0])-p) for s in getattr(a,'geoms',[a]) if s.length>3]
# --- srodki rond/skrzyzowan dokladnie w przecieciu osi ramion
for k in N:
    p=np.array(N[k],float); ks=[]
    for u in ramiona(p,20):
        q=p+u*20; s=przekroj(q,u,J0); m=np.array(s.interpolate(.5,normalized=True).coords[0]); q2=m+u*8; s2=przekroj(q2,u,J0)
        if s2 is not None: ks.append((m,un(np.array(s2.interpolate(.5,normalized=True).coords[0])-m)))
    if len(ks)>1:
        A=sum(np.eye(2)-np.outer(u,u) for _,u in ks); b=sum((np.eye(2)-np.outer(u,u))@m for m,u in ks); c=np.linalg.solve(A,b)
        if np.linalg.norm(c-p)<4: p=c
    N[k]=p
# --- osie ulic: idziemy srodkiem jezdni od wezla do wezla
osie=[]; seen=set()
for k,p in N.items():
    for u in ramiona(p):
        L=[p]; q=p+u*13; end=None
        for _ in range(200):
            s=przekroj(q,u,J0)
            if s is None or s.length>8.5: 
                if len(L)<3 and s is not None: q=q+u*2; continue
                break
            m=np.array(s.interpolate(.5,normalized=True).coords[0]); L.append(m); u=un(m-L[-2]) if len(L)>2 else u
            near=[j for j in N if j!=k and np.linalg.norm(N[j]-m)<12.5]
            if near: end=near[0]; L.append(N[end]); break
            q=m+u*2
        if not end:
            near=[j for j in N if j!=k and np.linalg.norm(N[j]-L[-1])<24]
            if near: end=near[0]; L.append(N[end])
        key=tuple(sorted((k,end))) if end else (k,'x',round(L[-1][0]),round(L[-1][1]))
        if len(L)>3 and key not in seen: seen.add(key); osie.append((k,end,LineString(L).simplify(.12)))
print('ulice',[(a,b,round(l.length)) for a,b,l in osie])
def ramie(k):      # osie wychodzace z wezla k, liczone od srodka
    return [l if a==k else l.reverse() for a,b,l in osie if k in(a,b)]
def na(l,s):       # punkt i kierunek na osi
    a=np.array(l.interpolate(s).coords[0]); b=np.array(l.interpolate(min(s+.8,l.length)).coords[0]); c=np.array(l.interpolate(max(s-.8,0)).coords[0]); return a,un(b-c)
def pas(l,s0,s1,o0,o1,n=1.):   # wycinek wzdluz osi: odleglosc s, odsuniecie o (+ = lewa strona patrzac od wezla)
    ss=np.linspace(s0,s1,max(2,int((s1-s0)/n)+1)); X=[na(l,s) for s in ss]; f=lambda o:[tuple(p+lv(u)*(o(s) if callable(o) else o)) for (p,u),s in zip(X,ss)]
    return Polygon(f(o0)+f(o1)[::-1]).buffer(0)
zn,zn13,wyspy,przej,luki,znP=[],[],[],[],[],[]     # znaki poziome, wyspy dzielace, przejscia, wyciete kreski, znaki pionowe
Jz=unary_union([C[k] for k in('jezdnia','pierscien','wyspa','kraweznik')]).buffer(.02).buffer(-.02-KR)
J=Jz; nowe=[]; wys=[]
SZ=4.; OG=P1.union(BU).union(DO.buffer(.3))
for k,R in RONDA.items():
    p=N[k]; ram=ramie(k); J=J.difference(Point(p).buffer(R+20)); g=[Point(p).buffer(R,12)]; 
    for l in ram:
        E=R+20.5; w=lambda s,a=1: a*(4.4-1.82*min(1,max(0,(s-R-11))/9)); full=pas(l,0,min(E,l.length),lambda s:w(s,1),lambda s:w(s,-1)); poza=full.buffer(.2).intersection(OG).difference(Point(p).buffer(R)).area
        isl=poza<3 and l.length>R+24
        g.append(full if isl else pas(l,0,min(E,l.length),2.7,-2.7)); r=R+3+SZ/2 if not isl else R+4+SZ/2
        if isl:
            nos=lambda sg:(lambda s:sg*min(1.25,1.25*math.sqrt(max(0,min(1,(R+11-s)/1.25)))+.02,1.25*math.sqrt(max(0,min(1,(s-R-1.2+.05)/1.0)))+.02))
            wy=pas(l,R+1.2,R+11,nos(1),nos(-1),.2); wyspy.append(wy)
        przej.append((l,r,isl,k)); luki.append(pas(l,0,R+11.3,6,-6))
        if l.length>R+30: zn.append(unary_union([pas(l,R+11.6,R+22,o-.06,o+.06) for o in(-.12,.12)])); luki.append(pas(l,0,R+23,1,-1))
        # P-13 na krawedzi ronda, tylko pas wjazdowy (lewa strona osi patrzac od ronda)
        x0,u=na(l,R); a0=math.atan2(*(x0-p)[::-1]); o1=(1.45 if isl else .25); o2=(4.2 if isl else 2.6); o=o1+.3
        while o+.25<o2:
            a=a0+math.asin(o/R); d=np.array([math.cos(a),math.sin(a)]); t=lv(d); b=p+d*(R+.15); zn13.append(Polygon([b-t*.25,b+t*.25,b+d*.7])); o+=.75
        znP.append(('A7C12',l,R+1.4 if not isl else R+2.2,1)); 
        if isl: znP.append(('C9',l,R+10.1,0))
    x=unary_union(g); x=x.buffer(7,quad_segs=5).buffer(-7,quad_segs=5).union(x); nowe.append(x.intersection(Point(p).buffer(R+20.4)))
    wys.append(Point(p).buffer(R-5,8))
J=unary_union([J]+nowe).buffer(.25,join_style=2).buffer(-.25,join_style=2); J=J.difference(P1.buffer(.02)).difference(BU).intersection(S)
J=unary_union([q for q in parts(J,20)]).simplify(.045)
# --- pozostale skrzyzowania: przejscia i podporzadkowane wloty
def bliska(k,kat): return min(ramie(k),key=lambda l:abs((math.degrees(math.atan2(*na(l,8)[1][::-1]))-kat+180)%360-180))
for k,kat,podp in(('F',302,1),('F',207,0),('I',236,1),('J',43,1),('J',131,0),('O',163,1),('P',251,1),('Q',242,1)):
    l=bliska(k,kat); r=8.3 if k in'PQ' else 11.; przej.append((l,r,False,k)); luki.append(pas(l,0,r+2.5,6,-6)); 
    if l.length>40: zn.append(unary_union([pas(l,r+2.6,r+11,o-.06,o+.06) for o in(-.12,.12)])); luki.append(pas(l,0,r+12,1,-1))
    if podp:
        o=.45
        while o+.25<2.7: b,u=na(l,5.6 if k not in'PQ' else 4.9); b=b+lv(u)*o; t=lv(u); zn13.append(Polygon([b-t*.25,b+t*.25,b+u*.7])); o+=.75
        znP.append(('A7',l,5.6 if k in'PQ' else 7.6,1))
for k in N: luki.append(Point(N[k]).buffer(9))
# --- przejscia: P-10, dojscia, plytki z faktura
P10,doj,fakt=[],[],[]; 
for l,r,isl,k in przej:
    z=pas(l,r-SZ/2,r+SZ/2,7.5,-7.5); jj=J.intersection(z); 
    a,u=na(l,r); pr=lambda o0,o1,s0=-SZ/2,s1=SZ/2:Polygon([tuple(a+u*x+lv(u)*y) for x,y in((s0,o0),(s1,o0),(s1,o1),(s0,o1))]); o=-6.75
    while o<6.8:
        if not isl or abs(o)>1.5: P10.append(pr(o-.25,o+.25).intersection(J.buffer(-.12)))
        o+=1.
    a,u=na(l,r); s=przekroj(a,u,J,12); 
    for e in(s.coords[0],s.coords[-1]):
        e=np.array(e); v=un(e-a); ram_=LineString([e,e+v*2.7]).buffer(SZ/2,cap_style='flat'); doj.append(ram_)
        fakt.append(LineString([e+v*.55,e+v*1.05]).buffer(SZ/2,cap_style='flat'))
    if isl: fakt+= [pas(l,r-SZ/2,r+SZ/2,x,x+.4) for x in(-1.1,.7)]
    znP.append(('D6',l,r+SZ/2+.4,1)); znP.append(('D6',l,r-SZ/2-.4,-1)); znP.append(('LAMPA',l,r+SZ/2+1.4,1)); znP.append(('LAMPA',l,r-SZ/2-1.4,-1))
P10=unary_union(P10); W=unary_union(wyspy).simplify(.05).intersection(J); DW=unary_union([pas(l,r-SZ/2,r+SZ/2,1.3,-1.3) for l,r,isl,k in przej if isl]); refugium=W.intersection(DW); W=W.difference(DW)
C['pierscien']=unary_union(wys); C['wyspa']=cut(W.buffer(-KR),.05); Jp=J; J=J.difference(C['pierscien']).difference(W); C['jezdnia']=cut(J.difference(refugium),4)
kraw=Jp.buffer(KR,quad_segs=3).difference(Jp).intersection(S).difference(BU).union(W.difference(C['wyspa']))
used=unary_union([Jp,kraw])
# --- chodniki: stare + obejscia rond (2 m) + dojscia do przejsc
ob=unary_union([Jp.buffer(KR+2.05,quad_segs=6).intersection(Point(N[k]).buffer(R+11)) for k,R in RONDA.items()]); wjazdowe=OG
ch=cut(unary_union([C['chodnik'],ob,unary_union(doj)]).intersection(S).difference(used).difference(P1.difference(C['chodnik'])).difference(BU).difference(DO))
ch=ch.buffer(.3,join_style=2).buffer(-.3,join_style=2).difference(used).difference(BU).difference(P1.difference(C['chodnik'])).intersection(S)
# --- zjazdy i ogrodzenia dzialek z domami
Jo=Jp.buffer(.8); dz=[(n,k,g.difference(Jo)) for n,k,g in D['plots'] if n in('MN5','MR6')]; cr=unary_union([pas(l,r-3,r+3,7,-7) for l,r,isl,k in przej]+[Point(N[k]).buffer(11) for k in 'PQRS'])
bramy=[]; podj=[]
for n,k,g in dz:
    H=[h for h in D['dom'] if h.intersection(g).area>20]; g=max(parts(g),key=lambda q:q.area); c=np.array(g.exterior.coords)
    front=g.exterior.intersection(Jp.buffer(7.5)); front=front.difference(cr); best=[]
    def kandydaci(h,ile):
        out=[]
        for s in np.arange(0,g.exterior.length,.5):
            a=np.array(g.exterior.interpolate(s).coords[0]); 
            if front.distance(Point(a))>.05: continue
            b=np.array(g.exterior.interpolate((s+.3)%g.exterior.length).coords[0]); t=un(b-a); 
            if any(LineString([a-t*2.6,a+t*2.6]).difference(front.buffer(.1)).length>.1 for _ in(0,)): continue
            nn=lv(t); nn=nn if g.contains(Point(a+nn*.5)) else -nn; hit=LineString([a,a+nn*30]).intersection(h)
            if not hit.is_empty: out.append((hit.distance(Point(a)),s,a,t,nn))
        return sorted(out,key=lambda q:q[0])
    if n=='MN5':
        K=[q for h in H for q in kandydaci(h,1)]
        if not K: print('brak bramy',k); continue
        dmin=min(q[0] for q in K); K=[q for q in K if q[0]<dmin+.7]; wyb=[K[len(K)//2]] if len(H)==1 else [K[len(K)//2]]
        wyb=[sorted(K,key=lambda q:q[1])[len(K)//2]]
    else:
        h=min(H,key=lambda h:h.distance(Jp)); hr=max(H,key=lambda h:h.distance(Jp)); ax_=un(np.array(hr.centroid.coords[0])-np.array(h.centroid.coords[0])); mr=np.array(h.minimum_rotated_rectangle.exterior.coords); ed=[un(mr[1]-mr[0]),un(mr[2]-mr[1])]; ax_=max(ed+[-e for e in ed],key=lambda e:e@ax_); hc=np.array(h.centroid.coords[0]); bok=[]
        for sg in(1,-1):
            w_=lv(ax_)*sg; y0=max((np.array(q)-hc)@w_ for q in h.exterior.coords); y1=min(LineString([hc+ax_*t,hc+ax_*t+w_*40]).intersection(g).length for t in(-9,0,9,14)); bok.append((y1-y0,w_,y0,y1))
        lu,w_,y0,y1=max(bok,key=lambda q:q[0]); print(k,'luz z boku %.1f / %.1f'%(bok[0][0],bok[1][0]))
        if lu>2.4: b=min(3.,lu-.5); y=y1-.2-b/2; t1=min((np.array(q)-hc)@ax_ for H_ in H if H_ is not h for q in H_.exterior.coords); podj.append(LineString([hc+w_*y-ax_*9,hc+w_*y+ax_*(t1-.1)]).buffer(b/2,cap_style='flat')); podj.append(LineString([hc+w_*(y+b/2)+ax_*(t1-3.6),hc-w_*6+ax_*(t1-3.6)]).buffer(1.5,cap_style='flat'))
        K=sorted(kandydaci(h,2),key=lambda q:q[1]); wyb=[K[len(K)//4],K[3*len(K)//4]] if len(K)>8 else K[:1]
    for d,s,a,t,nn in wyb:
        e=nearest_points(Jp,Point(a))[0]; d0=min(9,e.distance(Point(a))+1)
        bramy.append((k,a,t,nn)); podj.append(LineString([a-nn*d0,a+nn*(d if n=='MN5' else 1)]).buffer(1.9,cap_style='flat'))
print('bramy',len(bramy),'dzialek',len(dz))
podj=unary_union(podj)
C['podworze']=cut(unary_union([C['podworze'],podj]).intersection(S).difference(used).difference(ch).difference(DO.buffer(.02)).difference(BU))
pd=C['podworze']; op=cut(C['opaska'].difference(unary_union([used,ch,pd])),.3)
# --- pasy zieleni przy jezdni; szeroki chodnik (od 3,6 m) dostaje pas zieleni od strony jezdni
wol=unary_union([podj.buffer(.4),unary_union(doj).buffer(.3)]+[Point(N[k]).buffer(13) for k in'PQRS']+[Point(N[k]).buffer(RONDA[k]+11) for k in RONDA])
sz=ch.buffer(-1.75).buffer(1.85); nowy=sz.intersection(Jp.buffer(KR+1.5).difference(Jp.buffer(KR))).difference(wol); nowy=unary_union([q for q in parts(nowy.buffer(-.4).buffer(.4,join_style=2),5)]); ch=cut(ch.difference(nowy))
C['chodnik']=ch.difference(kraw); C['azyl']=refugium.difference(kraw); C['faktura']=cut(unary_union(fakt).intersection(C['chodnik']),.2); C['fakt_azyl']=unary_union(fakt).intersection(C['azyl']); 
used=unary_union([used,ch,pd,op,C['boisko_cz'],C['boisko_n']]); C['opaska']=op
for b in('boisko_cz','boisko_n'): C[b]=C[b].difference(unary_union([Jp,kraw,ch]))
C['obrzeze']=cut(C['obrzeze'].difference(used).difference(unary_union([g for *_,g in dz]).buffer(1)),.2)   # tam, gdzie stoi plot, obrzeze zbedne
used=used.union(C['obrzeze']); C['kraweznik']=snap(kraw)
tr=S.difference(unary_union([used,kraw])).difference(BU.buffer(-.4)).difference(DO.buffer(-.4))
# pas zieleni = trawa miedzy jezdnia a chodnikiem w korytarzu ulicy
kor=Jp.buffer(4.2).intersection(ch.buffer(3.2)).intersection(R1.union(S.difference(P1).intersection(unary_union([l for *_,l in osie]).buffer(12))))
rab=tr.intersection(kor).difference(P1); rab=unary_union([q for q in parts(rab.buffer(-.45).buffer(.45,join_style=2),6)]).intersection(tr); C['rabata']=snap(rab)
las=D['las']; tr=snap(tr.difference(rab)); C['trawa_las']=tr.intersection(las); C['trawa']=tr.difference(las)
# --- os jezdni: P-1b (kreska 2 m, przerwa 4 m, 12 cm)
lk=unary_union(luki)
for a,b,l in osie:
    s=2.
    while s+2<l.length-1:
        q=substring(l,s,s+2).buffer(.06,cap_style='flat'); s+=6
        if not q.intersects(lk): zn.append(q)
C['znaki']=snap(unary_union([unary_union(zn).difference(DW),P10,unary_union(zn13)]).intersection(C['jezdnia'].buffer(-.05)))
cov=unary_union([v for k,v in C.items() if k not in('znaki','faktura','fakt_azyl')]).union(BU).union(DO); ks=[k for k in C if k not in('znaki','faktura','fakt_azyl')]
print('dziury',round(S.difference(cov.buffer(.02)).area,1),'nakladki',[(a,b,round(C[a].intersection(C[b]).area,1)) for i,a in enumerate(ks) for b in ks[:i] if C[a].intersection(C[b]).area>.5])
print({k:round(g.area) for k,g in C.items()}); print('ronda',len(RONDA),'przejscia',len(przej),'z azylem',sum(i for _,_,i,_ in przej),[(k) for l,r,i,k in przej if not i])
print('jezdnia na dzialkach budowlanych',round(Jp.intersection(P1).area,1),'chodnik',round(ch.intersection(P1).area,1))
D3=dict(D); D3.update(C=C,ruch=dict(osie=osie,N=N,RONDA=RONDA,przej=przej,znP=znP,Jp=Jp,dz=dz,bramy=bramy,wol=wol,las=las)); pickle.dump(D3,open('ulice3.pkl','wb'))
if __name__=='__main__':
    from rys import rys
    kol=dict(trawa=(200,215,165),trawa_las=(110,150,90),jezdnia=(95,97,100),pierscien=(200,150,110),wyspa=(230,230,120),chodnik=(235,190,150),podworze=(215,170,120),opaska=(200,200,230),obrzeze=(150,110,70),boisko_cz=(200,90,80),boisko_n=(80,140,200),rabata=(90,170,60),azyl=(235,190,150),kraweznik=(250,250,250),faktura=(240,200,40),znaki=(255,255,255))
    A=[(C[k],kol[k]) for k in kol]+[(BU,(170,170,180)),(DO,(190,120,100))]; li=[(g,(220,0,0),1) for *_,g in D['road']]
    rys(A,li,'s1.png',(-60,-320,140,-60),6); rys(A,li,'s2.png',(60,-400,390,-130),5); rys(A,li,'s3.png',(-360,-110,-170,240),4); rys(A,li,'s4.png',(-260,-190,30,70),5); rys(A,li,'s5.png',(30,-155,100,-85),18)
