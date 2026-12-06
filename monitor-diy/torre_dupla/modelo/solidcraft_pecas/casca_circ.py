import math
def tangente_ext(c1,c2):
    """tangente externa 'à direita' de c1→c2 (os círculos ficam à esquerda, contorno anti-horário)."""
    (x1,y1,r1),(x2,y2,r2)=c1,c2
    dx,dy=x2-x1,y2-y1; d=math.hypot(dx,dy); a=math.atan2(dy,dx); b=math.asin((r1-r2)/d)
    th=a-math.pi/2+b    # normal para fora (à direita)
    th=a-math.pi/2-(-b) if False else th
    nx,ny=math.cos(a+math.pi/2+math.pi+ -b*0),0
    # normal n com n·(c2-c1) = r1-r2... resolvido abaixo
    return None
def casca(C):
    """contorno anti-horário da casca convexa de círculos: lista de (círculo, ponto de entrada, ponto de saída)."""
    def tang(i,j):
        (x1,y1,r1),(x2,y2,r2)=C[i],C[j]
        dx,dy=x2-x1,y2-y1; d=math.hypot(dx,dy)
        # normal unitária n (para fora, à direita de i→j): n·(dx,dy) = r1 - r2, |n| = 1
        a=math.atan2(dy,dx); g=math.acos((r1-r2)/d)
        n=(math.cos(a-g),math.sin(a-g))
        return (x1+r1*n[0],y1+r1*n[1]),(x2+r2*n[0],y2+r2*n[1]),n
    def ok(i,j):
        p,q,n=tang(i,j)
        return all(n[0]*(C[k][0]-p[0])+n[1]*(C[k][1]-p[1])+C[k][2] <= 1e-9 for k in range(len(C)))
    # começa no círculo com o ponto mais baixo
    i0=min(range(len(C)),key=lambda k:C[k][1]-C[k][2]); seq=[i0]; i=i0
    while True:
        js=[j for j in range(len(C)) if j!=i and ok(i,j)]
        j=js[0] if len(js)==1 else min(js,key=lambda j: math.atan2(tang(i,j)[2][1],tang(i,j)[2][0])%(2*math.pi) - (math.atan2(tang(seq[-2] if len(seq)>1 else i,i)[2][1],tang(seq[-2] if len(seq)>1 else i,i)[2][0]) if len(seq)>1 else -10))
        if j==i0: break
        seq.append(j); i=j
        if len(seq)>len(C): raise SystemExit("casca não fechou")
    seq.append(i0)
    segs=[tang(seq[k],seq[k+1]) for k in range(len(seq)-1)]
    return seq,segs
def esboco(C):
    """passos de sketch (linhas + arcos de 3 pontos) do contorno, em coordenadas do esboço."""
    seq,segs=casca(C); P=[]
    for k in range(len(segs)):
        p,q,n=segs[k]; P.append(("linha",p,q))
        # arco no círculo seq[k+1], de q até o início do próximo segmento
        c=C[seq[k+1]]; p2=segs[(k+1)%len(segs)][0]
        a1=math.atan2(q[1]-c[1],q[0]-c[0]); a2=math.atan2(p2[1]-c[1],p2[0]-c[0])
        da=(a2-a1)%(2*math.pi)
        if da>1e-9 and c[2]>0:
            am=a1+da/2; P.append(("arco",q,(c[0]+c[2]*math.cos(am),c[1]+c[2]*math.sin(am)),p2))
    return P
def area(C):
    seq,segs=casca(C); A=0
    E=esboco(C)
    for e in E:
        if e[0]=="linha": (x1,y1),(x2,y2)=e[1],e[2]; A+=(x1*y2-x2*y1)/2
        else:
            s,m,f=e[1],e[2],e[3]
            # centro e raio pelo círculo de 3 pontos
            ax,ay=s;bx,by=m;cx,cy=f; d=2*(ax*(by-cy)+bx*(cy-ay)+cx*(ay-by))
            ux=((ax*ax+ay*ay)*(by-cy)+(bx*bx+by*by)*(cy-ay)+(cx*cx+cy*cy)*(ay-by))/d
            uy=((ax*ax+ay*ay)*(cx-bx)+(bx*bx+by*by)*(ax-cx)+(cx*cx+cy*cy)*(bx-ax))/d
            r=math.hypot(ax-ux,ay-uy); a1=math.atan2(ay-uy,ax-ux); a2=math.atan2(cy-uy,cx-ux); da=(a2-a1)%(2*math.pi)
            A+=(ux*(cy-ay)-uy*(cx-ax))/2*0  # corda tratada abaixo
            A+=(ax*cy-cx*ay)/2 + r*r*(da-math.sin(da))/2
    return A
if __name__=="__main__":
    C=[(34.2,-41.6,3),(78.6,-41.6,3),(78.6,-13.2,3),(34.2,-13.2,3),(120,-21,13.2),(120,-50,13.2)]
    seq,segs=casca(C); print("ordem",seq); print("área",area(C))
    print("botão",area([(120,-21,13.2),(120,-50,13.2)]), "conta", math.pi*13.2**2+29*26.4)
