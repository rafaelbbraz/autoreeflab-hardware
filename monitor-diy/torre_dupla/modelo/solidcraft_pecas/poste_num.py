# conta independente do poste fixo (integração numérica, grade de 0,01 no plano)
import numpy as np, math
h=0.01; xs=np.arange(-27+h/2,27,h); ys=np.arange(-30+h/2,20,h); X,Y=np.meshgrid(xs,ys,indexing='ij'); R=np.hypot(X,Y)
pol=lambda r,a:(r*math.cos(math.radians(a)),r*math.sin(math.radians(a)))
tubo=(R<=21); ore=np.zeros_like(X,bool); fur=np.zeros_like(X,bool)
for a in [-30,150,270]:
    (x0,y0),(x1,y1)=pol(13,a),pol(25,a); dx,dy=x1-x0,y1-y0; L2=dx*dx+dy*dy
    t=np.clip(((X-x0)*dx+(Y-y0)*dy)/L2,0,1); ore|=np.hypot(X-(x0+t*dx),Y-(y0+t*dy))<=4.5
    fur|=np.hypot(X-x1,Y-y1)<=1.7
dentro=R<18; ent=(X>=-9.5)&(X<=20.5)&(Y>=4)&(Y<=24)
fen=np.zeros_like(X,bool)
for s in (-1,1):
    a=math.radians(-90+s*30); u=X*math.cos(a)+Y*math.sin(a); v=-X*math.sin(a)+Y*math.cos(a); fen|=(u>=16.5)&(u<=22.5)&(np.abs(v)<=1.6)
V=0
for z0,z1 in [(6,9),(9,9.7),(9.7,11.3),(11.3,13.5)]:
    zc=(z0+z1)/2; sol=tubo|(ore&(zc<9)); sol&=~dentro; sol&=~ent
    if 9.7<zc<11.3: sol&=~fen
    if zc<9: sol&=~fur
    V+=np.count_nonzero(sol)*h*h*(z1-z0)
esc=3*(math.pi*1.75/12*(6.9**2+6.9*3.4+3.4**2)-math.pi*1.7**2*1.75)   # sobra do cone dos escareados acima do furo
print("conta numérica",round(V-esc,2))
