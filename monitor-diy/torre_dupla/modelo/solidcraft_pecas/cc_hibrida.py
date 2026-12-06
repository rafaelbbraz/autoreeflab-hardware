# conta híbrida do cilindro da câmara: parede em C exata + detalhes por integração local fina (h = 0,005)
import numpy as np, math
pol=lambda r,a:(r*math.cos(math.radians(a)),r*math.sin(math.radians(a)))
parede=240/360*math.pi*(100**2-97**2)*147.5
h=0.005
def janela(cx,cy,w):
    xs=np.arange(cx-w+h/2,cx+w,h); ys=np.arange(cy-w+h/2,cy+w,h); X,Y=np.meshgrid(xs,ys,indexing='ij'); return X,Y
def na_parede(X,Y):
    R=np.hypot(X,Y); A=np.degrees(np.arctan2(Y,X)); A=np.where(A<-90,A+360,A); return (R>=97)&(R<=100)&(A>=-30)&(A<=210)
extra=0
for a in [-15,15,60,120,165,195]:           # pé Ø9 × 8, menos o que já é parede; inserto Ø4 (6,99 dentro do pé)
    cx,cy=pol(93,a); X,Y=janela(cx,cy,5); pe=np.hypot(X-cx,Y-cy)<=4.5
    extra+=np.count_nonzero(pe&~na_parede(X,Y))*h*h*8 - math.pi*4*6.99
for a in [-11.8,31.4,132.4,190]:              # ressalto: cilindro Ø8 × 8 + mísula (loft Ø1 → Ø8 em 6), menos a parede; inserto Ø4 × 7
    cx,cy=pol(95,a); X,Y=janela(cx,cy,6); w=na_parede(X,Y)
    extra+=np.count_nonzero((np.hypot(X-cx,Y-cy)<=4)&~w)*h*h*8 - math.pi*4*7
    c0=pol(98.5,a); n=60
    for i in range(n):
        t=(i+0.5)/n; c=(c0[0]+t*(cx-c0[0]),c0[1]+t*(cy-c0[1])); r=0.5+3.5*t
        extra+=np.count_nonzero((np.hypot(X-c[0],Y-c[1])<=r)&~w)*h*h*(6/n)
for s in (-1,1):                              # fendas 3,2 × 8 × 1,6 (z 20 e 70) através da parede
    X,Y=janela(s*5,98.5,4.5); f=(np.abs(X-s*5)<=1.6)&(Y>=94.5)&(Y<=102.5)
    extra-=2*np.count_nonzero(f&na_parede(X,Y))*h*h*1.6
print("parede exata",round(parede,2),"detalhes",round(extra,2),"total",round(parede+extra,2))
