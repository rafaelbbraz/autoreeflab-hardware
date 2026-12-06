// C7 · Câmeras do aquário do AutoReefLab · rodada C7, 05/12/2026
// 2 unidades, cada uma = Raspberry Pi Camera Module 3 WIDE (102° × 67°) + Pi Zero 2 W, numa caixa com CAPUZ preto
// encostado no vidro (mata o reflexo da sala), presa num tubo que desce do teto (planta B3: braço do teto).
// Conta (verificar.py / LEIAME): com a lente a 60 mm do vidro de 12, a Wide cobre 1413 × 757 mm no fundo (500 mm) e
// 2 câmeras cobrem os 1840 mm; a normal (66° × 41°) precisaria de 3.
// Por que Pi Zero 2 W em cada câmera: a central de visão fica na bancada seca (parede oeste, B3), longe demais para o
// cabo de fita da câmera; a Zero manda a imagem pela rede.
// CARTÃO DE COR submerso no canto do quadro, preso por dentro do vidro com ímã (como um limpador magnético): a cor de
// referência fica sob a MESMA luz dos corais (doc 08). Material do cartão: PP laminado ou cartela subaquática
// comercial (a definir), nada de metal exposto na água.
// FONTE x ESTIMADO:
//   Camera Module 3: placa 25 × 24, altura 11,5 (12,4 na Wide); FOV da Wide 102° × 67° (Raspberry Pi, página do produto).
//   Pi Zero 2 W: 65 × 30 (Raspberry Pi). Vidro do aquário: 12 mm (ESTIMADO). Tubo do teto: alumínio Ø16 (ESTIMADO).
$fn = 48;
MOSTRAR = "tudo";
VIDRO = 12; D_LENTE = 60;                       // distância da lente até o vidro (comprimento do capuz)
CAM = [25, 24, 12.4]; ZERO = [65, 30, 5];
HFOV = 102; VFOV = 67;
BOCA = [2 * D_LENTE * tan(HFOV / 2) + 10, 2 * D_LENTE * tan(VFOV / 2) + 10];   // boca do capuz: o quadro inteiro + 5 de cada lado
CX = [76, 40, 40];                               // caixa (por dentro): Zero 2 W + câmera
TUBO = 16;

module vidro() color([0.8, 0.9, 0.92], 0.3) translate([-300, 0, -200]) cube([600, VIDRO, 400]);
module camera() color([0.1, 0.4, 0.2]) translate([-CAM[0] / 2, -D_LENTE - CAM[2], -CAM[1] / 2]) cube([CAM[0], CAM[2], CAM[1]]);
module zero() color([0.1, 0.4, 0.2]) translate([-ZERO[0] / 2, -D_LENTE - CAM[2] - 14, -ZERO[1] / 2]) cube([ZERO[0], ZERO[2], ZERO[1]]);
// 1. CAPUZ (PETG preto): pirâmide oca da lente até o vidro, com lábio para a borracha
module capuz() color([0.12, 0.13, 0.13]) difference() {
  hull() { translate([-20, -D_LENTE - 1, -20]) cube([40, 1, 40]); translate([-BOCA[0] / 2 - 3, -4, -BOCA[1] / 2 - 3]) cube([BOCA[0] + 6, 1, BOCA[1] + 6]); }
  hull() { translate([-14, -D_LENTE - 2, -14]) cube([28, 1, 28]); translate([-BOCA[0] / 2, -3.5, -BOCA[1] / 2]) cube([BOCA[0], 4, BOCA[1]]); }
}
module borracha() color([0.05, 0.05, 0.05]) difference() {      // espuma EPDM de 3 mm (compra), encosta no vidro
  translate([-BOCA[0] / 2 - 3, -3, -BOCA[1] / 2 - 3]) cube([BOCA[0] + 6, 3, BOCA[1] + 6]);
  translate([-BOCA[0] / 2, -4, -BOCA[1] / 2]) cube([BOCA[0], 5, BOCA[1]]);
}
// 2. CAIXA (PETG): atrás do capuz, com a câmera na frente e a Zero atrás; prensa-cabo do USB de energia por baixo
module caixa() color([0.05, 0.36, 0.39]) translate([-CX[0] / 2 - 2.4, -D_LENTE - 1 - CX[1] - 2.4, -CX[2] / 2 - 2.4]) difference() {
  cube([CX[0] + 4.8, CX[1] + 2.4, CX[2] + 4.8]);
  translate([2.4, 2.4, 2.4]) cube([CX[0], CX[1] + 1, CX[2]]);
  translate([CX[0] / 2 + 2.4, CX[1] + 1, CX[2] / 2 + 2.4]) rotate([-90, 0, 0]) cylinder(d = 14, h = 5);  // passagem da lente
  translate([CX[0] / 2 + 2.4, 14, -1]) cylinder(d = 12.5, h = 5);                                          // PG7 do cabo
}
// 3. ABRAÇADEIRA do tubo do teto (PETG), em cima da caixa
module abracadeira() color([0.05, 0.36, 0.39]) translate([0, -D_LENTE - 1 - CX[1] / 2, CX[2] / 2 + 2.4]) difference() {
  union() { translate([-15, -12, 0]) cube([30, 24, 6]); translate([0, 0, 6 + TUBO / 2]) rotate([0, 90, 0]) cylinder(d = TUBO + 8, h = 30, center = true); translate([-15, -(TUBO + 8) / 2, 6]) cube([30, TUBO + 8, TUBO / 2]); }
  translate([0, 0, 6 + TUBO / 2]) rotate([0, 90, 0]) cylinder(d = TUBO + 0.4, h = 32, center = true);
}
module tubo() color([0.75, 0.75, 0.77]) translate([-200, -D_LENTE - 1 - CX[1] / 2, CX[2] / 2 + 2.4 + 6 + TUBO / 2]) rotate([0, 90, 0]) cylinder(d = TUBO, h = 400);
// 4. CARTÃO DE COR submerso, por dentro do vidro, no canto inferior direito do quadro (porta-cartão + ímã interno)
CARTAO = [30, 20];
module porta_cartao() color([0.05, 0.36, 0.39]) translate([BOCA[0] / 2 - 5 - CARTAO[0] - 4, VIDRO, -BOCA[1] / 2 + 5]) difference() {
  cube([CARTAO[0] + 4, 6, CARTAO[1] + 4]); translate([2, 3, 2]) cube([CARTAO[0], 4, CARTAO[1]]); }
module cartao() color([0.9, 0.5, 0.3]) translate([BOCA[0] / 2 - 5 - CARTAO[0] - 2, VIDRO + 3.2, -BOCA[1] / 2 + 7]) cube([CARTAO[0], 0.6, CARTAO[1]]);
module ima_fora() color([0.3, 0.3, 0.32]) translate([BOCA[0] / 2 - 5 - CARTAO[0] / 2 - 2, -6, -BOCA[1] / 2 + 5 + 12]) rotate([-90, 0, 0]) cylinder(d = 20, h = 6);   // ímã de fora (dentro do capuz)
module unidade() { capuz(); borracha(); caixa(); abracadeira(); camera(); zero(); porta_cartao(); cartao(); }
module conjunto() { vidro(); tubo(); unidade(); }
if (MOSTRAR == "tudo") conjunto();

if (MOSTRAR == "corte") difference() { conjunto(); translate([-400, -300, -10]) cube([800, 600, 400]); }

// ponto de entrada com nome único para a cena do laboratório montado (C9). Rodada C7b: a cena usa o modelo detalhado
// (modelo/c7.scad, mesmo quadro de coordenadas); o rascunho fica em mod_c7_rascunho().
module mod_c7_rascunho() { unidade(); }
use <modelo/c7.scad>
module mod_c7() c7_modelo();
