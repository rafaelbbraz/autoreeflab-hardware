// etapas.scad — o C4 montado só até cada passo da "Ordem de montagem" do LEIAME (imagens de "Como montar" do site).
// ETAPA 0–7 = passos 0–7 do LEIAME. Usa os módulos do c4.scad (use: o conjunto dele não é desenhado aqui).
use <c4.scad>
ETAPA = 7;
MARCAS = false;
OSSO = "#dcd6c8"; GRAF = "#2b2f2e"; TAMPA = "#cfd8dc";   // LOOP 131: as cores do c4.scad (era o verde-água antigo #2f6f73 / #3f8f93)
module sub_sondas(regua) {
  color(GRAF) gancho_sondas(); color(GRAF) presilha();
  if (regua) { oring_12(0); oring_12(1); oring_18(); color(OSSO) regua(); color(OSSO) tampa_regua(); }
}
module sub_caixa() { color(OSSO) caixa(); for (k = [0:2]) prensa_m16(k); prensa_m12(); pico_w(); for (c = [0:2]) { isccb2(c); sma_sonda(c); } regulador(); }
if (ETAPA == 0) { color(GRAF) gancho_sondas(); color(GRAF) presilha(); color(OSSO) regua(); color(OSSO) tampa_regua(); color(GRAF) haste(); color(GRAF) gancho_caixa(); color(OSSO) caixa(); }
else if (ETAPA == 1) sub_sondas(false);
else if (ETAPA == 2) sub_sondas(true);
else if (ETAPA == 5) sub_caixa();
else {
  color("#bfe3ea", 0.3) intersection() { vidro(); translate([-1, -25, -190]) cube([20, 300, 200]); } sub_sondas(true); trava_vidro(0); trava_vidro(1);
  if (ETAPA >= 4) { color(GRAF) gancho_caixa(); trava_vidro(2); trava_vidro(3); }
  if (ETAPA >= 6) sub_caixa();
  if (ETAPA >= 7) { sonda_ph(); sonda_orp(); sonda_temp(); porca_pt1000(); arruela_pt1000(); color(GRAF) haste(); for (k = [0:2]) luva_sma(k); cabos(); color(TAMPA) tampa_caixa(); cordao(); }
}
