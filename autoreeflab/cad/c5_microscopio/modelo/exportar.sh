#!/bin/bash
# exportar.sh — C5 (cópia adaptada do ../../c6_fluorescencia/modelo/exportar.sh, que veio da C4 e do monitor-diy/torre_tc/exportar.sh):
# gera stl/<peça>.stl (orientação de impressão) e confere a mesa da Bambu A1 (256 × 256 × 256) e o PETG. A lista sai do
# c5.scad (LISTA_PECAS, só as "impressa"). O QUE MUDOU: lê c5.scad; no fim confere também as peças IMPRESSAS DO
# OPENFLEXURE (../of_stl/, geradas pelos .scad oficiais, já na orientação de impressão deles) na mesa da A1.
cd "$(dirname "$0")"
SCAD=c5.scad; D=${STL:-stl}
mkdir -p $D
rm -f $D/*.stl
openscad -o $D/.lista.echo -D 'PECA="LISTA"' "$SCAD" 2>/dev/null
PECAS=$(python3 -I - $D/.lista.echo <<'PY'
import sys, re, json
t = open(sys.argv[1]).read()
L = json.loads(re.search(r'ECHO: LISTA = (\[.*\])\s*$', t, re.M).group(1))
print(" ".join(f"{n}:{q}" for n, q, tipo in L if tipo == "impressa"))
PY
)
for pq in $PECAS; do p=${pq%%:*}; echo "$D/$p.stl $p"; done > $D/.fila
SCAD="$SCAD" xargs -P 8 -L 1 bash -c 'openscad --backend=Manifold --render -o "$0" -D "PECA=\"$1\"" "$SCAD" >/dev/null 2>&1 || echo "ERRO em $0"' < $D/.fila
python3 -I - $D $PECAS <<'PY'
import sys, struct, os
d = sys.argv[1]; args = sys.argv[2:]
def mede(path):
    b = open(path, 'rb').read()
    if b[:5] == b'solid':
        V = [tuple(map(float, l.split()[1:4])) for l in b.decode().splitlines() if l.strip().startswith('vertex')]
    else:
        m = struct.unpack('<I', b[80:84])[0]; V = [struct.unpack('<3f', b[84 + i * 50 + 12 + 12 * k:84 + i * 50 + 24 + 12 * k]) for i in range(m) for k in range(3)]
    vol = 0
    for i in range(0, len(V), 3):
        a, bb, c = V[i:i + 3]; vol += (a[0]*(bb[1]*c[2]-bb[2]*c[1]) - a[1]*(bb[0]*c[2]-bb[2]*c[0]) + a[2]*(bb[0]*c[1]-bb[1]*c[0])) / 6
    s = [max(v[k] for v in V) - min(v[k] for v in V) for k in range(3)]; z0 = min(v[2] for v in V)
    return abs(vol), s, z0
tot = 0; n = 0; ruins = 0; maior = ("", 0)
print(f"\nC5 · PEÇAS IMPRESSAS DO AUTOREEFLAB (PETG)\n{'peça':16s} {'qtd':>3s} {'x × y × z (mm)':>22s} {'~g cada':>8s}  A1")
for pq in args:
    p, q = pq.split(':'); q = int(q)
    f = os.path.join(d, p + '.stl')
    if not os.path.exists(f): print(f"{p:16s} FALTOU O STL"); ruins += 1; continue
    vol, s, z0 = mede(f)
    g = vol / 1000 * 1.27 * 0.55; tot += g * q; n += q
    ok = all(x <= 256 for x in s) and abs(z0) < 0.05
    ruins += not ok
    if max(s) > maior[1]: maior = (p, max(s))
    print(f"{p:16s} {q:3d} {s[0]:6.0f} × {s[1]:5.0f} × {s[2]:5.0f}   {g:7.0f}  {'cabe' if ok else 'NÃO CABE / z0 ' + str(round(z0, 1))}")
print(f"{n} peças · ~{tot:.0f} g de PETG · maior: {maior[0]} ({maior[1]:.0f} mm)" + (f" · {ruins} COM PROBLEMA" if ruins else " · todas cabem na A1"))
print("\nOPENFLEXURE (STL oficiais em ../of_stl, orientação de impressão deles; material do manual deles)")
of = sorted(f for f in os.listdir("../of_stl") if f.endswith(".stl"))
for f in of:
    vol, s, z0 = mede(os.path.join("../of_stl", f))
    ok = all(x <= 256 for x in s); ruins += not ok
    print(f"{f[:-4]:44s} {s[0]:6.0f} × {s[1]:5.0f} × {s[2]:5.0f}  {'cabe' if ok else 'NÃO CABE'}")
print("RESULTADO:", "TODAS NA A1" if ruins == 0 else f"{ruins} problemas")
PY
