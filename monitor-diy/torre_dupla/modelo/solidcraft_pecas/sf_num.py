import numpy as np, math, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))   # casca_circ.py fica nesta pasta
from casca_circ import esboco
FR=[(109.819,246.657),(218.435,158.702)]; R0=206.5; E=6; PT=(70,63); RD=216
pol=lambda r,a:(r*math.cos(math.radians(a)),r*math.sin(math.radians(a)))
circ=[(FR[0][0],FR[0][1],48.4),(FR[1][0],FR[1][1],48.4)]
for a in (18,55):
    cx,cy=pol(R0,a)
    for dx in (-0.5,0.5):
        for dy in (-0.5,0.5): circ.append((cx+dx,cy+dy,0))
for a in PT: cx,cy=pol(RD+2,a); circ.append((cx,cy,7))
# casca convexa: ponto dentro se dentro de todos os semiplanos das linhas (contorno anti-horário) e/ou dos círculos
h=0.05; xs=np.arange(61+h/2,267.5,h); ys=np.arange(63+h/2,296,h); X,Y=np.meshgrid(xs,ys,indexing='ij')
E_=esboco(circ); dentro=np.ones_like(X,bool)
for e in E_:
    if e[0]=="linha":
        (x1,y1),(x2,y2)=e[1],e[2]; dentro&=((x2-x1)*(Y-y1)-(y2-y1)*(X-x1))>=-1e-9
# polígono dos pontos de tangência (todas as pontas de reta, em ordem) OU dentro de algum círculo
Pt=[]
for e in E_:
    if e[0]=="linha": Pt+= [e[1],e[2]]
poly=np.ones_like(X,bool)
for i in range(len(Pt)):
    (x1,y1),(x2,y2)=Pt[i],Pt[(i+1)%len(Pt)]
    if (x2-x1)**2+(y2-y1)**2>1e-12: poly&=((x2-x1)*(Y-y1)-(y2-y1)*(X-x1))>=-1e-9
noc=np.zeros_like(X,bool)
for (cx,cy,r) in circ:
    if r>0: noc|=np.hypot(X-cx,Y-cy)<=r
placa=dentro&(poly|noc); R=np.hypot(X,Y); ang=np.degrees(np.arctan2(Y,X))
parede=(R>=R0)&(R<=R0+E)&(ang>=18)&(ang<=55)
copo=np.zeros_like(X,bool)
for x,y in FR: d=np.hypot(X-x,Y-y); copo|=(d<=48.4)&(d>=45.9)
def caixa_rot(a,x0,x1,y0,y1):
    c,s=math.cos(math.radians(-a)),math.sin(math.radians(-a)); u=X*c-Y*s; v=X*s+Y*c
    return (u>=x0)&(u<=x1)&(v>=y0)&(v<=y1)
pente=caixa_rot(70,RD-3,RD+5,-5,5)|caixa_rot(63,RD-3,RD+5,-5,5)
fenda=caixa_rot(70,RD-4,RD+2,-1.7,1.7)|caixa_rot(63,RD-4,RD+2,-1.7,1.7)
fora=R>=R0
V=0
for z0,z1 in [(-3,0.99),(0.99,1),(1,8),(8,22),(22,30.99),(30.99,40.99)]:
    zc=(z0+z1)/2
    sol=(placa&(zc<1))|(parede&(zc<22))|(copo&(zc>0.99)&(zc<40.99))|(pente&(zc>0.99)&(zc<30.99))
    sol&=fora; sol&=~(fenda&(zc>8))
    V+=np.count_nonzero(sol)*h*h*(z1-z0)
fur=2*(math.pi*1.7**2*6+(math.pi*1.75/12*(6.9**2+6.9*3.4+3.4**2)-math.pi*1.7**2*1.75))
print("numérica (sem os 2 escareados)",round(V,1),"com eles",round(V-fur,1))
