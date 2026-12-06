# conta independente da moldura da porta (integração numérica, grade de 0,02 no plano, camadas em z)
import numpy as np, math
h=0.02; xs=np.arange(-107+h/2,107,h); ys=np.arange(-196+h/2,-159.5,h); X,Y=np.meshgrid(xs,ys,indexing='ij')
R=np.hypot(X,Y); A=np.degrees(np.arctan2(Y,X))
sec=lambda a0,a1,ri,re:(R>=ri)&(R<=re)&(A>=a0)&(A<=a1)
mold=sec(-123,-57,191.6,195.4); jan=sec(-118,-61,191,196); reb=sec(-119.7,-60,191,194.4)
E=(-102.539,-164.097); dob=np.hypot(X-E[0],Y-E[1])<=4; pino=np.hypot(X-E[0],Y-E[1])<=1.6
def ret(c,w,l,a):
    ca,sa=math.cos(math.radians(a)),math.sin(math.radians(a)); u=(X-c[0])*ca+(Y-c[1])*sa; v=-(X-c[0])*sa+(Y-c[1])*ca
    return (np.abs(u)<=w/2)&(np.abs(v)<=l/2)
pol=lambda r,a:(r*math.cos(math.radians(a)),r*math.sin(math.radians(a)))
pux=ret(pol(195,-61),5,8,-57)
im=np.zeros_like(X,bool); d=(math.cos(math.radians(-58.3)),math.sin(math.radians(-58.3)))
u=X*d[0]+Y*d[1]; v=-X*d[1]+Y*d[0]
cil_ima=(u>=191.2)&(u<=193.7)   # cilindro radial Ø4,2: em cada camada, a faixa |v| e |z − zc| ≤ 2,1 (tratada abaixo)
cam=sorted(set([175,178.8,181,183,219,223,269,309,311,313.2,317]+[208,212,278,282]))
V=0
for i in range(len(cam)-1):
    z0,z1=cam[i],cam[i+1]; n=max(1,int(round((z1-z0)/0.1))) if (219<=z0<223 or 207.9<z0<212.1 or 277.9<z0<282.1) else 1
    for k in range(n):
        a,b=z0+(z1-z0)*k/n, z0+(z1-z0)*(k+1)/n; zc=(a+b)/2
        sol=mold.copy()
        if 223<zc<269: sol|=pux
        if 219<zc<223:
            t=(zc-219)/4; c0,c1=pol(193.5,-61),pol(195,-61); c=(c0[0]+t*(c1[0]-c0[0]),c0[1]+t*(c1[1]-c0[1])); sol|=ret(c,2+3*t,8,-57)
        if zc<183 or zc>309: sol|=dob
        if 181<zc<311: sol&=~jan
        if 178.8<zc<313.2: sol&=~reb
        if zc<181 or zc>311: sol&=~pino
        for zi in (210,280):
            if abs(zc-zi)<2.1: sol&=~(cil_ima&(np.abs(v)<=math.sqrt(2.1**2-(zc-zi)**2)))
        V+=np.count_nonzero(sol)*h*h*(b-a)
print("conta numérica",round(V,1))
