#!/usr/bin/env python3
"""optica.py — C6: teste óptico simples (novo; não existe na torre nem na C4).

Lê do c6.scad (echo OPTICA): o ponto de emissão de cada LED (centro da ponta) e o eixo dele, o centro do fotodiodo de cada
OPT101 (2,29 □) e o eixo, o centro da cubeta e a altura da câmara interna da cubeta. Usa as peças renderizadas pelo
validar_juntas.py (mesmo cache _validar/).
  1. ALINHAMENTO: o eixo de cada LED e de cada detector passa pelo centro da cubeta (≤ 0,1 mm), na altura da câmara
     interna da cubeta; as peças compradas (LED, filtros, placa do detector) estão centradas no eixo (bbox, ≤ 0,1 mm).
  2. CAMINHO LIVRE (controle positivo): do LED até o centro da cubeta e do centro da cubeta até o fotodiodo, um raio
     no eixo não bate em nenhuma peça opaca. Se este teste falhar, o teste 3 não vale nada.
  3. SEM VISADA DIRETA: entre cada ponto da ponta de cada LED (disco Ø4, 13 pontos) e cada ponto do fotodiodo (3 × 3),
     o segmento reto tem de bater numa peça opaca. Opacas: corpo da câmara, buchas, espaçadores, tampas e coberturas
     (PETG preto). Transparentes (conservador: a luz passaria): cubeta, filtros e o rubi.
  2b. A referência (rubi) tem caminho: os 2 furinhos estão abertos até a abertura do LED azul e a do detector.
Uso: <venv>/python optica.py
"""
import os, sys, math
from concurrent.futures import ThreadPoolExecutor
import numpy as np
import manifold3d as mf

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import validar_juntas as vj

OPACAS = ("camara", "bucha_led", "espacador_", "tampa_camara", "tampa_led", "cobertura_det")

def raio(a, b, r=0.05):
    a = np.array(a, float); b = np.array(b, float); L = float(np.linalg.norm(b - a))
    return vj.orienta(mf.Manifold.cylinder(L, r, r, 8), a, b - a)

def bloqueia(seg, OP):
    return (seg ^ OP).volume() > 1e-5

def base(e):
    e = np.array(e, float); e /= np.linalg.norm(e)
    a = np.array([0, 0, 1.0]) if abs(e[2]) < 0.9 else np.array([1.0, 0, 0])
    u = np.cross(e, a); u /= np.linalg.norm(u); v = np.cross(e, u)
    return e, u, v

def dist_reta(p, a, d):
    d = np.array(d, float) / np.linalg.norm(d); w = np.array(p, float) - np.array(a, float)
    return float(np.linalg.norm(w - (w @ d) * d))

def main():
    LISTA, FIX = vj.le_lista()
    LEDS, DETS, CC, CAM, REF = vj.ECHO["OPTICA"]
    h = vj.deps_hash()
    P, erros = vj.carrega([x for x in LISTA if x[0] != "cabos"], h)
    prob = 0
    print("1. ALINHAMENTO (distância do eixo ao centro da cubeta; peças compradas no eixo)")
    for nome, p, d, r in LEDS + DETS:
        e = dist_reta(CC, p, d); ok = e <= 0.1; prob += not ok
        print(f"   {nome:20s} eixo a {e:5.2f} mm do centro da cubeta  {'ok' if ok else 'DESALINHADO'}")
    ok = CAM[0] <= CC[2] <= CAM[1]; prob += not ok
    print(f"   feixe a z {CC[2]:.1f}; câmara interna da cubeta de z {CAM[0]:.1f} a {CAM[1]:.1f}  {'ok' if ok else 'FORA DA CÂMARA'}")
    pecas_eixo = [("led_uv#0", 0), ("led_azul#0", 1), ("filtro_ex_uv#0", 0), ("filtro_ex_azul#0", 1),
                  ("filtro_em_opa#0", 2), ("filtro_em_chl#0", 3), ("placa_det#0", 2), ("placa_det#1", 3)]
    eixos = [(x[1], x[2]) for x in LEDS + DETS]
    for nm, i in pecas_eixo:
        bb = P[nm].bounding_box(); c = (np.array(bb[:3]) + np.array(bb[3:])) / 2
        e = dist_reta(c, eixos[i][0], eixos[i][1]); ok = e <= 0.1; prob += not ok
        print(f"   {nm:20s} centro a {e:5.2f} mm do eixo  {'ok' if ok else 'FORA DO EIXO'}")
    OP = None
    for nm, m in P.items():
        if nm.split("#")[0].startswith(OPACAS): OP = m if OP is None else OP + m
    print("\n2. CAMINHO LIVRE NO EIXO (controle positivo)")
    for nome, p, d, r in LEDS:
        dd = np.array(d, float) / np.linalg.norm(d)
        b = bloqueia(raio(np.array(p) + 0.1 * dd, CC), OP); prob += b
        print(f"   {nome:20s} → centro da cubeta: {'BLOQUEADO' if b else 'livre'}")
    for nome, p, d, r in DETS:
        dd = np.array(d, float) / np.linalg.norm(d)
        b = bloqueia(raio(CC, np.array(p) - 0.1 * dd), OP); prob += b
        print(f"   centro da cubeta → {nome:20s}: {'BLOQUEADO' if b else 'livre'}")
    print("\n2b. CAMINHO DA REFERÊNCIA (furinhos Ø1,0: abertura do LED azul → rubi → abertura do detector da clorofila)")
    for a, b, txt in ((REF[0], REF[1], "abertura do LED azul → rubi"), (REF[1], REF[2], "rubi → abertura do detector")):
        bl = bloqueia(raio(a, b), OP); prob += bl
        print(f"   {txt:36s}: {'BLOQUEADO' if bl else 'livre'}")
    print("\n3. SEM VISADA DIRETA LED → DETECTOR (13 × 9 raios por par)")
    for nl, pl, dl, rl in LEDS:
        e, u, v = base(dl)
        PL = [np.array(pl) + 0.1 * e] + [np.array(pl) + 0.1 * e + rl * (math.cos(t) * u + math.sin(t) * v) * f
                                         for f in (0.5, 1.0) for t in np.linspace(0, 2 * math.pi, 6, endpoint=False)]
        for nd, pd, dd, rd in DETS:
            e2, u2, v2 = base(dd)
            PD = [np.array(pd) - 0.1 * e2 + rd * (i * u2 + j * v2) for i in (-0.9, 0, 0.9) for j in (-0.9, 0, 0.9)]
            pares = [(a, b) for a in PL for b in PD]
            with ThreadPoolExecutor(max_workers=os.cpu_count() or 4) as ex:
                res = list(ex.map(lambda ab: bloqueia(raio(*ab), OP), pares))
            livres = len(res) - sum(res); prob += livres
            print(f"   {nl:9s} → {nd:20s}: {sum(res)}/{len(res)} raios bloqueados" + ("" if livres == 0 else f"  ({livres} LIVRES: VISADA DIRETA)"))
    print("\nRESULTADO:", "ÓPTICA OK (eixos alinhados, caminho livre, sem visada direta)" if prob == 0 else f"{prob} problemas")
    sys.exit(0 if prob == 0 else 1)

if __name__ == "__main__":
    main()
