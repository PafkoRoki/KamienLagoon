import os,json,sys,urllib.request,urllib.parse,urllib.error
class R_:
    def __init__(s,c,h,b): s.status_code=c; s.headers={k.lower():v for k,v in h.items()}; s.content=b; s.ok=c<400; s.text=b.decode('utf8','ignore')
class requests:
    @staticmethod
    def get(u,params=None,data=None,headers={},timeout=60):
        q=urllib.request.Request(u+('?'+urllib.parse.urlencode(params) if params else ''),data=urllib.parse.urlencode(data).encode() if data else None,headers=dict({'User-Agent':'KamienLagoon-model'},**headers))
        try:
            with urllib.request.urlopen(q,timeout=timeout) as r: return R_(r.status,r.headers,r.read())
        except urllib.error.HTTPError as e: return R_(e.code,e.headers,e.read())
    post=staticmethod(lambda u,**k: requests.get(u,**k))
D=os.path.dirname(os.path.abspath(__file__))+'/okolica/'
E0,N0=222950,687925; R=1000
b=(E0-R,N0-R,E0+R,N0+R)
u='https://mapy.geoportal.gov.pl/wss/service/PZGIK/%s/GRID1/WCS/%s'
def cap(p,n):
    r=requests.get(u%(p,n),params=dict(SERVICE='WCS',REQUEST='GetCapabilities',VERSION='2.0.1'),timeout=60); import re
    return re.findall(r'CoverageId>([^<]+)',r.text)
for p,n,o in(('NMT','DigitalTerrainModelFormatTIFF','nmt'),('NMPT','DigitalSurfaceModel','nmpt')):
    ids=cap(p,n); print(o,ids)
    for i in ids:
        if os.path.exists(D+o+'.tif'): break
        for ax in(('x','y'),('E','N'),('X','Y')):
            r=requests.get(u%(p,n),params=[('SERVICE','WCS'),('REQUEST','GetCoverage'),('VERSION','2.0.1'),('COVERAGEID',i),('FORMAT','image/tiff'),('SUBSET','%s(%d,%d)'%(ax[0],b[0],b[2])),('SUBSET','%s(%d,%d)'%(ax[1],b[1],b[3]))],timeout=180)
            print(i,ax,r.status_code,r.headers.get('content-type'),len(r.content),r.content[:200] if len(r.content)<3000 else '')
            if 'tif' in r.headers.get('content-type',''): open(D+o+'.tif','wb').write(r.content); break
r=requests.get('https://mapy.geoportal.gov.pl/wss/service/PZGIK/ORTO/WMS/StandardResolution',params=dict(SERVICE='WMS',REQUEST='GetMap',VERSION='1.1.1',LAYERS='Raster',STYLES='',SRS='EPSG:2180',BBOX='%d,%d,%d,%d'%b,WIDTH=4000,HEIGHT=4000,FORMAT='image/jpeg'),timeout=180); print(r.status_code,r.headers.get('content-type'),len(r.content)); open(D+'orto.jpg','wb').write(r.content)
from pyproj import Transformer
t=Transformer.from_crs(2180,4326,always_xy=True); q=[t.transform(x,y) for x in(b[0],b[2]) for y in(b[1],b[3])]
bb='%f,%f,%f,%f'%(min(a[1] for a in q),min(a[0] for a in q),max(a[1] for a in q),max(a[0] for a in q))
for h in('https://overpass-api.de/api/interpreter','https://overpass.kumi.systems/api/interpreter'):
    try:
        r=requests.post(h,data=dict(data='[out:json][timeout:90];(way["building"](%s);relation["building"](%s););out geom tags;'%(bb,bb)),headers={'User-Agent':'KamienLagoon-model'},timeout=120); print(h,r.status_code,len(r.content))
        if r.ok: open(D+'osm.json','w',encoding='utf8').write(r.text); break
    except Exception as e: print(e)
