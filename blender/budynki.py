# Dane budynkow do zaznaczania na stronie: numer, rodzaj, kondygnacje, wysokosc, powierzchnie, panele elewacji i proste bryly do trafiania kursorem -> budynki.json
import json,pickle,numpy as np
from shapely.geometry import *; from shapely.ops import unary_union
SC=json.load(open('scena2.json')); FA=json.load(open('fasady.json')); F=pickle.load(open('fal/geo.pkl','rb')); T=np.load('teren.npy'); B=SC['buildings']; n=len(B)
P1=lambda p:Polygon(p).buffer(0); czesci=lambda g:[q for q in getattr(g,'geoms',[g]) if q.geom_type=='Polygon' and q.area>1]
grunt=lambda g:float(np.median([T[min(1349,int(675-y)),int(x+700)] for x,y in g.exterior.coords]))
S=[[unary_union([P1(p) for p in f['slab']]) for f in b['floors']] for b in B]; zak=sorted((int(k),v) for k,v in FA['zak'].items()); kon=dict(zip([k for k,_ in zak],[v for _,v in zak[1:]]+[FA['pan']])); zak=dict(zak); o=[]
wsp=[i for i,b in enumerate(B) if b['name'] in('garaz','podium')]
def bryly(L):                                            # sasiednie kondygnacje o tym samym obrysie w jednej bryle
    r=[]
    for g,z0,z1 in L:
        if r and abs(r[-1][0].area-g.area)<1: r[-1][2]=z1
        else: r.append([g,z0,z1])
    return [dict(poly=[[round(x,1),round(y,1)] for x,y in q.simplify(.4).exterior.coords[:-1]],z=[round(z0,1),round(z1,1)]) for g,z0,z1 in r for q in czesci(g)]
for i,b in enumerate(B):
    f=b['floors']; d=dict(id=i,zone=b['zone'],type=b['name'])
    if i==75: L=[(g,F['Z'][k+1],F['Z'][k+2]) for k,g in enumerate(F['pietra'])]; L=[(unary_union(F['cok']),0,F['Z'][1])]+L; ck=unary_union(F['cok']); d.update(floors=1+len(F['pietra']),area=ck.union(F['pietra'][0]).area,total=ck.area+sum(g.area for g in F['pietra'])); z0=f[0]['z0']; print('falowiec Z',F['Z'],[round(g.area) for g in F['pietra']],'cok',sum(g.area for g in F['cok'])); z1=F['Z'][-1]
    else:
        L=[(s,x['z0'] if k else (b['lo'] if b['lo'] is not None else x['z0']-.2),x['z1']) for k,(s,x) in enumerate(zip(S[i],f))]; a,w=FA['pole'][str(i)]; d.update(floors=len(f),area=S[i][0].area,total=a-w,panels=[zak[i],kon[i]]); z0,z1=f[0]['z0'],f[-1]['z1']
        if z0>3.5: j=max(wsp,key=lambda j:S[j][0].intersection(S[i][0]).area); assert S[j][0].intersection(S[i][0]).area>50; d['over']=B[j]['name']; z0=B[j]['floors'][0]['z0']
    d.update(height=round(z1-z0),solids=bryly(L)); o.append(d)
for i,h in enumerate(SC['houses']):
    g=max(czesci(unary_union([P1([q[:2] for q in p]) for m,p in h['faces'] if Polygon([q[:2] for q in p]).area>.5]).buffer(.01)),key=lambda q:q.area); z=max(q[2] for m,p in h['faces'] for q in p); G=grunt(g); d=dict(id=n+i,zone=h['zone'],type='dom' if h['zone']=='5MN' else 'zagroda',area=g.area,height=round(z-G)); print(d,round(G,2)); o.append(d)
for d in o:
    for k in('area','total'):
        if k in d: d[k]=int(round(d[k],-1))
    d['x']=np.mean([p[0] for s in d['solids'] for p in s['poly']]) if 'solids' in d else np.mean([q[0] for m,p in SC['houses'][d['id']-n]['faces'] for q in p])
w={'garaz':2,'podium':2,'parking':0}                     # numer w strefie: z zachodu na wschod, garaze i podia na koncu
for z in {d['zone'] for d in o}:
    for k,d in enumerate(sorted((d for d in o if d['zone']==z),key=lambda d:(w.get(d['type'],0),d['x']))): d['number']='%s.%d'%(z[0],k+1)
for d in o: del d['x']
o.sort(key=lambda d:tuple(map(int,d['number'].split('.')))); json.dump(o,open('budynki.json','w'),separators=(',',':'))
for d in o: print({k:v for k,v in d.items() if k!='solids'},len(d.get('solids',[])))
