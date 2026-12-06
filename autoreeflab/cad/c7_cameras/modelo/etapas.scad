// etapas.scad — uma unidade do C7 montada só até cada passo da "Ordem de montagem" do LEIAME (imagens do site).
// ETAPA 0–6 = passos 0–6 do LEIAME. Usa os módulos do c7.scad (use: o conjunto dele não é desenhado aqui).
use <c7.scad>
ETAPA = 6;
MARCAS = false;
OSSO = "#dcd6c8"; PRETO = "#1c1d1f";
module eletronica() { color(OSSO) caixa(); camera(); zero(); regulador(); }
module capsula_botao() {
  color(PRETO) capsula(); color(PRETO) tampa_capsula(); janela(); cartao(); cartao_chips(); ima(0); ima(1);
  color(OSSO) botao(); color(OSSO) tampa_botao(); ima(2); ima(3);
}
if (ETAPA == 0) { color(OSSO) caixa(); color(OSSO) abracadeira(); color(PRETO) capuz(); color(OSSO) tampa_caixa(); }
else if (ETAPA == 1) eletronica();
else if (ETAPA == 5) capsula_botao();
else {
  eletronica(); color(PRETO) capuz(); espuma();
  if (ETAPA >= 3) { color(OSSO) tampa_caixa(); cordao(); prensa_m12(); }
  if (ETAPA >= 4) color(OSSO) abracadeira();
  if (ETAPA >= 6) { color(OSSO) presilha(); tubo(); capsula_botao(); cabos(); color("#bfe3ea", 0.3) intersection() { vidro(); translate([-130, -1, -110]) cube([260, 20, 200]); } }
}
