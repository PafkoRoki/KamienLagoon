import pickle,sys
from PIL import Image,ImageDraw
def rys(cl,linie,fn,b=(-460,-400,520,420),S=2):
    x0,y0,x1,y1=b; im=Image.new('RGB',(int((x1-x0)*S),int((y1-y0)*S)),(235,240,225)); d=ImageDraw.Draw(im); q=lambda P:[((x-x0)*S,(y1-y)*S) for x,y in P]
    for g,c in cl:
        for a in (g.geoms if hasattr(g,'geoms') else [g]):
            if a.geom_type!='Polygon' or a.is_empty: continue
            m=Image.new('L',im.size,0); e=ImageDraw.Draw(m); e.polygon(q(a.exterior.coords),fill=255); [e.polygon(q(i.coords),fill=0) for i in a.interiors]; im.paste(c,(0,0),m)
    d=ImageDraw.Draw(im)
    for g,c,wd in linie:
        for a in (g.geoms if hasattr(g,'geoms') else [g]):
            if a.geom_type=='Polygon': [d.line(q(r.coords),fill=c,width=wd) for r in [a.exterior]+list(a.interiors)]
    im.save(fn)
if __name__=='__main__':
    D=pickle.load(open('ulice1.pkl','rb')); G=D['G']
    rys([(G['plac'],(180,180,180)),(G['chodnik'],(235,170,120)),(G['jezdnia'],(90,90,95)),(G['pierscien'],(245,225,120)),(G['boisko_cz'],(200,90,80)),(G['boisko_n'],(80,140,200))],[(D['S'],(0,0,0),2)]+[(g,(0,120,0),1) for _,g in D['plots']]+[(g,(220,0,0),2) for _,g in D['road']],'u1.png')
