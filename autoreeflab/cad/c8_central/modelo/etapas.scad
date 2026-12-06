// etapas.scad — a central de energia montada só até cada passo de "Como montar" do site (site/montagem/c8_central.json).
// ETAPA 0–7. Usa os módulos do c8.scad (use: o conjunto dele não é desenhado aqui). T190: sem a Pi (Pico W dos avisos).
use <c8.scad>
ETAPA = 7;
MARCAS = false;
module pico_montado() { caixa_pi(); pico(); }   // (o módulo da caixa manteve o nome caixa_pi; a peça é caixa_pico)
module potencia() { drc(); ddr(0); ddr(1); ddr(2); nivel(); rele(); for (k = [0 : 3]) ssr(k); for (k = [0 : 15]) wago(k); }
if (ETAPA == 0) { peca("caixa_pico"); translate([80, 0, 0]) peca("tampa_pico"); }   // as 2 peças impressas na posição de impressão
else if (ETAPA == 2) pico_montado();
else {
  placa(); trilho(360); trilho(630);
  if (ETAPA >= 3) { potencia(); pico_montado(); }
  if (ETAPA >= 4) for (k = [0, 1]) bateria(k);
  if (ETAPA >= 5) cabos();
  if (ETAPA >= 7) tampa_pi();
}
