import json, sys, os
D = sys.argv[1]; idx = json.load(open(os.path.join(D, "indice.json")))
lotes = [(0, 12), (13, 44), (45, 80), (81, 87), (88, 96), (97, 101), (102, 102), (103, 110)]
acum_v = 0; acum_c = 0; out = []
for a, b in lotes:
    cmds = []; 
    for e in idx:
        if a <= e["n"] <= b:
            cmds += json.load(open(e["arquivo"])); acum_v += e["volume_ref"]; acum_c += len(e["corpos"])
    f = os.path.join(D, f"lote_{a:03d}_{b:03d}.json"); json.dump(cmds, open(f, "w"))
    out.append({"arquivo": f, "passos": len(cmds), "volume_acum": round(acum_v, 1), "corpos_acum": acum_c})
    print(f, len(cmds), "passos · volume acumulado", round(acum_v, 1), "· corpos", acum_c)
json.dump(out, open(os.path.join(D, "lotes.json"), "w"), indent=1)
