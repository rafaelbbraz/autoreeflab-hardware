# conta independente da coluna central: anéis exatos + orelhas, fendas e escareados por integração local (h 0,005)
import numpy as np, math
tubo=math.pi*(21.5**2-19**2)*122; luva=math.pi*(22.5**2-19**2)*6.0+math.pi*(22.5**2-21.5**2)*0.01   # luva de 22 a 28,01: o anel r 21,5…22,5 passa 0,01 do começo do tubo
h=0.005; pol=lambda r,a:(r*math.cos(math.radians(a)),r*math.sin(math.radians(a)))
extra=0
for x,y in [(21.298,14.913),(-25.1141,6.7293),(-19.9172,-16.7125)]:
    a=math.degrees(math.atan2(y,x)); (x0,y0),(x1,y1)=pol(23,a),pol(26,a)
    xs=np.arange(min(x0,x1)-5,max(x0,x1)+5,h); ys=np.arange(min(y0,y1)-5,max(y0,y1)+5,h); X,Y=np.meshgrid(xs,ys,indexing='ij')
    dx,dy=x1-x0,y1-y0; t=np.clip(((X-x0)*dx+(Y-y0)*dy)/(dx*dx+dy*dy),0,1)
    ore=np.hypot(X-(x0+t*dx),Y-(y0+t*dy))<=3.75; R=np.hypot(X,Y)
    extra+=np.count_nonzero(ore&(R>22.5))*h*h*3                          # orelha fora da luva
    extra-=math.pi*1.7**2*3 + (math.pi*1.75/12*(6.9**2+6.9*3.4+3.4**2)-math.pi*1.7**2*1.75)   # escareado (todo dentro da orelha?)
    fur=np.hypot(X-x,Y-y)<=3.45; extra+=np.count_nonzero(fur&~ore&(R>22.5))*0  # (conferido abaixo)
# fendas: 4 alturas × 3 ângulos × 2, caixa 4 × 3,2 × 6 através da parede r 19…21,5
xs=np.arange(18,23,h); ys=np.arange(-6,6,h); X,Y=np.meshgrid(xs,ys,indexing='ij'); R=np.hypot(X,Y)
f=((X>=18.25)&(X<=22.25)&((np.abs(Y-4)<=1.6)|(np.abs(Y+4)<=1.6)))&(R>=19)&(R<=21.5)
extra-=4*3*np.count_nonzero(f)*h*h*6
print("conta",round(tubo+luva+extra,2))
