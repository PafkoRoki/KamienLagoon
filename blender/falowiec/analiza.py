import json,numpy as np; from PIL import Image,ImageDraw,ImageFont
hi=json.load(open('mapa.json'))['k'][1]; a,b=[Image.open('fal/%s_ogrod.png'%n).convert('RGB') for n in('an','w')]; m=Image.new('RGB',(1500,2250),(243,243,241)); d=ImageDraw.Draw(m); F=lambda s,w='':ImageFont.truetype('C:/Windows/Fonts/segoeui%s.ttf'%w,s); nv=(16,42,50); g=(52,82,91)
d.text((40,22),'Im dłużej świeci słońce, tym gęstsze panele',font=F(42,'b'),fill=nv); d.text((40,84),'Średnia liczba godzin słońca na dobę na ścianach, kwiecień–wrzesień, z cieniem sąsiednich budynków',font=F(22),fill=g)
m.paste(a,(0,140)); m.paste(b,(0,1250)); R=[(0,(.03,.12,.42)),(.35,(.07,.5,.62)),(.6,(.95,.8,.2)),(.8,(.93,.4,.05)),(1,(.7,.04,.03))]
for x in range(500): k=[np.interp(x/500,[r[0] for r in R],[r[1][c] for r in R])**(1/2.2) for c in range(3)]; d.line([(40+x,1158),(40+x,1182)],fill=tuple(int(255*v) for v in k))
for t,s in((0,'0 h'),(.5,'%.0f h'%(hi/2)),(1,'%.0f h i więcej'%hi)): d.text((40+500*t,1188),s,font=F(20),fill=g)
d.text((760,1160),'Poniżej: panele rozmieszczone według tej mapy',font=F(24,'b'),fill=nv); m.save('fal/analiza.png')
