// etapas.scad — o C6 montado só até cada passo da "Ordem de montagem" do LEIAME (para as imagens de "Como montar" do site).
// ETAPA 0–6 = passos 0–6 do LEIAME. Usa os módulos do c6.scad (use: o conjunto dele não é desenhado aqui).
use <c6.scad>
ETAPA = 6;
MARCAS = false;                // cubinhos nos cantos da caixa do conjunto: o enquadramento fica igual em todas as etapas
P = "#1c1d1f"; P2 = "#2b2d30"; PETG = "#2f6f73"; TAMPA = "#cfd8dc";
module camara_optica(tampa) {
  color(P) camara();
  for (k = [0:1]) { color(P2) bucha_led(k); led(k); color(P2) tampa_led(k); placa_det(k); color(P2) cobertura_det(k); }
  filtro_ex_uv(); filtro_ex_azul(); filtro_em_opa(); color(P2) espacador_opa(); filtro_em_chl(); color(P2) espacador_chl();
  if (tampa) { cubeta(); rubi(); color(P2) tampa_camara(); }
}
module caixa_eletronica() { color(P) caixa(); pico_w(); placa_a(); placa_potencia(); prensa_m12(); }
if (ETAPA == 0) { color(P) camara(); color(P) caixa(); color(PETG) base(); }
else if (ETAPA == 1) caixa_eletronica();
else if (ETAPA == 2) camara_optica(false);
else {
  color(PETG) base(); caixa_eletronica(); camara_optica(ETAPA >= 5);
  if (ETAPA >= 4) { for (k = [0:4]) { mini(k); abracadeira(k); } color(P2) presilha_coletor(); color(P2) presilha_linhas(); cabos(); }
  if (ETAPA >= 6) { for (k = [0:2]) frasco_c6(k); color(TAMPA) tampa_caixa(); }
}
if (MARCAS && ETAPA >= 3) for (p = [[-42, 0, 0], [283, 200, 124]]) translate(p) cube(0.05, center = true);
