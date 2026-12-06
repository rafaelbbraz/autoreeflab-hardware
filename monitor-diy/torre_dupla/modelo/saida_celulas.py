#!/usr/bin/env python3
"""saida_celulas.py: torre dupla (D3). Confere, por geometria, que cada célula do centro (T e C) sai pela PORTA da frente.

Para cada célula, na ordem de manutenção (sondas de pH e EC levantadas pela tampa, mangueiras soltas nos engates do bloco):
  1. FRASCO: levanta 0,3 mm do berço e desliza para a frente (−y) pela portinha do suporte, pela abertura do cilindro e
     pela porta (aberta 90°) até sair da torre;
  2. BLOCO DE BICOS (com os 3 pilares): desliza para a frente na altura dele (passa por baixo do anel-guia);
  3. SUPORTE (com berço, balança e sensores): sem os 3 M3, sobe 12 mm (passa por cima da borda da bandeja e do peitoril
     da porta) e desliza para a frente.
  O bloco e o suporte (~75 mm de largura em x) andam para a frente até y = −95, vão de lado até o meio (x = 0) e saem: os trilhos
  dos cassetes K2 e K7 entram 9° na faixa da porta e deixam um vão de ±67 mm no meio.
Em cada passo de 2 mm o objeto que sai não pode bater (> 0,3 mm³) em nenhuma peça que fica (as do validar_juntas.py, no lugar,
com a porta aberta 90°). Mangueiras e fios não entram (soltos e afastados à mão).

Uso: .venv/bin/python saida_celulas.py
"""
import os, sys, math, subprocess, hashlib
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import validar_juntas as vj

PASSO = 2.0
SAIR_Y = -230.0      # o objeto inteiro passa de y = −230 (o tambor tem R194 e a porta abre para fora)
CEL = [(48.0, 0.0), (-48.0, 0.0)]   # CEL_XY do torre.scad (D3)

def objeto(nome, cod, h):
    scad = os.path.join(vj.CACHE, f"saida_{nome}_{h}.scad"); stl = scad[:-5] + ".stl"
    if not os.path.exists(stl):
        open(scad, "w").write(f'include <{os.path.abspath(vj.VER3D)}>\nPECA = "-";\ntranslate([0, 0, H_GIRO]) {cod}\n')
        subprocess.run(["openscad", "--backend=Manifold", "-o", stl, scad], capture_output=True)
    return vj.stl_para_manifold(stl)

def main():
    LISTA, FIX = vj.le_lista()
    h = vj.deps_hash()
    tarefas = [(n, k) for n, q, t in LISTA if t != "tubo" for k in range(q)]
    P = {}
    for n, k in tarefas:
        _, _, stl, err = vj.renderiza(n, k, h)
        if stl: P[f"{n}#{k}"] = vj.stl_para_manifold(stl)
    # porta aberta 90° (como no teste de uso do validar_juntas.py)
    p0, _ = vj.EIXO_PORTA
    Rp = vj.rot_mat((0, 0, 1), -math.radians(90))
    for nm in list(P):
        if nm.startswith(("porta#", "acrilico_porta#", "pino_porta#")): P[nm] = vj.move(P[nm], Rp, p0)
    BB = {nm: m.bounding_box() for nm, m in P.items()}
    ruins = 0
    for c, cel in ((0, "T"), (1, "C")):
        blk = (f"cel_tr({c}) translate([0, 0, Z_CAM]) bloco_bicos_d([for (k = SAI_CEL[{c}]) [pa_k(k) - CEL_ROT, agua(k) ? 2.74 : 2.1]], [SUCCAO_D]);")
        passos = [("frasco", f"cel_tr({c}) translate([0, 0, Z_CAM]) frasco();", 0.3, ()),
                  ("bloco de bicos", blk, 0.0, ()),
                  ("suporte", None, 12.0, (f"suporte_camara#{c}",))]
        for nome, cod, dz, sai in passos:
            m = P[sai[0]] if cod is None else objeto(f"{cel}_{nome.replace(' ', '_')}", cod, h)
            fica = [nm for nm in P if nm not in sai and not nm.startswith("tampao_ph")]
            if nome == "suporte": fica = [nm for nm in fica if nm != f"suporte_camara#{c}"]
            y1 = m.bounding_box()[4]
            n = int(math.ceil((y1 - SAIR_Y) / PASSO))
            bate = None
            traj = [(0.0, 0.0, z) for z in np.arange(0.0, dz, PASSO)]                                    # sobe
            if nome == "frasco": traj += [(0.0, -i * PASSO, dz) for i in range(n + 1)]                     # o frasco sai reto
            else:   # o bloco e o suporte são mais largos: andam até y = −95 (fora do cilindro), vão para o meio (x = 0: entre os trilhos
                    # dos cassetes K2 e K7, que entram 9° na faixa da porta) e saem
                xc = CEL[c][0]; Y_MEIO = -95.0
                traj += [(0.0, -i * PASSO, dz) for i in range(int(-Y_MEIO / PASSO) + 1)]
                traj += [(-math.copysign(min(j * PASSO, abs(xc)), xc), Y_MEIO, dz) for j in range(int(abs(xc) / PASSO) + 2)]
                traj += [(-xc, Y_MEIO - i * PASSO, dz) for i in range(n + 1)]
            for t in traj:
                mm = vj.move(m, t=t); mb = mm.bounding_box()
                for nm in fica:
                    if vj.bb_inter(BB[nm], mb, 0.05) and (mm ^ P[nm]).volume() > vj.TOL_BATE:
                        bate = (nm, -t[1]); break
                if bate: break
            if bate: ruins += 1; print(f"célula {cel}: {nome:15s} NÃO SAI: bate em {bate[0]} depois de andar {bate[1]:.0f} mm para a frente")
            else: print(f"célula {cel}: {nome:15s} sai (sobe {dz} mm, {len(traj)} posições de {PASSO:.0f} mm até y = {SAIR_Y:.0f}" + (")" if nome == "frasco" else ", passando pelo meio)"))
    print("RESULTADO:", "AS 2 CÉLULAS SAEM PELA PORTA" if ruins == 0 else f"{ruins} passos bloqueados")
    sys.exit(0 if ruins == 0 else 1)

if __name__ == "__main__":
    main()
