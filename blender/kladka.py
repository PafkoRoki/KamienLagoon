# Istniejaca kladka do Kamienia Pomorskiego: usuwa jej plaski slad z tekstur (model 3D kladki powstaje w model2.py)
# Uruchamiac raz, po uklad2.py. Os kladki odczytana z ortofotomapy GUGiK: x = .18744*y - 27.418
import numpy as np
from PIL import Image,ImageDraw,ImageFilter
S=2; ax=lambda y:.18744*y-27.418; px=lambda x,y:((x+700)*S,(675-y)*S)
for n in ('tex_obecny','tex_projekt'):
    im=Image.open(n+'_przed.png').convert('RGB'); a=np.asarray(im); d=int(11*S); src=Image.fromarray(np.roll(a,-d,1))
    m=Image.new('L',im.size,0); ImageDraw.Draw(m).polygon([px(ax(y)+o,y) for y,o in((-387,-2.2),(-387,3.4),(-676,3.4),(-676,-2.2))],fill=255)
    im.paste(src,(0,0),m.filter(ImageFilter.GaussianBlur(1.2)))
    if n=='tex_projekt':   # dojscie od kladki przez przerwe w budynku
        ImageDraw.Draw(im).polygon([px(ax(y)+o,y) for y,o in((-353,-1.3),(-353,1.3),(-389,1.3),(-389,-1.3))],fill=(218,212,200))
    im.save(n+'.png')
