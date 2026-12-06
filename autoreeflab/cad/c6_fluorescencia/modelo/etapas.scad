// etapas.scad — o C6 (C6d) montado só até cada passo da "Ordem de montagem" do LEIAME (imagens de "Como montar" do site).
// ETAPA 0–7 = passos 0–7 do LEIAME. Usa os módulos do c6.scad (use: o conjunto dele não é desenhado aqui).
use <c6.scad>
ETAPA = 7;
MARCAS = false;                // cubinhos nos cantos da caixa do conjunto: o enquadramento fica igual em todas as etapas
P = "#1c1d1f"; P2 = "#2b2d30"; ESC = "#2b3335"; OSSO = "#eef1ef"; LUZ = "#19b39f"; TAMPA = "#cfd8dc";
module camara_optica(tampa) {
  color(P) camara();
  for (k = [0:1]) { color(P2) bucha_led(k); led(k); color(P2) tampa_led(k); placa_det(k); color(P2) cobertura_det(k); }
  filtro_ex_uv(); filtro_ex_azul(); filtro_em_opa(); color(P2) espacador_opa(); filtro_em_chl(); color(P2) espacador_chl();
  if (tampa) { cubeta(); rubi(); color(P2) tampa_camara(); }
}
module tampa_eletronica() { color(TAMPA) tampa_caixa(); pico_w(); placa_a(); placa_potencia(); prensa_m12(); }
if (ETAPA == 0) { color(P) camara(); color(P) caixa(); color(TAMPA) tampa_caixa(); color(ESC) base(); color(OSSO) suporte_frascos(); }
else if (ETAPA == 1) tampa_eletronica();
else if (ETAPA == 2) camara_optica(false);
else {
  color(ESC) base(); color(OSSO) suporte_frascos(); color(P) caixa(); camara_optica(ETAPA >= 5);
  if (ETAPA >= 4) { for (k = [0:4]) mini(k); color(P2) regua_minis(); color(P2) presilha_coletor(); cabos(); }
  if (ETAPA >= 6) tampa_eletronica();
  if (ETAPA >= 7) { color(OSSO) casco_osso(); color(LUZ) casco_luz(); acrilico(); for (k = [0:1]) frasco_c6(k); }
}
if (MARCAS && ETAPA >= 3) for (p = [[-32, -2, 0], [262, 150, 122]]) translate(p) cube(0.05, center = true);
