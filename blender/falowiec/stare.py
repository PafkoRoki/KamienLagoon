import pickle,json,shapely,shapely.ops
g=pickle.load(open('fal/geo.pkl','rb'))
def f(x,b): y=shapely.ops.unary_union(x).buffer(b); return [[list(p) for p in q.exterior.coords[:-1]] for q in getattr(y,'geoms',[y])]
json.dump(dict(stary=f([g['stary']],1.8),nowy=f(g['cok'],3)),open('fal/stare.json','w'))
