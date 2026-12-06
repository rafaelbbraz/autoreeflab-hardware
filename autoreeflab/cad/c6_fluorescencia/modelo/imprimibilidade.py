#!/usr/bin/env python3
"""imprimibilidade.py — C6 (cópia adaptada do ../../c4_eletroquimica/modelo/imprimibilidade.py, que veio do
monitor-diy/torre_tc/imprimibilidade.py; os originais não foram mexidos).

Confere se cada STL de modelo/stl/ (na orientação de impressão, gerado pelo ./exportar.sh) sai na A1 sem suporte.
O QUE MUDOU: lê c6.scad; SUPORTE vazio (nenhuma peça precisa); FINA_OK = as exceções da parede de 2 mm da C6.

Fatia cada peça como o fatiador faz (camadas de 0,2 mm) e, em cada camada, compara com a camada de baixo:
  1. Balanço: a parte da camada que não tem material embaixo (com a tolerância de 45°). Cada pedaço solto no ar vira
     - PONTE: está apoiado dos dois lados e o vão é de até PONTE_MAX (o PETG atravessa no ar);
     - BALANÇO: preso de um lado só, avançando mais que BAL_MAX além da camada de baixo, ou ILHA: começa no ar.
       Esses precisam de suporte (problema).
  2. Parede fina: trecho da camada mais estreito que PAREDE_MIN (2 linhas do bico de 0,4). Menos que isso o fatiador
     faz 1 linha só ou some com o trecho.
  3. Mesa: área da primeira camada e se a peça é alta e estreita demais para ficar de pé (descola ou tomba).
  4. Furos de inserto: cada inserto (FIXADORES do c6.scad) levado para a orientação de impressão; furo deitado sai
     levemente oval: aviso, não problema.
  5. Parede de projeto < 2 mm (mais de 1,5 mm de altura): problema, salvo as exceções de FINA_OK.
  6. (T79) Peça impressa em um pedaço só: as camadas fatiadas têm de se sobrepor; ligação mais fina que uma camada
     (película de 0,01 mm que a malha conta como ligada) é problema.

Uso: <venv>/python imprimibilidade.py [filtro] [-v]
"""
import os, sys, math, json, re, subprocess
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
import numpy as np
import manifold3d as mf

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import validar_juntas as vj

CAMADA = 0.2         # mm
TAN = 1.0            # 45°: cada camada pode avançar CAMADA × TAN sem suporte
BAL_OK = 0.6         # mm: avanço numa camada que sai sem marca (≈ 72°)
BAL_MAX = 2.0        # mm: balanço curto (preso de um lado) que sai com leve caimento: aviso; acima disso, problema
PONTE_OK = 20.0      # mm: vão de ponte que o PETG faz bem na A1 (com ventoinha e velocidade de ponte)
PONTE_MAX = 35.0     # mm: até aqui é aviso (cai um pouco no meio); acima, problema
FINA_H = 1.5         # mm: parede fina só conta se tiver essa altura (a ponta de um chanfro é fina numa camada só)
PAREDE_MIN = 0.85    # mm: 2 linhas de 0,42
AREA_MIN = 0.4       # mm²: pedaços menores que isso são ruído do fatiamento
LIGA_MIN = 0.5       # mm²: área comum mínima entre camadas vizinhas para os pedaços contarem como ligados (T79)
MESA_MIN = 250.0     # mm² na primeira camada: abaixo disso (e com mais de 20 mm de altura), brim
ESBELTEZ_MAX = 7.0   # altura / √(área da primeira camada)

# SUPORTE PREVISTO (decisão de 2026-12-05: suporte de árvore só onde sai fácil e longe de encaixes). Cada entrada:
# (peça (regex), z de, z até, x/y do centro (None = qualquer), raio, o que é e como pintar no Bambu Studio). Um balanço
# nesta faixa vira "suporte previsto"; em qualquer outro lugar continua sendo problema.
SUPORTE = []   # C6: nenhuma peça precisa de suporte
PAREDE_PROJ = 2.0
# exceções da parede de 2 mm (peça (regex), x, y, raio na mesa, o que é)
FINA_OK = [(r"caixa", None, None, 0, "pinos de posição do Pico W (Ø1,8 nos furos Ø2,1 da placa)")]
def previsto(nome, g):
    for rx, z0, z1, c, raio, txt in SUPORTE:
        if re.fullmatch(rx, nome) and z0 <= g["z0"] and g["z1"] <= z1 and (c is None or math.hypot(g["cx"] - c[0], g["cy"] - c[1]) <= raio):
            return txt
    return None

def analisa(path):
    m = vj.stl_para_manifold(path)
    nome = os.path.splitext(os.path.basename(path))[0]
    if m.is_empty(): return nome, {"erro": "STL vazio ou não fecha"}
    bb = m.bounding_box(); H = bb[5]
    zs = np.arange(bb[2] + CAMADA / 2, H, CAMADA)
    bal, pontes, finas, finas2 = [], [], [], []
    ant = None
    # T79: conectividade da peça IMPRESSA. Cada pedaço de camada se liga aos pedaços da camada de baixo que ele SOBREPÕE
    # (área comum > LIGA_MIN); no fim a peça tem de ser um pedaço só. Pega ligações mais finas que uma camada (película
    # de 0,01 mm que o fatiador descarta), que a malha conta como ligadas.
    pai = {}
    def raiz(i):
        while pai[i] != i: pai[i] = pai[pai[i]]; i = pai[i]
        return i
    comps_ant = []
    a0 = None; ilhas0 = []
    for z in zs:
        L = m.slice(float(z))
        if L.is_empty(): ant = L; comps_ant = []; continue
        comps = [c for c in L.decompose() if c.area() > AREA_MIN]
        ids = []
        for c in comps:
            i = len(pai); pai[i] = i; ids.append(i)
            for (j, cb) in comps_ant:
                if (c ^ cb).area() > min(LIGA_MIN, 0.8 * min(c.area(), cb.area())): pai[raiz(i)] = raiz(j)   # ilha pequena (miolo de letra gravada) liga pela própria área
        comps_ant = list(zip(ids, comps))
        if a0 is None:
            a0 = L.area(); ilhas0 = [c.area() for c in L.decompose()]
        # parede fina: o que some ao abrir (erodir e dilatar) com metade da largura mínima
        r = PAREDE_MIN / 2
        aberto = L.offset(-r, mf.JoinType.Round).offset(r, mf.JoinType.Round)
        for c in (L - aberto).decompose():
            if c.area() > AREA_MIN:
                b = c.bounds(); finas.append((round(float(z), 1), round(c.area(), 1), [round(b[0]), round(b[1])], [round(b[2]), round(b[3])]))
        r2 = PAREDE_PROJ / 2 - 0.05
        aberto2 = L.offset(-r2, mf.JoinType.Round).offset(r2, mf.JoinType.Round)
        for c in (L - aberto2).decompose():
            if c.area() > 1.0:
                b = c.bounds(); finas2.append((round(float(z), 1), round(c.area(), 1), [round(b[0]), round(b[1])], [round(b[2]), round(b[3])]))
        if ant is not None and not ant.is_empty():
            sup = ant.offset(CAMADA * TAN + 0.02, mf.JoinType.Round)
            U = L - sup
            if U.area() > AREA_MIN:
                for c in U.decompose():
                    ac = c.area()
                    if ac < AREA_MIN: continue
                    # quanto o pedaço avança além da camada de baixo
                    d = None
                    for dd in (0.4, 0.6, 1.0, 1.5, 2, 3, 4, 6, 8, 10, 15, 20, 30, 50, 80):
                        if (c - ant.offset(dd, mf.JoinType.Round)).area() < 0.02 * ac + 0.05: d = dd; break
                    if d is None: d = 999
                    if d <= BAL_OK: continue
                    anel = c.offset(0.7, mf.JoinType.Round) - c.offset(0.3, mf.JoinType.Round)   # (c já está 0,22 para dentro da borda)
                    contato = (anel ^ ant).decompose()
                    nc = sum(1 for k in contato if k.area() > 0.05)
                    if anel.area() > 0 and (anel - ant).area() < 0.15 * anel.area(): nc = max(nc, 2)   # teto de furo: apoiado em volta toda
                    elif anel.area() > 0 and (anel ^ ant).area() > 0.45 * anel.area(): nc = max(nc, 2)  # apoiado em 3 lados (U): ponte
                    b = c.bounds()
                    reg = (round(float(z), 1), round(ac, 1), d, nc, [round(b[0]), round(b[1])], [round(b[2]), round(b[3])])
                    if nc >= 2 and 2 * d <= PONTE_MAX: pontes.append(reg)
                    else: bal.append(reg)          # nc = 0: ilha (começa no ar); nc = 1: balanço
        ant = L
    return nome, {"H": round(H, 1), "mesa": round(a0 or 0), "ilhas0": [round(x, 1) for x in ilhas0],
                  "bal": bal, "pontes": pontes, "finas": finas, "finas2": finas2,
                  "pedacos": len({raiz(i) for i in pai}) if pai else 0}

def transf(nome, h):
    """orientação de impressão da peça: 4 cubinhos no MUNDO (MARCO = true) passam pelo mesmo peca(n)."""
    out = os.path.join(vj.CACHE, f"marco_{nome}_{h}.stl")
    if not os.path.exists(out):
        subprocess.run(["openscad", "-o", out, "-D", f'PECA="{nome}"', "-D", "MARCO=true", vj.SCAD], capture_output=True)
    if not os.path.exists(out): return None
    cs = vj.stl_para_manifold(out).decompose()
    if len(cs) != 4:   # o trilho do cassete é impresso direto de trilho_c() (só giros em z e espelho em y + deitado): rotate([-90, 0, 0])
        return None
    cs = sorted(cs, key=lambda c: c.volume())
    dst = np.array([(np.array(c.bounding_box()[:3]) + np.array(c.bounding_box()[3:])) / 2 for c in cs])
    src = np.array([(0.5, 0.5, 0.5), (101, 1, 1), (1.5, 101.5, 1.5), (2, 2, 102)])
    Rm, *_ = np.linalg.lstsq(src[1:] - src[0], dst[1:] - dst[0], rcond=None)
    return Rm.T

def fina_ok(nome, g):
    for rx, x, y, raio, txt in FINA_OK:
        if re.fullmatch(rx, nome) and (x is None or math.hypot(g["cx"] - x, g["cy"] - y) <= raio): return txt
    return None

def insertos(LISTA, FIX):
    """cada inserto: em pé (furo vertical na impressão: igual ao teste_inserto_bloco) ou deitado (furo sai levemente oval)."""
    h = vj.deps_hash()
    imp = [(n, q) for n, q, t in LISTA if t == "impressa"]
    F = [f for f in FIX if f[5] in ("ins", "porca")]
    def um(nq):
        n, q = nq
        nome, k, stl, err = vj.renderiza(n, 0, h)
        if stl is None: return n, q, None, []
        m = vj.stl_para_manifold(stl); bb = m.bounding_box()
        meus = []
        for f in F:
            d = np.array(f[2], float); d /= np.linalg.norm(d); c = np.array(f[1], float) + d * (f[3] + (2.85 if f[5] == "ins" else 1.2))
            if not all(bb[i] - 1 <= c[i] <= bb[i + 3] + 1 for i in range(3)): continue
            lado, vmin = (5.6, 40) if f[5] == "ins" else (9.0, 200)   # o cubo passa da parede do furo/rebaixo: só conta na peça que o tem
            if (m ^ mf.Manifold.cube([lado, lado, lado], True).translate(c.tolist())).volume() > vmin: meus.append(d)
        return n, q, transf(n, h), meus
    with ThreadPoolExecutor(max_workers=os.cpu_count() or 4) as ex:
        res = list(ex.map(um, imp))
    pe = dei = 0; lista_dei = []; sem = []
    for n, q, Rm, meus in res:
        if not meus: continue
        if Rm is None: sem.append(f"{n} ({len(meus)} × {q})"); continue
        v = sum(1 for d in meus if abs((Rm @ d)[2]) > 0.9)
        pe += v * q; dei += (len(meus) - v) * q
        if len(meus) - v: lista_dei.append(f"{n}: {len(meus) - v} × {q}")
    return pe, dei, lista_dei, sem

def agrupa(regs, dz=1.0):
    """junta registros de camadas seguidas no mesmo lugar: (z0, z1, área máx, avanço máx, centro)."""
    out = []
    for z, a, *rest in regs:
        lo, hi = rest[-2], rest[-1]; cx, cy = (lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2
        d = rest[0] if len(rest) == 4 else None
        for g in out:
            if z - g["z1"] <= dz + 1e-6 and abs(g["cx"] - cx) < 15 and abs(g["cy"] - cy) < 15:
                g["z1"] = z; g["a"] = max(g["a"], a); g["d"] = max(g["d"] or 0, d or 0); break
        else:
            out.append({"z0": z, "z1": z, "a": a, "d": d, "cx": cx, "cy": cy})
    return out

def main():
    args = [a for a in sys.argv[1:] if not a.startswith("-")]
    filtro = args[0] if args else ""
    pasta = os.path.join(AQUI, "stl")
    stls = sorted(os.path.join(pasta, f) for f in os.listdir(pasta) if f.endswith(".stl") and filtro in f)
    with ProcessPoolExecutor(max_workers=os.cpu_count() or 4) as ex:
        R = dict(ex.map(analisa, stls))
    probs = 0; avisos = 0; suportes = {}
    for nome in sorted(R):
        r = R[nome]
        if "erro" in r: print(f"\n{nome}: {r['erro']}"); probs += 1; continue
        bal_todos = agrupa([x for x in r["bal"] if x[2] > BAL_MAX or x[3] == 0])
        sup = [(g, previsto(nome, g)) for g in bal_todos if previsto(nome, g)]
        bal = [g for g in bal_todos if not previsto(nome, g)]
        if sup: suportes.setdefault(nome, sorted(set(t for g, t in sup)))
        curto = agrupa([x for x in r["bal"] if not (x[2] > BAL_MAX or x[3] == 0)])
        pon_av = agrupa([x for x in r["pontes"] if 2 * x[2] > PONTE_OK])
        pon = agrupa(r["pontes"])
        fin = [g for g in agrupa(r["finas"], 0.6) if g["z1"] - g["z0"] >= FINA_H - 1e-6 and g["a"] >= 0.6]
        fin2_t = [g for g in agrupa(r["finas2"], 0.6) if g["z1"] - g["z0"] >= FINA_H - 1e-6]
        fin2 = [g for g in fin2_t if not fina_ok(nome, g)]
        if len(fin2_t) > len(fin2): suportes.setdefault("_finas_ok", set()).add(f"{nome}: {fina_ok(nome, [g for g in fin2_t if fina_ok(nome, g)][0])}")
        esb = r["H"] / math.sqrt(max(r["mesa"], 1))
        mesa_ruim = esb > ESBELTEZ_MAX
        brim = r["mesa"] < MESA_MIN and r["H"] > 20
        solta = r.get("pedacos", 1) > 1
        if solta: print(f"\n{nome}: SAI EM {r['pedacos']} PEDAÇOS NA IMPRESSÃO (ligação mais fina que uma camada de {CAMADA} mm)")
        p = len(bal) + len(fin) + len(fin2) + mesa_ruim + solta; a = len(curto) + len(pon_av) + brim
        probs += p; avisos += a
        linha = f"{nome:22s} h {r['H']:5.0f}  mesa {r['mesa']:6.0f} mm²  esbeltez {esb:4.1f}  pontes {len(pon):2d}"
        print(("!! " if p else " ~ " if a else "   ") + linha + (f"  PROBLEMAS {p}" if p else "") + (f"  avisos {a}" if a else "") + (f"  suporte previsto {len(sup)}" if sup else ""))
        if mesa_ruim: print(f"      MESA: alta e estreita demais (altura / √área = {esb:.1f}; ilhas {r['ilhas0'][:6]})")
        if brim: print(f"      aviso: pouca área na mesa ({r['mesa']} mm²) para {r['H']} mm de altura: imprimir com brim de 5 mm")
        for g in bal[:8]: print(f"      BALANÇO/ILHA z {g['z0']}–{g['z1']}: avança {g['d']} mm, {g['a']} mm² em ({g['cx']:.0f}, {g['cy']:.0f})")
        for g in fin[:8]: print(f"      PAREDE FINA z {g['z0']}–{g['z1']}: {g['a']} mm² em ({g['cx']:.0f}, {g['cy']:.0f})")
        for g in fin2[:8]: print(f"      PAREDE < 2 mm z {g['z0']}–{g['z1']}: {g['a']} mm² em ({g['cx']:.0f}, {g['cy']:.0f})")
        if "-v" in sys.argv:
            for g in curto[:8]: print(f"      aviso: balanço curto z {g['z0']}–{g['z1']}: {g['d']} mm, {g['a']} mm² em ({g['cx']:.0f}, {g['cy']:.0f})")
            for g in pon_av[:8]: print(f"      aviso: ponte longa z {g['z0']}–{g['z1']}: vão ~{2 * g['d']} mm, {g['a']} mm² em ({g['cx']:.0f}, {g['cy']:.0f})")
    finas_ok = suportes.pop("_finas_ok", set())
    if finas_ok:
        print("\nPAREDE < 2 mm DE PROPÓSITO:"); [print("   " + x) for x in sorted(finas_ok)]
    if True:
        LISTA, FIX = vj.le_lista()
        pe, dei, ld, sem = insertos(LISTA, FIX)
        print(f"\nINSERTOS E PORCAS: {pe} em furo em pé e {dei} em furo deitado (sai levemente oval: aviso)" + (f"; sem orientação: {sem}" if sem else ""))
        for x in ld: print("   deitado — " + x)
    if suportes:
        print("\nSUPORTE PREVISTO (pintar só aqui; o resto sai sem suporte):")
        for n, ts in suportes.items():
            for t in ts: print(f"   {n}: {t}")
    json.dump({"pecas": R, "suportes": suportes}, open(os.path.join(vj.CACHE, "imprimibilidade.json"), "w"), indent=1)
    print("\nRESULTADO:", ("IMPRIME" + (f" (suporte só nos {sum(len(v) for v in suportes.values())} lugares previstos)" if suportes else " SEM SUPORTE") if probs == 0 else f"{probs} problemas") + f" ({avisos} avisos: balanço curto ou ponte longa; -v mostra)")
    sys.exit(0 if probs == 0 else 1)

if __name__ == "__main__":
    main()
