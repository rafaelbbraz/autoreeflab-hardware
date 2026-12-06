// etapas.scad — o C4 montado só até cada passo da "Ordem de montagem" do LEIAME (imagens de "Como montar" do site).
// ETAPA 0–7 = passos 0–7 do LEIAME. Usa os módulos do c4.scad (use: o conjunto dele não é desenhado aqui).
use <c4.scad>
ETAPA = 7;
MARCAS = false;
PETG = "#2f6f73"; PETG2 = "#3f8f93"; TAMPA = "#cfd8dc";
module sub_sondas(regua) {
  color(PETG) gancho_sondas(); color(PETG2) presilha();
  if (regua) { oring_12(0); oring_12(1); oring_18(); color(PETG2) regua(); color(PETG2) tampa_regua(); }
}
module sub_caixa() { color(PETG) caixa(); for (k = [0:2]) prensa_m16(k); prensa_m12(); pico_w(); for (c = [0:2]) { isccb2(c); sma_sonda(c); } regulador(); }
if (ETAPA == 0) { color(PETG) gancho_sondas(); color(PETG2) presilha(); color(PETG2) regua(); color(PETG2) tampa_regua(); color(PETG2) haste(); color(PETG) gancho_caixa(); color(PETG) caixa(); }
else if (ETAPA == 1) sub_sondas(false);
else if (ETAPA == 2) sub_sondas(true);
else if (ETAPA == 5) sub_caixa();
else {
  color("#bfe3ea", 0.3) intersection() { vidro(); translate([-1, -25, -190]) cube([20, 300, 200]); } sub_sondas(true); trava_vidro(0); trava_vidro(1);
  if (ETAPA >= 4) { color(PETG) gancho_caixa(); trava_vidro(2); trava_vidro(3); }
  if (ETAPA >= 6) sub_caixa();
  if (ETAPA >= 7) { sonda_ph(); sonda_orp(); sonda_temp(); porca_pt1000(); arruela_pt1000(); color(PETG2) haste(); for (k = [0:2]) luva_sma(k); cabos(); color(TAMPA) tampa_caixa(); cordao(); }
}
