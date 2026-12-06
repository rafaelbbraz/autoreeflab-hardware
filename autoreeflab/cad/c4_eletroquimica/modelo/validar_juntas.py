#!/usr/bin/env python3
"""validar_juntas.py — C4 (cópia adaptada do monitor-diy/torre_tc/validar_juntas.py, rodada 18g; o original não foi mexido).

Confere, por geometria, que TODA peça da C4 está presa e nada fica solto. Fonte única: c4.scad. Dele saem
  LISTA_PECAS: cada peça (impressa, comprada, ambiente = o vidro do sump, cabo) e quantas cópias tem;
  montada(n, k): a cópia k no lugar;
  FIXADORES(): cada parafuso [grupo, p, d, Lp, cabeça, fim, tamanho] (M2, M2.5, M3; fim "ins" = inserto, "porca").

Testes (os mesmos da torre):
  1. Cada peça sai inteira (um sólido só) e nenhum furo fica fechado por dentro.
  2. Cópias iguais (mesmo STL) têm o mesmo volume e área.
  3. Interferência: duas peças não ocupam o mesmo lugar (> 1 mm³). Feito ANTES de juntar as peças rosqueadas/coladas,
     então o prensa-cabo × furo, o SMA × fêmea, a porca × rebaixo também são conferidos.
  4. Cada parafuso: furo de passagem alinhado, cabeça assenta (escareado onde é escareado), inserto (ou porca) com furo
     e parede em volta, cabeça e inserto em peças diferentes.
  5. Travamento: cada conjunto é empurrado 0,6 mm em ±x, ±y, ±z e girado até a ponta andar 0,6 mm em volta dos 3 eixos.
     Algo tem de bater. Os únicos movimentos livres são os do projeto (LIVRE abaixo, com o porquê).
  6. Cabos não passam por dentro de peça.
  7. Uso: cada sonda sobe 30 mm (ajuste de altura) e sai inteira por cima; o regulador sai pelo trilho; a tampa da caixa
     sai para a frente sem os parafusos.

O QUE MUDOU EM RELAÇÃO À TORRE (e por quê):
  - eixos: a torre usa radial/tangencial/eixo da torre (RZ); aqui os movimentos são em x, y, z do mundo (vidro);
  - o "chão" é o VIDRO do sump (a torre usa o prato fixo); os ganchos não têm parafuso no vidro: o parafuso de nylon
    APERTA o vidro, então o gancho pode sair levantando e escorregar ao longo do vidro (é o projeto: atrito);
  - sem giro, gavetas, porta, cassetes e coroa (não existem aqui): livre_de() foi reescrito;
  - porca de nylon conta como inserto (a peça que segura a porca é a "dona" do parafuso), porque do lado da água não
    pode haver latão;
  - tamanhos M2/M2,5/M3 (a torre só tem M3).
Uso: <venv>/python validar_juntas.py [--sem-cache] [--tirar=<grupo>] | --autoteste
"""
import os, sys, json, re, hashlib, subprocess, struct, math, itertools
from concurrent.futures import ThreadPoolExecutor
import numpy as np
import manifold3d as mf

AQUI = os.path.dirname(os.path.abspath(__file__))
SCAD = os.path.join(AQUI, "c4.scad")
CACHE = os.path.join(AQUI, "_validar"); os.makedirs(CACHE, exist_ok=True)
DEPS = [SCAD]
CHAO = "vidro#0"
PASSO = 0.6; TOL_BATE = 0.3; TOL_INTERF = 1.0

# peças que viram UMA só para o teste de travamento (rosqueadas, coladas ou presas sem parafuso de junta)
UNIDAS = [("trava_vidro#0", "gancho_sondas#0", "parafuso de nylon rosqueado na porca de nylon presa no gancho"),
          ("trava_vidro#1", "gancho_sondas#0", "idem"), ("trava_vidro#2", "gancho_caixa#0", "idem"), ("trava_vidro#3", "gancho_caixa#0", "idem"),
          ("sonda_temp#0", "haste_temp#0", "rosca 1/4\"-28 da PT-1000 apertada pela porca de nylon no fundo da haste"),
          ("porca_pt1000#0", "haste_temp#0", "idem"), ("arruela_pt1000#0", "haste_temp#0", "idem"),
          ("prensa_m16#0", "caixa#0", "prensa-cabo rosqueado com contraporca"), ("prensa_m16#1", "caixa#0", "idem"), ("prensa_m16#2", "caixa#0", "idem"),
          ("prensa_m12#0", "caixa#0", "idem"), ("luva_sma#0", "caixa#0", "apertada pela vedação do prensa-cabo"), ("luva_sma#1", "caixa#0", "idem"),
          ("luva_sma#2", "caixa#0", "idem"), ("sma_sonda#0", "isccb2#0", "SMA rosqueado na fêmea do carrier"), ("sma_sonda#1", "isccb2#1", "idem"),
          ("sma_sonda#2", "isccb2#2", "idem"), ("cordao_vedacao#0", "tampa_caixa#0", "cordão no canal da tampa"),
          ("oring_12#0", "regua_sondas#0", "anel preso no rebaixo pela tampa da régua"), ("oring_12#1", "regua_sondas#0", "idem"), ("oring_18#0", "regua_sondas#0", "idem")]

# Movimentos livres por projeto. x, y, z do mundo; r* = giro em volta do eixo pelo centro do conjunto.
def livre_de(nomes):
    s = set(nomes)
    if any(n.startswith("gancho_") for n in s):
        return {"+z", "+y", "-y"}    # gancho no vidro: preso por atrito do parafuso de nylon; sai levantando, pode escorregar ao longo do vidro
    if s in ({"sonda_ph#0"}, {"sonda_orp#0"}, {"haste_temp#0"}):
        return {"+z", "rz+", "rz-"}  # sonda no anel de silicone: sobe (ajuste de altura) e gira na mão; a capa/aba apoia na tampa da régua
    if s == {"regulador#0"}:
        return {"+z"}                # regulador: desliza no trilho para cima (troca); preso pelos fios soldados
    return set()

# rc = raio do corpo; cabeça panela (ISO 7045 / DIN 7985); inserto (furo e comprimento, ruthex); porca ISO 4032 (chave, altura)
TAM = {"M2": dict(rc=0.95, rpan=2.0, hpan=1.3, rins=1.6, lins=4.0, af=4.0, hn=1.6),
       "M2.5": dict(rc=1.2, rpan=2.5, hpan=1.6, rins=2.0, lins=5.7, af=5.0, hn=2.0),
       "M3": dict(rc=1.45, rpan=2.75, hpan=2.0, rins=2.0, lins=5.7, af=5.5, hn=2.4)}

def run(cmd): return subprocess.run(cmd, capture_output=True, text=True)

def deps_hash():
    h = hashlib.md5()
    for d in DEPS: h.update(open(d, 'rb').read())
    return h.hexdigest()[:10]

ECHO = {}
def le_lista():
    out = os.path.join(CACHE, "lista.echo")
    run(["openscad", "-o", out, "-D", 'PECA="LISTA"', SCAD])
    txt = open(out).read()
    def pega(nome):
        m = re.search(r'ECHO: ' + nome + r' = (\[.*\])\s*$', txt, re.M)
        return json.loads(m.group(1).replace("undef", "null"))
    for k in ("TRAVAS", "CABOS", "SUB", "COMP"): ECHO[k] = pega(k)
    return pega("LISTA"), pega("FIX")

def stl_para_manifold(path):
    b = open(path, 'rb').read()
    if b[:5] == b'solid':
        V = np.array([list(map(float, l.split()[1:4])) for l in b.decode(errors="ignore").splitlines() if l.strip().startswith('vertex')])
    else:
        n = struct.unpack('<I', b[80:84])[0]
        a = np.frombuffer(b[84:84 + n * 50], dtype=np.dtype([('n', '<3f4'), ('v', '<9f4'), ('a', '<u2')]))
        V = a['v'].reshape(-1, 3).astype(np.float64)
    if len(V) == 0: return mf.Manifold()
    q = np.round(V, 4)
    uq, inv = np.unique(q, axis=0, return_inverse=True)
    tri = inv.reshape(-1, 3).astype(np.uint32)
    tri = tri[(tri[:, 0] != tri[:, 1]) & (tri[:, 1] != tri[:, 2]) & (tri[:, 0] != tri[:, 2])]
    return mf.Manifold(mf.Mesh(vert_properties=uq.astype(np.float32), tri_verts=tri))

def renderiza(nome, k, h):
    stl = os.path.join(CACHE, f"{nome}#{k}_{h}.stl")
    if not os.path.exists(stl):
        r = run(["openscad", "--backend=Manifold", "--render", "-o", stl, "-D", f'PECA="{nome}"', "-D", f"INST={k}", "-D", "MONTADA=true", SCAD])
        if not os.path.exists(stl): return nome, k, None, r.stderr[-400:]
    return nome, k, stl, ""

# ---------------- parafusos
def orienta(m, p, d):
    """m feito ao longo de +z → começa em p, ao longo de d. Mesma convenção do eixo(d) do c4.scad
    (rotate([0, acos(dz), atan2(dy, dx)])), para o sextavado da porca cair igual ao rebaixo."""
    d = np.array(d, float); d /= np.linalg.norm(d)
    b = math.acos(max(-1.0, min(1.0, d[2]))); c = math.atan2(d[1], d[0]) if math.hypot(d[0], d[1]) > 1e-9 else 0.0
    Ry = np.array([[math.cos(b), 0, math.sin(b)], [0, 1, 0], [-math.sin(b), 0, math.cos(b)]])
    Rz = np.array([[math.cos(c), -math.sin(c), 0], [math.sin(c), math.cos(c), 0], [0, 0, 1]])
    return m.transform(np.hstack([Rz @ Ry, np.array(p, float).reshape(3, 1)]).tolist())

def sext(af, h, z0=0.0):
    """prisma sextavado (chave af) com um vértice em +y, como o rotate(90) hex() do c4.scad."""
    r = af / math.sqrt(3)
    return mf.Manifold.extrude(mf.CrossSection([[(r * math.cos(math.radians(90 + 60 * i)), r * math.sin(math.radians(90 + 60 * i))) for i in range(6)]]), h).translate([0, 0, z0])

def cil(r0, r1, h, z0=0.0, n=24):
    return mf.Manifold.cylinder(h, r0, r1, n).translate([0, 0, z0])

def fixador(f):
    grupo, p, d, Lp, cab, fim, tam = f
    T = TAM[tam]; rc, rp, hp, ri, li, af, hn = T["rc"], T["rpan"], T["hpan"], T["rins"], T["lins"], T["af"], T["hn"]
    rn = af / math.sqrt(3)
    corpo = cil(rc, rc, Lp + (li - 0.2 if fim == "ins" else hn))
    cabeca = cil(3.3, 1.5, 1.8) if cab == "esc" else cil(rp, rp, hp, -hp)
    ponta = cil(ri - 0.05, ri - 0.05, li, Lp) if fim == "ins" else sext(af, hn, Lp)
    assento = cil(3.6, 1.8, 1.8, 0.35) if cab == "esc" else cil(rp, rp, 0.5, 0.0)
    ponta_chk = cil(ri - 0.15, ri - 0.15, li - 0.4, Lp + 0.2) if fim == "ins" else sext(af - 0.2, hn - 0.2, Lp + 0.1)
    cab_chk = cil(3.2, 1.4, 1.75, 0.02) if cab == "esc" else cil(rp - 0.05, rp - 0.05, hp - 0.1, -hp + 0.05)
    meio = cil(rc + 1.55, rc + 1.55, max(Lp - 0.6, 0.2), 0.3) - cil(rc + 0.3, rc + 0.3, Lp + 1, -0.2)
    furo = cil(rc, rc, Lp + li - 0.7, 0.3) if fim == "ins" else cil(rc, rc, max(Lp - 0.3, 0.1), 0.3)
    anel = (cil(ri + 1.5, ri + 1.5, li - 0.7, Lp + 0.3) - cil(ri + 0.25, ri + 0.25, li, Lp + 0.2)) if fim == "ins" else \
           (cil(rn + 1.4, rn + 1.4, hn - 0.4, Lp + 0.2) - cil(rn + 0.4, rn + 0.4, hn, Lp))   # parede em volta do rebaixo da porca
    O = lambda m: orienta(m, p, d)
    return {"grupo": grupo, "p": p, "solido": O(corpo + cabeca), "ponta": O(ponta), "assento": O(assento), "furo": O(furo),
            "anel": O(anel), "meio": O(meio), "ponta_chk": O(ponta_chk), "cab_chk": O(cab_chk), "fim": fim, "cab": cab, "Lp": Lp}

# ---------------- movimentos
def rot_mat(eixo, ang):
    e = np.array(eixo, float); e /= np.linalg.norm(e)
    K = np.array([[0, -e[2], e[1]], [e[2], 0, -e[0]], [-e[1], e[0], 0]])
    return np.eye(3) + math.sin(ang) * K + (1 - math.cos(ang)) * K @ K

def move(m, R=None, c=(0, 0, 0), t=(0, 0, 0)):
    if R is None: R = np.eye(3)
    c = np.array(c, float); t = np.array(t, float)
    return m.transform(np.hstack([R, (c - R @ c + t).reshape(3, 1)]).tolist())

def _rho_v(V, p, e):
    e = np.array(e, float); e /= np.linalg.norm(e); w = V - np.array(p, float)
    return max(float(np.max(np.linalg.norm(w - np.outer(w @ e, e), axis=1))), 1.0)

def movimentos(m, eixos=()):
    bb = m.bounding_box(); lo = np.array(bb[:3]); hi = np.array(bb[3:]); c = (lo + hi) / 2
    V = np.asarray(m.to_mesh().vert_properties)[:, :3].astype(float)
    M = {}
    for nm, e in (("x", (1, 0, 0)), ("y", (0, 1, 0)), ("z", (0, 0, 1))):
        e = np.array(e, float)
        M["+" + nm] = (None, (0, 0, 0), PASSO * e); M["-" + nm] = (None, (0, 0, 0), -PASSO * e)
        th = PASSO / _rho_v(V, c, e)
        M["r" + nm + "+"] = (rot_mat(e, th), c, (0, 0, 0)); M["r" + nm + "-"] = (rot_mat(e, -th), c, (0, 0, 0))
    for nm, p0, d in eixos:
        th = PASSO / _rho_v(V, p0, d)
        M[nm + "+"] = (rot_mat(d, th), p0, (0, 0, 0)); M[nm + "-"] = (rot_mat(d, -th), p0, (0, 0, 0))
    return M

def bb_inter(a, b, folga=0.0):
    return all(a[i] - folga <= b[i + 3] and b[i] - folga <= a[i + 3] for i in range(3))

def carrega(LISTA, h):
    tarefas = [(n, k) for n, q, tipo in LISTA for k in range(q)]
    with ThreadPoolExecutor(max_workers=os.cpu_count() or 4) as ex:
        res = list(ex.map(lambda t: renderiza(t[0], t[1], h), tarefas))
    P = {}; erros = []
    for n, k, stl, err in res:
        if stl is None: erros.append(f"ERRO ao gerar {n}#{k}: {err}"); continue
        m = stl_para_manifold(stl)
        if m.is_empty(): erros.append(f"{n}#{k}: vazia (não existe no modelo)"); continue
        P[f"{n}#{k}"] = m
    return P, erros

def main():
    if "--sem-cache" in sys.argv:
        for f in os.listdir(CACHE): os.remove(os.path.join(CACHE, f))
    LISTA, FIX = le_lista()
    tirar = [a.split("=", 1)[1] for a in sys.argv if a.startswith("--tirar=")]
    if tirar: FIX = [f for f in FIX if f[0] not in tirar]; print("autoteste: sem", tirar)
    h = deps_hash()
    print(f"{sum(q for n, q, t in LISTA)} peças no lugar, {len(FIX)} parafusos. Renderizando (cache {h})…", flush=True)
    P, erros = carrega(LISTA, h)
    CABOS = P.pop("cabos#0", None)
    R = {"pedacos": [], "vazios": [], "copias": [], "interf": [], "paraf": [], "solta": [], "ok_livre": [], "tubos": [], "uso": []}
    # 1. inteira
    for nm, m in P.items():
        comp = m.decompose()
        if len(comp) < 2: continue
        pos = sorted([c for c in comp if c.volume() > 0], key=lambda c: -c.volume())
        neg = [c for c in comp if c.volume() <= 0]
        if neg: R["vazios"].append(f"{nm}: {len(neg)} furo(s) fechado(s) por dentro em " + str([[round(x) for x in c.bounding_box()[:3]] for c in neg[:4]]))
        corpo = pos[0]; soltos = []
        for c in pos[1:]:
            if c.min_gap(corpo, 0.05) > 0.02: soltos.append(c)
            else: corpo = corpo + c
        if soltos and not nm.startswith(("isccb2", "pico_w", "regulador", "sonda_", "prensa_", "trava_vidro", "sma_sonda")):   # compradas = vários corpos de propósito
            R["pedacos"].append(f"{nm}: {len(soltos)} pedaço(s) solto(s), ex. em {[round(x) for x in soltos[0].bounding_box()[:3]]} ({round(soltos[0].volume())} mm³)")
    # 2. cópias iguais (só as impressas)
    for n, q, tipo in LISTA:
        if q < 2 or tipo != "impressa": continue
        ref = P.get(f"{n}#0")
        dif = [k for k in range(1, q) if f"{n}#{k}" in P and abs(P[f"{n}#{k}"].volume() - ref.volume()) > 0.002 * ref.volume() + 1]
        if dif: R["copias"].append(f"{n}: cópias {dif} diferentes da 0")
    # 3. interferência (antes de juntar)
    nomes0 = sorted(P); BB0 = {nm: P[nm].bounding_box() for nm in nomes0}
    for a, b in itertools.combinations(nomes0, 2):
        if bb_inter(BB0[a], BB0[b], 0.5):
            v = (P[a] ^ P[b]).volume()
            if v > TOL_INTERF: R["interf"].append((a, b, round(v, 1)))
    # junta as unidas
    raiz = {}
    def acha_r(x):
        while x in raiz: x = raiz[x]
        return x
    for a, b, como in UNIDAS:
        if a in P and b in P or (a in P and acha_r(b) in P):
            rb = acha_r(b); P[rb] = P[rb] + P[a]; del P[a]; raiz[a] = rb
    nomes = sorted(P); BB = {nm: P[nm].bounding_box() for nm in nomes}
    # 4. parafusos
    F = [fixador(f) for f in FIX]
    dono = {}; elos = []
    for i, f in enumerate(F):
        fb = f["solido"].bounding_box()
        perto = [nm for nm in nomes if bb_inter(BB[nm], fb, 1.5)]
        corta = [(nm, round((f["furo"] ^ P[nm]).volume(), 1)) for nm in perto]
        corta = [x for x in corta if x[1] > 0.3]
        cab = [nm for nm in perto if (f["assento"] ^ P[nm]).volume() > 0.05]
        meio = [nm for nm in perto if (f["meio"] ^ P[nm]).volume() > 0.25 * f["meio"].volume()]
        cab_corta = [nm for nm in perto if (f["cab_chk"] ^ P[nm]).volume() > 0.3]
        prob = []
        cand = [(nm, (f["anel"] ^ P[nm]).volume() / max(f["anel"].volume(), 1e-6)) for nm in perto]
        cand = [c for c in cand if c[1] > 0.5]
        pon = [(nm, round((f["ponta_chk"] ^ P[nm]).volume(), 1)) for nm in perto]
        pon = [x for x in pon if x[1] > 0.3]
        ins = max(cand, key=lambda c: c[1])[0] if cand else None
        oque = "o inserto" if f["fim"] == "ins" else "a porca"
        if not cand: prob.append(f"sem parede para {oque} (não há peça em volta)")
        if pon: prob.append(f"{oque} não tem furo/rebaixo em {pon}")
        if corta: prob.append(f"o corpo corta {corta} (falta furo ou está desalinhado)")
        if cab_corta: prob.append(f"a cabeça corta {cab_corta} (falta o escareado/rebaixo)")
        if not cab: prob.append("a cabeça não assenta em nenhuma peça")
        if ins and cab and cab == [ins]: prob.append(f"a cabeça e {oque} estão na mesma peça ({ins})")
        if prob: R["paraf"].append(f"{f['grupo']} em {np.round(f['p'], 1).tolist()}: " + "; ".join(prob))
        if ins:
            dono[i] = ins
            for c in sorted(set(cab) | set(meio)):
                if c != ins: elos.append((c, ins, i))
    def uf(pares):
        pai = {nm: nm for nm in nomes}
        def acha(x):
            while pai[x] != x: pai[x] = pai[pai[x]]; x = pai[x]
            return x
        for a, b in pares: pai[acha(a)] = acha(b)
        g = {}
        for nm in nomes: g.setdefault(acha(nm), []).append(nm)
        return acha, g
    acha_c, grupos = uf([(a, b) for a, b, i in elos])
    solo_c = acha_c(CHAO)
    paraf_de = {}
    for a, b, i in elos:
        for x in (a, b): paraf_de.setdefault(x, set()).add(i)
    FS = {i: f["solido"] + f["ponta"] for i, f in enumerate(F)}
    FBB = {i: FS[i].bounding_box() for i in FS}
    def junta(membros):
        corpo = None
        for nm in membros: corpo = P[nm] if corpo is None else corpo + P[nm]
        meus = [i for i, o in dono.items() if o in membros]
        for i in meus: corpo = corpo + FS[i]
        return corpo, meus
    fixos = set(grupos[solo_c])
    def bate_em(mm, membros, meus, sem=(), todos=False, sem_paraf=()):
        mbb = mm.bounding_box()
        quem = [o for o in nomes if (todos or o in fixos) and o not in membros and not o.startswith(sem) and bb_inter(BB[o], mbb, 0.1) and (mm ^ P[o]).volume() > TOL_BATE]
        if not quem:
            quem = [f"parafuso {F[i]['grupo']}" for i in FS if i not in meus and i not in sem_paraf and (todos or dono.get(i) in fixos)
                    and bb_inter(FBB[i], mbb, 0.1) and (mm ^ FS[i]).volume() > TOL_BATE][:1]
        return quem
    def testa(membros, livre, eixos=(), so_eixos=False):
        corpo, meus = junta(membros)
        soltos = []; bate = {}
        mvs = movimentos(corpo, eixos)
        if so_eixos: mvs = {k: v for k, v in mvs.items() if k.startswith("paraf")}
        for mv, (Rm, c, t) in mvs.items():
            quem = bate_em(move(corpo, Rm, c, t), membros, meus)
            if not quem: soltos.append(mv)
            else: bate[mv] = quem[:3]
        return [x for x in soltos if x not in livre], [l for l in livre if l in bate], bate
    def nome_de(mem): return mem[0] if len(mem) == 1 else "{" + ", ".join(mem) + "}"
    # 5a. peça com um parafuso só: não gira em volta dele
    for nm in nomes:
        if len(paraf_de.get(nm, ())) != 1: continue
        i = list(paraf_de[nm])[0]
        ruins, faltou, bate = testa([nm], set(), [(f"paraf {F[i]['grupo']} ", np.array(FIX[i][1], float), FIX[i][2])], True)
        if ruins: R["solta"].append(f"{nm}: gira em volta do único parafuso ({F[i]['grupo']})")
    # 5b. cada conjunto, do vidro para fora
    pend = {g: mem for g, mem in grupos.items() if g != solo_c}
    res = {}; mudou = True
    while mudou and pend:
        mudou = False
        for g, mem in sorted(pend.items()):
            livre = livre_de(mem)
            ruins, faltou, bate = testa(mem, livre)
            res[g] = (ruins, faltou, bate, livre)
            if not ruins:
                fixos.update(mem); del pend[g]; mudou = True
                if faltou: R["ok_livre"].append(f"{nome_de(mem)}: devia poder {faltou} e não pode (bate em {[bate[x] for x in faltou]})")
    for g, mem in sorted(pend.items()):
        ruins, faltou, bate, livre = res[g]
        R["solta"].append(f"{nome_de(mem)}: SOLTO em {ruins}" + ("" if livre else " (nenhum parafuso o liga ao resto)"))
    # 6. cabos × peças
    if CABOS is not None:
        TB = CABOS.bounding_box()
        for nm in nomes:
            if not bb_inter(BB[nm], TB, 0.5): continue
            x = CABOS ^ P[nm]
            if x.volume() > 0.5: R["tubos"].append(f"{nm}: {round(x.volume(), 1)} mm³ de cabo por dentro da peça, em {[round(v) for v in x.bounding_box()]}")
    # 7. uso
    for nm in ("sonda_ph#0", "sonda_orp#0", "haste_temp#0"):
        corpo, meus = junta([nm])
        for dz, oque in ((30, "subir 30 mm (ajuste de altura)"), (260, "sair inteira por cima")):
            q = bate_em(move(corpo, t=(0, 0, dz)), [nm], meus, todos=True)
            if q: R["uso"].append(f"{nm}: não consegue {oque} (bate em {q})")
    corpo, meus = junta(["regulador#0"])
    q = bate_em(move(corpo, t=(0, 0, 20)), ["regulador#0"], meus, todos=True)
    if q: R["uso"].append(f"regulador: não sai 20 mm pelo trilho (bate em {q})")
    corpo, meus = junta(["tampa_caixa#0"])
    sem_p = [i for i, f in enumerate(F) if f["grupo"].startswith("tampa-caixa")]
    q = bate_em(move(corpo, t=(-30, 0, 0)), ["tampa_caixa#0"], meus, todos=True, sem_paraf=sem_p)
    if q: R["uso"].append(f"tampa da caixa: não sai 30 mm para a frente sem os parafusos (bate em {q})")
    # relatório
    print()
    for t, lst in (("ERROS", erros), ("PEÇA EM PEDAÇOS", R["pedacos"]), ("FURO FECHADO (não abre na face)", R["vazios"]),
                   ("CÓPIAS DIFERENTES COM O MESMO STL", R["copias"]),
                   ("INTERFERÊNCIA (peças no mesmo lugar)", [f"{a} × {b}: {v} mm³" for a, b, v in R["interf"]]),
                   ("PARAFUSOS COM PROBLEMA", R["paraf"]), ("PEÇAS OU CONJUNTOS SOLTOS", R["solta"]),
                   ("MOVIMENTO DO PROJETO IMPEDIDO", R["ok_livre"]), ("USO (ajustar, tirar)", R["uso"]), ("CABO DENTRO DE PEÇA", R["tubos"])):
        print(f"== {t}: {len(lst)}")
        for x in lst: print("   " + x)
    print(f"\n{len(P)} conjuntos rígidos (depois de juntar {len(UNIDAS)} peças rosqueadas/coladas), {len(F)} parafusos;"
          f" preso ao vidro por parafuso: {len(grupos[solo_c])} peça(s); conjuntos com movimento de projeto: "
          f"{[nome_de(m) + ' ' + str(sorted(livre_de(m))) for g, m in grupos.items() if g != solo_c]}")
    print(f"sondas submersas (mm): ORP {ECHO['SUB'][0]}, pH {ECHO['SUB'][1]}, temperatura {ECHO['SUB'][2]} (mínimo 40)")
    total = sum(len(v) for v in R.values()) + len(erros)
    json.dump(R, open(os.path.join(CACHE, "relatorio.json"), "w"), ensure_ascii=False, indent=1, default=str)
    print("RESULTADO:", "TUDO PRESO" if total == 0 else f"{total} problemas")
    sys.exit(0 if total == 0 else 1)

AUTOTESTE = [["presilha-aba (nylon M3)"], ["régua-pé (nylon M3)"], ["caixa-gancho (inox M3)"], ["tampa-caixa (inox M3)"],
             ["pico-coluna (nylon M2)"], ["isccb2-coluna (inox M2.5)"]]
def autoteste():
    """sem cada grupo de parafusos, o validador TEM de acusar peça solta (senão ele não está testando nada)."""
    ok = True
    for g in AUTOTESTE:
        r = subprocess.run([sys.executable, __file__] + [f"--tirar={x}" for x in g], capture_output=True, text=True).stdout
        acusou = "TUDO PRESO" not in r
        ok &= acusou
        print(f"  sem {' + '.join(g):32s} → {'acusou' if acusou else 'NÃO ACUSOU (o teste falhou)'}")
    print("AUTOTESTE:", "ok" if ok else "FALHOU"); sys.exit(0 if ok else 1)

if __name__ == "__main__":
    autoteste() if "--autoteste" in sys.argv else main()
