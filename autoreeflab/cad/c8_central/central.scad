// C8 · Gabinete da central local (Edge) do AutoReefLab · rodada C8, 05/12/2026
// Onde: no gabinete de 650 × 650 × 800 sob o tampo, no canto da bancada úmida (planta B3, item 9).
// O que entra (doc 04, catálogo B7): fonte com UPS Mean Well DRC-180B, DC-DC DDR-30G-5 (Pi) e DDR-30G-12 (torre, T1),
// relé de segurança, bornes; Raspberry Pi 5 + M.2 HAT+ + SSD numa caixa impressa de trilho DIN; hub USB e isoladores
// num suporte de trilho; 2 baterias VRLA 12 V 7 Ah no piso.
// Arranjo pela segurança (doc 04): baterias e fonte EMBAIXO (peso e calor longe da Pi); a Pi e os sinais em cima; o
// gabinete fica ATRÁS de uma bandeja de gota — nenhum cabo sai por cima do tampo onde corre água; tudo sai pelas costas.
// FONTE x ESTIMADO:
//   Raspberry Pi 5: placa 85 × 56 (formato padrão da Raspberry Pi). Altura com M.2 HAT+ e cooler ativo: 40 (ESTIMADO).
//   VRLA 12 V 7 Ah: 151 × 65 × 94 (tamanho padrão de bateria de alarme/no-break; conferir a comprada).
//   Trilho TS35 (EN 60715): 35 × 7,5.
//   DRC-180B, DDR-30G-5/12, relé: larguras e alturas ESTIMADAS (envelopes) até ter os datasheets da Mean Well.
$fn = 40;
MOSTRAR = "tudo";
GAB = [650, 650, 800]; PAR = 18;                  // gabinete de MDF/compensado naval 18 mm (ESTIMADO)
PLACA = [560, 6, 640];                            // placa de montagem (PP 6 mm) nas costas
YP = GAB[1] - PAR - PLACA[1];                     // face da frente da placa de montagem
TS35 = [35, 7.5];
Z_T1 = 470; Z_T2 = 620;                           // trilhos: potência embaixo, sinais em cima
BAT = [151, 65, 94];
DRC = [125, 110, 125]; DDR = [35, 90, 100]; RELE = [36, 70, 80]; BORNE = [6, 45, 45];   // ESTIMADO: L × prof × A
PI = [85, 56, 40];
CX_PI = [PI[0] + 10, PI[1] + 10, PI[2] + 8];        // caixa da Pi por dentro

module gabinete() color([0.85, 0.83, 0.78], 0.25) difference() {
  cube(GAB); translate([PAR, -1, PAR]) cube([GAB[0] - 2 * PAR, GAB[1] - PAR + 1, GAB[2] - 2 * PAR]);
}
module placa_montagem() color([0.95, 0.95, 0.93]) translate([(GAB[0] - PLACA[0]) / 2, YP, PAR + 60]) cube(PLACA);
module trilho(z) color([0.75, 0.76, 0.78]) translate([(GAB[0] - PLACA[0]) / 2 + 10, YP - TS35[1], z - TS35[0] / 2]) cube([PLACA[0] - 20, TS35[1], TS35[0]]);
// módulos de trilho: x de cada um, envelope [L, prof, A], centro em z
module mod_din(x, e, z, cor) color(cor) translate([x, YP - TS35[1] - e[1], z - e[2] / 2]) cube(e);
X0 = (GAB[0] - PLACA[0]) / 2 + 20;
module potencia() {
  mod_din(X0, DRC, Z_T1, [0.75, 0.77, 0.78]);                                  // DRC-180B
  mod_din(X0 + DRC[0] + 8, DDR, Z_T1, [0.75, 0.77, 0.78]);                     // DDR-30G-5
  mod_din(X0 + DRC[0] + DDR[0] + 16, DDR, Z_T1, [0.75, 0.77, 0.78]);           // DDR-30G-12
  mod_din(X0 + DRC[0] + 2 * DDR[0] + 24, RELE, Z_T1, [0.88, 0.35, 0.23]);      // relé de segurança
  for (k = [0 : 11]) mod_din(X0 + DRC[0] + 2 * DDR[0] + RELE[0] + 40 + k * (BORNE[0] + 0.5), BORNE, Z_T1, [0.3, 0.45, 0.7]);   // bornes
}
module baterias() color([0.2, 0.2, 0.2]) for (k = [0, 1]) translate([X0 + k * (BAT[0] + 20), YP - 30 - BAT[1], PAR]) cube(BAT);

// 1. CAIXA DA PI (PETG): base com clipe de trilho TS35 atrás e furos de M2.5 da Pi; ventilação em cima e embaixo
module caixa_pi() color([0.05, 0.36, 0.39]) translate([X0, YP - TS35[1] - CX_PI[2] - 2.4, Z_T2 - (CX_PI[1] + 4.8) / 2]) difference() {
  union() {
    cube([CX_PI[0] + 4.8, CX_PI[2] + 2.4, CX_PI[1] + 4.8]);
    translate([(CX_PI[0] + 4.8) / 2 - 15, CX_PI[2] + 2.4, (CX_PI[1] + 4.8) / 2 - TS35[0] / 2 - 3]) difference() {   // clipe
      cube([30, TS35[1], TS35[0] + 6]); translate([-1, -0.1, 3]) cube([32, TS35[1] - 1, TS35[0]]);
    }
  }
  translate([2.4, -1, 2.4]) cube([CX_PI[0], CX_PI[2] + 1, CX_PI[1]]);                       // interior (aberto na frente: tampa)
  for (k = [0 : 5]) translate([12 + k * 13, 10, -1]) cube([6, CX_PI[2] - 10, 4]);          // ventilação embaixo
  for (k = [0 : 5]) translate([12 + k * 13, 10, CX_PI[1] + 2]) cube([6, CX_PI[2] - 10, 4]); // ventilação em cima
}
module tampa_pi() color([0.05, 0.36, 0.39]) translate([X0, YP - TS35[1] - CX_PI[2] - 2.4 - 3, Z_T2 - (CX_PI[1] + 4.8) / 2]) difference() {
  cube([CX_PI[0] + 4.8, 3, CX_PI[1] + 4.8]);
  translate([12, -1, (CX_PI[1] + 4.8) / 2 - 8]) cube([50, 5, 16]);                           // janela das portas USB e Ethernet
}
module pi() color([0.1, 0.4, 0.2]) translate([X0 + 7.4, YP - TS35[1] - CX_PI[2] - 2.4 + 4, Z_T2 - PI[1] / 2]) cube([PI[0], PI[2], PI[1]]);
// 2. SUPORTE DO HUB E DOS ISOLADORES (PETG): bandeja de trilho de 250 (cabe na A1) com o hub e 2 isoladores ADuM3160
HUB = [110, 40, 25]; ISO = [40, 25, 15];
module suporte_hub() color([0.05, 0.36, 0.39]) translate([X0 + CX_PI[0] + 30, YP - TS35[1] - 60, Z_T2 - 35]) difference() {
  union() { cube([250, 60, 4]); translate([0, 54, 0]) cube([250, 6, 70]); }
  for (k = [0, 1]) translate([40 + k * 140, 53, 35 - 3]) cube([30, 8, TS35[0] / 2]);         // encaixe no trilho (2 ganchos)
}
module hub_iso() {
  color([0.2, 0.2, 0.22]) translate([X0 + CX_PI[0] + 40, YP - TS35[1] - 55, Z_T2 - 31]) cube(HUB);
  color([0.25, 0.3, 0.35]) for (k = [0 : 1]) translate([X0 + CX_PI[0] + 30 + 155 + k * 47, YP - TS35[1] - 55, Z_T2 - 31]) cube(ISO);
}
module conjunto() { gabinete(); placa_montagem(); trilho(Z_T1); trilho(Z_T2); potencia(); baterias(); caixa_pi(); tampa_pi(); pi(); suporte_hub(); hub_iso(); }
if (MOSTRAR == "tudo") conjunto();

// ponto de entrada com nome único para a cena do laboratório montado (C9)
module mod_c8() { conjunto(); }
