// etapas.scad — o C5 montado só até cada passo da "Ordem de montagem" do LEIAME (imagens de "Como montar" do site).
// ETAPA 0–5 = passos 0–5 do LEIAME. Usa os módulos do c5.scad (use: o conjunto dele não é desenhado aqui).
use <c5.scad>
ETAPA = 5;
MARCAS = false;
OSSO = "#dcd6c8"; GRAF = "#2b2f2e";
module of() { color(OSSO) { of_stl("suporte"); of_stl("corpo_optica"); of_stl("iluminacao"); of_stl("atuadores"); } color(GRAF) { of_stl("motores"); of_stl("gaveta"); } }
module sub_caixa(minis) {
  color(OSSO) caixa(); placa_potencia(); for (k = [0:1]) prensa_m12(k);
  if (minis) { for (k = [0:2]) { mini(k); abracadeira(k); } color(OSSO) presilha_te(); }
}
if (ETAPA == 0) of();
else if (ETAPA == 1) sub_caixa(false);
else if (ETAPA == 2) sub_caixa(true);
else {
  color(OSSO) base(); of(); for (i = [0:3]) color(OSSO) trava(i); sub_caixa(true);
  if (ETAPA >= 4) { color(OSSO) berco(); lamina(); for (k = [0:1]) luer(k); for (k = [0:1]) color(OSSO) grampo(k); }
  if (ETAPA >= 5) { frasco_ro(); cabos(); color(OSSO) tampa_caixa(); }
}
