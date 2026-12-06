#!/usr/bin/env python3
"""acesso_chave.py: confere se a chave alcança CADA parafuso, na ordem do MONTAGEM.md (rodada 18g).

Para cada parafuso de FIXADORES() (torre.scad), no passo em que ele é apertado, só existem as peças já montadas até ali
(ou, nos passos de bancada, só as peças daquele subconjunto). Do lado da cabeça sai a ferramenta, e ela não pode bater
em nenhuma peça presente nem na mesa (nos passos com a torre em pé). Testa, nesta ordem:
  RETA:   chave de fenda/bit Ø4,5 × 70 + cabo Ø24 × 100 (a chave comum);
  CURTA:  haste Ø4,5 × 40 + cabo Ø24 × 50 (chave toco);
  LONGA:  haste Ø4,5 × 150 + cabo Ø24 × 100 (bit longo);
  L:      chave L (Allen) de 2–2,5 mm: perna curta de 18 mm no eixo + perna longa de 65 mm para o lado (os dedos, Ø8, de 25 a 65 mm),
          e ela tem de girar pelo menos 60° (3 posições seguidas a cada 30° livres).
Resultado de cada grupo: quantos saem com cada ferramenta e os que não saem com nenhuma (com a peça que bate).
Usa as peças no lugar do cache do validar_juntas.py (_validar/), e as gera se faltarem.

Uso: solidcraft/.venv/bin/python acesso_chave.py [-v]
"""
import os, sys, math, re
from concurrent.futures import ThreadPoolExecutor
import numpy as np
import manifold3d as mf

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import validar_juntas as vj

# Passos do MONTAGEM.md. pecas: prefixos das peças que entram neste passo (ficam na torre daí em diante);
# bancada: o passo é feito fora da torre, só com estas peças; mesa: a torre está em pé na mesa (z = -3 no mundo).
ETAPAS = [
    dict(passo="2.1 prato + rolamento", pecas=["prato_setor_", "rolamento"], grupos=["prato-rolamento"]),
    dict(passo="2.2 poste", pecas=["poste_fixo"], grupos=["poste-prato"]),
    dict(passo="2.3a trava na base (bancada, base de cabeça para baixo)", bancada=["base_setor_", "trava_giro"], grupos=["trava-base"]),
    dict(passo="2.3b base no rolamento (por baixo, pelos furos do prato)", pecas=["base_setor_", "trava_giro"], grupos=["rolamento-base"], calco=True),
    dict(passo="2.4 coluna central", pecas=["coluna_central"], grupos=["coluna central-base"]),
    dict(passo="2.5a colunas no setor do piso (bancada)", bancada=["piso_setor_", "coluna"], grupos=["coluna-piso"]),
    dict(passo="2.5b setores do piso na base", pecas=["piso_setor_", "coluna"], grupos=["piso-base"]),
    dict(passo="3.1 ombro nas colunas (de dentro, antes do deck)", pecas=["ombro_setor_"], grupos=["ombro-coluna"]),
    dict(passo="3.2 deck na bancada (de cabeça para baixo)", bancada=["deck_terco_", "bandeja_gota", "suporte_camara", "cilindro_camara", "trilho_cassete", "chamine"],
         grupos=["câmara-bandeja-deck", "cilindro-deck", "trilho-deck", "chaminé-deck"]),
    dict(passo="3.3 deck no ombro + canaleta", pecas=["canaleta", "deck_terco_", "bandeja_gota", "suporte_camara", "cilindro_camara", "trilho_cassete", "chamine"],
         grupos=["deck-ombro", "canaleta-deck"]),
    dict(passo="4.1a tambor: juntar os 3 setores de baixo (bancada, por dentro)", bancada=["tambor_setor_"], grupos=["tambor-junta"]),
    dict(passo="4.1b tambor + faixa no ombro", pecas=["tambor_setor_", "acrilico_faixa"], grupos=["tambor-deck-ombro"]),
    dict(passo="4.2 anel de cima do tambor", pecas=["tambor_anel_"], grupos=["anel-tambor"]),
    dict(passo="4.3 porta", pecas=["porta", "acrilico_porta", "pino_porta"], grupos=[]),
    dict(passo="5 câmara, anel-guia, cassetes", pecas=["camara", "frasco_camara", "guia_saidas", "cassete"], grupos=["anel-guia-cilindro"]),
    dict(passo="6 gaveta: braço no berço (bancada)", bancada=["berco_", "braco_"], grupos=["berço-braço"]),
    dict(passo="7 coroa: piso na casca (bancada)", bancada=["coroa_terco_", "piso_coroa_terco_"], grupos=["coroa: piso-casca"]),
    dict(passo="8 suporte dos frascos externos no prato (D4, por fora, com a torre montada)", pecas=["suporte_frascos", "frasco_externo"], grupos=["suporte-prato"]),
]
TOL = 0.5           # mm³
CALCO = 40          # mm: altura dos calços para os parafusos por baixo do prato (passo 2.3b)

def cil(r, h, z0=0.0, n=20):
    return mf.Manifold.cylinder(h, r, r, n).translate([0, 0, z0])

def base_eixo(e):
    e = np.array(e, float); e /= np.linalg.norm(e)
    a = np.array([1.0, 0, 0]) if abs(e[0]) < 0.9 else np.array([0, 1.0, 0])
    u = np.cross(e, a); u /= np.linalg.norm(u); v = np.cross(e, u)
    return e, u, v

def no_eixo(m, p, e):
    """m feito ao longo de +z → começa em p e segue e."""
    return vj.orienta(m, p, e)

def ferramentas(f):
    grupo, p, d, Lp, cab, fim = f
    e = -np.array(d, float); e /= np.linalg.norm(e)              # sai da cabeça para fora
    s0 = 0.3 if cab == "esc" else 2.3
    p = np.array(p, float)
    reta = no_eixo(cil(2.25, 70, s0) + cil(12, 100, s0 + 70), p, e)
    longa = no_eixo(cil(2.25, 150, s0) + cil(12, 100, s0 + 150), p, e)
    curta = no_eixo(cil(2.25, 40, s0) + cil(12, 50, s0 + 40), p, e)
    _, u, v = base_eixo(e)
    perna = no_eixo(cil(1.25, 18, s0), p, e)
    pe = p + e * (s0 + 18)
    Ls = []
    for k in range(12):
        a = math.radians(30 * k); w = math.cos(a) * u + math.sin(a) * v
        Ls.append(perna + no_eixo(cil(1.25, 65, -1.25) + cil(4, 40, 25), pe, w))   # a chave Ø2,5 e, de 25 a 65 mm, os dedos (Ø8)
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
    h = vj.deps_hash()
    tarefas = [(n, k) for n, q, t in LISTA for k in range(q) if n != "tubos"]
    with ThreadPoolExecutor(max_workers=os.cpu_count() or 4) as ex:
        res = list(ex.map(lambda t: vj.renderiza(t[0], t[1], h), tarefas))
    P = {}
    for n, k, stl, err in res:
        if stl is None: continue
        m = vj.stl_para_manifold(stl)
        if not m.is_empty(): P[f"{n}#{k}"] = m
    PBB = {nm: m.bounding_box() for nm, m in P.items()}
    mesa = mf.Manifold.cube([1200, 1200, 200], True).translate([0, 0, -3 - 100])
    calco = mf.Manifold.cube([1200, 1200, 200], True).translate([0, 0, -3 - CALCO - 100])
    PBB["MESA"] = mesa.bounding_box(); PBB["MESA (em calços de %d mm)" % CALCO] = calco.bounding_box()
    na_torre = []
    usados = set(); resumo = []; ruins = 0
    def de(prefixos): return [nm for nm in P if any(nm.split("#")[0].startswith(x) for x in prefixos)]
    for et in ETAPAS:
        if "bancada" in et: presentes = [(nm, P[nm]) for nm in de(et["bancada"])]
        else:
            na_torre += [nm for nm in de(et["pecas"]) if nm not in na_torre]
            presentes = [(nm, P[nm]) for nm in na_torre]
            presentes.append(("MESA (em calços de %d mm)" % CALCO, calco) if et.get("calco") else ("MESA", mesa))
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
        for g in et["grupos"]:
            gi = [(f, r) for f, r in zip(fs, rs) if f[0] == g]
            c = {k: sum(1 for f, r in gi if r[0] == k) for k in cont}
            for k in cont: cont[k] += c[k]
            NOME = {"reta": "chave reta", "curta": "chave toco (40)", "longa": "chave longa (150)", "L": "chave L", "nenhuma": "NENHUMA"}
            txt = ", ".join(f"{c[k]} {NOME[k]}" for k in cont if c[k])
            print(f"   {g:22s} {len(gi):3d}: {txt}")
            for f, r in gi:
                if r[0] == "nenhuma" or ("-v" in sys.argv and r[0] != "reta"):
                    print(f"      {'SEM ACESSO' if r[0] == 'nenhuma' else r[0]:10s} em {np.round(f[1], 1).tolist()}: a chave reta bate em {sorted(set(x.split('#')[0] for x in r[1]))[:4]}")
        ruins += cont["nenhuma"]
        resumo.append((et["passo"], cont))
    faltou = sorted(set(f[0] for f in FIX) - usados)
    if faltou: print("\nGRUPOS FORA DO ROTEIRO (não testados):", faltou); ruins += len(faltou)
    tot = {k: sum(c[k] for _, c in resumo) for k in ("reta", "curta", "longa", "L", "nenhuma")}
    print(f"\n{len(FIX)} parafusos: {tot['reta']} com chave reta, {tot['curta']} com chave toco, {tot['longa']} só com chave longa, {tot['L']} só com chave L, {tot['nenhuma']} sem acesso")
    print("RESULTADO:", "TODOS ALCANÇÁVEIS" if ruins == 0 else f"{ruins} problemas")
    sys.exit(0 if ruins == 0 else 1)

if __name__ == "__main__":
    main()
