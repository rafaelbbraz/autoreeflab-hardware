#!/bin/bash
# exportar.sh — gera stl/<peça>.stl da torre (orientação de impressão) e confere a mesa da A1 (256 × 256 × 256) e o PETG.
# A lista sai do próprio torre.scad (LISTA_PECAS, só as "impressa"): o que o validar_juntas.py testa é o que se imprime.
# Peças de teste das juntas (imprimir ANTES da torre): stl/testes/ (ver TESTES_JUNTAS no torre.scad).
cd "$(dirname "$0")"
SCAD=${VER3D:-../../ver_3d_D.scad}; D=${STL:-stl}      # Torre T: VER3D=../ver_3d_T.scad STL=stl_T ./exportar.sh
mkdir -p $D $D/testes
rm -f $D/*.stl $D/testes/*.stl
openscad -o $D/.lista.echo -D 'PECA="LISTA"' "$SCAD" 2>/dev/null
PECAS=$(python3 -I - $D/.lista.echo <<'PY'
import sys, re, json
t = open(sys.argv[1]).read()
L = json.loads(re.search(r'ECHO: LISTA = (\[.*\])\s*$', t, re.M).group(1))
print(" ".join(f"{n}:{q}" for n, q, tipo in L if tipo == "impressa"))
PY
)
TESTES=$(python3 -I - $D/.lista.echo <<'PY'
import sys, re, json
t = open(sys.argv[1]).read()
m = re.search(r'ECHO: TESTES = (\[.*\])\s*$', t, re.M)
print(" ".join(f"{n}:1" for n in json.loads(m.group(1))) if m else "")
PY
)
for pq in $PECAS; do p=${pq%%:*}; echo "$D/$p.stl $p"; done > $D/.fila
for pq in $TESTES; do p=${pq%%:*}; echo "$D/testes/$p.stl $p"; done >> $D/.fila
# 8 em paralelo
SCAD="$SCAD" xargs -P 8 -L 1 bash -c 'openscad --backend=Manifold -o "$0" -D "PECA=\"$1\"" "$SCAD" >/dev/null 2>&1 || echo "ERRO em $0"' < $D/.fila
python3 -I - $D $PECAS -- $TESTES <<'PY'
import sys, struct, os
d = sys.argv[1]; args = sys.argv[2:]; i = args.index("--") if "--" in args else len(args)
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
for titulo, lst, sub in (("TORRE", args[:i], ""), ("PEÇAS DE TESTE DAS JUNTAS", args[i + 1:], "testes")):
    if not lst: continue
    tot = 0; n = 0; ruins = 0
    print(f"\n{titulo}\n{'peça':22s} {'qtd':>3s} {'x × y × z (mm)':>22s} {'~g cada':>8s}  A1")
    for pq in lst:
        p, q = pq.split(':'); q = int(q)
        f = os.path.join(d, sub, p + '.stl')
        if not os.path.exists(f): print(f"{p:22s} FALTOU O STL"); ruins += 1; continue
        vol, s, z0 = mede(f)
        g = vol / 1000 * 1.27 * 0.55; tot += g * q; n += q   # PETG, 4 paredes + 25 % ≈ 55 % do volume
        ok = all(x <= 256 for x in s) and abs(z0) < 0.05
        ruins += not ok
        print(f"{p:22s} {q:3d} {s[0]:6.0f} × {s[1]:5.0f} × {s[2]:5.0f}   {g:7.0f}  {'cabe' if ok else 'NÃO CABE / z0 ' + str(round(z0, 1))}")
    print(f"{n} peças · ~{tot / 1000:.2f} kg de PETG" + (f" · {ruins} COM PROBLEMA" if ruins else " · todas cabem na A1"))
PY
