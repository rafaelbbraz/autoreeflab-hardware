# folga entre tubos: lê a árvore CSG, pega cada hull de 2 esferas (trecho de mangueira/fio), mede distância segmento-segmento
import sys, json, numpy as np, hashlib, os, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); os.chdir(os.path.dirname(os.path.abspath(__file__)))
from csg2sc import P, tokenize
import gerar
pecas = {n: c for n, c, *_ in gerar.pecas()}
alvo = ["Mangueiras", "Cabo de 12 V e fios de serviço", "Feixe no prato fixo", "Cabos da coroa"] + [f"Cassete {i}" for i in range(1, gerar.NC + 1)]
tub = []   # (peça, id do tubo, cor, p0, p1, r)
for nome in alvo:
    scad = f'include <{gerar.VER3D}>\nvista = "torre"; giro = 0; gaveta_aberta = -1; PECA = "-";\n{pecas[nome]}\n'
    h = hashlib.md5(scad.encode() + open("../torre.scad", 'rb').read()).hexdigest()[:12]
    if not os.path.exists(f"_cache/{h}.csg"):
        open(f"_cache/{h}.scad", "w").write(scad)
        r = subprocess.run(["openscad", "-o", os.path.abspath(f"_cache/{h}.csg"), os.path.abspath(f"_cache/{h}.scad")], capture_output=True, text=True)
        if "WARNING" in r.stderr or "ERROR" in r.stderr: print(nome, [l for l in r.stderr.splitlines() if "WARN" in l or "ERR" in l][:5])
    tree = P(tokenize(open(f"_cache/{h}.csg").read())).all()
    cont = [0]
    def walk(nds, M, tid, cor):
        for name, a, ch in nds:
            if name == 'color':
                cont[0] += 1; walk(ch, M, f"{nome}#{cont[0]}", a.get('c', a.get('_pos', [None])[0])); continue
            if name == 'multmatrix':
                walk(ch, M @ np.array(a['_pos'][0] if '_pos' in a else a['m'], float), tid, cor); continue
            if name == 'hull':
                es = []
                def esf(n2, M2):
                    for nm, a2, c2 in n2:
                        if nm == 'multmatrix': esf(c2, M2 @ np.array(a2['_pos'][0] if '_pos' in a2 else a2['m'], float))
                        elif nm == 'sphere': es.append(((M2 @ [0, 0, 0, 1])[:3], float(a2.get('r', 1))))
                        elif nm in ('group', 'union'): esf(c2, M2)
                esf(ch, M)
                if len(es) == 2: tub.append((nome, tid, str(cor), es[0][0], es[1][0], es[0][1])); continue
            walk(ch, M, tid, cor)
    walk(tree, np.eye(4), f"{nome}#0", None)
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
print(len(tub), "trechos,", len({t[1] for t in tub}), "tubos/fios")
ruins = {}
for i in range(len(tub)):
    for j in range(i + 1, len(tub)):
        A, B = tub[i], tub[j]
        if A[1] == B[1]: continue
        # trechos que se continuam (ponta com ponta, mesmo raio): emenda de um tubo só (feixe fixo → coluna)
        if min(np.linalg.norm(x - y) for x in (A[3], A[4]) for y in (B[3], B[4])) < 0.01: continue
        # o mesmo cabo continuando do prato fixo para a torre (mesma cor, ponta com ponta no eixo): não são dois
        if A[2] == B[2] and "Feixe no prato fixo" in (A[0] + B[0]) and min(np.linalg.norm(x - y) for x in (A[3], A[4]) for y in (B[3], B[4])) < A[5] + B[5] + 1: continue
        g = segdist(A[3], A[4], B[3], B[4]) - A[5] - B[5]
        k = tuple(sorted((A[1] + " " + A[2], B[1] + " " + B[2])))
        if g < 0.5 and (k not in ruins or g < ruins[k][0]):
            ruins[k] = (g, (A[3] + A[4]) / 2)
for k, (g, p) in sorted(ruins.items(), key=lambda x: x[1][0]):
    print(f"{g:6.2f} mm  {k[0]}  ×  {k[1]}   perto de {np.round(p, 1).tolist()}")
print(len(ruins), "pares com folga < 0,5 mm")
