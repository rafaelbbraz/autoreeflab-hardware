#!/usr/bin/env python3
"""gerar.py — gera os scripts do SolidCraft da torre inteira a partir do modelo OpenSCAD (ver_3d.scad + torre/torre.scad).

Para cada peça: um .scad que inclui o painel (vista "torre", giro 0) e chama só aquela peça na posição montada →
OpenSCAD exporta a árvore CSG e o STL (volume de referência) → csg2sc.py converte em passos do SolidCraft.
Saída: <saida>/NN_<slug>.json (um por peça) + indice.json (nome, arquivo, volume de referência, corpos).
Uso: .venv/bin/python gerar.py <saida> [filtro]
"""
import os, sys, json, re, struct, subprocess, hashlib
sys.path.insert(0, os.path.dirname(__file__))
from csg2sc import converte

AQUI = os.path.dirname(os.path.abspath(__file__))
VER3D = os.environ.get("VER3D", os.path.abspath(os.path.join(AQUI, "..", "..", "..", "ver_3d_D.scad")))
NC = 3 if VER3D.endswith("_T8.scad") else 8 if VER3D.endswith("_D.scad") else 5   # T8 (arquivada): 3 cassetes; torre dupla (D2): 8; T, C e r18g: 5
CACHE = os.path.join(AQUI, "_cache"); os.makedirs(CACHE, exist_ok=True)
G = "translate([0, 0, H_GIRO])"           # tudo o que gira fica 14 mm acima do chão

C_CASCA, C_ESC, C_LUZ, C_PLACA = "#eef1ef", "#2b3335", "#19b39f", "#3b4245"
FR = [[5,"KH IND",30,"#8e44ad"],[6,"KH TIT",60,"#8e44ad"],[7,"Ca 1",30,"#e86aa6"],[8,"Ca 2",60,"#e86aa6"],
      [9,"PO4 A",60,"#27ae60"],[10,"PO4 B",30,"#27ae60"],[11,"NO3 A",30,"#e67e22"],[12,"NO3 B",30,"#e67e22"],
      [4,"HCl",60,"#c0392b"],
      [13,"Mg A",30,"#f1c40f"],[14,"Mg B",30,"#f1c40f"],[15,"Mg TIT",60,"#f1c40f"],[16,"NO3 C",30,"#95a5a6"],
      [17,"K-1",30,"#1abc9c"],[18,"K-2",30,"#1abc9c"],[19,"K-3",30,"#1abc9c"],[20,"IODO",30,"#6c5ce7"]]

def pecas():
    P = []   # (nome, código scad, cor padrão, rótulos de cor)
    # ---------------- prato fixo (não gira)
    P += [("Prato fixo", "prato_sem_cor();", C_ESC, None),
          ("Rolamento lazy susan", "translate([0, 0, 6]) { anel(R_ROL[1], R_ROL[0], 3.6); translate([0, 0, 4.4]) anel(R_ROL[1], R_ROL[0], 3.6); }", "#b9bec2", None),
          ("Pés de borracha", "for (a = [0:60:300]) translate(pol(R1 - 26, a, -3)) cylinder(d = 24, h = 3, $fn = 40);", "#111111", None),
          ("Bocais de trás", "for (p = PORTAS_TRAS) color(p[2]) translate(pol(R1 - 1, p[0], 9)) rotate([0, 90, p[0]]) cylinder(d = p[1] - 1, h = 4, center = true, $fn = 32);", None,
           {"#222222": "12 V", "#2e86de": "amostra", "#dfe6e9": "RO", "#7f8c8d": "descarte"}),
          ("Poste central", "poste_central();", C_CASCA, None),
          ("Feixe no prato fixo", "feixe_fixo();", None, {"#1b1b1b": "12 V", "#2e86de": "amostra", "#dfe6e9": "RO", "#7f8c8d": "descarte"})]
    # ---------------- base que gira
    P += [("Base giratória", G + " base_sem_cor();", C_ESC, None),
          ("Trava do giro", G + " trava_giro();", "#5d666b", None),
          ("Anel de luz da base", G + " translate([0, 0, H_BASE - 1]) anel(R1 - 4, R1 - 6, 1);", C_LUZ, None),
          ("Agitadores dos frascos", G + " for (k = AGITA) let(i = fr_do_canal(k)) translate(pol(R_F, ang_fr(i), H_BASE - 12)) agitador_reagente();", None, None),
          ("Piso das gavetas", G + " piso_sem_cor();", C_CASCA, None),
          ("Pente de vazamento do piso", G + " vazamento_piso();", "#c9a227", None),
          ("Colunas", G + " colunas_sem_cor();", C_CASCA, None)]
    for i, (k, nm, v, col) in enumerate(FR):
        P += [(f"Gaveta {k} ({nm}) · berço", G + f" rotate(ang_fr({i})) gaveta_berco({i});", C_CASCA, None),
              (f"Gaveta {k} ({nm}) · braço", G + f" rotate(ang_fr({i})) gaveta_braco({i});", C_CASCA, None),
              (f"Gaveta {k} ({nm}) · número", G + f" rotate(ang_fr({i})) {{ translate([R1 - 0.2, 0, Z_PISO + 22]) rotate([90, 0, 90]) rotulo(str({k}), 6, 0.6); translate([R1 - 0.2, 0, Z_PISO + 12]) rotate([0, 90, 0]) cylinder(d = 6, h = 0.6, $fn = 24); }}", col, None),
              (f"Frasco {k} ({nm})", G + f" rotate(ang_fr({i})) translate([R_F, 0, Z_PISO + 3.5]) rotate(180) frasco_reagente({v}, \"{col}\");", None,
               {col: "tampa e mangueira", "#7a3e0e": "vidro âmbar", "#dddddd": "respiro"})]
    P += [("Ombro", G + " ombro_sem_cor();", C_CASCA, None),
          ("Ombro · pontos de cor", G + " for (i = [0:N_F - 1]) color(FR[i][3]) translate(pol((R1 + R2) / 2 - 7, ang_fr(i), Z_OMBRO + 5.5)) cylinder(d = 5, h = 0.6, $fn = 24);", None, None),
          ("Deck", G + " deck_sem_cor();", C_CASCA, None),
          ("Bandeja de gota", G + " bandeja_gota();", None, {C_ESC: "bandeja", "#c9a227": "pente de vazamento"}),
          ("Tambor das bombas", G + " tambor_bombas();", None, {C_CASCA: "casca", "#121f1f": "acrílico fumê"}),
          ("Porta da câmara", G + " porta();", None, {C_CASCA: "moldura", C_ESC: "puxador", "#9aa3a8": "dobradiças"})]
    for c in range(NC):
        P += [(f"Cassete {c + 1} · trilhos", G + f" trilhos_cassete({c});", C_PLACA, None),
              (f"Cassete {c + 1}", G + f" cassete({c});", None,
               {C_PLACA: "placa", C_LUZ: "faixa", "#f2f2f2": "conector", "#f5f5f0": "engates", "#c9ccd0": "minis (cabeça)", "#b0a07a": "minis (motor)",
                "#e7e7e7": "minis (tampa do motor)", "#f4f4f4": "minis (rotor)", "#f1f1f1": "minis (mangueira)", "#c0392b": "fios +", "#111111": "fios −"})]
    P += [("Câmara", G + " camara_torre();", None, {C_ESC: "cilindro escuro"}),
          ("Coluna central", G + " coluna_central();", C_CASCA, None),
          ("Canaleta", G + " canaleta();", C_CASCA, None),
          ("Chaminé dos fios", G + " chamine();", C_PLACA, None),
          ("Anel-guia das saídas", G + " guia_saidas();", C_CASCA, None),
          ("Mangueiras", G + " mangueiras();", None, None),
          ("Cabo de 12 V e fios de serviço", G + " { cabo_12v(); fios_servico(); }", None, {"#1b1b1b": "12 V", "#e67e22": "agitador Ca 2", "#d35400": "agitador NO3 B", "#7f8c8d": "vazamento", "#2980b9": "reed"}),
          ("Coroa · piso", G + " coroa_piso();", C_CASCA, None),
          ("Coroa · casca", G + " coroa_casca();", C_CASCA, None),
          ("Coroa · tampa das sondas", G + " translate([0, 0, Z_COROA + H_COROA - 5]) tampa_sondas();", C_CASCA, None),
          ("Coroa · anel de status e luz", G + " { translate([0, 0, Z_COROA + H_COROA - 1.2]) anel(47, 44.4, 1.4); translate([0, 0, Z_COROA - 1.6]) anel(R2 + 0.2, R2 - 2, 1.6); }", C_LUZ, None),
          ("Coroa · tela e USB-C", G + " { color(\"#0c1414\") translate(pol(R2 - 2.4, -90, Z_COROA + 22)) cube([62, 1.2, 26], center = true); color(\"#222\") translate(pol(R2 - 2, 90, Z_COROA + 14)) rotate(90) cube([9, 3, 3.2], center = true); }", None,
           {"#0c1414": "tela", "#222222": "USB-C"}),
          ("Eletrônica", G + " translate([0, 0, Z_COROA + 6]) eletronica();", None, None),
          ("Cabos da coroa", G + " cabos_coroa();", None, None)]
    return P

def volume_stl(path):
    b = open(path, 'rb').read()
    if b[:5] == b'solid':
        V = [tuple(map(float, l.split()[1:4])) for l in b.decode(errors="ignore").splitlines() if l.strip().startswith('vertex')]
    else:
        n = struct.unpack('<I', b[80:84])[0]
        V = [struct.unpack('<3f', b[84 + i * 50 + 12 + 12 * k:84 + i * 50 + 24 + 12 * k]) for i in range(n) for k in range(3)]
    t = 0
    for i in range(0, len(V), 3):
        a, c, d = V[i:i + 3]
        t += (a[0] * (c[1] * d[2] - c[2] * d[1]) - a[1] * (c[0] * d[2] - c[2] * d[0]) + a[2] * (c[0] * d[1] - c[1] * d[0])) / 6
    return abs(t)

def slug(s): return re.sub(r'[^a-z0-9]+', '_', s.lower()).strip('_')[:40]

def main():
    out = sys.argv[1]; filtro = sys.argv[2] if len(sys.argv) > 2 else ""
    os.makedirs(out, exist_ok=True)
    idx = []
    for n, (nome, cod, cor, rot) in enumerate(pecas()):
        if filtro and filtro.lower() not in nome.lower(): continue
        scad = f'include <{VER3D}>\nvista = "torre"; giro = 0; gaveta_aberta = -1; PECA = "-";\n{cod}\n'
        h = hashlib.md5(scad.encode() + open(os.path.join(AQUI, "..", "torre.scad"), 'rb').read()).hexdigest()[:12]
        base = os.path.join(CACHE, h)
        if not os.path.exists(base + ".csg"):
            open(base + ".scad", "w").write(scad)
            subprocess.run(["openscad", "-o", base + ".csg", base + ".scad"], capture_output=True)
            subprocess.run(["openscad", "--backend=Manifold", "-o", base + ".stl", base + ".scad"], capture_output=True)
        vol = volume_stl(base + ".stl") if os.path.exists(base + ".stl") and os.path.getsize(base + ".stl") > 84 else 0
        pre = f"p{n:03d}"
        por_no = nome.startswith(("Cassete", "Mangueiras", "Cabo de 12 V", "Cabos da coroa")) and "trilhos" not in nome
        cmds, warn, corpos = converte(open(base + ".csg").read(), nome, cor, 1.0, pre, rot, por_no)
        arq = os.path.join(out, f"{n:03d}_{slug(nome)}.json")
        json.dump(cmds, open(arq, "w"))
        idx.append({"n": n, "nome": nome, "arquivo": arq, "volume_ref": round(vol, 1), "corpos": corpos, "passos": len(cmds), "avisos": sorted(set(warn))})
        print(f"{n:3d} {nome:42s} {len(cmds):5d} passos  {len(corpos):2d} corpos  vol {vol:11.1f}" + (f"  AVISOS: {sorted(set(warn))}" if warn else ""))
    json.dump(idx, open(os.path.join(out, "indice.json"), "w"), ensure_ascii=False, indent=1)

if __name__ == "__main__":
    main()
