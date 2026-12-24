import numpy as np
def wyspy(me):
    n=len(me.vertices); e=np.zeros(len(me.edges)*2,int); me.edges.foreach_get('vertices',e); e=e.reshape(-1,2); l=np.arange(n)
    while True:
        m=np.minimum(l[e[:,0]],l[e[:,1]]); q=l.copy(); np.minimum.at(q,e[:,0],m); np.minimum.at(q,e[:,1],m)
        if (q==l).all(): return l
        l=q
