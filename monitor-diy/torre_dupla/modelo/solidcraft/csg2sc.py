#!/usr/bin/env python3
"""csg2sc.py — converte uma árvore CSG do OpenSCAD (.csg) em comandos do SolidCraft (batch JSON), peça por peça.

Cada primitiva vai direto para a posição final (sem 'mover' depois, quando dá):
  cube → solid.box (eixos alinhados) ou box + solid.move (matriz rígida, girada)
  cylinder → solid.cylinder / solid.cone com base e eixo transformados
  sphere → solid.sphere
  linear_extrude { polygon | square | circle | text | offset(r){square} } → sketch no plano transformado + solid.extrude
  hull(2 esferas) → cápsula exata (cilindro + 2 esferas)
  hull(cilindros paralelos de mesmo raio) → rasgo (sketch.slot) extrudado
  hull(cubos / prisma) → polígono convexo extrudado
  union/group/color → solid.combine join; difference → cut; intersection → intersect
Uso: csg2sc.py peca.csg NomeDaPeça '#cor' [opacidade] > passos.json
"""
import re, sys, json, math
import numpy as np

# ----------------------------------------------------------------- parser
TOK = re.compile(r'\s*(?:(-?\d+\.?\d*(?:[eE][-+]?\d+)?)|("(?:\\.|[^"\\])*")|([A-Za-z_$][A-Za-z0-9_$]*)|(.))', re.S)

def tokenize(s):
    out = []
    for m in TOK.finditer(s):
        num, st, ident, ch = m.groups()
        if num is not None: out.append(('n', float(num)))
        elif st is not None: out.append(('s', json.loads(st)))
        elif ident is not None: out.append(('i', ident))
        elif ch is not None and ch.strip(): out.append(('c', ch))
    return out

class P:
    def __init__(s, toks): s.t = toks; s.i = 0
    def peek(s): return s.t[s.i] if s.i < len(s.t) else (None, None)
    def nxt(s): v = s.t[s.i]; s.i += 1; return v
    def expect(s, ch):
        k, v = s.nxt()
        assert v == ch, f"esperava {ch}, veio {v} em {s.i}"
    def value(s):
        k, v = s.nxt()
        if k == 'n' or k == 's': return v
        if k == 'i':
            if v == 'true': return True
            if v == 'false': return False
            if v == 'undef': return None
            return v
        if v == '[':
            arr = []
            while s.peek()[1] != ']':
                arr.append(s.value())
                if s.peek()[1] == ',': s.nxt()
            s.nxt(); return arr
        if v == '-':
            return -s.value()
        raise ValueError(f"valor inesperado {v}")
    def args(s):
        s.expect('('); a = {}; pos = []
        while s.peek()[1] != ')':
            k, v = s.peek()
            if k == 'i' and s.t[s.i + 1][1] == '=':
                s.nxt(); s.nxt(); a[v] = s.value()
            else:
                pos.append(s.value())
            if s.peek()[1] == ',': s.nxt()
        s.nxt()
        if pos: a['_pos'] = pos
        return a
    def stmt(s):
        k, name = s.nxt()
        a = s.args()
        ch = []
        if s.peek()[1] == '{':
            s.nxt()
            while s.peek()[1] != '}':
                ch.append(s.stmt())
            s.nxt()
        else:
            s.expect(';')
        return (name, a, ch)
    def all(s):
        out = []
        while s.i < len(s.t): out.append(s.stmt())
        return out

# ----------------------------------------------------------------- conversor
class Conv:
    def __init__(s, pre="p"):
        s.cmds = []; s.n = 0; s.sk = 0; s.warn = []; s.pre = pre; s.feats = []
    def tmp(s):
        s.n += 1; return f"{s.pre}_{s.n}"
    def add(s, c, p):
        if c.startswith("solid.") and "name" in p: s.feats.append(p["name"])
        if c == "sketch.create": s.feats.append(p["name"])
        s.cmds.append({"command": c, "params": p})

    # --- helpers geométricos
    @staticmethod
    def R(M): return M[:3, :3]
    @staticmethod
    def pt(M, p): return (M @ np.array([p[0], p[1], p[2], 1.0]))[:3]
    @staticmethod
    def vec(M, v):
        w = M[:3, :3] @ np.array(v, float); n = np.linalg.norm(w); return w / n if n else w
    @staticmethod
    def L(v): return [round(float(x), 6) for x in v]

    def rigid_fix(s, M, sym_fix):
        """matriz com espelho (det<0): compõe com a reflexão de simetria da primitiva para ficar rígida."""
        if np.linalg.det(M[:3, :3]) < 0: M = M @ sym_fix
        # tira escala (OpenSCAD só usa escala em casos raros: aqui não há)
        return M

    # --- primitivas
    def cube(s, a, M):
        size = a.get('size', a.get('_pos', [1])[0])
        if not isinstance(size, list): size = [size] * 3
        sx, sy, sz = size
        c = a.get('center', False)
        o = np.array([-sx / 2, -sy / 2, -sz / 2]) if c else np.zeros(3)
        R = s.R(M)
        nm = s.tmp()
        # eixos alinhados (permutação com sinais)?
        if np.allclose(np.abs(R), np.round(np.abs(R)), atol=1e-9) and np.allclose(np.abs(R).sum(0), 1):
            corners = [s.pt(M, o + np.array([i * sx, j * sy, k * sz])) for i in (0, 1) for j in (0, 1) for k in (0, 1)]
            mn = np.min(corners, 0); mx = np.max(corners, 0)
            s.add("solid.box", {"length": round(mx[0] - mn[0], 6), "width": round(mx[1] - mn[1], 6), "height": round(mx[2] - mn[2], 6),
                                "corner": s.L(mn), "operation": "new", "body_name": nm, "name": nm})
            return nm
        F = np.eye(4); F[0, 0] = -1; F[0, 3] = sx if not c else 0     # reflexão no plano de simetria x da caixa
        M2 = s.rigid_fix(M, F)
        s.add("solid.box", {"length": sx, "width": sy, "height": sz, "corner": s.L(o), "operation": "new", "body_name": nm, "name": nm})
        U, _, Vt = np.linalg.svd(M2[:3, :3]); Rr = U @ Vt                       # rotação exatamente ortonormal
        Mm = np.hstack([Rr, M2[:3, 3:4]])
        s.add("solid.move", {"bodies": [nm], "matrix": [[float(x) for x in r] for r in Mm], "name": nm + "_pos"})
        return nm

    def cylinder(s, a, M):
        h = a.get('h', 1); r1 = a.get('r1', a.get('r', 1)); r2 = a.get('r2', a.get('r', r1))
        z0 = -h / 2 if a.get('center') else 0
        base = s.pt(M, [0, 0, z0]); top = s.pt(M, [0, 0, z0 + h]); ax = top - base; H = np.linalg.norm(ax)
        if H < 1e-9: return None
        ax = ax / H; nm = s.tmp()
        if abs(r1 - r2) < 1e-9:
            if r1 <= 1e-6: return None
            s.add("solid.cylinder", {"radius": r1, "height": round(H, 6), "base": s.L(base), "axis": s.L(ax), "operation": "new", "body_name": nm, "name": nm})
        else:
            if r1 <= 1e-6:   # ponta embaixo: inverte
                base, top, ax, r1, r2 = top, base, -ax, r2, 0.0
            s.add("solid.cone", {"radius": r1, "top_radius": max(r2, 0), "height": round(H, 6), "base": s.L(base), "axis": s.L(ax),
                                 "operation": "new", "body_name": nm, "name": nm})
        return nm

    def sphere(s, a, M):
        r = a.get('r', 1); nm = s.tmp()
        s.add("solid.sphere", {"radius": r, "center": s.L(s.pt(M, [0, 0, 0])), "operation": "new", "body_name": nm, "name": nm})
        return nm

    # --- 2D (para linear_extrude): devolve lista de itens no plano do sketch
    def shapes2d(s, nodes, A):
        out = []
        for name, a, ch in nodes:
            if name in ('group', 'union', 'color', 'render'):
                out += s.shapes2d(ch, A)
            elif name == 'multmatrix':
                m = np.array(a['_pos'][0] if '_pos' in a else a['m'], float)
                A2 = A @ np.array([[m[0][0], m[0][1], m[0][3]], [m[1][0], m[1][1], m[1][3]], [0, 0, 1]])
                out += s.shapes2d(ch, A2)
            elif name == 'polygon':
                pts = a.get('points') or a['_pos'][0]; paths = a.get('paths')
                if not paths: paths = [list(range(len(pts)))]
                for pth in paths:
                    P2 = [(A @ np.array([pts[i][0], pts[i][1], 1]))[:2] for i in pth]
                    out.append(('poly', P2))
            elif name == 'square':
                sz = a.get('size', a.get('_pos', [1])[0]); sz = sz if isinstance(sz, list) else [sz, sz]
                o = [-sz[0] / 2, -sz[1] / 2] if a.get('center') else [0, 0]
                P2 = [(A @ np.array([o[0] + x, o[1] + y, 1]))[:2] for x, y in ((0, 0), (sz[0], 0), (sz[0], sz[1]), (0, sz[1]))]
                out.append(('poly', P2))
            elif name == 'circle':
                r = a.get('r', a.get('_pos', [1])[0]); c = (A @ np.array([0, 0, 1]))[:2]
                out.append(('circle', c, r))
            elif name == 'text':
                c = (A @ np.array([0, 0, 1]))[:2]; ang = math.degrees(math.atan2(A[1, 0], A[0, 0]))
                out.append(('text', c, ang, a))
            elif name == 'offset':
                r = a.get('r', 0); inner = s.shapes2d(ch, A)
                for it in inner:
                    if it[0] == 'poly' and len(it[1]) == 4:
                        P2 = np.array(it[1]); mn = P2.min(0) - r; mx = P2.max(0) + r
                        out.append(('rrect', mn, mx, r))
                    else:
                        s.warn.append('offset de forma não retangular: sem arredondar'); out.append(it)
            elif name == 'hull':
                inner = s.shapes2d(ch, A); pts = []
                for it in inner:
                    if it[0] == 'poly': pts += list(it[1])
                    elif it[0] == 'circle': pts += [it[1] + it[2] * np.array([math.cos(t), math.sin(t)]) for t in np.linspace(0, 2 * math.pi, 96, endpoint=False)]
                out.append(('poly', convex2d(pts)))
            else:
                s.warn.append(f'2D sem suporte: {name}')
        return out

    def sketch_plane(s, M):
        o = s.pt(M, [0, 0, 0]); x = s.vec(M, [1, 0, 0]); y = s.vec(M, [0, 1, 0]); z = s.vec(M, [0, 0, 1])
        flip = np.dot(np.cross(x, y), z) < 0
        if flip: x = -x
        return o, x, y, z, flip

    def draw2d(s, items, flip):
        for it in items:
            if it[0] == 'poly':
                P2 = [[(-p[0] if flip else p[0]), p[1]] for p in it[1]]
                P2 = [[round(float(a), 6), round(float(b), 6)] for a, b in P2]
                # remove pontos repetidos seguidos
                Q = [P2[0]] + [p for i, p in enumerate(P2[1:], 1) if p != P2[i - 1]]
                if Q[0] == Q[-1]: Q = Q[:-1]
                if len(Q) >= 3: s.add("sketch.line", {"points": Q + [Q[0]]})
            elif it[0] == 'circle':
                c = it[1]; s.add("sketch.circle.center", {"center": [round(float((-c[0] if flip else c[0])), 6), round(float(c[1]), 6)], "radius": it[2]})
            elif it[0] == 'rrect':
                mn, mx, r = it[1], it[2], it[3]
                x0, x1 = (-mx[0], -mn[0]) if flip else (mn[0], mx[0])
                s.add("sketch.rectangle.rounded", {"p0": [round(float(x0), 6), round(float(mn[1]), 6)], "p1": [round(float(x1), 6), round(float(mx[1]), 6)], "radius": r})
            elif it[0] == 'text':
                c, ang, a = it[1], it[2], it[3]
                size = a.get('size', 10); hal = a.get('halign', 'left'); val = a.get('valign', 'baseline')
                capH = 0.72 * size
                x, y = float(c[0]), float(c[1])
                if val == 'center': y -= capH / 2 * math.cos(math.radians(ang)); x += capH / 2 * math.sin(math.radians(ang))
                if flip: x = -x; ang = 180 - ang
                s.add("sketch.text", {"text": str(a.get('text', a.get('_pos', [''])[0])), "at": [round(x, 6), round(y, 6)], "height": round(capH, 4),
                                      "angle": round(ang, 4), "align": {"center": "center", "right": "right"}.get(hal, "left")})

    def linear_extrude(s, a, ch, M):
        h = a.get('height', 1)
        items = s.shapes2d(ch, np.eye(3))
        if not items: return None
        o, x, y, z, flip = s.sketch_plane(M)
        s.sk += 1; skn = f"{s.pre}_s{s.sk}"
        s.add("sketch.create", {"plane": {"origin": s.L(o), "x_dir": s.L(x), "y_dir": s.L(y)}, "name": skn})
        s.draw2d(items, flip)
        s.add("sketch.finish", {})
        nm = s.tmp()
        p = {"sketch": skn, "distance": h, "operation": "new", "body_name": nm, "name": nm}
        if a.get('center'): p["direction"] = "symmetric"
        s.add("solid.extrude", p)
        # um texto de n caracteres sai em n corpos (nm, nm (2), …): junta os extras no primeiro
        n_txt = sum(len(str(it[3].get('text', '')).replace(' ', '')) for it in items if it[0] == 'text')
        extras = [f"{nm} ({k})" for k in range(2, n_txt + 1)]
        if extras: s.add("solid.combine", {"target": nm, "tools": extras, "operation": "join", "name": s.tmp()})
        return nm

    # --- hull 3D
    def hull3d(s, ch, M):
        prims = []
        def collect(nodes, MM):
            for name, a, cc in nodes:
                if name in ('group', 'union', 'color', 'render'): collect(cc, MM)
                elif name == 'multmatrix':
                    m = np.array(a['_pos'][0] if '_pos' in a else a['m'], float); collect(cc, MM @ m)
                elif name in ('sphere', 'cylinder', 'cube'): prims.append((name, a, MM))
                else: s.warn.append(f'hull com {name}')
        collect(ch, M)
        kinds = {p[0] for p in prims}
        if kinds == {'sphere'} and len(prims) == 2 and abs(prims[0][1]['r'] - prims[1][1]['r']) < 1e-9:
            # cápsula: cilindro + esferas nas pontas (0,05 mm maiores, para a união não ter faces tangentes);
            # uma esfera já feita no mesmo ponto (curva da mangueira) não se repete
            r = prims[0][1]['r']; c1 = s.pt(prims[0][2], [0, 0, 0]); c2 = s.pt(prims[1][2], [0, 0, 0])
            if not hasattr(s, 'esferas'): s.esferas = set()
            parts = []
            for cc in (c1, c2):
                key = tuple(np.round(cc, 3)) + (round(r, 3),)
                if key in s.esferas: continue
                s.esferas.add(key)
                nm = s.tmp()
                s.add("solid.sphere", {"radius": round(r + 0.05, 6), "center": s.L(cc), "operation": "new", "body_name": nm, "name": nm})
                parts.append(nm)
            d = c2 - c1; L = np.linalg.norm(d)
            if L > 1e-6:
                nm = s.tmp()
                s.add("solid.cylinder", {"radius": r, "height": round(L, 6), "base": s.L(c1), "axis": s.L(d / L), "operation": "new", "body_name": nm, "name": nm})
                parts.append(nm)
            return s.join(parts)
        if kinds == {'cylinder'}:
            cyl = []
            for _, a, MM in prims:
                h = a.get('h', 1); r1 = a.get('r1', a.get('r', 1)); r2 = a.get('r2', r1); z0 = -h / 2 if a.get('center') else 0
                b = s.pt(MM, [0, 0, z0]); t = s.pt(MM, [0, 0, z0 + h]); cyl.append((b, t, r1, r2))
            ax = (cyl[0][1] - cyl[0][0]); H = np.linalg.norm(ax); ax /= H
            same = all(abs(c[2] - cyl[0][2]) < 1e-9 and abs(c[3] - c[2]) < 1e-9 for c in cyl) and \
                   all(np.allclose(np.cross((c[1] - c[0]) / np.linalg.norm(c[1] - c[0]), ax), 0, atol=1e-6) for c in cyl)
            if same and len(cyl) == 2:
                # base comum ao longo do eixo?
                b0, b1 = cyl[0][0], cyl[1][0]
                if abs(np.dot(b1 - b0, ax)) < 1e-6:
                    r = cyl[0][2]
                    # plano do sketch: origem b0, normal ax, x na direção b0→b1
                    xd = b1 - b0; Ld = np.linalg.norm(xd)
                    if Ld < 1e-9: return s.cylinder(prims[0][1], prims[0][2])
                    xd /= Ld; yd = np.cross(ax, xd)
                    s.sk += 1; skn = f"{s.pre}_s{s.sk}"
                    s.add("sketch.create", {"plane": {"origin": s.L(b0), "x_dir": s.L(xd), "y_dir": s.L(yd)}, "name": skn})
                    s.add("sketch.slot.center_to_center", {"p0": [0, 0], "p1": [round(Ld, 6), 0], "width": round(2 * r, 6)})
                    s.add("sketch.finish", {})
                    nm = s.tmp()
                    s.add("solid.extrude", {"sketch": skn, "distance": round(H, 6), "operation": "new", "body_name": nm, "name": nm})
                    return nm
            if len(cyl) == 2 and all(abs(c[2] - c[3]) < 1e-9 and abs(c[2] - cyl[0][2]) < 1e-9 for c in cyl):
                # 2 cilindros iguais fora de eixo comum (canal inclinado do bloco de bicos): os 2 + um cilindro inclinado entre os meios
                # um cilindro inclinado só, da ponta mais alta à mais baixa (unir os 3 quebra o kernel com raios tão finos)
                r = cyl[0][2]; P = [p for c in cyl for p in (c[0], c[1])]
                hi = max(P, key=lambda p: p[2]); lo = min(P, key=lambda p: p[2]); d = lo - hi; L = np.linalg.norm(d)
                nm = s.tmp()
                s.add("solid.cylinder", {"radius": r, "height": round(L, 6), "base": s.L(hi), "axis": s.L(d / L), "operation": "new", "body_name": nm, "name": nm})
                return nm
        # prisma genérico: vértices (cilindros como polígonos de 96 lados)
        V = []
        for name, a, MM in prims:
            if name == 'cube':
                size = a.get('size', [1, 1, 1]); size = size if isinstance(size, list) else [size] * 3
                o = np.array([-size[0] / 2, -size[1] / 2, -size[2] / 2]) if a.get('center') else np.zeros(3)
                V += [s.pt(MM, o + np.array([i * size[0], j * size[1], k * size[2]])) for i in (0, 1) for j in (0, 1) for k in (0, 1)]
            elif name == 'cylinder':
                h = a.get('h', 1); r1 = a.get('r1', a.get('r', 1)); r2 = a.get('r2', r1); z0 = -h / 2 if a.get('center') else 0
                for t in np.linspace(0, 2 * math.pi, 96, endpoint=False):
                    V.append(s.pt(MM, [r1 * math.cos(t), r1 * math.sin(t), z0])); V.append(s.pt(MM, [r2 * math.cos(t), r2 * math.sin(t), z0 + h]))
            elif name == 'sphere':
                V.append(s.pt(MM, [0, 0, 0]))
        V = np.array(V)
        for axis in range(3):
            vals = np.unique(np.round(V[:, axis], 5))
            if len(vals) == 2:
                o = np.zeros(3); o[axis] = vals[0]
                idx = [i for i in range(3) if i != axis]
                pts2 = convex2d([v[idx] for v in V])
                xd = np.zeros(3); xd[idx[0]] = 1; yd = np.zeros(3); yd[idx[1]] = 1; zd = np.cross(xd, yd)
                sign = 1 if zd[axis] > 0 else -1
                s.sk += 1; skn = f"{s.pre}_s{s.sk}"
                s.add("sketch.create", {"plane": {"origin": s.L(o), "x_dir": s.L(xd), "y_dir": s.L(yd)}, "name": skn})
                Q = [[round(float(p[0]), 6), round(float(p[1]), 6)] for p in pts2]
                s.add("sketch.line", {"points": Q + [Q[0]]})
                s.add("sketch.finish", {})
                nm = s.tmp()
                s.add("solid.extrude", {"sketch": skn, "distance": round(float(vals[1] - vals[0]), 6), "operation": "new", "body_name": nm, "name": nm,
                                        "direction": "positive" if sign > 0 else "negative"})
                return nm
        s.warn.append(f'hull 3D não prismático ({kinds}): ignorado')
        return None

    # --- booleanas
    def join(s, parts):
        parts = [p for p in parts if p]
        if not parts: return None
        if len(parts) == 1: return parts[0]
        nm = s.tmp()
        s.add("solid.combine", {"target": parts[0], "tools": parts[1:], "operation": "join", "name": nm})
        return parts[0]

    def node(s, nd, M):
        name, a, ch = nd
        if name in ('group', 'union', 'color', 'render'):
            return s.join([s.node(c, M) for c in ch])
        if name == 'multmatrix':
            m = np.array(a['_pos'][0] if '_pos' in a else a['m'], float)
            return s.join([s.node(c, M @ m) for c in ch])
        if name == 'difference':
            parts = [s.node(c, M) for c in ch]
            if not parts or not parts[0]: return None
            tools = [p for p in parts[1:] if p]
            if tools:
                s.add("solid.combine", {"target": parts[0], "tools": tools, "operation": "cut", "name": s.tmp()})
            return parts[0]
        if name == 'intersection':
            parts = [s.node(c, M) for c in ch]
            if any(p is None for p in parts): return None
            for p in parts[1:]:
                s.add("solid.combine", {"target": parts[0], "tools": [p], "operation": "intersect", "name": s.tmp()})
            return parts[0]
        if name == 'cube': return s.cube(a, M)
        if name == 'cylinder': return s.cylinder(a, M)
        if name == 'sphere': return s.sphere(a, M)
        if name == 'linear_extrude': return s.linear_extrude(a, ch, M)
        if name == 'hull': return s.hull3d(ch, M)
        s.warn.append(f'nó sem suporte: {name}')
        return None

def convex2d(pts):
    P = sorted(set((round(float(p[0]), 6), round(float(p[1]), 6)) for p in pts))
    if len(P) < 3: return P
    def cross(o, a, b): return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    lo = []; up = []
    for p in P:
        while len(lo) >= 2 and cross(lo[-2], lo[-1], p) <= 0: lo.pop()
        lo.append(p)
    for p in reversed(P):
        while len(up) >= 2 and cross(up[-2], up[-1], p) <= 0: up.pop()
        up.append(p)
    return lo[:-1] + up[:-1]

def hexcor(c):
    if isinstance(c, str): return c, 1.0
    r, g, b = [max(0, min(255, round(x * 255))) for x in c[:3]]
    return "#%02x%02x%02x" % (r, g, b), (c[3] if len(c) > 3 else 1.0)

def separa_cores(nodes, M, cor=None, out=None, por_no=False, cont=None):
    """divide a árvore nos grupos de cor de fora (color() mais externo); devolve {chave: [(nó, M)]}.
    por_no: cada color() vira um grupo próprio (mangueiras e fios: não se juntam com os vizinhos da mesma cor)."""
    if out is None: out = {}
    if cont is None: cont = [0]
    for nd in nodes:
        name, a, ch = nd
        if name == 'color' and cor is None:
            c = a.get('c', a.get('_pos', [None])[0])
            cont[0] += 1
            key = json.dumps([c, cont[0]] if por_no else c)
            out.setdefault(key, []); separa_cores(ch, M, key, out, por_no, cont); continue
        if name in ('group', 'union', 'render'):
            separa_cores(ch, M, cor, out, por_no, cont); continue
        if name == 'multmatrix' and cor is None:
            m = np.array(a['_pos'][0] if '_pos' in a else a['m'], float)
            separa_cores(ch, M @ m, cor, out, por_no, cont); continue
        out.setdefault(cor if cor is not None else json.dumps(None), []).append((nd, M))
    return out

def converte(csg_text, nome, cor=None, opac=1.0, pre="p", rotulos=None, por_no=False):
    """nome do corpo; cor: cor padrão (partes sem color()). rotulos: {hex: sufixo} para nomear os grupos de cor."""
    tree = P(tokenize(csg_text)).all()
    c = Conv(pre)
    grupos = separa_cores(tree, np.eye(4), por_no=por_no)
    grupos = {k: v for k, v in grupos.items() if v}
    nomes = []
    for i, (k, itens) in enumerate(grupos.items()):
        col = json.loads(k)
        if por_no and isinstance(col, list) and len(col) == 2 and isinstance(col[1], int): col = col[0]
        hx, op = hexcor(col) if col is not None else (cor, opac)
        if por_no:
            # fios e mangueiras: cada trecho fica um corpo (a união de trechos finos com curva fechada quebra o kernel)
            def folhas(nd, M):
                nm_, a_, ch_ = nd
                if nm_ in ('group', 'union', 'color', 'render'):
                    for x in ch_: yield from folhas(x, M)
                elif nm_ == 'multmatrix':
                    m = np.array(a_['_pos'][0] if '_pos' in a_ else a_['m'], float)
                    for x in ch_: yield from folhas(x, M @ m)
                else: yield nd, M
            partes = [p for p in (c.node(x, M2) for nd, MM in itens for x, M2 in folhas(nd, MM)) if p]
            if not partes: continue
            if len(grupos) == 1: base_nm = nome
            else: base_nm = f"{nome} · {(rotulos or {}).get(hx) or i + 1}"
            for j, p in enumerate(partes):
                nm = base_nm if len(partes) == 1 else f"{base_nm} {j + 1}"
                while nm in nomes: nm += "'"
                nomes.append(nm)
                c.add("body.rename", {"body": p, "name": nm})
                if hx: c.add("appearance.assign", {"bodies": [nm], "color": hx})
            continue
        body = c.join([c.node(nd, MM) for nd, MM in itens])
        if not body: continue
        if len(grupos) == 1: nm = nome
        else:
            suf = (rotulos or {}).get(hx) or f"{i + 1}"
            nm = f"{nome} · {suf}"
            while nm in nomes: nm += "'"
        nomes.append(nm)
        c.add("body.rename", {"body": body, "name": nm})
        if hx:
            p = {"bodies": [nm], "color": hx}
            if op is not None and op < 1: p["opacity"] = round(float(op), 3)
            c.add("appearance.assign", p)
    if c.feats: c.add("timeline.group", {"name": nome, "features": c.feats})
    return c.cmds, c.warn, nomes

if __name__ == '__main__':
    f, nome = sys.argv[1], sys.argv[2]
    cor = sys.argv[3] if len(sys.argv) > 3 else None
    op = float(sys.argv[4]) if len(sys.argv) > 4 else 1.0
    cmds, warn, ok = converte(open(f).read(), nome, cor, op)
    for w in sorted(set(warn)): print('AVISO:', w, file=sys.stderr)
    json.dump(cmds, sys.stdout)
