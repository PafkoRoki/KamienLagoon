import re,json,os
from pyproj import Transformer
from shapely.geometry import Polygon,MultiPolygon
from shapely.ops import unary_union
R=r'E:\RDB.page\1.00 WEB PAFKO\KamienLagoon\src\data'
T=Transformer.from_crs(4326,2180,always_xy=True)
def load(n):
    s=open(os.path.join(R,n+'.js'),encoding='utf-8').read(); out=[]
    for m in re.finditer(r'properties:\s*\{(.*?)\}.*?coordinates:\s*\[\[(.*?)\]\s*\]',s,re.S):
        pr=dict(re.findall(r'(\w+):\s*"([^"]*)"',m[1])); pts=[T.transform(float(a),float(b)) for a,b in re.findall(r'\[?\s*(1\d\.\d+),\s*(5\d\.\d+)',m[2])]
        out.append((pr,Polygon(pts).buffer(0)))
    return out
