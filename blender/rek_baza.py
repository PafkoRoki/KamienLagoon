import pickle,json,math,numpy as np,shapely
from shapely.geometry import Point,LineString,Polygon,box
from shapely.ops import unary_union
from shapely import affinity
D=pickle.load(open('ulice3.pkl','rb'));C=D['C'];Q=D['ruch'];Jp=Q['Jp'];BU=D['BU'];las=D['las']
R1=unary_union([g for *_,g in D['road']]).buffer(.05); ul=Jp.union(R1)
f=lambda g:[q for q in getattr(g,'geoms',[g]) if q.geom_type=='Polygon' and q.area>1]
w=unary_union([C['trawa'],C['trawa_las'],C['boisko_cz'],C['boisko_n']]).buffer(.3).buffer(-.3).difference(unary_union([g for *_,g in Q['dz']]))
zw=sorted(f(w.buffer(-4).buffer(4)),key=lambda q:-q.area)
def przy(x,y): return min(zw,key=lambda q:q.distance(Point(x,y)))
T=dict(sport=przy(-55,-45),dziedz=przy(-60,-200),park=przy(-60,-300),las=przy(0,60),skwer=przy(25,-108))
rdz={k:g.difference(ul.buffer(10)).difference(BU.buffer(10)) for k,g in T.items()}
if __name__=='__main__':
    for k in T:
        print(k,'teren',round(T[k].area),'poza lasem',round(T[k].difference(las).area),'rdzen 10 m',round(rdz[k].area),'poza lasem',round(rdz[k].difference(las).area),[ (round(q.area),[round(v) for v in q.bounds]) for q in f(rdz[k].difference(las))][:5])
    for b in('boisko_cz','boisko_n'):
        for q in f(C[b]): print(b,round(q.area),'do jezdni %.1f'%q.distance(Jp),'do budynku %.1f'%q.distance(BU),'w lesie %d%%'%(100*q.intersection(las).area/q.area))
    from rys import rys
    rys([(C['trawa'],(200,215,165)),(C['trawa_las'],(110,150,90)),(C['jezdnia'],(95,97,100)),(C['chodnik'],(235,190,150)),(BU,(170,170,180)),(C['boisko_cz'],(200,90,80)),(C['boisko_n'],(80,140,200))]+[(rdz[k].difference(las),(250,210,60)) for k in T],[(las,(0,80,0),2)],'w1.png',(-200,-350,100,80),4)
