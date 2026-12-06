// C4 · Eletroquímica do AutoReefLab · rodada C4, 05/12/2026
// Regra 13: a torre JÁ tem sondas de pH e EC na célula dela (titulação). A C4 só faz o que falta:
//   1. SONDAS FIXAS NO SUMP: pH do aquário (escala total, doc 08), ORP e temperatura, num suporte de pendurar no vidro.
//   2. (V4: SAIU) ESTAÇÃO DE CALIBRAÇÃO: 3 copos (Tris em água do mar sintética, tampão 2, água RO/DI) para calibrar sem bagunça.
//   3. (V4: SAIU) CÉLULA DE 3 ELETRODOS na bancada (trabalho, referência, auxiliar) para o potenciostato Rodeostat (doc 07).
// Eletrônica: EZO-pH e EZO-ORP nos carriers isolados ISCCB-2 vão DENTRO da caixa da coleta (C1), que já fica ao lado do
// sump com o ESP32-S3 e o RS-485: nenhum controlador novo. Cabo BNC da sonda até a caixa: ~1 m.
// FONTE x ESTIMADO:
//   Sonda de pH/ORP de laboratório: corpo Ø12 mm (padrão comum de eletrodo de laboratório) × 120 mm; conferir a escolhida.
//   DS18B20 à prova d'água: tubo de inox Ø6 × 50 (forma comum do módulo) — no aquário, só se o inox for 316 (regra de
//     materiais); alternativa: sonda com capa de PP/epóxi.
//   Vidro do sump: 10 mm (ESTIMADO, parâmetro VIDRO). Copos: béquer de PP 100 mL Ø52 × 70 (ESTIMADO).
//   Eletrodos da célula: trabalho Ø6, referência Ø12, auxiliar fio de platina num tubo Ø6 (ESTIMADO, depende do kit).
use <modelo/c4.scad>   // C4b: modelo detalhado (mod_c4 no fim)
$fn = 48;
MOSTRAR = "tudo";
VIDRO = 10; ALT_AGUA = 140;                // vidro do sump e nível da água abaixo da borda (ESTIMADO)
SONDA = [12, 120]; TEMP = [6, 50];
COPO = [52, 70];

// --------------------------------------------------------------- 1. suporte de pendurar no vidro do sump
// gancho em U sobre o vidro + braço que desce por dentro; 3 furos: pH, ORP, temperatura. As pontas ficam 45–50 mm submersas
// (nível da água ALT_AGUA abaixo da borda; conferido por agua_ok() no verificar). Um anel de silicone em cada sonda acerta a altura.
SUP_L = 70; SUP_H = 120;
module suporte_sump() color([0.05, 0.36, 0.39]) difference() {
  union() {
    translate([-4, 0, 0]) cube([VIDRO + 8, SUP_L, 6]);                      // ponte em cima do vidro
    translate([-4, 0, -40]) cube([4, SUP_L, 46]);                           // aba de fora
    translate([VIDRO, 0, -SUP_H]) cube([4, SUP_L, SUP_H + 6]);              // costas por dentro
    translate([VIDRO, 0, -30]) cube([36, SUP_L, 8]);                         // prateleira dos furos
  }
  for (k = [0 : 2]) translate([VIDRO + 24, 12 + k * 23, -31]) cylinder(d = k == 2 ? TEMP[0] + 0.4 : SONDA[0] + 0.4, h = 10);
  translate([-5, SUP_L / 2, -20]) rotate([0, 90, 0]) cylinder(d = 3.4, h = 6);    // parafuso de nylon que trava no vidro
}
module vidro() color([0.8, 0.9, 0.92], 0.35) translate([0, -40, -300]) cube([VIDRO, SUP_L + 80, 300]);
module agua() color([0.05, 0.36, 0.39], 0.12) translate([VIDRO, -40, -300]) cube([80, SUP_L + 80, 300 - ALT_AGUA + 60]);
module sondas() for (k = [0 : 2]) translate([VIDRO + 24, 12 + k * 23, -31 - (k == 2 ? 95 : 100)])   // pontas ≥ 45 mm abaixo da água
  color(k == 2 ? [0.7, 0.7, 0.72] : [0.12, 0.12, 0.12]) cylinder(d = k == 2 ? TEMP[0] : SONDA[0], h = k == 2 ? TEMP[1] + 30 : SONDA[1]);

// --------------------------------------------------------------- 2. estação de calibração (bancada)
EST = [3 * (COPO[0] + 14) + 10, COPO[0] + 24, 30];
module estacao() translate([0, 220, 0]) color([0.05, 0.36, 0.39]) difference() {
  cube(EST);
  for (k = [0 : 2]) translate([12 + COPO[0] / 2 + k * (COPO[0] + 14), EST[1] / 2, 6]) cylinder(d = COPO[0] + 1, h = 30);
  for (k = [0 : 2]) translate([12 + COPO[0] / 2 + k * (COPO[0] + 14) - 10, -1, 18]) cube([20, 4, 13]);   // janela da etiqueta
}
module copos() for (k = [0 : 2]) translate([12 + COPO[0] / 2 + k * (COPO[0] + 14), 220 + EST[1] / 2, 6])
  color([0.9, 0.93, 0.95], 0.6) difference() { cylinder(d = COPO[0], h = COPO[1]); translate([0, 0, 1.5]) cylinder(d = COPO[0] - 3, h = COPO[1]); }

// --------------------------------------------------------------- 3. célula de 3 eletrodos (bancada, potenciostato)
CEL_X = 260;
module tampa_celula() translate([CEL_X, 220 + EST[1] / 2, COPO[1] + 6]) color([0.05, 0.36, 0.39]) difference() {
  union() { cylinder(d = COPO[0] + 8, h = 5); translate([0, 0, -8]) difference() { cylinder(d = COPO[0] - 3.4, h = 8); translate([0, 0, -1]) cylinder(d = COPO[0] - 7, h = 10); } }
  translate([0, 0, -2]) cylinder(d = SONDA[0] + 0.4, h = 10);                         // referência Ø12 no centro
  translate([14, 0, -10]) cylinder(d = 6.4, h = 20);                                  // trabalho Ø6
  translate([-14, 0, -10]) cylinder(d = 6.4, h = 20);                                 // auxiliar Ø6
  translate([0, 15, -10]) cylinder(d = 4, h = 20);                                    // entrada de gás / amostra
}
module base_celula() translate([CEL_X, 220 + EST[1] / 2, 0]) color([0.05, 0.36, 0.39]) difference() {
  cylinder(d = COPO[0] + 16, h = 6); translate([0, 0, 2]) cylinder(d = COPO[0] + 1, h = 5);
}
module copo_celula() translate([CEL_X, 220 + EST[1] / 2, 6]) color([0.9, 0.93, 0.95], 0.6) difference() { cylinder(d = COPO[0], h = COPO[1]); translate([0, 0, 1.5]) cylinder(d = COPO[0] - 3, h = COPO[1]); }
module eletrodos() translate([CEL_X, 220 + EST[1] / 2, 20]) {
  color([0.12, 0.12, 0.12]) cylinder(d = SONDA[0], h = 110);
  color([0.6, 0.6, 0.62]) for (x = [-14, 14]) translate([x, 0, 0]) cylinder(d = 6, h = 100);
}

// --------------------------------------------------------------- V4 (usuário, 05/12): caixa da eletrônica no sump
// A coleta (C1) saiu, e a eletrônica que ia na caixa dela vem para cá. O sump fica a ~3,2 m da central (mais que o USB),
// então um Pico W fala por Wi-Fi, como as torres. A caixa pendura no vidro do sump, POR FORA, ao lado do suporte, com o
// mesmo gancho em U. Dentro: Pico W (51 × 21, datasheet) + 2 placas isoladas ISCCB-2 com EZO-pH e EZO-ORP (ESTIMADO
// 40 × 30 cada: conferir as compradas) + 2 prensa-cabos para os BNC. Calibração: sem copos; a célula T da torre
// corrige a sonda do sump (doc 08).
CX = [36, 104, 62];                                                 // caixa por fora do vidro (x para fora, y ao longo, z)
CX_Y = SUP_L + 8;
module caixa_sump() color([0.05, 0.36, 0.39]) difference() {
  union() {
    translate([-4 - CX[0], CX_Y, -CX[2] + 6]) cube([CX[0], CX[1], CX[2]]);       // caixa
    translate([-4, CX_Y, 0]) cube([VIDRO + 8, CX[1], 6]);                          // ponte em cima do vidro
    translate([VIDRO, CX_Y, -30]) cube([4, CX[1], 36]);                            // aba por dentro
  }
  translate([-4 - CX[0] + 2.4, CX_Y + 2.4, -CX[2] + 8.4]) cube([CX[0] - 4.8, CX[1] - 4.8, CX[2]]);   // oco (tampa por cima)
  for (k = [0 : 1]) translate([-4 - CX[0] / 2, CX_Y + 28 + k * 48, -CX[2] + 5]) cylinder(d = 12.5, h = 4);   // prensa-cabos M12 no fundo
  translate([VIDRO - 1, CX_Y + CX[1] / 2, -20]) rotate([0, 90, 0]) cylinder(d = 3.4, h = 6);   // parafuso de nylon que trava no vidro
}
module eletronica_sump() translate([-4 - CX[0] + 4, CX_Y + 6, -CX[2] + 9]) {
  color([0.1, 0.45, 0.2]) translate([0, 0, 0]) cube([1.6, 51, 21]);                                 // Pico W, em pé
  color([0.15, 0.2, 0.45]) for (k = [0 : 1]) translate([8, 54 + 0 * k, k * 26]) cube([1.6, 40, 24]); // ISCCB-2 (ESTIMADO), em pé
}

module conjunto() { vidro(); agua(); suporte_sump(); sondas(); caixa_sump(); eletronica_sump(); }   // V4: estação e célula de bancada saíram
// pontas das sondas abaixo do nível da água: interseção de cada ponta com a água tem de existir
module agua_ok() intersection() { agua(); sondas(); }
if (MOSTRAR == "tudo") conjunto();

// ponto de entrada com nome único para a cena do laboratório montado (C9)
// C4b (05/12): o rascunho de blocos acima fica só como histórico; a cena usa o MODELO DETALHADO (modelo/c4.scad), no
// mesmo sistema de coordenadas (origem na borda de cima do vidro, face de fora; x para dentro do sump).
module mod_c4_rascunho() { suporte_sump(); sondas(); caixa_sump(); eletronica_sump(); }   // V4: no vidro do sump
module mod_c4() c4_modelo();
