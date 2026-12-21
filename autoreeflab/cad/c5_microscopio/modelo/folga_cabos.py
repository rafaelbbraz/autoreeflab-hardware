#!/usr/bin/env python3
"""folga_cabos.py — C5 (cópia adaptada do ../../c6_fluorescencia/modelo/folga_cabos.py, que veio da C4 e do
monitor-diy/torre_tc/solidcraft/folga_tubos.py; os originais não foram mexidos).

Cada mangueira e cada cabo é uma sequência de hull() de 2 esferas (c5.scad, CABOS()). Mede a distância segmento-segmento
entre trechos de linhas DIFERENTES, menos os raios: tem de dar ≥ 0,5 mm (mangueiras de 3,2 mm entre si, com o PTFE da
amostra e com os cabos). O QUE MUDOU (em relação à C6): lê c5.scad; o resto é igual: não há limite de comprimento (tudo cortado na
medida), então só o comprimento de cada linha é impresso; as linhas que se encontram num tê ou numa união terminam no
barb/união (não se tocam), então não há exceção.
Uso: <venv>/python folga_cabos.py
"""
import os, sys, re, json, subprocess
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__))
out = os.path.join(AQUI, "_validar", "cabos.echo"); os.makedirs(os.path.dirname(out), exist_ok=True)
subprocess.run(["openscad", "-o", out, "-D", 'PECA="LISTA"', os.path.join(AQUI, "c5.scad")], capture_output=True)
txt = open(out).read()
CABOS = json.loads(re.search(r'ECHO: CABOS = (\[.*\])\s*$', txt, re.M).group(1))

def segdist(p1, q1, p2, q2):
    d1, d2, r = q1 - p1, q2 - p2, p1 - p2
    a, e, f = d1 @ d1, d2 @ d2, d2 @ r
    if a < 1e-9 and e < 1e-9: return np.linalg.norm(r)
    if a < 1e-9: s, t = 0, np.clip(f / e, 0, 1)
    else:
        c = d1 @ r
        if e < 1e-9: t, s = 0, np.clip(-c / a, 0, 1)
        else:
            b = d1 @ d2; den = a * e - b * b
            s = np.clip((b * f - c * e) / den, 0, 1) if den > 1e-12 else 0
            t = (b * s + f) / e
            if t < 0: t, s = 0, np.clip(-c / a, 0, 1)
            elif t > 1: t, s = 1, np.clip((b - c) / a, 0, 1)
    return np.linalg.norm(p1 + d1 * s - (p2 + d2 * t))

tub = []
for nome, d, pts, lim in CABOS:
    P = [np.array(p, float) for p in pts]
    for i in range(len(P) - 1): tub.append((nome, P[i], P[i + 1], d / 2))
print(len(tub), "trechos,", len(CABOS), "cabos")
ruins = {}; menor = {}
for i in range(len(tub)):
    for j in range(i + 1, len(tub)):
        A, B = tub[i], tub[j]
        if A[0] == B[0]: continue
        g = segdist(A[1], A[2], B[1], B[2]) - A[3] - B[3]
        k = tuple(sorted((A[0], B[0])))
        if k not in menor or g < menor[k][0]: menor[k] = (g, (A[1] + A[2]) / 2)
        if g < 0.5 and (k not in ruins or g < ruins[k][0]): ruins[k] = (g, (A[1] + A[2]) / 2)
for k, (g, p) in sorted(menor.items(), key=lambda x: x[1][0]):
    print(f"   folga {g:6.2f} mm  {k[0]}  ×  {k[1]}   (perto de {np.round(p, 1).tolist()})")
prob = len(ruins)
print("\nCOMPRIMENTO (caminho modelado × cabo do datasheet):")
for nome, d, pts, lim in CABOS:
    L = sum(np.linalg.norm(np.array(pts[i + 1]) - np.array(pts[i])) for i in range(len(pts) - 1))
    if lim > 0:
        ok = L <= lim - 40; prob += not ok
        print(f"   {nome:36s} {L:6.0f} mm de {lim} → sobra {lim - L:4.0f} mm {'ok' if ok else 'NÃO CABE'}")
    else: print(f"   {nome:36s} {L:6.0f} mm (cortado na medida; vai até a caixa de energia)")
print(f"\n{len(ruins)} pares com folga < 0,5 mm")
print("RESULTADO:", "FOLGA OK (todos ≥ 0,5 mm)" if prob == 0 else f"{prob} problemas")
sys.exit(0 if prob == 0 else 1)
