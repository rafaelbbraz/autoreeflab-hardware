#!/usr/bin/env python3
"""campo_visao.py — C7: verificador do campo de visão (novo; não existe na torre nem na C4/C6).

Lê do c7.scad (echo CAMPO): ponta da lente, pupila de entrada (f / N = 2,75 / 2,2 = 1,25 mm), campos 102° × 67° (120° na
diagonal), distância da lente ao vidro, vidro, índices (vidro 1,52; água do mar 1,34; acrílico 1,49), a abertura do cartão
no plano do cartão, a posição das 2 câmeras no aquário e a CONTA (quadro e cobertura) que o LEIAME publica. Usa as peças
renderizadas pelo validar_juntas.py (mesmo cache _validar/).
  1. A CONTA: refaz o quadro traçando raios com a lei de Snell em forma vetorial (ar → vidro → água) nas bordas do quadro
     e confere os números do c7.scad / LEIAME (±1 mm e ±1 %). Mostra também o que o rascunho dizia (sem refração).
  2. O CAPUZ NÃO ENTRA NO CAMPO: raios de 5 pontos da pupila para 21 × 13 direções da borda e do miolo do quadro, até a
     face de fora do vidro. O quadro é ESTICADO nos cantos até a diagonal de 120° (conservador: o quadro retilíneo de
     102° × 67° daria só 109°). Nenhum raio pode bater em peça opaca (capuz, espuma, caixa, abraçadeira, botão...).
  3. O CARTÃO ESTÁ NO QUADRO: os 4 cantos da abertura do cartão, e eles deslocados 3 mm para fora, ficam dentro do quadro
     RETILÍNEO (conservador para este teste), traçando a volta pela janela de acrílico, o lábio com água e o vidro. E o
     raio de cada canto até a lente não bate em nada (o lábio da cápsula não tapa os chips).
  4. Quanto da imagem a cápsula tapa (informativo).
  CONTROLES NEGATIVOS (o teste tem de acusar): (a) com o campo aumentado 25 %, os raios batem no capuz/espuma; (b) um
  canto do cartão deslocado 30 mm para a direita fica fora do quadro; (c) um raio para um ponto 4 mm além da borda dos chips (3 mm além da
  abertura, sob o lábio, no plano do cartão) bate na cápsula.
Uso: <venv>/python campo_visao.py
"""
import os, sys, math
from concurrent.futures import ThreadPoolExecutor
import numpy as np
import manifold3d as mf

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import validar_juntas as vj

OPACAS_CAPUZ = ("capuz", "espuma", "caixa", "abracadeira", "presilha", "botao", "tampa_botao", "tampa_caixa", "zero", "regulador", "prensa_", "cabos")
OPACAS_CARTAO = OPACAS_CAPUZ + ("capsula", "tampa_capsula", "ima")

def refrata(d, n1, n2):
    """lei de Snell vetorial na interface plana de normal +y (o raio vai para +y)."""
    d = d / np.linalg.norm(d); nrm = np.array([0, 1.0, 0])
    c = d @ nrm; r = n1 / n2
    k = 1 - r * r * (1 - c * c)
    return r * d + (math.sqrt(k) - r * c) * nrm

def ate_y(p, d, y):
    return p + d * (y - p[1]) / d[1]

def caminho(o, d, camadas):
    """o (ponto), d (direção no ar), camadas = [(y_fim, n), ...] a partir de y = 0 (vidro). Devolve os pontos."""
    pts = [o]; p = ate_y(o, d, 0.0); pts.append(p); n0 = 1.0
    for yf, n in camadas:
        d = refrata(d, n0, n); p = ate_y(p, d, yf); pts.append(p); n0 = n
    return pts

def raio(a, b, r=0.05):
    a = np.array(a, float); b = np.array(b, float); L = float(np.linalg.norm(b - a))
    return vj.orienta(mf.Manifold.cylinder(L, r, r, 6), a, b - a)

def bate(segs, OP, OPBB):
    for a, b in zip(segs[:-1], segs[1:]):
        s = raio(a, b); sb = s.bounding_box()
        if vj.bb_inter(sb, OPBB, 0.1) and (s ^ OP).volume() > 1e-6: return True
    return False

def dentro_poly(px, pz, poly):
    x, z = poly[:, 0], poly[:, 1]; dentro = np.zeros(px.shape, bool); n = len(poly)
    for i in range(n):
        j = (i - 1) % n
        c = ((z[i] > pz) != (z[j] > pz)) & (px < (x[j] - x[i]) * (pz - z[i]) / (z[j] - z[i] + 1e-12) + x[i])
        dentro ^= c
    return dentro

def main():
    LISTA, FIX = vj.le_lista()
    C = vj.ECHO["CAMPO"]
    PONTA, PUP, HF, VF, DF, D, VID, (NV, NA, NP), LAB, TJ, Y_CART, ABE, Y_HM, XC, AQ, FUNDO, CONTA, FOCO = C
    PONTA = np.array(PONTA, float)
    TX, TZ = math.tan(math.radians(HF / 2)), math.tan(math.radians(VF / 2))
    K = math.tan(math.radians(DF / 2)) / math.hypot(TX, TZ)
    h = vj.deps_hash()
    P, erros = vj.carrega([x for x in LISTA if x[0] not in ("vidro", "tubo")], h)
    if erros: print("\n".join(erros)); sys.exit(1)
    def uniao(pref):
        m = None
        for nm, x in P.items():
            if nm.split("#")[0].startswith(pref):
                m = x if m is None else m + x
        return m
    OPc = uniao(OPACAS_CAPUZ); OPk = uniao(OPACAS_CARTAO)
    BBc = OPc.bounding_box(); BBk = OPk.bounding_box()
    ruins = 0

    # ---- 1. a conta
    print("1. A CONTA (Snell vetorial: ar → vidro → água do mar)")
    CAM_AGUA = lambda dw: [(VID, NV), (VID + dw, NA)]
    def meia(dw, eixo):
        d = np.array([TX, 1.0, 0.0]) if eixo == 0 else np.array([0.0, 1.0, TZ])
        pts = caminho(PONTA, d, CAM_AGUA(dw) if dw > 0 else [(VID, NV)])
        return abs(pts[-1][0 if eixo == 0 else 2] - PONTA[0 if eixo == 0 else 2])
    print(f"   {'na água (mm)':>12s} {'quadro (mm)':>14s} {'conta do scad':>14s} {'cobertura 2 câmeras':>22s} {'rascunho (sem refração)':>24s}")
    for d, W, H, cob, pc in CONTA:
        w, hh = 2 * meia(d, 0), 2 * meia(d, 1)
        a0, a1 = max(XC[0] - w / 2, VID), min(XC[0] + w / 2, AQ[0] - VID); b0, b1 = max(XC[1] - w / 2, VID), min(XC[1] + w / 2, AQ[0] - VID)
        c = max(0, a1 - a0) + max(0, b1 - b0) - max(0, min(a1, b1) - max(a0, b0))
        ok = abs(w - W) <= 1 and abs(hh - H) <= 1 and abs(c - cob) <= 2
        ruins += not ok
        ar = 2 * (D + VID + d) * TX
        print(f"   {d:12.0f} {w:7.0f} × {hh:4.0f} {W:7.0f} × {H:4.0f}   {c:6.0f} mm = {100 * c / (AQ[0] - 2 * VID):3.0f} %  {'ok' if ok else 'DIFERENTE'}   {ar:8.0f} de largura")
    print(f"   câmeras a {XC} mm da ponta esquerda; aquário {AQ[0]} (por dentro {AQ[0] - 2 * VID}); foco mínimo da Wide {FOCO} mm")

    # ---- 2. capuz fora do campo
    pupila = [PONTA + np.array([0, 0.02, 0])] + [PONTA + np.array([PUP / 2 * math.cos(a), 0.02, PUP / 2 * math.sin(a)]) for a in (0, math.pi / 2, math.pi, 3 * math.pi / 2)]
    S = np.linspace(-1, 1, 21); T = np.linspace(-1, 1, 13)
    dirs = [(s, t) for s in S for t in T if abs(s) == 1 or abs(t) == 1 or (abs(s * 10) % 2 == 0 and abs(t * 6) % 2 == 0)]
    def dir_de(s, t, esc=1.0):
        k = 1 + (K - 1) * abs(s * t)
        return np.array([TX * s * k * esc, 1.0, TZ * t * k * esc])
    def testa(esc):
        def um(st):
            s, t = st; n = 0
            for o in pupila:
                d = dir_de(s, t, esc); fim = ate_y(o, d, -0.01)
                n += bate([o, fim], OPc, BBc)
            return n
        with ThreadPoolExecutor(max_workers=os.cpu_count() or 4) as ex:
            return list(ex.map(um, dirs))
    r = testa(1.0); nb = sum(r)
    ruins += nb > 0
    print(f"\n2. CAPUZ FORA DO CAMPO: {len(dirs)} direções × {len(pupila)} pontos da pupila = {len(dirs) * len(pupila)} raios até o vidro; "
          f"{nb} batem em peça opaca  {'ok' if nb == 0 else 'PROBLEMA'}  (cantos esticados × {K:.3f} para a diagonal de {DF}°)")
    # folga do capuz na boca: o canto do quadro (esticado) e o meio das bordas, na face da espuma
    yb = Y_HM
    cx, cz = (yb - PONTA[1]) * TX * K, (yb - PONTA[1]) * TZ * K
    print(f"   na boca do capuz (y = {yb}): canto do quadro em ±{cx:.1f} × ±{cz:.1f}; meio das bordas ±{(yb - PONTA[1]) * TX:.1f} × ±{(yb - PONTA[1]) * TZ:.1f}")
    rn = testa(1.25); nn = sum(rn)
    print(f"   controle negativo (a): campo + 25 %: {nn} raios batem  {'acusou' if nn > 0 else 'NÃO ACUSOU (o teste falhou)'}")
    ruins += nn == 0

    # ---- 3. cartão
    CAM_C = [(VID, NV), (VID + LAB, NA), (VID + LAB + TJ, NP)]
    Yc = Y_CART - 0.1   # face da frente do cartão (a janela termina aqui)
    def r_de(th):   # deslocamento lateral total na face do cartão para um ângulo no ar th
        s = math.sin(th); return (0 - PONTA[1]) * math.tan(th) + sum(t * math.tan(math.asin(s / n)) for t, n in ((VID, NV), (LAB, NA), (TJ, NP)))
    def dir_para(x, z):
        rr = math.hypot(x - PONTA[0], z - PONTA[2]); ph = math.atan2(z - PONTA[2], x - PONTA[0])
        lo, hi = 0.0, math.radians(89)
        for _ in range(60):
            mid = (lo + hi) / 2
            if r_de(mid) < rr: lo = mid
            else: hi = mid
        tt = math.tan(lo); return np.array([tt * math.cos(ph), 1.0, tt * math.sin(ph)])
    def no_quadro(x, z):
        d = dir_para(x, z); return abs(d[0]) <= TX and abs(d[2]) <= TZ, d
    x0, z0, x1, z1 = ABE[0] + 0.3, ABE[1] + 0.3, ABE[2] - 0.3, ABE[3] - 0.3   # 0,3 mm para dentro da abertura
    cantos = [(x0, z0), (x1, z0), (x0, z1), (x1, z1)]
    print(f"\n3. CARTÃO (abertura {x1 - x0:.0f} × {z1 - z0:.0f} no plano do cartão, y = {Yc:.1f})")
    for x, z in cantos:
        ok1, d = no_quadro(x, z); ok2, _ = no_quadro(x + (3 if x > 0 else -3), z + (3 if z > 0 else -3))
        pts = caminho(PONTA, d, CAM_C); livre = not bate(pts[:3] + [pts[3]], OPk, BBk)   # até a janela (o resto é acrílico)
        ok = ok1 and ok2 and livre; ruins += not ok
        print(f"   canto ({x:5.1f}, {z:5.1f}): no quadro a {100 * max(abs(d[0]) / TX, abs(d[2]) / TZ):3.0f} % da borda; com +3 mm para fora "
              f"{'dentro' if ok2 else 'FORA'}; raio {'livre' if livre else 'TAPADO'}  {'ok' if ok else 'PROBLEMA'}")
    okn, _ = no_quadro(x1 + 30, z0)
    print(f"   controle negativo (b): canto 30 mm à direita → {'fora: acusou' if not okn else 'dentro: NÃO ACUSOU'}")
    ruins += okn
    d = dir_para(ABE[2] + 4.0, (z0 + z1) / 2); pts = caminho(PONTA, d, CAM_C)
    tap = bate(pts[:3] + [pts[3]], OPk, BBk)
    print(f"   controle negativo (c): ponto 4 mm além dos chips (3 além da abertura, sob o lábio) → {'tapado: acusou' if tap else 'livre: NÃO ACUSOU'}")
    ruins += not tap

    # ---- 4. quanto a cápsula tapa
    cap = P["capsula#0"].transform([[1, 0, 0, 0], [0, 0, 1, 0], [0, -1, 0, 0]])   # (x, y, z) → (x, z, −y): o corte em z' = −(VID + 0,05) é o plano y = VID + 0,05
    cs = cap.slice(-(VID + 0.05))
    poly = max((np.array(p) for p in cs.to_polygons()), key=lambda p: len(p))
    sg, tg = np.meshgrid(np.linspace(-1, 1, 241), np.linspace(-1, 1, 133))
    a = TX * sg; b = TZ * tg; th = np.arctan(np.hypot(a, b)); ph = np.arctan2(b, a)
    rr = (0 - PONTA[1]) * np.tan(th) + VID * np.tan(np.arcsin(np.sin(th) / NV)) + 0.05 * np.tan(np.arcsin(np.sin(th) / NA))
    px, pz = rr * np.cos(ph), rr * np.sin(ph)
    frac = dentro_poly(px, -pz, poly).mean()   # o corte inverte z
    if frac == 0: frac = dentro_poly(px, pz, poly).mean()
    print(f"\n4. A cápsula do cartão ocupa {100 * frac:.1f} % da imagem (canto de baixo à direita; informativo)")
    print("\nRESULTADO:", "CAMPO OK (conta confere, capuz fora do campo, cartão no quadro)" if ruins == 0 else f"{ruins} problemas")
    sys.exit(0 if ruins == 0 else 1)

if __name__ == "__main__":
    main()
