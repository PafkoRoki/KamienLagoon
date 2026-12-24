# Rysunek planu miejscowego (zalacznik nr 1) wpasowany w mape strony (EPSG:3857) + strefy jako GeoJSON
import json,sys,numpy as np
from zones import M,B0,Z
from pyproj import Transformer; from scipy import ndimage as ndi
from PIL import Image,ImageDraw
R=sys.argv[1]; W=Transformer.from_crs(2180,3857,always_xy=True); I=Transformer.from_crs(3857,2180,always_xy=True); G=Transformer.from_crs(2180,4326,always_xy=True); G3=Transformer.from_crs(3857,4326,always_xy=True)
im=Image.open('rys_full.png').convert('L'); w,h=im.size
# napis zalacznika nachodzi na rysunek: usuniety, przecieta linia strefy odtworzona
d_=ImageDraw.Draw(im); d_.polygon([(577,1382),(612,1382),(612,1422),(577,1422)],fill=255); d_.rectangle((430,1410,536,1422),fill=255); d_.line([(565,1365),(659,1427)],fill=30,width=2)
OB=[(105,95),(170,115),(225,85),(350,110),(358,40),(445,40),(450,380),(620,515),(930,790),(1062,925),(1115,1040),(1180,1075),(1470,1200),(1478,1262),(1400,1290),(1405,1330),(1312,1490),(1235,1450),(960,1398),(830,1432),(720,1488),(615,1465),(535,1424),(500,1370),(462,1290),(370,1185),(250,1178),(128,1070),(170,990),(130,900),(95,860),(112,800),(65,795),(8,480),(90,425),(105,335),(82,300)]
ma=Image.new('L',(w,h),0); ImageDraw.Draw(ma).polygon(OB,fill=255); a=(255-np.asarray(im,float))*(np.asarray(ma)>0)
p=np.array([W.transform(*(np.array([x,y,1])@M+B0)) for x,y in OB]); x0,y0=p.min(0); x1,y1=p.max(0); nw=2600; sk=(x1-x0)/nw; nh=round((y1-y0)/sk)
X,Y=np.meshgrid(x0+(np.arange(nw)+.5)*sk,y1-(np.arange(nh)+.5)*sk); E,N=I.transform(X.ravel(),Y.ravel()); Li=np.linalg.inv(M[:2]); q=(np.c_[E,N]-B0-M[2])@Li
A=np.clip(ndi.map_coordinates(a,[q[:,1]-.0,q[:,0]-.0],order=3),0,255).reshape(nh,nw); A=np.clip((A-14)*1.12,0,255)
o=np.zeros((nh,nw,4),'uint8'); o[...,:3]=(16,42,50); o[...,3]=A; Image.fromarray(o).save(R+'/src/assets/map/plan-miejscowy.webp',quality=70,alpha_quality=70,method=6,exact=True)
b0=G3.transform(x0,y0); b1=G3.transform(x1,y1); SC=json.load(open('scena_nowa.json')); T=lambda P:[[round(v,7) for v in G.transform(x+222950,y+687925)] for x,y in P]
json.dump(dict(bounds=[[round(b0[1],7),round(b0[0],7)],[round(b1[1],7),round(b1[0],7)]],zones=dict(type='FeatureCollection',features=[dict(type='Feature',properties=dict(id=z['id']),geometry=dict(type='Polygon',coordinates=[T(z['poly']+[z['poly'][0]])])) for z in SC['zones']])),open(R+'/src/data/planZones.json','w')); print(nw,nh)
