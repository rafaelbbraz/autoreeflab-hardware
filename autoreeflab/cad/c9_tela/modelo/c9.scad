// c9.scad — AutoReefLab · C9 Tela touch com o app · MODELO DETALHADO (T180, 06/12/2026)
// Equipamento novo da central dividida (site/INSTRUMENTOS.md, seção 21): a Raspberry Pi 5 do Edge (doc 01), com M.2 HAT+ e
// SSD, presa atrás da Raspberry Pi Touch Display 2 de 7", numa caixa impressa pendurada na parede ao lado do aquário.
// Recebe 24 V da caixa de energia (no nobreak) e baixa para 5 V num Pololu D36V50F5; a Pi recebe os 5 V pelos pinos do
// GPIO (sem USB-PD, como na V8) e a tela tira os 5 V do GPIO pelo cabo dela. Rede: cabo de rede da casa na porta Ethernet
// (internet) e Wi-Fi da Pi como ponto de acesso dos instrumentos.
//
// SISTEMA DE COORDENADAS: x na largura da tela (centro em x = 0), y para trás (a face do vidro em y = 0, a parede atrás),
// z para cima (a borda de baixo da tela em z = 0). Tela em retrato (720 × 1280).
//
// CONVENÇÕES (as da torre e da C4–C8):
//   LISTA_PECAS = [nome, cópias, "impressa" | "comprada" | "ambiente" | "cabo"]
//   montada(n, k) = cópia k no lugar;  peca(n) = na orientação de impressão (sem suporte)
//   FIXADORES() = [grupo, p, d, Lp, cabeça "esc"|"pan", fim "ins"|"porca", tamanho "M2"|"M2.5"|"M3"]
// FONTES (../datasheets/): Touch Display 2 product brief RP-009106 p. 2 e 4 (desenho do 7"); Raspberry Pi 5 e M.2 HAT+
// product briefs (os da V8, ../../c8_central/datasheets/); Pololu D36V50F5 (pololu.com/product/4091/specs).
// ESTIMADO: a espessura de cada degrau atrás da tela fora da chapa (o desenho dá 2,0 / 3,0 / 8,5 / 14,92 sem dizer onde
// cada um vale: aqui vidro + painel 2,0 em toda a área, chapa até 3,0, abas até 8,5, colunas da Pi até 14,92); a rosca das
// abas (o verificador a trata como inserto de 5,7); a altura das portas da Pi (16) e do conector do GPIO acima do HAT+;
// os furos do D36V50F5 (2 dos 3, a 2,54 das bordas) e o SSD 2230 de 2,4.

$fn = 48;
vista = "montada";            // "montada" | "explodida" | "corte"
PECA = "";                     // "" = conjunto; nome de LISTA_PECAS = peça; "LISTA" = só os echos para os verificadores
MONTADA = false; INST = 0; MARCO = false;
mostrar_fixadores = true;

// ======================= CORES E AUXILIARES =======================
C_OSSO = "#dcd6c8"; C_GRAFITE = "#2b2f2e"; C_PRETO = "#1c1d1f"; C_INOX = "#c0c6cc"; C_LATAO = "#c9a227";
C_PCB = "#2b6b3a"; C_VIDRO = "#111417"; C_CHAPA = "#9aa0a6"; C_PAREDE = "#e9e6dc"; C_REG = "#1f4f8f";
function d_ins(t) = t == "M2" ? 3.2 : 4.0;
function l_ins(t) = t == "M2" ? 4.0 : 5.7;
function d_passa(t) = t == "M2" ? 2.4 : t == "M2.5" ? 2.9 : 3.4;
module eixo(d) rotate([0, acos(d[2] / norm(d)), atan2(d[1], d[0])]) children();
module ret_arred(w, h, r, e) translate([-w / 2, 0, 0]) hull() for (x = [r, w - r], z = [r, h - r]) translate([x, 0, z]) rotate([-90, 0, 0]) cylinder(r = r, h = e);

// ======================= TOUCH DISPLAY 2, 7" (product brief p. 4) =======================
TELA = [120.24, 189.32]; R_TELA = 8;          // contorno e cantos
Y_VIDRO = 2.0; Y_CHAPA = 3.0; Y_ABA = 8.5; Y_COL = 14.92;   // degraus atrás (14,92 sem o filme)
CHAPA = [99.71, 168.55]; Z_CHAPA = TELA[1] - 6.45 - CHAPA[1];   // chapa traseira, centrada na largura
ABA_X = 70.71 / 2; ABA_Z = [TELA[1] - 158.21, TELA[1] - 18.21];  // 4 abas da caixa: 70,71 × 140
COL_X = 49 / 2; COL_Z = [TELA[1] - 144.21, TELA[1] - 86.21];     // 4 colunas Ø 5 da Pi: 49 × 58 (o padrão da Pi 5)
DSI_Z = TELA[1] - 105.55;                      // conector DSI (7,34 + 98,21 do topo)
J1 = [-23.6, Y_CHAPA, TELA[1] - 97];          // conector de energia da tela (medido no desenho, ±1)

// ======================= PI 5, HAT+, SSD, CONVERSOR =======================
PI = [56, 85, 1.6];                           // x × z × espessura (retrato: as portas USB/Ethernet para baixo)
Y_PI = Y_COL; Y_PI2 = Y_PI + PI[2];
PI_Z0 = COL_Z[0] - 23.5;                      // furo a 3,5 da ponta de cima e a 23,5 da ponta das portas
ESPAC = 16; HAT = [56.5, 65, 1.6];
Y_HAT = Y_PI2 + ESPAC; Y_HAT2 = Y_HAT + HAT[2];
HAT_Z0 = COL_Z[1] + 3.5 - HAT[1];
PORTAS = [52, 21, 16];                        // envelope: x × z × altura acima da placa; sai 3 da borda (ESTIMADO)
SSD = [22, 30, 2.4];
GPIO = [7, 16, 16];                           // conectores Dupont nos pinos 2–6 do GPIO, acima do HAT+ (ESTIMADO)
GPIO_X = -PI[0] / 2 + 3.5; GPIO_Z = COL_Z[1] - 12;
REG = [25.4, 25.4, 9.5]; REG_X0 = 31; REG_Z0 = 60;   // Pololu D36V50F5
REG_FUROS = [[REG_X0 + 2.54, REG_Z0 + 2.54], [REG_X0 + REG[0] - 2.54, REG_Z0 + REG[1] - 2.54]];

// ======================= CAIXA (impressa) =======================
T = 2.5;                                      // paredes
Y_CX0 = Y_CHAPA + 0.2;                        // borda da frente da caixa: 0,2 atrás da chapa
Y_FUNDO = Y_GPIO_TOPO() + 3.5 + T;            // face de trás (encosta na parede)
function Y_GPIO_TOPO() = Y_HAT2 + GPIO[2];
TUBO_D = 11.2; BOLSO_D = 7.2; PEGA = 4;       // tubos dos 4 parafusos das abas: pega de 4, bolso da chave por trás
BOSS_D = 7.4; BOSS_H = 5;                     // ressaltos do conversor (inserto M2)
Y_REG = Y_FUNDO - T - BOSS_H;                 // face de trás da placa do conversor
FECH = [[-35, 150], [35, 150]];               // buracos de fechadura (parafusos de parede)

// ======================= FIXADORES =======================
F_TELA = [for (x = [-ABA_X, ABA_X], z = ABA_Z) ["caixa-tela (inox M2.5 escareado)", [x, Y_ABA + PEGA, z], [0, -1, 0], PEGA, "esc", "ins", "M2.5"]];
F_REG = [for (f = REG_FUROS) ["conversor-caixa (inox M2)", [f[0], Y_REG - 1.6, f[1]], [0, 1, 0], 1.6, "pan", "ins", "M2"]];
function FIXADORES() = concat(F_TELA, F_REG);

// ======================= PEÇAS =======================
module tela() {
  color(C_VIDRO) ret_arred(TELA[0], TELA[1], R_TELA, Y_VIDRO);
  color(C_CHAPA) difference() {
    union() {
      translate([-CHAPA[0] / 2, Y_VIDRO - 0.01, Z_CHAPA]) cube([CHAPA[0], Y_CHAPA - Y_VIDRO + 0.01, CHAPA[1]]);
      for (x = [-ABA_X, ABA_X], z = ABA_Z) translate([x - 4.5, Y_CHAPA - 0.01, z - 4.5]) cube([9, Y_ABA - Y_CHAPA + 0.01, 9]);
      for (x = [-COL_X, COL_X], z = COL_Z) translate([x, Y_CHAPA - 0.01, z]) rotate([-90, 0, 0]) cylinder(d = 5, h = Y_COL - Y_CHAPA + 0.01);
      translate([-12, Y_CHAPA - 0.01, DSI_Z - 3]) cube([24, 2.5, 6]);              // conector DSI
      translate([J1[0] - 3, Y_CHAPA - 0.01, J1[2] - 2.5]) cube([6, 3, 5]);         // J1 (energia)
    }
    for (x = [-ABA_X, ABA_X], z = ABA_Z) translate([x, Y_ABA - l_ins("M2.5") - 0.3, z]) rotate([-90, 0, 0]) cylinder(d = d_ins("M2.5"), h = l_ins("M2.5") + 1, $fn = 20);
  }
}
module pi5() {
  color(C_PCB) difference() { translate([-PI[0] / 2, Y_PI, PI_Z0]) cube([PI[0], PI[2], PI[1]]);
    for (x = [-COL_X, COL_X], z = COL_Z) translate([x, Y_PI - 1, z]) rotate([-90, 0, 0]) cylinder(d = 2.7, h = 4, $fn = 16); }
  color(C_INOX) translate([-PORTAS[0] / 2, Y_PI2, PI_Z0 - 3]) cube([PORTAS[0], PORTAS[2], PORTAS[1]]);
}
module espacador(k) let(x = [-COL_X, COL_X][k % 2], z = COL_Z[floor(k / 2)]) color(C_LATAO) translate([x, Y_PI2, z]) rotate([-90, 0, 0])
  difference() { cylinder(d = 5, h = ESPAC, $fn = 6); translate([0, 0, -1]) cylinder(d = 2.7, h = ESPAC + 2, $fn = 16); }
module espacadores() for (k = [0 : 3]) espacador(k);
module hat() color(C_PCB) difference() { translate([-HAT[0] / 2, Y_HAT, HAT_Z0]) cube([HAT[0], HAT[2], HAT[1]]);
  for (x = [-COL_X, COL_X], z = COL_Z) translate([x, Y_HAT - 1, z]) rotate([-90, 0, 0]) cylinder(d = 2.7, h = 4, $fn = 16); }
module ssd() color(C_PRETO) translate([-SSD[0] / 2 + 6, Y_HAT2, HAT_Z0 + 8]) cube([SSD[0], SSD[2], SSD[1]]);
module gpio() color(C_GRAFITE) translate([GPIO_X - GPIO[0] / 2, Y_HAT2, GPIO_Z - GPIO[1] / 2]) cube([GPIO[0], GPIO[2], GPIO[1]]);   // conectores nos pinos do GPIO
module regulador() color(C_REG) difference() {
  union() { translate([REG_X0, Y_REG - 1.6, REG_Z0]) cube([REG[0], 1.6, REG[1]]);
    translate([REG_X0 + 5, Y_REG - REG[2], REG_Z0 + 5]) cube([REG[0] - 10, REG[2] - 1.6 + 0.01, REG[1] - 10]); }
  for (f = REG_FUROS) translate([f[0], Y_REG - 3, f[1]]) rotate([-90, 0, 0]) cylinder(d = 2.2, h = 5, $fn = 16);
}
module caixa() color(C_OSSO) difference() {
  union() {
    difference() { translate([0, Y_CX0, 0]) ret_arred(TELA[0], TELA[1], R_TELA, Y_FUNDO - Y_CX0);
      translate([0, Y_CX0 - 1, T]) ret_arred(TELA[0] - 2 * T, TELA[1] - 2 * T, R_TELA - T, Y_FUNDO - T - Y_CX0 + 1); }
    for (x = [-ABA_X, ABA_X], z = ABA_Z) translate([x, Y_ABA, z]) rotate([-90, 0, 0]) cylinder(d = TUBO_D, h = Y_FUNDO - Y_ABA - 0.01);
    for (f = REG_FUROS) translate([f[0], Y_REG, f[1]]) rotate([-90, 0, 0]) cylinder(d = BOSS_D, h = BOSS_H + 0.01);
  }
  // furo, escareado e bolso da chave de cada parafuso das abas (a cabeça fica dentro do tubo, a PEGA da aba)
  for (x = [-ABA_X, ABA_X], z = ABA_Z) translate([x, 0, z]) rotate([-90, 0, 0]) {
    translate([0, 0, Y_ABA - 1]) cylinder(d = d_passa("M2.5"), h = PEGA + 2, $fn = 20);
    translate([0, 0, Y_ABA + PEGA - 1.76]) cylinder(d1 = 3.4, d2 = 6.9 + 0.01, h = 1.76, $fn = 24);
    translate([0, 0, Y_ABA + PEGA - 0.01]) cylinder(d = BOLSO_D, h = Y_FUNDO, $fn = 28);
  }
  for (f = REG_FUROS) translate([f[0], Y_REG - 0.3, f[1]]) rotate([-90, 0, 0]) cylinder(d = d_ins("M2"), h = l_ins("M2") + 0.3, $fn = 20);
  // embaixo: rasgo das portas da Pi (o cabo de rede sai para baixo) e do cabo de 24 V, abertos até a borda da frente
  translate([-PORTAS[0] / 2 - 1, Y_CX0 - 1, -1]) cube([PORTAS[0] + 2, Y_PI2 + PORTAS[2] + 1.5 - Y_CX0 + 1, T + 2]);
  translate([40, Y_CX0 - 1, -1]) cube([8, Y_FUNDO - T - 4 - Y_CX0 + 1, T + 2]);
  // ventilação: 8 rasgos de 3 × 18 em cima e 2 embaixo, mais o rasgo das portas (o ar entra por baixo e sai por cima)
  for (i = [0 : 7]) translate([-38.5 + i * 11, 22, TELA[1] - T - 1]) cube([3, 18, T + 2]);
  for (x = [-50, -40]) translate([x, 22, -1]) cube([3, 18, T + 2]);   // (à direita fica o rasgo do cabo de 24 V)
  // 2 buracos de fechadura na costa (cabeça Ø 8,5 entra embaixo, o corpo Ø 4,5 sobe 8)
  for (f = FECH) translate([f[0], Y_FUNDO - T - 1, f[1]]) rotate([-90, 0, 0]) { cylinder(d = 8.5, h = T + 2);
    hull() for (dz = [0, 8]) translate([0, -dz, 0]) cylinder(d = 4.5, h = T + 2); }
}
module parede() color(C_PAREDE) translate([-160, Y_FUNDO, -60]) cube([320, 10, 320]);

module fixadores_vis() for (f = FIXADORES()) let(m = f[6]) color(C_INOX) translate(f[1]) eixo(f[2]) {
  if (f[4] == "esc") cylinder(d1 = 4.7, d2 = 2.5, h = 1.4, $fn = 16); else translate([0, 0, -1.3]) cylinder(d = 3.8, h = 1.3, $fn = 16);
  cylinder(d = d_passa(m) - 0.5, h = f[3] + 3, $fn = 12);
}

// ======================= CABOS (hull de 2 esferas por trecho; CABOS() vai para o folga_cabos.py) =======================
// 24 V da caixa de energia (par 0,5 mm², capa Ø 5 ESTIMADO) entra pelo rasgo de baixo e sobe até a entrada do conversor;
// 5 V do conversor até os pinos 2/6 do GPIO (Ø 2,4) por cima do HAT+; cabo de energia da tela (J1 → pinos 4/6, Ø 2,4)
// sai de baixo da Pi pela esquerda e sobe até o GPIO. O flat DSI (22 vias) vai do conector da tela ao da Pi por baixo da
// placa (fica entre a chapa e a Pi; não entra na conta de folga).
Y_C = Y_GPIO_TOPO() + 1.6;                    // pista dos cabos entre os conectores do GPIO e a costa
CAB_24 = [[44, Y_REG - 6, -25], [44, Y_REG - 6, REG_Z0 - 5], [REG_X0 + 6, Y_REG - 6, REG_Z0 - 5], [REG_X0 + 6, Y_REG - 6, REG_Z0 + 1.5]];
CAB_5V = [[REG_X0 + 6, Y_REG - 4, REG_Z0 + REG[1] - 1.5], [REG_X0 + 6, Y_REG - 4, REG_Z0 + REG[1] + 4], [REG_X0 + 6, Y_C, REG_Z0 + REG[1] + 4],
          [GPIO_X + 1.5, Y_C, REG_Z0 + REG[1] + 4], [GPIO_X + 1.5, Y_C, GPIO_Z + 4]];
CAB_TELA = [[J1[0], Y_CHAPA + 4.4, J1[2]], [-PI[0] / 2 - 3, Y_CHAPA + 4.4, J1[2]], [-PI[0] / 2 - 3, Y_C, J1[2]],
            [GPIO_X - 1.5, Y_C, J1[2]], [GPIO_X - 1.5, Y_C, GPIO_Z - 4]];
function CABOS() = [["24 V (capa)", 5, CAB_24, 0], ["5 V conversor-GPIO", 2.4, CAB_5V, 0], ["energia da tela", 2.4, CAB_TELA, 0]];
module cabo(pts, d, cor) color(cor) for (i = [0 : len(pts) - 2]) hull() { translate(pts[i]) sphere(d = d, $fn = 12); translate(pts[i + 1]) sphere(d = d, $fn = 12); }
module cabos() for (c = CABOS()) cabo(c[2], c[1], c[0] == "24 V (capa)" ? "#555" : "#c0392b");

// ======================= LISTA DE PEÇAS, MONTADA, PEÇA =======================
LISTA_PECAS = [["parede", 1, "ambiente"], ["caixa", 1, "impressa"], ["tela", 1, "comprada"], ["pi5", 1, "comprada"],
  ["espacador", 4, "comprada"], ["hat", 1, "comprada"], ["ssd", 1, "comprada"], ["gpio", 1, "comprada"], ["regulador", 1, "comprada"], ["cabos", 1, "cabo"]];
module montada(n, k = 0) {
  if (MARCO) { cube(1); translate([100, 0, 0]) cube(2); translate([0, 100, 0]) cube(3); translate([0, 0, 100]) cube(4); } else
  if (n == "parede") parede(); else if (n == "caixa") caixa(); else if (n == "tela") tela(); else if (n == "pi5") pi5();
  else if (n == "espacador") espacador(k); else if (n == "hat") hat(); else if (n == "ssd") ssd(); else if (n == "gpio") gpio(); else if (n == "regulador") regulador();
  else if (n == "cabos") cabos();
}
// para imprimir (sem suporte): a caixa deitada de costas na mesa (os tubos e os ressaltos sobem; os rasgos de baixo e
// do cabo abrem para a borda de cima, sem ponte)
module peca(n) { if (n == "caixa") translate([0, 0, Y_FUNDO]) rotate([-90, 0, 0]) montada(n); }

// ======================= CONJUNTO =======================
EXP = vista == "explodida" ? 1 : 0;
module c9_conjunto() {
  translate([0, -90 * EXP, 0]) tela();
  translate([0, -60 * EXP, 0]) { pi5(); espacadores(); }
  translate([0, -40 * EXP, 0]) { hat(); ssd(); gpio(); }
  translate([0, -15 * EXP, 0]) regulador();
  caixa();
  if (mostrar_fixadores && EXP == 0) fixadores_vis();
  if (EXP == 0) cabos();
}
// plano x = coluna esquerda da Pi: corta a tela, a coluna e o espaçador, a Pi, o HAT+, o SSD, a caixa e um tubo das abas
module recorte() intersection() { children(); translate([-COL_X, -1, -1]) cube([200, 200, 300]); }
module c9_corte() { color(C_VIDRO) recorte() tela(); color(C_PCB) recorte() pi5(); color(C_LATAO) recorte() espacadores();
  color("#3f7d5c") recorte() hat(); color(C_PRETO) recorte() ssd(); color(C_GRAFITE) recorte() gpio(); color(C_REG) recorte() regulador();
  color(C_OSSO) recorte() caixa(); color(C_INOX) recorte() fixadores_vis(); }
if (vista == "corte") c9_corte(); else
if (PECA == "LISTA") { echo(LISTA = LISTA_PECAS); echo(FIX = FIXADORES()); echo(TRAVAS = []); echo(CABOS = [for (c = CABOS()) [c[0], c[1], c[2], c[3]]]); }
else if (PECA != "") { if (MONTADA) montada(PECA, INST); else peca(PECA); }
else c9_conjunto();
echo(str("C9: caixa ", TELA[0], " × ", TELA[1], " × ", Y_FUNDO - Y_CX0, " mm; tela + caixa ", Y_FUNDO, " mm de espessura"));
