#!/usr/bin/env python3
"""validar_juntas.py: confere, por geometria, que TODA peça da torre está presa e nada fica solto (rodada 18g).

Fonte única: torre.scad. Dele saem
  LISTA_PECAS: cada peça (impressa ou comprada) e quantas cópias tem;
  montada(n, k): a cópia k no lugar, com o giro em 0;
  FIXADORES(): cada parafuso M3, com o ponto da cabeça, a direção, a espessura que ele aperta, o tipo de cabeça e
    se termina em inserto ou em porca.

Testes:
  1. Cada peça sai inteira: a peça impressa é um sólido só, sem pedaço solto.
  2. Cópias iguais: as cópias de uma peça com 1 STL só têm o mesmo volume e a mesma área. Se a gaveta com agitador
     ou o setor com a porta for diferente, ele precisa de um STL próprio.
  3. Interferência: duas peças não podem ocupar o mesmo lugar (tolerância de 1 mm³).
  4. Cada parafuso:
     - o furo de passagem existe e está alinhado (o corpo não corta nenhuma peça);
     - a cabeça assenta numa peça;
     - o inserto (ou a porca) tem furo e parede em volta;
     - a peça da cabeça é diferente da peça do inserto.
  5. Travamento: cada peça e cada conjunto aparafusado é movido de leve, 0,6 mm em ±radial, ±tangencial e ±z, e
     girado até a ponta andar 0,6 mm (em volta dos 3 eixos e do eixo da torre). Em cada movimento alguma peça,
     parafuso ou inserto tem de bater. Os únicos movimentos livres são os que o projeto quer, listados em LIVRE: a
     gaveta sai pela frente, o cassete e a coroa saem por cima, a porta abre.
Uso: solidcraft/.venv/bin/python validar_juntas.py [--sem-cache] [--tirar=<grupo de parafusos>] [filtro]
     solidcraft/.venv/bin/python validar_juntas.py --autoteste   (tira cada grupo de parafusos: o validador TEM de acusar)
"""
import os, sys, json, re, hashlib, subprocess, struct, math, itertools
from concurrent.futures import ThreadPoolExecutor
import numpy as np
import manifold3d as mf

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(AQUI)
VER3D = os.environ.get("VER3D", os.path.join(RAIZ, "..", "ver_3d_D.scad"))   # torre dupla (V3)   # cópia: VER3D=../ver_3d_T.scad para a Torre T
CACHE = os.path.join(AQUI, "_validar"); os.makedirs(CACHE, exist_ok=True)
DEPS = [os.path.join(AQUI, "torre.scad"), os.path.join(AQUI, "placas_coroa_dados.scad"), VER3D, os.path.join(RAIZ, "camara.scad"), os.path.join(RAIZ, "modulo_bombas.scad"),
        os.path.join(AQUI, "frasco_reagente.scad")]
ARTICULADAS = [("pino_porta#0", "porta#0"), ("pino_porta#1", "porta#0")]   # testadas juntas (a porta gira nos pinos)
COLADAS = [("acrilico_porta#0", "porta#0", "silicone neutro no rebaixo")]   # peças coladas contam como uma só
TRAVA = 70           # curso da gaveta (torre.scad)
PASSO = 0.6          # mm: quanto cada peça é empurrada no teste de travamento
TOL_BATE = 0.3       # mm³: acima disso o movimento "bateu"
TOL_INTERF = 1.0     # mm³: acima disso, duas peças paradas se sobrepõem

# Movimentos livres por projeto (nome do conjunto → movimentos que podem ficar livres)
#   u = radial (para fora), v = tangencial, z = vertical; r* = giro em volta do eixo; RZ = giro em volta do eixo da torre
def livre_de(nomes):
    s = set(nomes)
    if len(s) == 2 and any(n.startswith("berco_") for n in s) and any(n.startswith("braco_") for n in s): return {"+u"}   # gaveta (berço + braço): puxa para fora
    if s and all(n.startswith("cassete") for n in s): return {"+z"}                             # cassete: sai por cima
    if len(s) >= 6 and all(n.startswith(("coroa_terco", "piso_coroa_terco")) for n in s): return {"+z"}   # coroa: sai INTEIRA por cima (os 6 terços; D2: 5 + 5 setores)
    if s == {"tampa_sondas#0"}: return {"+z", "rz+", "rz-", "RZ+", "RZ-"}                         # tampinha das sondas (redonda, sai por cima)
    if s == {"tampao_ph#0"}: return {"+u", "-u", "ru+", "ru-", "+v", "-v", "rv+", "rv-", "+z", "-z", "rz+", "rz-", "RZ+", "RZ-"}   # Torre C: pino de pressão no bloco de bicos da câmara;
                                                                  # o bloco é do módulo da câmara (camara.scad), fora deste verificador: aqui só a interferência
    if len(s) == 1 and next(iter(s)).startswith("frasco_externo"): return {"+z", "rz+", "rz-"}   # D4: frasco externo em pé no copo do suporte (sai por cima, gira no copo)
    if s and all(n.startswith("pino_porta") for n in s): return {"rz+", "rz-"}                       # pino redondo gira no furo
    if s and all(n.startswith(("porta", "acrilico_porta", "pino_porta")) for n in s) and "porta#0" in s: return {"dobradica-"}   # a porta abre (para fora)
    return set()

def run(cmd): return subprocess.run(cmd, capture_output=True, text=True)

EXTRA_D = [x for d in os.environ.get("OPENSCAD_D", "").split(";") if d.strip() for x in ("-D", d.strip())]   # D4b: ex. OPENSCAD_D="D4B=false" (controle negativo)
def deps_hash():
    h = hashlib.md5(); h.update(" ".join(EXTRA_D).encode())
    for d in DEPS:
        if os.path.exists(d): h.update(open(d, 'rb').read())
    return h.hexdigest()[:10]

def le_lista():
    out = os.path.join(CACHE, "lista.echo")
    r = run(["openscad", "-o", out, "-D", 'PECA="LISTA"'] + EXTRA_D + [VER3D])
    txt = open(out).read()
    def pega(nome):
        m = re.search(r'ECHO: ' + nome + r' = (\[.*\])\s*$', txt, re.M)
        return json.loads(m.group(1).replace("undef", "null"))
    global EIXO_PORTA
    e = pega("EIXO"); EIXO_PORTA = (np.array(e[0], float), float(e[1]))
    global ANG
    ANG = dict(pega("ANG"))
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
    m = mf.Manifold(mf.Mesh(vert_properties=uq.astype(np.float32), tri_verts=tri))
    return m

def renderiza(nome, k, h):
    stl = os.path.join(CACHE, f"{nome}#{k}_{h}.stl")
    if not os.path.exists(stl):
        r = run(["openscad", "--backend=Manifold", "-o", stl, "-D", f'PECA="{nome}"', "-D", f"INST={k}", "-D", "MONTADA=true"] + EXTRA_D + [VER3D])
        if not os.path.exists(stl): return nome, k, None, r.stderr[-400:]
    return nome, k, stl, ""

# ---------------- parafusos
def orienta(m, p, d):
    """m feito ao longo de +z a partir da origem → começa em p, ao longo de d."""
    d = np.array(d, float); d /= np.linalg.norm(d)
    z = np.array([0, 0, 1.0])
    v = np.cross(z, d); s = np.linalg.norm(v); c = float(np.dot(z, d))
    if s < 1e-9: R = np.eye(3) if c > 0 else np.diag([1, -1, -1.0])
    else:
        vx = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]])
        R = np.eye(3) + vx + vx @ vx * ((1 - c) / s ** 2)
    M = np.hstack([R, np.array(p, float).reshape(3, 1)])
    return m.transform(M.tolist())

def cil(r0, r1, h, z0=0.0, n=24):
    return mf.Manifold.cylinder(h, r0, r1, n).translate([0, 0, z0])

def fixador(f):
    grupo, p, d, Lp, cab, fim = f
    corpo = cil(1.45, 1.45, Lp + 5.5)                                       # M3: corpo Ø2,9, entra 5,5 no inserto
    if cab == "esc": cabeca = cil(3.3, 1.5, 1.8)                             # escareada 90°, rente à face
    else: cabeca = cil(2.75, 2.75, 2.0, -2.0)                                # panela Ø5,5 × 2, fica para fora da face
    if fim == "ins": ponta = cil(1.95, 1.95, 5.7, Lp)                        # inserto Ø4 × 5,7
    else: ponta = cil(3.2, 3.2, 2.4, Lp)                                     # porca M3 (~Ø6,4 × 2,4)
    # sondas (para os testes)
    assento = (cil(3.6, 1.8, 1.8, 0.35) if cab == "esc" else cil(2.75, 2.75, 0.5, 0.0))   # a cabeça empurrada 0,35 tem de bater
    ponta_chk = cil(1.85, 1.85, 5.3, Lp + 0.2) if fim == "ins" else cil(3.1, 3.1, 2.2, Lp + 0.1)   # sonda: o furo do inserto existe
    cab_chk = cabeca.translate([0, 0, 0]) if cab == "pan" else cil(3.2, 1.4, 1.75, 0.02)              # sonda: a cabeça cabe (escareado ou fora)
    meio = cil(3.0, 3.0, max(Lp - 0.6, 0.2), 0.3) - cil(1.75, 1.75, Lp + 1, -0.2)   # anel em volta do corpo do parafuso
    furo = cil(1.45, 1.45, Lp + 5.0, 0.3) if fim == "ins" else cil(1.45, 1.45, Lp - 0.3, 0.3)
    anel_ins = cil(3.5, 3.5, 5.0, Lp + 0.3) - cil(2.25, 2.25, 5.2, Lp + 0.2)  # parede em volta do inserto (Ø4,5 … Ø7)
    O = lambda m: orienta(m, p, d)
    return {"grupo": grupo, "p": p, "solido": O(corpo + cabeca), "ponta": O(ponta), "assento": O(assento), "furo": O(furo),
            "anel": O(anel_ins), "meio": O(meio), "ponta_chk": O(ponta_chk), "cab_chk": O(cab_chk) if cab == "esc" else O(cil(2.7, 2.7, 1.9, -1.95)), "fim": fim, "cab": cab, "Lp": Lp}

# ---------------- movimentos
def rot_mat(eixo, ang):
    e = np.array(eixo, float); e /= np.linalg.norm(e)
    K = np.array([[0, -e[2], e[1]], [e[2], 0, -e[0]], [-e[1], e[0], 0]])
    return np.eye(3) + math.sin(ang) * K + (1 - math.cos(ang)) * K @ K

def move(m, R=None, c=(0, 0, 0), t=(0, 0, 0)):
    if R is None: R = np.eye(3)
    c = np.array(c, float); t = np.array(t, float)
    off = c - R @ c + t
    return m.transform(np.hstack([R, off.reshape(3, 1)]).tolist())

def _rho(lo, hi, p, e):
    """maior distância de um canto da caixa até o eixo (p, e)."""
    e = np.array(e, float); e /= np.linalg.norm(e); best = 1.0
    for x in (lo[0], hi[0]):
        for y in (lo[1], hi[1]):
            for z in (lo[2], hi[2]):
                w = np.array([x, y, z]) - p; best = max(best, np.linalg.norm(w - np.dot(w, e) * e))
    return best

def _rho_v(V, p, e):
    e = np.array(e, float); e /= np.linalg.norm(e); w = V - np.array(p, float)
    return max(float(np.max(np.linalg.norm(w - np.outer(w @ e, e), axis=1))), 1.0)

def movimentos(m, eixos=(), eixo_porta=None, ang=None):
    """empurra 0,6 mm em ±u, ±v, ±z; gira em volta dos 3 eixos (pelo centro), do eixo da torre e de cada parafuso único,
    sempre até o ponto mais longe do eixo andar 0,6 mm."""
    bb = m.bounding_box(); lo = np.array(bb[:3]); hi = np.array(bb[3:])
    c = (lo + hi) / 2
    V = np.asarray(m.to_mesh().vert_properties)[:, :3].astype(float)
    if ang is None: ang = math.atan2(c[1], c[0]) if math.hypot(c[0], c[1]) > 20 else 0.0
    else: ang = math.radians(ang)
    u = np.array([math.cos(ang), math.sin(ang), 0]); v = np.array([-math.sin(ang), math.cos(ang), 0]); z = np.array([0, 0, 1.0])
    M = {}
    for nm, e in (("u", u), ("v", v), ("z", z)):
        M["+" + nm] = (None, (0, 0, 0), PASSO * e); M["-" + nm] = (None, (0, 0, 0), -PASSO * e)
        th = PASSO / _rho_v(V, c, e)
        M["r" + nm + "+"] = (rot_mat(e, th), c, (0, 0, 0)); M["r" + nm + "-"] = (rot_mat(e, -th), c, (0, 0, 0))
    th = PASSO / _rho_v(V, np.zeros(3), z)
    M["RZ+"] = (rot_mat(z, th), (0, 0, 0), (0, 0, 0)); M["RZ-"] = (rot_mat(z, -th), (0, 0, 0), (0, 0, 0))
    for nm, p0, d in eixos:
        th = PASSO / _rho_v(V, p0, d)
        M[nm + "+"] = (rot_mat(d, th), p0, (0, 0, 0)); M[nm + "-"] = (rot_mat(d, -th), p0, (0, 0, 0))
    if eixo_porta is not None:
        p0, a = eixo_porta
        M["dobradica-"] = (rot_mat(z, -math.radians(a)), p0, (0, 0, 0)); M["dobradica+"] = (rot_mat(z, math.radians(a)), p0, (0, 0, 0))
    return M

def bb_inter(a, b, folga=0.0):
    return all(a[i] - folga <= b[i + 3] and b[i] - folga <= a[i + 3] for i in range(3))

def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    filtro = args[0] if args else ""
    if "--sem-cache" in sys.argv:
        for f in os.listdir(CACHE): os.remove(os.path.join(CACHE, f))
    LISTA, FIX = le_lista()
    tirar = [a.split("=", 1)[1] for a in sys.argv if a.startswith("--tirar=")]     # autoteste: tira um grupo de parafusos
    if tirar: FIX = [f for f in FIX if f[0] not in tirar]; print("autoteste: sem", tirar)
    h = deps_hash()
    tarefas = [(n, k) for n, q, tipo in LISTA for k in range(q)]
    print(f"{len(tarefas)} peças no lugar, {len(FIX)} parafusos. Renderizando (cache {h})…", flush=True)
    with ThreadPoolExecutor(max_workers=os.cpu_count() or 4) as ex:
        res = list(ex.map(lambda t: renderiza(t[0], t[1], h), tarefas))
    P = {}; erros = []
    tipo_de = {n: tipo for n, q, tipo in LISTA}
    for n, k, stl, err in res:
        if stl is None: erros.append(f"ERRO ao gerar {n}#{k}: {err}"); continue
        m = stl_para_manifold(stl)
        if m.is_empty(): erros.append(f"{n}#{k}: vazia (não existe no modelo)"); continue
        P[f"{n}#{k}"] = m
    TUBOS = P.pop("tubos#0", None)
    R = {"pedacos": [], "copias": [], "interf": [], "paraf": [], "solta": [], "ok_livre": []}

    # 1. inteira
    R["vazios"] = []
    for nm, m in P.items():
        comp = m.decompose()
        if len(comp) < 2: continue
        pos = sorted([c for c in comp if c.volume() > 0], key=lambda c: -c.volume())
        neg = [c for c in comp if c.volume() <= 0]
        if neg: R["vazios"].append(f"{nm}: {len(neg)} furo(s) fechado(s) por dentro (não abrem na face) em " +
                                   str([[round(x) for x in c.bounding_box()[:3]] for c in neg[:4]]))
        corpo = pos[0]; soltos = []
        for c in pos[1:]:
            if c.min_gap(corpo, 0.05) > 0.02: soltos.append(c)
            else: corpo = corpo + c
        if soltos: R["pedacos"].append(f"{nm}: {len(soltos)} pedaço(s) solto(s), ex. em {[round(x) for x in soltos[0].bounding_box()[:3]]} ({round(soltos[0].volume())} mm³)")
    # 2. cópias iguais
    for n, q, tipo in LISTA:
        if q < 2 or tipo != "impressa": continue
        ref = P.get(f"{n}#0")
        if ref is None: continue
        dif = [k for k in range(1, q) if f"{n}#{k}" in P and (abs(P[f"{n}#{k}"].volume() - ref.volume()) > 0.002 * ref.volume() + 1 or
                                                             abs(P[f"{n}#{k}"].surface_area() - ref.surface_area()) > 0.002 * ref.surface_area() + 1)]
        if dif: R["copias"].append(f"{n}: {q} cópias de 1 STL, mas as cópias {dif} são diferentes da 0 (precisam de STL próprio)")
    for a, b, como in COLADAS:
        if a in P and b in P: P[b] = P[b] + P[a]; del P[a]
    nomes = sorted(P)
    BB = {nm: P[nm].bounding_box() for nm in nomes}
    viz = {nm: [o for o in nomes if o != nm and bb_inter(BB[nm], BB[o], 2.0)] for nm in nomes}
    # 3. interferência
    for a, b in itertools.combinations(nomes, 2):
        if b in viz[a]:
            v = (P[a] ^ P[b]).volume()
            if v > TOL_INTERF: R["interf"].append((a, b, round(v, 1)))
    # 4. parafusos
    F = [fixador(f) for f in FIX]
    dono = {}          # parafuso i → peça do inserto (o parafuso anda com ela)
    elos = []          # (peça apertada, peça do inserto, parafuso)
    for i, f in enumerate(F):
        fb = f["solido"].bounding_box()
        perto = [nm for nm in nomes if bb_inter(BB[nm], fb, 1.0)]
        corta = [(nm, round((f["furo"] ^ P[nm]).volume(), 1)) for nm in perto]
        corta = [x for x in corta if x[1] > 0.3]
        cab = [nm for nm in perto if (f["assento"] ^ P[nm]).volume() > 0.2]
        meio = [nm for nm in perto if (f["meio"] ^ P[nm]).volume() > 0.25 * f["meio"].volume()]   # peças que o parafuso atravessa e aperta
        cab_corta = [nm for nm in perto if (f["cab_chk"] ^ P[nm]).volume() > 0.3]
        ins = None; prob = []
        if f["fim"] == "ins":
            cand = [(nm, (f["anel"] ^ P[nm]).volume() / max(f["anel"].volume(), 1e-6)) for nm in perto]
            cand = [c for c in cand if c[1] > 0.5]
            pon = [(nm, round((f["ponta_chk"] ^ P[nm]).volume(), 1)) for nm in perto]
            pon = [x for x in pon if x[1] > 0.3]
            if not cand: prob.append("sem parede para o inserto (não há peça em volta)")
            else: ins = max(cand, key=lambda c: c[1])[0]
            if pon: prob.append(f"o inserto não tem furo em {pon}")
        else:
            pon = [(nm, round((f["ponta"] ^ P[nm]).volume(), 1)) for nm in perto]
            pon = [x for x in pon if x[1] > 0.3]
            if pon: prob.append(f"a porca bate em {pon}")
        if corta: prob.append(f"o corpo corta {corta} (falta furo ou está desalinhado)")
        if cab_corta: prob.append(f"a cabeça corta {cab_corta} (falta o escareado)")
        if not cab: prob.append("a cabeça não assenta em nenhuma peça")
        if ins and cab and cab == [ins]: prob.append(f"a cabeça e o inserto estão na mesma peça ({ins})")
        if prob: R["paraf"].append(f"{f['grupo']} em {np.round(f['p'], 1).tolist()}: " + "; ".join(prob))
        if ins:
            dono[i] = ins
            for c in sorted(set(cab) | set(meio)):
                if c != ins: elos.append((c, ins, i))
    # Junta aparafusada e apertada = rígida. O conjunto ligado ao prato por parafusos é o "chão". Testes:
    #  - peça com UM parafuso só: não pode girar em volta dele;
    #  - todo conjunto que NÃO está ligado ao chão (gaveta, cassete, coroa, porta, acrílico, peça sem parafuso), inteiro.
    def uf(pares):
        pai = {nm: nm for nm in nomes}
        def acha(x):
            while pai[x] != x: pai[x] = pai[pai[x]]; x = pai[x]
            return x
        for a, b in pares: pai[acha(a)] = acha(b)
        g = {}
        for nm in nomes: g.setdefault(acha(nm), []).append(nm)
        return acha, g
    acha_c, grupos = uf([(a, b) for a, b, i in elos] + [x for x in ARTICULADAS if x[0] in P and x[1] in P])
    solo_c = acha_c("prato_setor_0#0")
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
    fixos = set(grupos[solo_c])          # o que já está comprovadamente preso (cresce do chão para cima)
    def bate_em(mm, membros, meus, sem=()):
        mbb = mm.bounding_box()
        quem = [o for o in nomes if o in fixos and o not in membros and not o.startswith(sem) and bb_inter(BB[o], mbb, 0.1) and (mm ^ P[o]).volume() > TOL_BATE]
        if not quem:
            quem = [f"parafuso {F[i]['grupo']}" for i in FS if i not in meus and dono.get(i) in fixos and bb_inter(FBB[i], mbb, 0.1) and (mm ^ FS[i]).volume() > TOL_BATE][:1]
        return quem
    def ang_de(mem):
        for nm in mem:
            if nm in ANG: return ANG[nm]
        return None
    def testa(membros, livre, eixos=(), so_eixos=False, sem=()):
        corpo, meus = junta(membros)
        ep = EIXO_PORTA if any(n.startswith("porta") for n in membros) else None
        soltos = []; bate = {}
        mvs = movimentos(corpo, eixos, ep, ang_de(membros))
        if so_eixos: mvs = {k: v for k, v in mvs.items() if k.startswith("paraf")}
        for mv, (Rm, c, t) in mvs.items():
            quem = bate_em(move(corpo, Rm, c, t), membros, meus, sem)
            if not quem: soltos.append(mv)
            else: bate[mv] = quem[:3]
        return [x for x in soltos if x not in livre and x.rstrip("+-") not in livre], [l for l in livre if l in bate], bate
    def nome_de(mem): return mem[0] if len(mem) == 1 else "{" + ", ".join(mem) + "}"
    # 5a. peça com um parafuso só
    for nm in nomes:
        if len(paraf_de.get(nm, ())) != 1: continue
        if filtro and filtro not in nm: continue
        i = list(paraf_de[nm])[0]
        ruins, faltou, bate = testa([nm], set(), [(f"paraf {F[i]['grupo']} ", np.array(FIX[i][1], float), FIX[i][2])], True)
        if ruins: R["solta"].append(f"{nm}: gira em volta do único parafuso ({F[i]['grupo']})")
    # 5b. cada conjunto que não está ligado ao chão, inteiro, contra o que JÁ está preso (do chão para cima: a tampinha
    #     apoia na coroa, que apoia no tambor…). O que nunca fica preso é solto.
    pend = {g: mem for g, mem in grupos.items() if g != solo_c}
    res = {}
    mudou = True
    while mudou and pend:
        mudou = False
        for g, mem in sorted(pend.items()):
            livre = livre_de(mem)
            sem = ("tampa_sondas",) if any(n.startswith("coroa_terco") for n in mem) else ()
            ruins, faltou, bate = testa(mem, livre, sem=sem)
            res[g] = (ruins, faltou, bate, livre)
            if not ruins:
                fixos.update(mem); del pend[g]; mudou = True
                if faltou: R["ok_livre"].append(f"{nome_de(mem)}: devia poder {faltou} e não pode (bate em {[bate[x] for x in faltou]})")
    for g, mem in sorted(pend.items()):
        if filtro and not any(filtro in x for x in mem): continue
        ruins, faltou, bate, livre = res[g]
        R["solta"].append(f"{nome_de(mem)}: SOLTO em {ruins}" + ("" if livre else " (nenhum parafuso o liga ao resto)"))
    # 6. mangueiras e fios × peças: nenhum passa por dentro de peça (só pelos furos e fendas feitos para eles)
    R["tubos"] = []
    if TUBOS is not None:
        TB = TUBOS.bounding_box()
        for nm in nomes:
            if not bb_inter(BB[nm], TB, 0.5): continue
            x = TUBOS ^ P[nm]
            if x.volume() > 0.5: R["tubos"].append(f"{nm}: {round(x.volume(), 1)} mm³ de mangueira/fio por dentro da peça, em {[round(v) for v in x.bounding_box()]}")
    # 5c. movimentos de uso: a gaveta abre 70 e para; o cassete sai por cima sem a coroa; a porta abre 90°
    R["uso"] = []
    for g, mem in sorted(grupos.items()):
        if filtro and not any(filtro in x for x in mem): continue
        corpo, meus = junta(mem)
        bb = corpo.bounding_box(); c = (np.array(bb[:3]) + np.array(bb[3:])) / 2
        aa_ = ang_de(mem); uu = np.array([math.cos(math.radians(aa_)), math.sin(math.radians(aa_)), 0]) if aa_ is not None else np.array([c[0], c[1], 0]) / max(math.hypot(c[0], c[1]), 1e-9)
        if livre_de(mem) == {"+u"}:
            # D4: os frascos externos ficam atrás, no prato fixo (não gira): a gaveta abre NA FRENTE (a torre gira até ela). Aqui a gaveta
            # abre no lugar contra a torre; contra o que não gira, ela abre girada para a frente (−90°), mais abaixo.
            EXT_ = ("suporte_frascos", "frasco_externo")
            if bate_em(move(corpo, t=uu * (TRAVA - 1)), mem, meus, EXT_): R["uso"].append(f"gaveta {nome_de(mem)}: não abre {TRAVA - 1} mm (bate em {bate_em(move(corpo, t=uu * (TRAVA - 1)), mem, meus, EXT_)})")
            if not bate_em(move(corpo, t=uu * (TRAVA + 0.6)), mem, meus, EXT_): R["uso"].append(f"gaveta {nome_de(mem)}: passa dos {TRAVA} mm (sai inteira)")
            ext_ = [o for o in nomes if o.startswith(EXT_)]
            if ext_ and aa_ is not None:
                Rf = rot_mat((0, 0, 1), math.radians(-90 - aa_)); fr_ = move(move(corpo, Rf), t=np.array([0, -1.0, 0]) * TRAVA)
                q = [o for o in ext_ if (fr_ ^ P[o]).volume() > TOL_BATE]
                if q: R["uso"].append(f"gaveta {nome_de(mem)}: aberta na frente bate em {q}")
        if livre_de(mem) == {"+z"} and all(n.startswith("cassete") for n in mem):
            q = bate_em(move(corpo, t=(0, 0, 140)), mem, meus, sem=("coroa_terco", "piso_coroa_terco", "tampa_sondas", "pino_porta"))
            if q: R["uso"].append(f"{nome_de(mem)}: não sai 140 mm por cima sem a coroa (bate em {q})")
        if any(n.startswith("porta") for n in mem):
            for aa in (30, 60, 90):
                q = bate_em(move(corpo, rot_mat((0, 0, 1), -math.radians(aa)), EIXO_PORTA[0]), mem, meus, sem=("pino_porta",))
                if q: R["uso"].append(f"porta: não abre {aa}° (bate em {q})")
    # 7. GIRO (D4): a torre gira ±172° sobre o prato fixo. O que fica de fora e NÃO gira (suporte e frascos externos, e os seus tubos
    #    por fora da saia do prato) não pode entrar no volume varrido pelas peças que giram. Volume varrido = sólido de revolução: em
    #    cada faixa de 1 mm de altura, o raio máximo das peças que giram (os vértices dão o raio máximo de cada triângulo). A volta
    #    inteira (360°) cobre os ±172° com sobra.
    R["giro"] = []; GIRO_INFO = ""
    FIXAS = ("prato_setor_", "poste_fixo", "rolamento", "suporte_frascos", "frasco_externo")
    externas = [nm for nm in nomes if nm.startswith(("suporte_frascos", "frasco_externo"))]
    if externas:
        gira = [nm for nm in nomes if not nm.startswith(FIXAS)]
        z0, z1 = -5.0, 420.0; nb = int(z1 - z0); rmax = np.zeros(nb)
        for nm in gira:
            msh = P[nm].to_mesh(); V = np.asarray(msh.vert_properties)[:, :3].astype(float); T = np.asarray(msh.tri_verts)
            r = np.hypot(V[:, 0], V[:, 1]); zt = V[T][:, :, 2]; rt = r[T].max(axis=1)
            b0 = np.clip(np.floor(zt.min(axis=1) - z0).astype(int), 0, nb - 1); b1 = np.clip(np.floor(zt.max(axis=1) - z0).astype(int), 0, nb - 1)
            for i0, i1, rr in zip(b0, b1, rt): rmax[i0:i1 + 1] = np.maximum(rmax[i0:i1 + 1], rr)
        env = mf.Manifold.batch_boolean([mf.Manifold.cylinder(1.0, float(rmax[i]), float(rmax[i]), 360).translate([0, 0, z0 + i]) for i in range(nb) if rmax[i] > 0], mf.OpType.Add)
        alvos = [(nm, P[nm]) for nm in externas]
        if TUBOS is not None: alvos.append(("tubos por fora do prato", TUBOS - mf.Manifold.cylinder(500, 199.0, 199.0, 360).translate([0, 0, -50])))
        folgas = []
        for nm, m in alvos:
            v = (m ^ env).volume()
            if v > 0.5: R["giro"].append(f"{nm}: {round(v, 1)} mm³ dentro do volume que a torre varre ao girar")
            else: folgas.append((nm, round(m.min_gap(env, 30.0), 1)))
        GIRO_INFO = "GIRO ±172°: folga até o volume varrido pela torre: " + ", ".join(f"{a} {b} mm" for a, b in folgas)
        # D4b: DENTRO do prato (abaixo da base que gira, z < 14,5): o que gira ali (trava: placa, bloco do pino de esfera, batente) é
        # girado de −172° a +172° a cada 1° e unido (volume varrido de verdade, não de revolução: no meio passam o poste e o feixe).
        # Nada do que não gira (tubos do feixe fixo, prato, poste) pode entrar nele.
        corte = mf.Manifold.cube([1000, 1000, 14.5 + 50], False).translate([-500, -500, -50])
        baixo = [P[nm] ^ corte for nm in gira if P[nm].bounding_box()[2] < 14.5]
        baixo = [m for m in baixo if not m.is_empty()]
        if baixo:
            B = mf.Manifold.batch_boolean(baixo, mf.OpType.Add)
            varre = mf.Manifold.batch_boolean([B.rotate([0, 0, float(a)]) for a in range(-172, 173)], mf.OpType.Add)
            dentro = [("tubos do feixe fixo", TUBOS ^ corte if TUBOS is not None else None)] + [(nm, P[nm]) for nm in nomes if nm.startswith(("prato_setor_", "poste_fixo", "rolamento"))]
            fol2 = []
            for nm, m in dentro:
                if m is None or m.is_empty(): continue
                v = (m ^ varre).volume()
                if v > 0.5: R["giro"].append(f"dentro do prato: {nm}: {round(v, 1)} mm³ no volume varrido pela trava (batente / pino de esfera) ao girar ±172°")
                elif nm.startswith("tubos"): fol2.append(round(m.min_gap(varre, 10.0), 2))
            if fol2: GIRO_INFO += f"; dentro do prato: tubos a {fol2[0]} mm do volume varrido pela trava"
    # relatório
    print()
    for t, lst in (("ERROS", erros), ("PEÇA EM PEDAÇOS", R["pedacos"]), ("FURO FECHADO (não abre na face)", R["vazios"]), ("CÓPIAS DIFERENTES COM O MESMO STL", R["copias"]),
                   ("INTERFERÊNCIA (peças no mesmo lugar)", [f"{a} × {b}: {v} mm³" for a, b, v in R["interf"]]),
                   ("PARAFUSOS COM PROBLEMA", R["paraf"]), ("PEÇAS OU CONJUNTOS SOLTOS", R["solta"]),
                   ("MOVIMENTO DO PROJETO IMPEDIDO", R["ok_livre"]), ("USO (abrir, tirar)", R["uso"]), ("MANGUEIRA OU FIO DENTRO DE PEÇA", R.get("tubos", [])), ("GIRO (o que não gira dentro do volume da torre)", R["giro"])):
        print(f"== {t}: {len(lst)}")
        for x in lst: print("   " + x)
    print(f"\n{len(P)} peças, {len(F)} parafusos; conjunto preso ao chão: {len(grupos[solo_c])} peças;"
          f" conjuntos que saem: {[nome_de(m) for g, m in grupos.items() if g != solo_c]}")
    if GIRO_INFO: print(GIRO_INFO)
    total = sum(len(v) for v in R.values() if v is not R["ok_livre"]) + len(R["ok_livre"]) + len(erros)
    json.dump({k: v for k, v in R.items()}, open(os.path.join(CACHE, "relatorio.json"), "w"), ensure_ascii=False, indent=1, default=str)
    print("RESULTADO:", "TUDO PRESO" if total == 0 else f"{total} problemas")
    sys.exit(0 if total == 0 else 1)

EIXO_PORTA = None
ANG = {}
AUTOTESTE = [["chaminé-deck"], ["ombro-coluna"], ["tambor-junta", "tambor-deck-ombro"], ["trilho-deck"], ["piso-base"],
             ["coroa: piso-casca"], ["berço-braço"], ["câmara-bandeja-deck"], ["anel-guia-cilindro"], ["cilindro-deck"], ["anel-tambor"]]
def autoteste():
    """sem cada grupo de parafusos, o validador TEM de acusar peça solta (senão ele não está testando nada)."""
    ok = True
    for g in AUTOTESTE + ([["suporte-prato"]] if VER3D.endswith("_D.scad") else []):   # D4: suporte dos frascos externos
        r = subprocess.run([sys.executable, __file__] + [f"--tirar={x}" for x in g], capture_output=True, text=True).stdout
        acusou = "TUDO PRESO" not in r
        ok &= acusou
        print(f"  sem {' + '.join(g):40s} → {'acusou' if acusou else 'NÃO ACUSOU (o teste falhou)'}")
    print("AUTOTESTE:", "ok" if ok else "FALHOU"); sys.exit(0 if ok else 1)

if __name__ == "__main__":
    autoteste() if "--autoteste" in sys.argv else main()
