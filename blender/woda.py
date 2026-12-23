# Woda: usuwa z terenu pas "ladu" pod kladka, liczy odleglosc od brzegu (glebia koloru) i mape fal. Uruchamiac po uklad.py, przed model2.py
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
T=np.load('teren_przed.npy'); H,W=T.shape
for r in range(H):
    y=675-r-.5; c=.18744*y-27.418+700
    if y>-448: continue
    ref=T[r,min(W-1,int(c+13))]
    if ref<0:
        a=int(c-(7 if y>-604 else 2)); T[r,a:int(c+8)]=np.minimum(T[r,a:int(c+8)],ref)
np.save('teren.npy',T)
sd=ndi.gaussian_filter(ndi.distance_transform_edt(T<0),1.5)
Image.fromarray((255*np.sqrt(np.clip(sd/80,0,1))).astype('uint8')).resize((700,675),Image.LANCZOS).save('woda-glebia.webp',quality=90,method=6)
# powtarzalna mapa normalnych: losowe fale o przewadze jednego kierunku wiatru
N=512; rng=np.random.default_rng(7); k=np.fft.fftfreq(N)*N; KX,KY=np.meshgrid(k,k); K=np.hypot(KX,KY); K[0,0]=1
cosw=(KX*.8+KY*.6)/K; A=np.where((K>3)&(K<110),K**-2.1,0)*(.25+.75*cosw**2)
h=np.real(np.fft.ifft2(np.fft.fft2(rng.normal(size=(N,N)))*A)); gx=np.roll(h,-1,1)-np.roll(h,1,1); gy=np.roll(h,-1,0)-np.roll(h,1,0); s=np.std([gx,gy]); gx=gx/s*.3; gy=gy/s*.3
n=np.dstack([-gx,-gy,np.ones_like(h)]); n/=np.linalg.norm(n,axis=2,keepdims=True)
Image.fromarray(((n*.5+.5)*255).astype('uint8')).save('woda-fale.webp',quality=82,method=6)
