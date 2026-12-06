# conta independente do cilindro da câmara: integração numérica (grade de 0,04 no plano, camadas em z; mísula em fatias de 0,05)
import numpy as np, math
import sys; h=float(sys.argv[1]) if len(sys.argv)>1 else 0.04; xs=np.arange(-100+h/2,100,h); ys=np.arange(-50+h/2,100,h); X,Y=np.meshgrid(xs,ys,indexing='ij')
R=np.hypot(X,Y); A=np.degrees(np.arctan2(Y,X)); A=np.where(A<-90,A+360,A)
pol=lambda r,a:(r*math.cos(math.radians(a)),r*math.sin(math.radians(a)))
par=(R>=97)&(R<=100)&(A>=-30)&(A<=210)
PE=[pol(93,a) for a in [-15,15,60,120,165,195]]; GA=[-11.8,31.4,132.4,190]
pe=np.zeros_like(X,bool); ipe=np.zeros_like(X,bool)
for x,y in PE: d=np.hypot(X-x,Y-y); pe|=d<=4.5; ipe|=d<=2
ig=np.zeros_like(X,bool)
for a in GA: x,y=pol(95,a); ig|=np.hypot(X-x,Y-y)<=2
fen=np.zeros_like(X,bool)
for s in (-1,1): fen|=(np.abs(X-s*5)<=1.6)&(Y>=94.5)&(Y<=102.5)
def disco(z):
    m=np.zeros_like(X,bool)
    for a in GA:
        if z>=111.5: c=pol(95,a); r=4
        else: t=(z-105.5)/6; c0=pol(98.5,a); c1=pol(95,a); c=(c0[0]+t*(c1[0]-c0[0]),c0[1]+t*(c1[1]-c0[1])); r=0.5+t*3.5
        m|=np.hypot(X-c[0],Y-c[1])<=r
    return m
V=0
cam=[(-28,-21.01),(-21.01,-20),(-20,19.2),(19.2,20.8),(20.8,69.2),(69.2,70.8),(70.8,105.5)]+[(105.5+i*0.05,105.55+i*0.05) for i in range(120)]+[(111.5,112.5),(112.5,119.5)]
for z0,z1 in cam:
    zc=(z0+z1)/2; sol=par.copy()
    if zc<-20: sol|=pe
    if zc>105.5: sol|=disco(zc)
    if zc<-21.01: sol&=~ipe
    if zc>112.5: sol&=~ig
    if 19.2<zc<20.8 or 69.2<zc<70.8: sol&=~fen
    V+=np.count_nonzero(sol)*h*h*(z1-z0)
print("conta numérica",round(V,1))
