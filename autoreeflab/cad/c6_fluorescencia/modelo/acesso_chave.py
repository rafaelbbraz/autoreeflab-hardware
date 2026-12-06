#!/usr/bin/env python3
"""acesso_chave.py — C6 (cópia adaptada do ../../c4_eletroquimica/modelo/acesso_chave.py, que veio do
monitor-diy/torre_tc/acesso_chave.py; os originais não foram mexidos).

Confere se a chave alcança CADA parafuso, na ordem de montagem do LEIAME.md. No passo em que o parafuso é apertado só
existem as peças já montadas até ali (ou, nos passos de bancada, só as do subconjunto). Ferramentas (as da torre):
  RETA: haste Ø4,5 × 70 + cabo Ø24 × 100; CURTA: Ø4,5 × 40 + cabo Ø24 × 50; LONGA: Ø4,5 × 150 + cabo Ø24 × 100;
  L: chave L (perna curta 18 no eixo, perna longa 65 para o lado), girando ≥ 60°.
O QUE MUDOU: as etapas são as da C6; não há travas no vidro.
Uso: <venv>/python acesso_chave.py [-v]
"""
import os, sys, math
from concurrent.futures import ThreadPoolExecutor
import numpy as np
import manifold3d as mf

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import validar_juntas as vj

# pecas/bancada: prefixos do nome da peça ("trava_vidro#2" = só aquela cópia)
ETAPAS = [
    dict(passo="1 eletrônica na tampa (bancada, tampa de face para baixo, colunas para cima)",
         bancada=["tampa_caixa", "prensa_", "pico_w", "placa_a", "placa_potencia"], grupos=["pico-tampa (nylon M2)", "placa_A-tampa (inox M3)", "perfurada-tampa (inox M3)"]),
    dict(passo="2 óptica na câmara (bancada): pilhas dos LEDs + tampas; filtros, espaçadores, placas dos detectores + coberturas",
         bancada=["camara", "bucha_led", "led_", "filtro_", "espacador_", "placa_det", "tampa_led", "cobertura_det"],
         grupos=["tampa_led-câmara (inox M3)", "cobertura-placa_det-câmara (inox M3)"]),
    dict(passo="3 câmara, caixa e berço na base (parafusos escareados por baixo)",
         pecas=["base", "camara", "bucha_led", "led_", "filtro_", "espacador_", "placa_det", "tampa_led", "cobertura_det", "caixa", "suporte_frascos"],
         grupos=["base-câmara (inox M3)", "base-caixa (inox M3)", "base-suporte_frascos (inox M3)"]),
    dict(passo="4 minis nos berços (motor para dentro), régua das minis, presilha do coletor", pecas=["mini", "regua_minis", "presilha_"],
         grupos=["regua_minis-caixa (inox M3)", "presilha_coletor-caixa (inox M3)"]),
    dict(passo="5 cubeta e rubi; tampa da câmara", pecas=["cubeta", "rubi", "tampa_camara"], grupos=["tampa-câmara (inox M3)"]),
    dict(passo="6 tampa de trás (com a eletrônica)", pecas=["tampa_caixa", "prensa_", "pico_w", "placa_a", "placa_potencia"], grupos=["tampa-caixa (inox M3)"]),
    dict(passo="7 casco com o acrílico já colado, por cima de tudo (4 M3 por baixo da base); frascos no berço", pecas=["casco", "acrilico", "frasco"], grupos=["base-casco (inox M3)"]),
]
TOL = 0.5

def cil(r, h, z0=0.0, n=20):
    return mf.Manifold.cylinder(h, r, r, n).translate([0, 0, z0])

def base_eixo(e):
    e = np.array(e, float); e /= np.linalg.norm(e)
    a = np.array([1.0, 0, 0]) if abs(e[0]) < 0.9 else np.array([0, 1.0, 0])
    u = np.cross(e, a); u /= np.linalg.norm(u); v = np.cross(e, u)
    return e, u, v

def ferramentas(f):
    grupo, p, d, Lp, cab, fim, tam = f
    e = -np.array(d, float); e /= np.linalg.norm(e)
    s0 = 0.3 if cab == "esc" else (3.2 if tam == "M4" else 2.6)       # sai da face da cabeça
    p = np.array(p, float)
    reta = vj.orienta(cil(2.25, 70, s0) + cil(12, 100, s0 + 70), p, e)
    longa = vj.orienta(cil(2.25, 150, s0) + cil(12, 100, s0 + 150), p, e)
    curta = vj.orienta(cil(2.25, 40, s0) + cil(12, 50, s0 + 40), p, e)
    _, u, v = base_eixo(e)
    perna = vj.orienta(cil(1.25, 18, s0), p, e)
    pe = p + e * (s0 + 18)
    Ls = []
    for k in range(12):
        a = math.radians(30 * k); w = math.cos(a) * u + math.sin(a) * v
        Ls.append(perna + vj.orienta(cil(1.25, 65, -1.25) + cil(4, 40, 25), pe, w))
    return reta, curta, longa, Ls

def bate(t, presentes, PBB):
    tb = t.bounding_box(); quem = []
    for nm, m in presentes:
        b = PBB[nm]
        if not all(b[i] - 0.5 <= tb[i + 3] and tb[i] - 0.5 <= b[i + 3] for i in range(3)): continue
        if (t ^ m).volume() > TOL: quem.append(nm)
    return quem

def main():
    LISTA, FIX = vj.le_lista()
    FIX = FIX
    h = vj.deps_hash()
    P, erros = vj.carrega([x for x in LISTA if x[0] != "cabos"], h)
    PBB = {nm: m.bounding_box() for nm, m in P.items()}
    def de(prefixos): return [nm for nm in P if any((nm == x) if "#" in x else nm.split("#")[0].startswith(x) for x in prefixos)]
    na_obra = []; usados = set(); resumo = []; ruins = 0
    for et in ETAPAS:
        if "bancada" in et: presentes = [(nm, P[nm]) for nm in de(et["bancada"])]
        else:
            na_obra += [nm for nm in de(et["pecas"]) if nm not in na_obra]
            presentes = [(nm, P[nm]) for nm in na_obra]
        fs = [f for f in FIX if f[0] in et["grupos"]]
        usados.update(et["grupos"])
        def testa(f):
            reta, curta, longa, Ls = ferramentas(f)
            q = bate(reta, presentes, PBB)
            if not q: return "reta", []
            if not bate(curta, presentes, PBB): return "curta", q
            q2 = bate(longa, presentes, PBB)
            if not q2: return "longa", q
            livres = [not bate(L, presentes, PBB) for L in Ls]
            if any(livres[i] and livres[(i + 1) % 12] and livres[(i + 2) % 12] for i in range(12)): return "L", q
            return "nenhuma", q2
        with ThreadPoolExecutor(max_workers=os.cpu_count() or 4) as ex:
            rs = list(ex.map(testa, fs))
        cont = {"reta": 0, "curta": 0, "longa": 0, "L": 0, "nenhuma": 0}
        print(f"\n{et['passo']}  ({len(fs)} parafusos)")
        NOME = {"reta": "chave reta", "curta": "chave toco (40)", "longa": "chave longa (150)", "L": "chave L", "nenhuma": "NENHUMA"}
        for g in et["grupos"]:
            gi = [(f, r) for f, r in zip(fs, rs) if f[0] == g]
            c = {k: sum(1 for f, r in gi if r[0] == k) for k in cont}
            for k in cont: cont[k] += c[k]
            print(f"   {g:40s} {len(gi):3d}: " + ", ".join(f"{c[k]} {NOME[k]}" for k in cont if c[k]))
            for f, r in gi:
                if r[0] == "nenhuma" or ("-v" in sys.argv and r[0] != "reta"):
                    print(f"      {'SEM ACESSO' if r[0] == 'nenhuma' else r[0]:10s} em {np.round(f[1], 1).tolist()}: a chave reta bate em {sorted(set(x.split('#')[0] for x in r[1]))[:4]}")
        ruins += cont["nenhuma"]; resumo.append((et["passo"], cont))
    faltou = sorted(set(f[0] for f in FIX) - usados)
    if faltou: print("\nGRUPOS FORA DO ROTEIRO (não testados):", faltou); ruins += len(faltou)
    tot = {k: sum(c[k] for _, c in resumo) for k in ("reta", "curta", "longa", "L", "nenhuma")}
    print(f"\n{len(FIX)} parafusos: {tot['reta']} com chave reta, {tot['curta']} com chave toco, "
          f"{tot['longa']} só com chave longa, {tot['L']} só com chave L, {tot['nenhuma']} sem acesso")
    print("RESULTADO:", "TODOS ALCANÇÁVEIS" if ruins == 0 else f"{ruins} problemas")
    sys.exit(0 if ruins == 0 else 1)

if __name__ == "__main__":
    main()
