#!/bin/bash
# gerar_of.sh — gera of_montado/<grupo>.stl a partir do gerar_of.scad (peças oficiais do OpenFlexure, já montadas).
cd "$(dirname "$0")"
for p in suporte corpo_optica iluminacao motores atuadores gaveta; do
  ( openscad --backend=Manifold --render -o $p.stl -D "PARTE=\"$p\"" gerar_of.scad > _$p.log 2>&1 && echo "ok $p" || echo "FALHOU $p (ver _$p.log)" ) &
done
wait
