// c8.scad — AutoReefLab · C8 Central local → CAIXA DE ENERGIA · MODELO DETALHADO (V8 no T167; sem a Pi no T186, 06/12/2026)
// T186 (central dividida, INSTRUMENTOS.md seção 21): a Raspberry Pi 5 com o HAT+ e o SSD foi para a tela touch (C9) e a
// DDR-30G-5 que a alimentava saiu. No lugar: um Raspberry Pi Pico W numa caixa impressa de trilho, que lê os 3 Finder 38.81
// (AC OK, bateria baixa, relé cortado) e manda os avisos pela rede Wi-Fi da tela, alimentado por uma Mean Well DDR-15G-5
// (24 → 5 V 3 A, 17,5 mm de trilho; DDR-15 spec, `../datasheets/ddr-15-spec.pdf`). Cópia de antes em ../_antes/c8.antes_T186.scad.
// T194 (decidido no T193): fonte com nobreak Mean Well DRS-480-24 (110 × 125,2 × 150,7; DRS-480-SPEC) no lugar da DRC-180B
// e 1 bateria Eco-Worthy 24 V 100 Ah LiFePO4 (384 × 194 × 254; ficha em ../datasheets/) no lugar das 2 Yuasa; os trilhos
// subiram 160 mm (a bateria tem 254 de altura e fica no piso, à frente da placa, sob o trilho de potência).
// O texto abaixo é o da V8; onde ele fala da Pi, da DRC-180B ou das Yuasa, valem as notas acima.
// Substitui o rascunho ../central.scad (cópia em ../_antes/central.antes_T167.scad).
//
// O QUE É (V8 decidida no T161): Raspberry Pi 5 + M.2 HAT+ + SSD, que também é o PONTO DE ACESSO Wi-Fi dos instrumentos
// (hotspot; Wi-Fi 802.11ac de banda dupla). Fonte com UPS Mean Well DRC-180B (27,6 V, regulada para 27,3 V: flutuação da
// Yuasa) com 2 baterias Yuasa NP7-12 em série; DC-DC DDR-30G-5 (Pi) e DDR-30G-12 (torre); relé Finder 38.51 (24 V DC) do
// laço de segurança (emergência e vazamento, normalmente fechado: corta o trilho de 24 V dos atuadores); bornes WAGO
// 2002-1201. SAEM do rascunho: hub USB, 2 isoladores ADuM3160 e o RS-485 (tudo por Wi-Fi).
//
// SISTEMA DE COORDENADAS: x ao longo dos trilhos (da esquerda da placa de montagem), y para fora da placa (a face da
// frente da placa em y = 0), z para cima (a borda de baixo da placa em z = 0, no piso do gabinete).
//
// CONVENÇÕES (as da torre e da C4/C6/C7):
//   LISTA_PECAS = [nome, cópias, "impressa" | "comprada" | "ambiente" | "cabo"]
//   montada(n, k) = cópia k no lugar;  peca(n) = na orientação de impressão (sem suporte)
//   FIXADORES() = [grupo, p, d, Lp, cabeça "esc"|"pan", fim "ins"|"porca", tamanho "M2"|"M2.5"|"M3"]
// FONTES (datasheets em ../datasheets/): DRC-180-SPEC p. 2/5; DDR-30-SPEC p. 2/4; Raspberry Pi 5 e M.2 HAT+ product
// briefs p. 3–4; Finder série 38 p. 1/13; Yuasa NP7-12 (ficha 26/02/2019); WAGO 2002-1201 (05.12.2018) p. 1–2.
// T220: o gabinete é uma Fibox ARCA 806030 (policarbonato, IP66, IK10; ficha da Fibox lida no T220) em pé, com a placa de
// montagem que vem com ela (730 × 530 × 2); a placa de PP de 560 × 700 saiu. Cópia de antes em ../_antes/c8.antes_T220.scad.
// ESTIMADO (até o T220): placa de montagem (PP 6 mm, 560 × 700) e as alturas dos trilhos; a altura dos componentes da Pi 5 acima
// da placa (o product brief não traz) fica dentro da folga de 16 mm do espaçador do HAT+.

$fn = 48;
vista = "montada";            // "montada" | "explodida" | "corte"
PECA = "";                     // "" = conjunto; nome de LISTA_PECAS = peça; "LISTA" = só os echos para os verificadores
MONTADA = false; INST = 0; MARCO = false;
mostrar_fixadores = true; mostrar_tampa = true; mostrar_gabinete = true; mostrar_porta = false;

// ======================= CORES E AUXILIARES =======================
C_OSSO = "#dcd6c8"; C_GRAFITE = "#2b2f2e"; C_PRETO = "#1c1d1f"; C_INOX = "#c0c6cc"; C_LATAO = "#c9a227";
C_NYLON = "#ece6d6"; C_ALU = "#b9bfc4"; C_PCB = "#2b6b3a"; C_DET = "#5b4bb7"; C_PP = "#e9e6dc"; C_MW = "#c9ced3";
C_FINDER = "#2f6fae"; C_WAGO = "#9aa0a6"; C_BAT = "#e6e6e0";
function d_ins(t) = t == "M2" ? 3.2 : 4.0;
function l_ins(t) = t == "M2" ? 4.0 : 5.7;
function d_passa(t) = t == "M2" ? 2.4 : t == "M2.5" ? 2.9 : 3.4;
module eixo(d) rotate([0, acos(d[2] / norm(d)), atan2(d[1], d[0])]) children();

// ======================= MEDIDAS (datasheets) =======================
// T220: gabinete Fibox ARCA 806030 (ficha Fibox, desenho: 800 × 600 × 300 por fora, 303 com a porta; abertura de 748,5 ×
// 548,5; furos de parede Ø8 a 690 × 490; fundo de 8,5 + 4,5 até a placa; porta de 50). Placa MPS ARCA 8060 730 × 530 × 2
// (vem com a caixa). A placa fica centrada na abertura; o piso de dentro é z = 0 (a bateria apoia nele).
ARCA = [600, 303, 800];                       // largura x, profundidade y (com a porta), altura z
ARCA_AB = [548.5, 748.5];                     // abertura de dentro (x, z)
ARCA_FUNDO = 8.5 + 4.5;                       // da face de fora do fundo até a face de trás da placa (desenho lateral)
ARCA_PORTA = 50; ARCA_PAREDE = 4.5;           // profundidade da porta (desenho); parede da porta ESTIMADO
PLACA = [530, 730, 2];                        // MPS ARCA 8060
PL_X0 = 0; PL_Z0 = (ARCA_AB[1] - PLACA[1]) / 2;   // placa centrada na abertura (9,25 de cada lado)
GX0 = PL_X0 - (ARCA_AB[0] - PLACA[0]) / 2 - (ARCA[0] - ARCA_AB[0]) / 2;   // x da face de fora da esquerda
GZ0 = -(ARCA[2] - ARCA_AB[1]) / 2;            // z da face de fora de baixo (o piso de dentro em z = 0)
GY0 = -PLACA[2] - ARCA_FUNDO;                 // y da face de fora do fundo
Y_PORTA_IN = GY0 + ARCA[1] - ARCA_PAREDE;     // face de dentro da porta (limite da frente para peças e cabos)
TR_L = 520; TR_X0 = 5; TR_H = 35; TR_P = 7.5;  // trilho TS35 × 7,5 (EN 60715)
Z_T1 = 360; Z_T2 = 630;                       // eixo do trilho de potência e do de sinais (ESTIMADO; T194: +160 pela bateria de lítio)
DRC = [110, 125.2, 150.7];                    // T194: DRS-480-24, L × A × P (DRS-480-SPEC: "110*125.2*150.7mm"); bornes ESTIMADO na posição dos da DRC
DDR = [35, 90, 54.5];                         // DDR-30G: L × A × P sem o clipe (DDR-30-SPEC p. 2, 4)
DDR15 = [17.5, 90, 54.5];                     // DDR-15G-5: L × A × P (DDR-15 spec, "17.5*90*54.5mm")
PICO = [51, 21, 1];                           // Pico W: 51 × 21 × 1, furos Ø2,1 a 47 × 11,4, a 2 das pontas (datasheet, cap. 2; as mesmas do C4)
REL = [6.2, 87.8, 72.1];                      // Finder 38.51 borne de parafuso (série 38 p. 13)
WAGO = [5.2, 48.5, 32.9];                     // WAGO 2002-1201: largura, profundidade no trilho, altura acima do trilho
N_WAGO = 16;
// T224: fonte reserva automática (projeto T223, ../LEIAME.md): Mean Well DRDN40-24 (DRDN40-SPEC: "55*125.2*100mm (W*H*D)"),
// 2º Finder 38.51 (bobina na saída da DRS; NF fecha a bateria no DRDN40 se a DRS parar) e porta-fusível WAGO 2006-1681
// (ficha: 7,5 de largura, 96,3 de altura, 32,9 acima do trilho; fusível de lâmina 19,1 × 5,1 × 18,5, aqui de 7,5 A)
DRDN = [55, 125.2, 100];
FUS = [7.5, 96.3, 32.9];
RS = [23.3, 91.6, 58.7];                       // T219: Waveshare TTL TO RS485 (B), L × A × P com o clipe (ficha: "91.6 × 58.7 × 23.3mm", trilho 35 mm)
SSR = [6.2, 87.8, 72.1];                       // Finder 38.81 (relé de estado sólido 24 V DC → saída 6 A / 24 V DC; série 38 p. 2, 10, 13)
N_SSR = 4;                                    // AC OK, Bat. Low, estado do relé de segurança e (T207) vazamento (NF do 72.01)
NIV = [35, 90, 65];                           // T207: relé de nível Finder 72.01 (35 mm de trilho pelo resumo da série 72; altura e fundo ESTIMADO)
BAT = [384, 194, 254];                        // T194: Eco-Worthy 24 V 100 Ah LiFePO4 (ficha: 384 × 194 × 254 mm, 20,3 kg)
BX = TR_X0 + 120;                             // ponta esquerda da bateria (à direita da descida do cabo de rede)
PI = [85, 56, 1.6]; PI_FURO = [3.5, 3.5, 58, 49];   // Raspberry Pi 5: placa e furos (product brief p. 3)
HAT = [65, 56.5, 1.6]; ESPAC = 16;            // M.2 HAT+: placa e espaçador (product brief p. 3–4)

// ======================= TRILHO DE POTÊNCIA: posições em x =======================
GAP = 5;
X_DRC = TR_X0 + 15;
X_DDR5 = X_DRC + DRC[0] + GAP;
X_DDR12 = X_DDR5 + DDR15[0] + GAP;
X_DDR24 = X_DDR12 + DDR[0] + GAP;             // T207: DDR-15G-24 isolada, só para o 72.01 (o tipo de 24 V DC não isola os eletrodos)
X_NIV = X_DDR24 + DDR15[0] + GAP;
X_REL = X_NIV + NIV[0] + GAP;
X_SSR = X_REL + REL[0] + GAP;
function xssr(k) = X_SSR + k * (SSR[0] + 0.2);
X_WAGO = xssr(N_SSR - 1) + SSR[0] + GAP;
X_FIM1 = X_WAGO + N_WAGO * WAGO[0];
X_REL2 = X_FIM1 + GAP; X_FUS = X_REL2 + REL[0] + GAP; X_DN = X_FUS + FUS[0] + GAP;   // T224
X_FIM_RES = X_DN + DRDN[0];
assert(X_FIM1 < TR_X0 + TR_L, "o trilho de potência não comporta os módulos");

// ======================= CAIXA DO PICO W (impressa) =======================
T = 2.5;                                      // paredes
CAV = [64, 60, 18];                           // cavidade: x × z × profundidade y (coluna 5 + Pico 1 + componentes ~3 + fios soldados)
                                              // (z 60: o clipe de trilho impresso pede ≥ 64 de altura por fora)
CX = [CAV[0] + T, CAV[2] + T, CAV[1] + 2 * T];   // externo: x (ponta do micro-USB aberta), y (frente aberta), z
COL_H = 5; COL_D = 7.2;                       // colunas do Pico (inserto M2 de 4 numa coluna de 5)
PI_X0 = T + 2; PI_Z0 = T + (CAV[1] - PICO[1]) / 2; // canto da placa do Pico dentro da caixa (micro-USB para a ponta aberta)
Y_PI = T + COL_H;                             // face de trás da placa do Pico
T_TAMPA = 3;
TAMPA_X = [12, 52]; TAMPA_Z = [T + 4, CX[2] - T - 4];   // 4 ressaltos da tampa (acima e abaixo do Pico)
X_PI = 300;                                   // canto esquerdo da caixa no trilho de sinais
Y_CAIXA = TR_P;                               // a costa da caixa encosta na frente do trilho
Z_CAIXA = Z_T2 - CX[2] / 2;
X_RS = X_PI - 10 - RS[0];                     // T219: conversor RS-485 isolado no trilho de sinais, à esquerda da caixa (ponta fechada)
ZT_RS = Z_T2 + RS[1] / 2; ZB_RS = Z_T2 - RS[1] / 2; Y_RS_B = TR_P + RS[2] - 12;   // bornes: TTL em cima (RXD TXD GND VCC), RS-485 embaixo (B− A+ SGND)

// furos do Pico no quadro da caixa: 2 da ponta fechada com parafuso; na ponta do micro-USB a cabeça de um M2 (Ø3,8) encostaria
// no conector (achado do C4), então lá o Pico só apoia nas 2 colunas
PI_FUROS = [for (i = [0, 1], j = [0, 1]) [PI_X0 + 2 + i * 47, PI_Z0 + (PICO[1] - 11.4) / 2 + j * 11.4]];
PICO_PARAF = [PI_FUROS[0], PI_FUROS[1]];

// ======================= FIXADORES =======================
// Pico W: 2 M2 na ponta fechada, da face de cima do Pico até o inserto na coluna da caixa
F_PI = [for (f = PICO_PARAF) ["pico-caixa (inox M2)", [X_PI + f[0], Y_CAIXA + Y_PI + PICO[2], Z_CAIXA + f[1]], [0, -1, 0], PICO[2], "pan", "ins", "M2"]];
// tampa: 4 M3 escareados nos ressaltos
F_TAMPA = [for (x = TAMPA_X, z = TAMPA_Z) ["tampa-caixa (inox M3)", [X_PI + x, Y_CAIXA + CX[1] + T_TAMPA, Z_CAIXA + z], [0, -1, 0], T_TAMPA, "esc", "ins", "M3"]];
// trilhos na placa de montagem: M3 a cada 100 mm, porca de nylon por trás da placa (os furos do trilho são de 5,2)
F_TRILHO = [for (z = [Z_T1, Z_T2], x = [TR_X0 + 10 : 100 : TR_X0 + TR_L - 10]) ["trilho-placa (inox M3)", [x, 1, z], [0, -1, 0], 1 + PLACA[2], "pan", "porca_livre", "M3"]];   // T220: placa de 2 mm da Fibox: M3 com porca autotravante atrás (os trilhos vão na placa na bancada, antes de ela entrar na caixa; atrás sobram 4,5 até o fundo)
function FIXADORES() = concat(F_PI, F_TAMPA, F_TRILHO);

// ======================= PEÇAS COMPRADAS =======================
module placa() color("#c9ccc8") difference() { translate([PL_X0, -PLACA[2], PL_Z0]) cube([PLACA[0], PLACA[2], PLACA[1]]);
  for (f = F_TRILHO) translate(f[1] + [0, 0.5, 0]) rotate([90, 0, 0]) cylinder(d = d_passa("M3"), h = f[3] + 2, $fn = 20); }   // T220: furos passantes das M3
module trilho(zc) color(C_ALU) translate([TR_X0, 0, zc - TR_H / 2]) difference() {
  union() { translate([0, 0, 4]) cube([TR_L, 1, 27]); translate([0, 0, 4]) cube([TR_L, TR_P, 1]); translate([0, 0, 30]) cube([TR_L, TR_P, 1]);
            translate([0, TR_P - 1, 0]) cube([TR_L, 1, 5]); translate([0, TR_P - 1, 30]) cube([TR_L, 1, 5]); }
  for (x = [10 : 100 : TR_L - 10]) translate([x, -1, TR_H / 2]) rotate([-90, 0, 0]) cylinder(d = 5.2, h = 3, $fn = 20);
}
module modulo(x, d, c, rotulo = "") color(c) translate([x, TR_P, Z_T1 - d[1] / 2]) cube([d[0], d[2], d[1]]);
module drc() modulo(X_DRC, DRC, C_MW);
module ddr(k) modulo(k == 0 ? X_DDR5 : k == 1 ? X_DDR12 : X_DDR24, k == 1 ? DDR : DDR15, C_PRETO);
module nivel() { color("#2f6fae") translate([X_NIV, TR_P, Z_T1 - NIV[1] / 2]) cube([NIV[0], NIV[2], NIV[1]]);   // T207: relé de nível 72.01
  color("#e8e2c8") translate([X_NIV + 6, TR_P + NIV[2] - 0.5, Z_T1 + 8]) cube([10, 1, 6]); }                   // seletor de função (FS) e sensibilidade
module rele(k = 0) color(C_FINDER) translate([k == 0 ? X_REL : X_REL2, TR_P, Z_T1 - REL[1] / 2]) cube([REL[0], REL[2] - 3.5, REL[1]]);   // 72,1 contam os 3,5 que entram no perfil do trilho
module ssr(k) color("#3b6fb6") translate([xssr(k), TR_P, Z_T1 - SSR[1] / 2]) cube([SSR[0], SSR[2] - 3.5, SSR[1]]);
module wago(k) color(k % 3 == 2 ? "#3b6fb6" : C_WAGO) translate([X_WAGO + k * WAGO[0], TR_P, Z_T1 - WAGO[1] / 2]) cube([WAGO[0] - 0.05, WAGO[2], WAGO[1]]);
module rs485() { color("#f2f2ee") translate([X_RS, TR_P, ZB_RS]) cube([RS[0], RS[2], RS[1]]);              // caixa ABS branca
  color("#2e9e4f") translate([X_RS + 3, TR_P + RS[2] - 0.5, ZB_RS + 22]) cube([RS[0] - 6, 1, 47.3]);              // painel verde (47,3 de altura)
  color("#2e9e4f") for (z = [ZT_RS - 4, ZB_RS + 4]) translate([X_RS + 1, TR_P + RS[2] - 22, z - 3]) cube([RS[0] - 2, 10, 6]); }   // bornes
// T220: gabinete (base com a abertura da frente) e porta; prensa-cabo M20 do cabo de rede no piso (Ø20,5)
X_GL = X_DRC + 31; Y_GL = 40;
module gabinete() color("#c8c9c4") difference() {
  translate([GX0, GY0, GZ0]) cube([ARCA[0], ARCA[1] - ARCA_PORTA, ARCA[2]]);
  translate([GX0 + (ARCA[0] - ARCA_AB[0]) / 2, GY0 + 8.5, 0])   /* fundo de 8,5; a placa fica 4,5 à frente dele */ cube([ARCA_AB[0], ARCA[1], ARCA_AB[1]]);
  translate([X_GL, Y_GL, GZ0 - 1]) cylinder(d = 20.5, h = -GZ0 + 2);
  for (i = [-1, 1], j = [-1, 1]) translate([GX0 + ARCA[0] / 2 + i * 245, GY0 - 1, GZ0 + ARCA[2] / 2 + j * 345]) rotate([-90, 0, 0]) cylinder(d = 8, h = 10);   // furos de parede 490 × 690
}
// T231: avisos na porta da Fibox (T208): luz vermelha XB5AVB4 (vazamento), luz âmbar XB5AVB5 (falta de luz) e cigarra XB5KSB.
// Ficha XB5AVB4 (Schneider, 25/09/2024, p. 5): furo Ø22,5; 11 para fora da porta; 43 para dentro; corpo 30 × 41,5; aperto 1–6 mm.
// XB5KSB: 29 × 29 × 55 (RS Components; o desenho da Schneider não foi lido: divisão 12 fora + 43 dentro ESTIMADA).
Y_PORTA_EXT = GY0 + ARCA[1];                  // face de fora da porta
Z_AV = 690; X_AV = [GX0 + ARCA[0] / 2 + 60, GX0 + ARCA[0] / 2, GX0 + ARCA[0] / 2 - 60];   // vermelha, âmbar, cigarra (vistas de fora: da direita para a esquerda)
module porta() color("#d4d5d0") difference() {
  translate([GX0, GY0 + ARCA[1] - ARCA_PORTA, GZ0]) cube([ARCA[0], ARCA_PORTA, ARCA[2]]);
  translate([GX0 + ARCA_PAREDE, GY0 + ARCA[1] - ARCA_PORTA - 1, GZ0 + ARCA_PAREDE]) cube([ARCA[0] - 2 * ARCA_PAREDE, ARCA_PORTA - ARCA_PAREDE + 1, ARCA[2] - 2 * ARCA_PAREDE]);
  for (x = X_AV) translate([x, Y_PORTA_EXT - ARCA_PAREDE - 1, Z_AV]) rotate([-90, 0, 0]) cylinder(d = 22.5, h = ARCA_PAREDE + 2);
}
module aviso_porta(k) {
  x = X_AV[k]; fora = k == 2 ? 12 : 11; dentro = 43; corpo = k == 2 ? [29, 29] : [30, 41.5];
  color(k == 0 ? "#c0392b" : k == 1 ? "#e0a030" : "#2b2f2e") translate([x, Y_PORTA_EXT, Z_AV]) rotate([-90, 0, 0]) cylinder(d = 29, h = fora);   // cabeça
  color("#3a3f3c") translate([x - corpo[0] / 2, Y_PORTA_EXT - dentro, Z_AV - corpo[1] / 2]) cube([corpo[0], dentro - ARCA_PAREDE, corpo[1]]);    // corpo atrás da porta
  color("#2b2f2e") translate([x, Y_PORTA_EXT - ARCA_PAREDE - 0.01, Z_AV]) rotate([-90, 0, 0]) cylinder(d = 22, h = ARCA_PAREDE + 0.02);           // pescoço no furo
}
module drdn() { color(C_MW) translate([X_DN, TR_P, Z_T1 - DRDN[1] / 2]) cube([DRDN[0], DRDN[2], DRDN[1]]);   // T224
  color("#2f9e44") translate([X_DN + 6, TR_P + DRDN[2] - 0.5, Z_T1 + 20]) cube([4, 1, 4]); }               // LED verde "OK"
module fusivel() { color("#8a8f94") translate([X_FUS, TR_P, Z_T1 - FUS[1] / 2]) cube([FUS[0], FUS[2], FUS[1]]);
  color("#d64545") translate([X_FUS + 1.2, TR_P + FUS[2] - 0.5, Z_T1 - 9]) cube([5.1, 4, 18.5]); }        // fusível de lâmina de 7,5 A (vermelho)
module bateria(k) color(C_BAT) translate([BX, 12, 0]) cube(BAT);   // no piso do gabinete, à frente da placa, sob o trilho de potência
module pico() translate([X_PI, Y_CAIXA, Z_CAIXA]) {
  color(C_PCB) translate([PI_X0, Y_PI, PI_Z0]) difference() { cube([PICO[0], PICO[2], PICO[1]]); for (f = PI_FUROS) translate([f[0] - PI_X0, -1, f[1] - PI_Z0]) rotate([-90, 0, 0]) cylinder(d = 2.1, h = 4, $fn = 16); }
  color(C_INOX) translate([PI_X0 + PICO[0] - 5.5, Y_PI + PICO[2], PI_Z0 + PICO[1] / 2 - 4]) cube([6.8, 2.8, 8]);   // micro-USB (sai 1,3 da borda)
  color(C_PRETO) translate([PI_X0 + 18, Y_PI + PICO[2], PI_Z0 + 6]) cube([7, 1, 7]);                               // RP2040
}

// ======================= PEÇAS IMPRESSAS =======================
// caixa da Pi, no quadro local (x 0…CX[0], y 0…CX[1], z 0…CX[2]); frente (y = CX[1]) e ponta das portas (x = CX[0]) abertas
module clipe_din() {   // perfil no plano yz, extrudado em x: gancho de cima fixo e trava de baixo flexível (prisma: imprime em pé)
  zc = CX[2] / 2;
  rotate([90, 0, 90]) linear_extrude(CX[0] - 0.01) {
    // gancho de cima: desce atrás da aba do trilho (aba em z = +13,5…+17,5, y = TR_P−1…TR_P no quadro global)
    translate([-2.6, zc + 17.6]) square([3.1, 3]);              // entra 0,5 na costa da caixa (fundido, não só encostado)
    translate([-2.6, zc + 13.8]) square([1.4, 3.9]);
    // trava de baixo: braço de 1,4 mm que flexiona, com dente atrás da aba de baixo (espelho do gancho de cima)
    translate([-2.6, zc - 32]) square([3.1, 2]);
    translate([-2.6, zc - 32]) square([1.4, 14.4]);
    translate([-2.6, zc - 17.7]) square([1.4, 3.9]);
  }
}
module caixa_pi() translate([X_PI, Y_CAIXA, Z_CAIXA]) color(C_OSSO) difference() {
  union() {
    difference() { cube(CX); translate([T, T, T]) cube([CX[0], CX[1], CAV[1]]); }
    // colunas da Pi com o lado de baixo (x menor, para baixo na impressão) em cone de 45° até a parede de trás
    for (f = PI_FUROS) hull() {   // cilindro + ponto na parede de trás: todo o lado de baixo (x menor) fica a ≤ 45°
      translate([f[0], T - 0.01, f[1]]) rotate([-90, 0, 0]) cylinder(d = COL_D, h = COL_H + 0.01);
      translate([max(f[0] - COL_D / 2 - COL_H, T), T - 0.01, f[1] - 0.005]) cube(0.01);
      if (f[0] - COL_D / 2 - T < 3) translate([T - 0.01, T - 0.01, f[1] - 0.005]) cube([0.01, COL_H, 0.01]); }   // T186: coluna a < 3 da ponta fechada desce até ela (sem ilha na impressão)
    // ressaltos da tampa encostados na parede de cima/baixo, com chanfro de 45° por baixo (x menor) até a parede
    for (x = TAMPA_X, z = TAMPA_Z) let(zp = z < CX[2] / 2 ? T : CX[2] - T, sz = z < CX[2] / 2 ? 1 : -1)
      hull() { translate([x - 4, T - 0.01, z - 4]) cube([8, CX[1] - T + 0.01, 8]); translate([x - 10, T - 0.01, zp - (sz < 0 ? 2 : 0)]) cube([0.01, CX[1] - T + 0.01, 2]); }   // faixa de 2 junto à parede: o chanfro não afina
    clipe_din();
  }
  for (f = PICO_PARAF) translate([f[0], Y_PI - l_ins("M2") - 0.3, f[1]]) rotate([-90, 0, 0]) cylinder(d = d_ins("M2"), h = l_ins("M2") + 0.6, $fn = 20);
  for (x = TAMPA_X, z = TAMPA_Z) translate([x, CX[1] - l_ins("M3") - 0.3, z]) rotate([-90, 0, 0]) cylinder(d = d_ins("M3"), h = l_ins("M3") + 1, $fn = 20);
  // ventilação: 2 rasgos de 3 × 28 em cima e embaixo, entre os ressaltos (o ar entra por baixo e sai por cima)
  // (correm ao longo de x, que fica em pé na impressão: o topo de cada rasgo é uma ponte de 3 mm)
  for (j = [0 : 1]) { translate([18, T + 4 + j * 7, CX[2] - T - 1]) cube([28, 3, T + 2]);   // em cima
    translate([18, T + 4 + j * 7, -1]) cube([28, 3, T + 1.01]); }                            // embaixo
}
module tampa_pi() translate([X_PI, Y_CAIXA + CX[1], Z_CAIXA]) color(C_OSSO) difference() {
  cube([CX[0], T_TAMPA, CX[2]]);
  for (x = TAMPA_X, z = TAMPA_Z) translate([x, -1, z]) rotate([-90, 0, 0]) { cylinder(d = d_passa("M3"), h = T_TAMPA + 2); translate([0, 0, 1 + T_TAMPA - 1.75]) cylinder(d1 = 3.4, d2 = 6.9 + 0.01, h = 1.76); }
  for (i = [0 : 3]) translate([19 + i * 8.5, -1, 22]) cube([3, T_TAMPA + 2, CX[2] - 44]);   // rasgos de ar na frente
}

module fixadores_vis() for (f = FIXADORES()) let(m = f[6]) color(f[5] == "porca" ? C_INOX : C_INOX) translate(f[1]) eixo(f[2]) {
  if (f[4] == "esc") cylinder(d1 = 6.6, d2 = 3, h = 1.7, $fn = 16); else translate([0, 0, -2]) cylinder(d = m == "M3" ? 5.6 : 4.5, h = 2, $fn = 16);
  cylinder(d = d_passa(m) - 0.5, h = f[3] + 3, $fn = 12);
}


// ======================= CABOS (hull de 2 esferas por trecho; CABOS() vai para o folga_cabos.py) =======================
// Bornes nos datasheets: DRC-180 TB1 (FG, N, L) embaixo, TB2 (+V, −V, Bat+, Bat−) e TB3 (alarmes) em cima (p. 5);
// DDR-30 saída (1, 2) em cima e entrada (3, 4) embaixo (p. 4); Finder 38.51 contatos (11, 12, 14) em cima e bobina (A1, A2)
// embaixo (p. 1); WAGO 2002 entrada em cima e embaixo, pela frente. Diâmetros por fora (ESTIMADO): 1,5 mm² Ø3,0;
// 0,75 mm² Ø2,4; cabo de rede 3 × 1,5 mm² Ø7; USB-C Ø4.
Y_DRC_B = TR_P + DRC[2] - 20; Y_DDR_B = TR_P + DDR[2] - 10; Y_W = TR_P + WAGO[2] - 8;
ZT_DRC = Z_T1 + DRC[1] / 2; ZB_DRC = Z_T1 - DRC[1] / 2; ZT_DDR = Z_T1 + DDR[1] / 2; ZB_DDR = Z_T1 - DDR[1] / 2;
ZT_W = Z_T1 + WAGO[1] / 2; ZB_W = Z_T1 - WAGO[1] / 2; ZB_REL = Z_T1 - REL[1] / 2;
function xw(k) = X_WAGO + (k + 0.5) * WAGO[0];
function xs(x, k) = x + 12 + 9 * k;          // borne k na face de cima/baixo de um módulo DDR (35 de largura)
function xs15(k) = X_DDR5 + 4.5 + 8.5 * k;   // borne k da DDR-15G-5 (17,5 de largura; ESTIMADO pela família DDR)
BAT_T = [[BX + 30, 12 + BAT[1] / 2, BAT[2]], [BX + BAT[0] - 30, 12 + BAT[1] / 2, BAT[2]]];   // bornes − e + em cima, um em cada ponta (ESTIMADO)
CAB_REDE = [[X_DRC + 31, Y_DRC_B, ZB_DRC - 3.8], [X_DRC + 31, Y_DRC_B, 40], [X_GL, Y_GL, 40], [X_GL, Y_GL, GZ0 - 30]];   // T220: sai pelo prensa-cabo M20 do piso
// em cima: cada fio sobe até um nível só dele, corre em x na pista y da origem e desce no borne (destinos ordenados para
// nenhuma horizontal cruzar a descida de outro fio); embaixo: cada fio desce a um nível só dele, passa para uma pista y
// só dele (à frente de tudo) e corre em x até o destino
function cima(x0, y0, z0, xd, zn) = [[x0, y0, z0 + 1.8], [x0, y0, zn], [xd, y0, zn], [xd, Y_W, zn], [xd, Y_W, ZT_W + 1.8]];
// T224: o +V da DRS vai à entrada 1 do DRDN40 (não mais direto aos bornes); bornes do DRDN40 em cima, ESTIMADO na casa do mm
ZT_DN = Z_T1 + DRDN[1] / 2; ZB_REL2 = Z_T1 - REL[1] / 2; ZT_REL2 = Z_T1 + REL[1] / 2; ZT_FUS = Z_T1 + FUS[1] / 2; ZB_FUS = Z_T1 - FUS[1] / 2;
XV1 = X_DN + 10; XV2 = X_DN + 25; XVN = X_DN + 35; XVO = X_DN + 45; XOK = X_DN + 50;
XF = X_FUS + FUS[0] / 2; X11 = X_REL2 + 1.6; X12 = X_REL2 + 4.6;
CAB_24P = [[X_DRC + 40, Y_DRC_B, ZT_DRC + 1.8], [X_DRC + 40, Y_DRC_B, ZT_DRC + 37], [XV1, Y_DRC_B, ZT_DRC + 37], [XV1, 30, ZT_DRC + 37], [XV1, 30, ZT_DN + 1.8]];
CAB_RES = [
  ["0 V DRS → −Vin do DRDN40 (1,5 mm², Ø3)", 3, [[X_DRC + 34, Y_DRC_B - 16, ZT_DRC + 1.8], [X_DRC + 34, Y_DRC_B - 16, 466], [XVN, Y_DRC_B - 16, 466], [XVN, 40, 466], [XVN, 40, ZT_DN + 1.8]]],
  ["Vout do DRDN40 → bornes +24 V (1,5 mm², Ø3)", 3, [[XVO, 20, ZT_DN + 1.8], [XVO, 20, 448], [xw(1), 20, 448], [xw(1), 20, ZT_W + 1.8]]],
  ["Bat+ → fusível 7,5 A (1,5 mm², Ø3)", 3, [[BAT_T[1][0] - 7, BAT_T[1][1], BAT[2] + 2.5], [BAT_T[1][0] - 7, BAT_T[1][1], 266], [XF, BAT_T[1][1], 266], [XF, 25, 266], [XF, 25, ZB_FUS - 1.8]]],
  ["fusível → 11 do 2º 38.51 (Ø3)", 3, [[XF, 30, ZT_FUS + 1.8], [XF, 30, 418], [X11, 30, 418], [X11, 30, ZT_REL2 + 1.8]]],
  ["NF 12 do 2º 38.51 → Vin2 do DRDN40 (Ø3)", 3, [[X12, 50, ZT_REL2 + 1.8], [X12, 50, 436], [XV2, 50, 436], [XV2, 50, ZT_DN + 1.8]]],
  ["+V da DRS → A1 do 2º 38.51 (bobina, 0,75 mm², Ø2,4)", 2.4, [[XV1 - 5, 22, ZT_DN + 1.5], [XV1 - 5, 22, 429], [XV1 - 5, 115, 429], [XV1 - 5, 115, 305], [X11, 115, 305], [X11, 60, 305], [X11, 60, ZB_REL2 - 1.5]]],
  ["A2 do 2º 38.51 → 0 V (Ø2,4)", 2.4, [[X12, 20, ZB_REL2 - 1.5], [X12, 20, 300], [xw(0), 20, 300], [xw(0), 20, ZB_W - 1.5]]],
  ["DC OK 1 do DRDN40 → GP6 do Pico (2 × 0,25 mm², Ø2,4)", 2.4, [[XOK, 60, ZT_DN + 1.5], [XOK, 60, 634], [X_PI + CX[0] + 38, 60, 634], [X_PI + CX[0] + 38, Y_CAIXA + Y_PI + PICO[2] + 7, 634], [X_PI + PI_X0 + PICO[0] - 1.6 - 8 * 2.54, Y_CAIXA + Y_PI + PICO[2] + 7, 634]]]];   // na pista de dentro (Y_DENTRO), entre o TTL e o 5 V
CAB_24N = cima(X_DRC + 46, Y_DRC_B - 8, ZT_DRC, xw(0), ZT_DRC + 29);
// T194: cabo da bateria de 4 mm² (a DRS carrega com até 15,4 A; Ø5 por fora, ESTIMADO); desce à frente da DRS até acima da
// bateria e corre em x até o borne
CAB_BATP = [[X_DRC + 52, Y_DRC_B, ZT_DRC + 2.5], [X_DRC + 52, Y_DRC_B, ZT_DRC + 8], [X_DRC + 52, Y_DRC_B + 35, ZT_DRC + 8], [X_DRC + 52, Y_DRC_B + 35, BAT[2] + 20],
            [BAT_T[1][0], Y_DRC_B + 35, BAT[2] + 20], [BAT_T[1][0], BAT_T[1][1], BAT[2] + 20], [BAT_T[1][0], BAT_T[1][1], BAT[2] + 2.5]];
CAB_BATN = [[X_DRC + 60, Y_DRC_B, ZT_DRC + 2.5], [X_DRC + 60, Y_DRC_B, ZT_DRC + 4], [X_DRC + 60, Y_DRC_B + 45, ZT_DRC + 4], [X_DRC + 60, Y_DRC_B + 45, BAT[2] + 10],
            [BAT_T[0][0], Y_DRC_B + 45, BAT[2] + 10], [BAT_T[0][0], BAT_T[0][1], BAT[2] + 10], [BAT_T[0][0], BAT_T[0][1], BAT[2] + 2.5]];
function baixo(kw, xd, yd, zd, i) = let(zr = ZB_DDR - 10 - 5 * i, yl = 82 + 5 * i)
  [[xw(kw), Y_W, ZB_W - 1.5], [xw(kw), Y_W, zr], [xw(kw), yl, zr], [xd, yl, zr], [xd, yd, zr], [xd, yd, zd - 1.5]];
CAB_IN5 = [baixo(2, xs15(0), Y_DDR_B, ZB_DDR, 0), baixo(3, xs15(1), Y_DDR_B, ZB_DDR, 1)];
CAB_IN12 = [baixo(4, xs(X_DDR12, 0), Y_DDR_B, ZB_DDR, 2), baixo(5, xs(X_DDR12, 1), Y_DDR_B, ZB_DDR, 3)];
CAB_BOB = [for (k = [0, 1]) baixo(6 + k, X_REL + 1.5 + 3 * k, TR_P + REL[2] - 3.5 - 10, ZB_REL, 4 + k)];
CAB_OUT12 = [for (k = [0, 1]) let(x0 = xs(X_DDR12, k), zn = ZT_DRC + 53 - 8 * k) [[x0, Y_DDR_B, ZT_DDR + 1.5], [x0, Y_DDR_B, zn], [xw(10 - k), Y_DDR_B, zn], [xw(10 - k), Y_W, zn], [xw(10 - k), Y_W, ZT_W + 1.5]]];
// alarmes da DRC (TB3 em cima, à esquerda do TB2): +24 V (borne 11 / 12, ponte do +24) → pino 1 (3) → pino 2 (4) → A1 do 38.81;
// A2 de cada 38.81 → borne de 0 V (13, 14, 15, ponte do 0 V). O 38.81 do estado do relé fica em paralelo com a bobina
// (bornes 6 e 7, pelo ponto de cima, livre).
ZB_SSR = Z_T1 - SSR[1] / 2; Y_SSR_B = TR_P + SSR[2] - 3.5 - 10;
function xtb3(p) = X_DRC + 8 + 4 * p;   // pinos 1–4 do TB3 (posição pelo desenho da p. 5; ESTIMADO na casa do mm)
CAB_ALM_IN = [for (k = [0, 1]) let(zn = ZT_DRC + 95 + 8 * k, yl = Y_DRC_B - 30 - 6 * k)
  [[xw(11 + k), Y_W - 4, ZT_W + 1.8], [xw(11 + k), Y_W - 4, zn], [xw(11 + k), yl, zn], [xtb3(1 + 2 * k), yl, zn], [xtb3(1 + 2 * k), yl, ZT_DRC + 1.8]]];
CAB_ALM_OUT = [for (k = [0, 1]) let(zt = ZT_DRC + 12 + 5 * k, yf = TR_P + DRC[2] + 34 + 6 * k, zr = ZB_DDR - 5)
  [[xtb3(2 + 2 * k), Y_DRC_B - 45, ZT_DRC + 1.8], [xtb3(2 + 2 * k), Y_DRC_B - 45, zt], [xtb3(2 + 2 * k), yf, zt], [xtb3(2 + 2 * k), yf, zr],
   [xssr(k) + 1.4, yf, zr], [xssr(k) + 1.4, Y_SSR_B, zr], [xssr(k) + 1.4, Y_SSR_B, ZB_SSR - 1.5]]];
CAB_SSR_N = [for (k = [0 : 2]) baixo(13 + k, xssr(k) + 4.8, Y_SSR_B - 6, ZB_SSR, 6 + k)];
CAB_SSR_REL = let(yf = TR_P + DRC[2] + 58, zr = ZB_SSR - 6)   // do ponto de cima (livre) do borne 6, que alimenta a bobina
  [[xw(6), Y_W - 4, ZT_W + 1.8], [xw(6), Y_W - 4, ZT_W + 14], [xw(6), yf, ZT_W + 14], [xw(6), yf, zr], [xssr(2) + 1.4, yf, zr], [xssr(2) + 1.4, Y_SSR_B, zr], [xssr(2) + 1.4, Y_SSR_B, ZB_SSR - 1.5]];
// saídas dos 38.81 (13 = sinal, 14 = comum, em ponte) até o GPIO do Pico W: cabo de 4 vias (0,25 mm², Ø5 ESTIMADO); entra pela
// ponta aberta da caixa (a do micro-USB), passa à frente do Pico e as vias são soldadas nos furos da borda de baixo (GP2–GP4)
ZT_SSR = Z_T1 + SSR[1] / 2;
Y_DENTRO = Y_CAIXA + Y_PI + PICO[2] + 7;      // pista dos fios dentro da caixa: à frente dos componentes do Pico, atrás da tampa
X_GPIO = X_PI + PI_X0 + 12; Z_GPIO = Z_CAIXA + PI_Z0 - 3;
CAB_GPIO = [[xssr(1) + 3.1, Y_SSR_B, ZT_SSR + 3], [xssr(1) + 3.1, Y_SSR_B, ZT_SSR + 12], [xssr(1) + 3.1, 84, ZT_SSR + 12], [xssr(1) + 3.1, 84, Z_T1 + 200],
            [X_PI + CX[0] + 14, 84, Z_T1 + 200], [X_PI + CX[0] + 14, 84, Z_GPIO], [X_PI + CX[0] + 14, Y_DENTRO, Z_GPIO], [X_GPIO, Y_DENTRO, Z_GPIO]];
// 5 V da DDR-15G-5 (saída em cima) até o VSYS (pino 39) e o GND do Pico: par de 0,5 mm² (Ø2,4); entra pela ponta aberta,
// acima do cabo dos sinais
Z_5V = Z_CAIXA + PI_Z0 + PICO[1] + 4;
CAB_USB = [[xs15(0) + 4, Y_DDR_B, ZT_DDR + 1.5], [xs15(0) + 4, Y_DDR_B, ZT_DRC + 77], [X_PI + CX[0] + 22, Y_DDR_B, ZT_DRC + 77],
           [X_PI + CX[0] + 22, Y_DDR_B, 700], [X_PI + CX[0] + 22, Y_DENTRO + 1, 700],      // T219: entra por cima (antes subia na pista de dentro)
           [X_PI + CX[0] + 22, Y_DENTRO + 1, Z_5V], [X_PI + PI_X0 + PICO[0] - 6, Y_DENTRO + 1, Z_5V]];
// T219: TTL do conversor (VCC = 3V3 pino 36, GND, RXD ← GP8 TX, TXD → GP9 RX; 4 × 0,25 mm², Ø5 ESTIMADO): sobe dos bornes de
// cima, passa por cima da caixa, desce pela ponta aberta e corre em x à frente do Pico, entre o cabo dos 38.81 e o micro-USB,
// até a borda dos GP8/GP9 (pinos 11–12, ~23 mm da ponta do micro-USB; ESTIMADO)
Z_TTL = Z_CAIXA + PI_Z0 + 4;
CAB_TTL = [[X_RS + 12, Y_RS_B, ZT_RS + 2.6], [X_RS + 12, Y_RS_B, 715], [X_PI + CX[0] + 30, Y_RS_B, 715], [X_PI + CX[0] + 30, Y_RS_B, Z_TTL],
           [X_PI + CX[0] + 30, Y_DENTRO, Z_TTL], [X_PI + PI_X0 + PICO[0] - 1.6 - 10.5 * 2.54, Y_DENTRO, Z_TTL]];
// T219: RS-485 do conversor (B−, A+, SGND) até o RJ45 da DRS (DA = 7, DB = 6, GND_AUX = 8; par trançado, Ø5 ESTIMADO): desce
// dos bornes de baixo, vai para a pista da frente (y 230, à frente de todos os fios) e chega na frente da DRS (RJ45 ESTIMADO)
CAB_485 = [[X_RS + 12, Y_RS_B, ZB_RS - 2.6], [X_RS + 12, Y_RS_B, 575], [X_RS + 12, 230, 575], [X_RS + 12, 230, ZT_DRC - 30],
           [X_DRC + 90, 230, ZT_DRC - 30], [X_DRC + 90, TR_P + DRC[2] + 3, ZT_DRC - 30]];
function CABOS() = concat(
  [["rede 3 × 1,5 mm² (Ø7 ESTIMADO)", 7, CAB_REDE, 0], ["+24 V DRC → bornes (1,5 mm², Ø3)", 3, CAB_24P, 0], ["0 V DRC → bornes (1,5 mm², Ø3)", 3, CAB_24N, 0],
   ["Bat+ (4 mm², Ø5)", 5, CAB_BATP, 0], ["Bat− (4 mm², Ø5)", 5, CAB_BATN, 0],
   ["5 V DDR-15G-5 → VSYS do Pico (Ø2,4)", 2.4, CAB_USB, 0]],
  [for (k = [0, 1]) [str("entrada DDR-15G-5 ", k), 2.4, CAB_IN5[k], 0]], [for (k = [0, 1]) [str("entrada DDR-30G-12 ", k), 2.4, CAB_IN12[k], 0]],
  [for (k = [0, 1]) [str("bobina do relé ", k), 2.4, CAB_BOB[k], 0]], [for (k = [0, 1]) [str("12 V da torre ", k), 2.4, CAB_OUT12[k], 0]],
  [for (k = [0, 1]) [str("+24 V → alarme da DRC ", k), 2.4, CAB_ALM_IN[k], 0]], [for (k = [0, 1]) [str("alarme da DRC → 38.81 ", k), 2.4, CAB_ALM_OUT[k], 0]],
  [for (k = [0 : 2]) [str("A2 do 38.81 → 0 V ", k), 2.4, CAB_SSR_N[k], 0]], [["38.81 do estado do relé (paralelo à bobina)", 2.4, CAB_SSR_REL, 0]],
  [["saídas dos 38.81 → GPIO do Pico (4 × 0,25 mm², Ø5)", 5, CAB_GPIO, 0]],
  [for (c = CAB_RES) [c[0], c[1], c[2], 0]],
  [["TTL do conversor RS-485 → Pico (4 × 0,25 mm², Ø5)", 5, CAB_TTL, 0], ["RS-485 → RJ45 da DRS (par trançado, Ø5)", 5, CAB_485, 0]]);
module cabo(pts, d, cor) color(cor) for (i = [0 : len(pts) - 2]) hull() { translate(pts[i]) sphere(d = d, $fn = 12); translate(pts[i + 1]) sphere(d = d, $fn = 12); }
module cabos() for (c = CABOS()) cabo(c[2], c[1], search("−", c[0]) != [] || search("0 V", c[0]) != [] ? "#222" : c[1] >= 7 ? "#555" : "#c0392b");

// ======================= LISTA DE PEÇAS, MONTADA, PEÇA =======================
LISTA_PECAS = [
  ["gabinete", 1, "comprada"], ["porta", 1, "comprada"], ["aviso_porta", 3, "comprada"], ["placa", 1, "comprada"],
  ["caixa_pico", 1, "impressa"], ["tampa_pico", 1, "impressa"],
  ["trilho", 2, "comprada"], ["drc", 1, "comprada"], ["ddr", 3, "comprada"], ["nivel", 1, "comprada"], ["rele", 2, "comprada"], ["drdn", 1, "comprada"], ["fusivel", 1, "comprada"], ["ssr", N_SSR, "comprada"], ["wago", N_WAGO, "comprada"],
  ["bateria", 1, "comprada"], ["pico", 1, "comprada"], ["rs485", 1, "comprada"], ["cabos", 1, "cabo"]];
module montada(n, k = 0) {
  if (MARCO) translate([X_PI, Y_CAIXA, Z_CAIXA]) { cube(1); translate([100, 0, 0]) cube(2); translate([0, 100, 0]) cube(3); translate([0, 0, 100]) cube(4); } else
  if (n == "placa") placa();
  else if (n == "gabinete") gabinete();
  else if (n == "porta") porta();
  else if (n == "aviso_porta") aviso_porta(k);
  else if (n == "caixa_pico") caixa_pi();
  else if (n == "tampa_pico") tampa_pi();
  else if (n == "trilho") trilho(k == 0 ? Z_T1 : Z_T2);
  else if (n == "drc") drc();
  else if (n == "ddr") ddr(k);
  else if (n == "nivel") nivel();
  else if (n == "rele") rele(k);
  else if (n == "drdn") drdn();
  else if (n == "fusivel") fusivel();
  else if (n == "ssr") ssr(k);
  else if (n == "wago") wago(k);
  else if (n == "bateria") bateria(k);
  else if (n == "pico") pico();
  else if (n == "rs485") rs485();
  else if (n == "cabos") cabos();
}
// para imprimir (sem suporte): a caixa em pé na ponta fechada (x = 0 na mesa; o clipe, os rasgos e os ressaltos viram
// prismas verticais); a tampa deitada, face de fora na mesa (os escareados para cima)
module peca(n) {
  if (n == "caixa_pico") rotate([0, -90, 0]) translate([-X_PI, -Y_CAIXA, -Z_CAIXA]) montada(n);
  else if (n == "tampa_pico") rotate([-90, 0, 0]) translate([-X_PI, -(Y_CAIXA + CX[1] + T_TAMPA), -Z_CAIXA]) montada(n);
}

// ======================= CONJUNTO =======================
EXP = vista == "explodida" ? 1 : 0;
module c8_conjunto() {
  if (mostrar_gabinete) gabinete();
  if (mostrar_porta) { porta(); for (k = [0 : 2]) aviso_porta(k); }
  placa();
  translate([0, 0, 0]) { trilho(Z_T1); trilho(Z_T2); }
  translate([0, 60 * EXP, 0]) { drc(); ddr(0); ddr(1); ddr(2); nivel(); rele(0); rele(1); drdn(); fusivel(); for (k = [0 : N_SSR - 1]) ssr(k); for (k = [0 : N_WAGO - 1]) wago(k); }
  translate([0, 0, -40 * EXP]) bateria(0);
  translate([0, 40 * EXP, 0]) caixa_pi();
  translate([0, 60 * EXP, 0]) rs485();
  translate([0, 80 * EXP, 0]) pico();
  if (mostrar_tampa) translate([0, 160 * EXP, 0]) tampa_pi();
  if (mostrar_fixadores && EXP == 0) fixadores_vis();
  if (EXP == 0) cabos();
}
// ======================= CORTE (seção "Por dentro" do site) =======================
// plano x = coluna dos parafusos do Pico (T188): corta a caixa, a coluna com inserto M2, o Pico W, a tampa
// e o clipe de trilho preso na aba do TS35; recorte na região da caixa e do trilho de sinais
XC = X_PI + PI_FUROS[0][0];
module recorte() intersection() { children(); translate([X_PI - 60, -PLACA[2] - 2, Z_T2 - 70]) cube([XC - (X_PI - 60), 80, 140]); }
module c8_corte() {
  color("#b8b4aa") recorte() placa(); color(C_ALU) recorte() trilho(Z_T2);
  color(C_OSSO) recorte() caixa_pi(); color("#cfc8b8") recorte() tampa_pi();
  color(C_PCB) recorte() pico();
  color(C_INOX) recorte() fixadores_vis();
}
if (vista == "corte") c8_corte(); else
if (PECA == "LISTA") { echo(LISTA = LISTA_PECAS); echo(FIX = FIXADORES()); echo(TRAVAS = []); echo(CABOS = [for (c = CABOS()) [c[0], c[1], c[2], c[3]]]); }
else if (PECA != "") { if (MONTADA) montada(PECA, INST); else peca(PECA); }
else c8_conjunto();
assert(X_FIM_RES < TR_X0 + TR_L, "a fonte reserva não cabe no trilho");
echo(str("C8: trilho de potência ocupa ", X_FIM_RES - TR_X0, " de ", TR_L, " mm · caixa do Pico ", CX[0], " × ", CX[1] + T_TAMPA, " × ", CX[2], " mm"));
