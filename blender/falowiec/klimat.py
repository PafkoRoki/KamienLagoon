import json,numpy as np,math
h=json.load(open('klimat.json'))['hourly']; ws,wd,t,dni,dhi=(np.array([np.nan if v is None else v for v in h[k]],float) for k in('wind_speed_10m','wind_direction_10m','temperature_2m','direct_normal_irradiance','diffuse_radiation'))
tm=np.array(h['time'],'datetime64[h]'); mo=tm.astype('datetime64[M]').astype(int)%12+1; doy=(tm.astype('datetime64[D]')-tm.astype('datetime64[Y]')).astype(int)+1; hr=tm.astype(int)%24
s=((wd+11.25)//22.5%16).astype(int); N='N NNE NE ENE E ESE SE SSE S SSW SW WSW W WNW NW NNW'.split()
def roza(m,v=0): c=np.array([((s==i)&m&(ws>=v)).sum() for i in range(16)]); return c/m.sum()*100
al=np.ones(len(ws),bool); ze=np.isin(mo,(10,11,12,1,2,3)); la=np.isin(mo,(5,6,7,8,9))&(hr>7)&(hr<20)
for n,m,v in(('rok',al,0),('silny>8',al,8),('lato dzien',la,0),('zima',ze,0)): r=roza(m,v); print(n,' '.join('%s %.1f'%q for q in zip(N,r)))
print('srednia',np.nanmean(ws),'max',np.nanmax(ws),'silny% ',(ws>=8).mean()*100)
# slonce (srodek godziny, dane = srednia z poprzedniej)
la0,lo=math.radians(53.97),14.79; B=2*np.pi*(doy-81)/364; E=9.87*np.sin(2*B)-7.53*np.cos(B)-1.5*np.sin(B); de=np.radians(23.45*np.sin(2*np.pi*(284+doy)/365)); H=np.radians(15*(hr-.5+lo/15+E/60-12))
alt=np.arcsin(np.sin(la0)*np.sin(de)+np.cos(la0)*np.cos(de)*np.cos(H)); az=np.degrees(np.arctan2(np.sin(H),np.cos(H)*np.sin(la0)-np.tan(de)*np.cos(la0)))+180
Y=10; dn=np.where(alt>.03,dni,0)
def pion(a,m,): return (np.nansum((dn*np.cos(alt)*np.maximum(0,np.cos(np.radians(az-a))))[m])+.5*np.nansum(dhi[m]))/1000/Y
lt=np.isin(mo,(5,6,7,8,9)); zi=np.isin(mo,(10,11,12,1,2,3,4))
A=np.arange(0,360,15); T=[(a,pion(a,al),pion(a,lt),pion(a,zi)) for a in A]
for q in T: print('elewacja %3d rok %4.0f lato %4.0f zima %4.0f'%q)
np.savez('klimat.npz',rok=roza(al),silny=roza(al,8),lato=roza(la),A=A,T=np.array(T),alt=alt,az=az%360,dn=dn,mo=mo,dhi=dhi)
