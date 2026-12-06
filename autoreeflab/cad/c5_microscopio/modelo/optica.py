#!/usr/bin/env python3
"""optica.py — C5: verificador óptico simples (novo; a ideia é a do ../../c6_fluorescencia/modelo/optica.py, que não foi
mexido; os testes mudaram porque aqui é microscopia de transmissão, não fluorescência em 90°).

Lê do c5.scad (echo OPTICA): LED da iluminação, lente do condensador (centro, Ø), canal da célula (centro e meias medidas),
plano focal da objetiva (ombro + parfocal 45), ombro, sensor da câmera, campo de visão no plano da amostra, curso do foco
e o topo da mesa. Usa as peças renderizadas pelo validar_juntas.py (mesmo cache _validar/).
  1. ALINHAMENTO: LED, lente do condensador, centro do canal, plano focal e sensor no MESMO eixo vertical (x = y = 0,
     ≤ 0,1 mm); a lâmina comprada e o bolso do berço centrados no eixo (caixa envolvente, ≤ 0,1 mm).
  2. FOCO: o plano focal do OF (fundo da lâmina = sample_z) e o meio do canal; a diferença tem de caber no curso do foco.
  3. CAMPO NO CANAL: o campo de visão (câmera v2 + objetiva 20× + lente de tubo f 50) cabe inteiro dentro do canal.
  4. CAMINHO LIVRE (controle positivo): 5 × 5 raios da lente do condensador até os cantos e o centro do campo, e do
     campo até 3 mm abaixo da mesa, não batem em nenhuma peça (a lâmina é transparente). Se este teste falhar, nada vale.
  5. CONTROLES NEGATIVOS (o teste tem de acusar): (a) um bloco opaco de 2 × 2 × 1 no eixo, em cima da lâmina; (b) o canal
     deslocado 5 mm em y; (c) a lâmina em cima do berço em vez de dentro do bolso (sobe H_LAM).
Uso: <venv>/python optica.py
"""
import os, sys, math
import numpy as np
import manifold3d as mf

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import validar_juntas as vj

TRANSPARENTES = ("lamina",)

def raio(a, b, r=0.05):
    a = np.array(a, float); b = np.array(b, float); L = float(np.linalg.norm(b - a))
    return vj.orienta(mf.Manifold.cylinder(L, r, r, 8), a, b - a)

def raios(OP, campo, zc, lente, z_lente):
    """raios da lente (5 pontos, r ≤ 3) até 5 pontos do campo, e do campo até 3 mm abaixo da mesa (abaixo: 5 raios)."""
    cx, cy = campo[0] / 2, campo[1] / 2
    PC = [(0, 0)] + [(sx * cx, sy * cy) for sx in (-1, 1) for sy in (-1, 1)]
    PL = [(0, 0)] + [(3 * math.cos(a), 3 * math.sin(a)) for a in (0, math.pi / 2, math.pi, 3 * math.pi / 2)]
    livres = bloq = 0
    for xl, yl in PL:
        for xc, yc in PC:
            b = (raio([xl, yl, z_lente], [xc, yc, zc]) ^ OP).volume() > 1e-5
            bloq += b; livres += not b
    for xc, yc in PC:
        b = (raio([xc, yc, zc], [xc, yc, zc - 3 - 0.28]) ^ OP).volume() > 1e-5
        bloq += b; livres += not b
    return livres, bloq

def main():
    LISTA, FIX = vj.le_lista()
    LED, (LENTE, D_LENTE), (CC, MEIO), Z_FOCO, Z_OMBRO, Z_SENSOR, CAMPO, CURSO, Z_ST = vj.ECHO["OPTICA"]
    h = vj.deps_hash()
    P, erros = vj.carrega(LISTA, h)
    prob = 0
    print("1. ALINHAMENTO (distância ao eixo óptico x = y = 0)")
    for nome, p in (("LED da iluminação", LED), ("lente do condensador", LENTE), ("centro do canal", CC), ("sensor da câmera", [0, 0, Z_SENSOR])):
        e = math.hypot(p[0], p[1]); ok = e <= 0.1; prob += not ok
        print(f"   {nome:24s} z {p[2]:7.2f}  a {e:4.2f} mm do eixo  {'ok' if ok else 'DESALINHADO'}")
    for nm in ("lamina#0", "berco#0"):
        bb = P[nm].bounding_box(); c = ((bb[0] + bb[3]) / 2, (bb[1] + bb[4]) / 2); e = math.hypot(*c); ok = e <= 0.1; prob += not ok
        print(f"   {nm:24s} centro em ({c[0]:.2f}, {c[1]:.2f})  {'ok' if ok else 'FORA DO EIXO'}")
    ordem = [Z_SENSOR, Z_OMBRO, Z_FOCO, LENTE[2], LED[2]]
    ok = ordem == sorted(ordem); prob += not ok
    print(f"   ordem no eixo (de baixo para cima): sensor {Z_SENSOR:.1f} < ombro da objetiva {Z_OMBRO:.1f} < foco {Z_FOCO:.1f} < "
          f"lente do condensador {LENTE[2]:.1f} < LED {LED[2]:.1f}  {'ok' if ok else 'FORA DE ORDEM'}")

    def foco(zc):
        d = zc - Z_FOCO; return d, abs(d) <= CURSO
    print("\n2. FOCO")
    d, ok = foco(CC[2]); prob += not ok
    print(f"   plano focal do OF em z {Z_FOCO:.2f} (topo da mesa {Z_ST:.2f}); meio do canal em z {CC[2]:.2f} → o foco sobe {d:.2f} mm "
          f"(curso do OF ±{CURSO:.2f}; canal de {2 * MEIO[2]:.2f} mm: o autofoco varre)  {'ok' if ok else 'FORA DO CURSO'}")

    def campo_no_canal(cy_canal):
        return all(abs(sx * CAMPO[0] / 2) <= MEIO[0] and abs(sy * CAMPO[1] / 2 - cy_canal) <= MEIO[1] for sx in (-1, 1) for sy in (-1, 1))
    print("\n3. CAMPO NO CANAL")
    ok = campo_no_canal(0); prob += not ok
    n = int(2 * MEIO[0] // CAMPO[0]) * int(2 * MEIO[1] // CAMPO[1])
    print(f"   campo {CAMPO[0]:.3f} × {CAMPO[1]:.3f} mm dentro do canal {2 * MEIO[0]:.0f} × {2 * MEIO[1]:.1f}  {'ok' if ok else 'FORA DO CANAL'}")
    print(f"   volume por campo = {CAMPO[0]:.3f} × {CAMPO[1]:.3f} × {2 * MEIO[2]:.2f} = {CAMPO[0] * CAMPO[1] * 2 * MEIO[2] * 1000:.1f} nL; "
          f"o canal tem {n} campos sem sobrepor (a mesa do OF anda só alguns mm: a varredura usa os campos ao alcance e enche de novo)")

    OP = None
    for nm, m in P.items():
        if not nm.split("#")[0].startswith(TRANSPARENTES): OP = m if OP is None else OP + m
    z_lente = LENTE[2] - 1.2
    print("\n4. CAMINHO LIVRE (controle positivo): lente do condensador → campo → 3 mm abaixo da mesa")
    livres, bloq = raios(OP, CAMPO, CC[2], LENTE, z_lente); prob += bloq
    print(f"   {livres} raios livres, {bloq} bloqueados  {'ok' if bloq == 0 else 'BLOQUEADO'}")

    print("\n5. CONTROLES NEGATIVOS (cada um TEM de acusar)")
    ruim = 0
    bloco = mf.Manifold.cube([2, 2, 1], True).translate([0, 0, Z_ST + 2.5 + 0.6])
    l2, b2 = raios(OP + bloco, CAMPO, CC[2], LENTE, z_lente)
    ac = b2 > 0; ruim += not ac
    print(f"   (a) bloco opaco no eixo sobre a lâmina: {b2} raios bloqueados  {'acusou' if ac else 'NÃO ACUSOU (o teste falhou)'}")
    ac = not campo_no_canal(5.0); ruim += not ac
    print(f"   (b) canal deslocado 5 mm em y: campo fora do canal  {'acusou' if ac else 'NÃO ACUSOU (o teste falhou)'}")
    d2, ok2 = foco(CC[2] + 2.5); ac = not ok2; ruim += not ac
    print(f"   (c) lâmina em cima do berço (+2,5): o foco teria de subir {d2:.2f} mm  {'acusou' if ac else 'NÃO ACUSOU (o teste falhou)'}")
    prob += ruim
    print("\nRESULTADO:", "ÓPTICA OK (eixo alinhado, canal no foco e no campo, caminho livre, controles negativos acusaram)" if prob == 0 else f"{prob} problemas")
    sys.exit(0 if prob == 0 else 1)

if __name__ == "__main__":
    main()
