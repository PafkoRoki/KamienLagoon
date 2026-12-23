import urllib.request,numpy as np,pickle,json,shapely
from shapely import wkt,affinity
from PIL import Image,ImageDraw
from scipy import ndimage as ndi
seen={}
for x,y in [(-215,262),(-100,145),(50,20),(136,-50),(152,-76),(120,-40),(125,-80),(150,-110),(190,-160),(300,-219),(450,-292),(600,-360),(-213,300),(-213,600),(-201,440)]:
    u=f'https://uldk.gugik.gov.pl/?request=GetParcelByXY&xy={x+222950},{y+687925},2180&result=id,geom_wkt&srid=2180'
    r=urllib.request.urlopen(u,timeout=30).read().decode().strip().split('\n')
    if r[0].startswith('0') and '|' in r[1]:
        i,g=r[1].split('|'); g=affinity.translate(wkt.loads(g.split(';')[-1]),-222950,-687925); print((x,y),i,round(g.area)); seen[i]=g
    else: print((x,y),r)
pickle.dump(seen,open('zol_dz.pkl','wb'))
T=np.load('teren.npy'); H=T-ndi.gaussian_filter(T,8); a=np.clip(128+H*160,0,255).astype('uint8'); s=2
im=Image.fromarray(a).resize((2800,2700),Image.BICUBIC).convert('RGB'); d=ImageDraw.Draw(im); P=lambda c:[((x+700)*s,(675-y)*s) for x,y in c]
for g in seen.values():
    if g.area<60000: d.line(P(g.exterior.coords),fill='cyan')
D=pickle.load(open('ulice2.pkl','rb')); d.line(P(D['S'].exterior.coords),fill='red')
im.crop((900,750,1900,1750)).resize((1400,1400)).save('zol3.png'); im.crop((1600,1450,2800,2200)).save('zol4.png')
