// c7.scad — AutoReefLab · C7 Câmeras do aquário · MODELO DETALHADO (rodada C7b, 05/12/2026)
// Substitui o rascunho ../cameras.scad (que continua lá; o mod_c7() dele agora chama c7_modelo() daqui).
// Este arquivo é UMA unidade; o aquário leva 2 iguais (no tubo do teto, em x = 3500 e 4400 da planta: 470 e 1370 mm da
// ponta esquerda do aquário de 1840).
//
// O QUE É (validado pelo usuário, V7): Raspberry Pi Camera Module 3 WIDE + Pi Zero 2 W numa caixa presa por abraçadeira
// no tubo de alumínio horizontal que pende do teto (o mesmo tubo da cena C9: eixo em y = −81, z = +36,4 deste quadro).
// Capuz preto com espuma EPDM até o vidro (mata o reflexo da sala). Cartão de cor (Calibrite ColorChecker Classic Nano)
// numa cápsula estanque por dentro do vidro, presa por ímãs através do vidro a um botão por fora. A luz do aquário tem
// horário fixo: as fotos são agendadas sempre na mesma hora, sem comandar a luz. O software descarta foto com vidro sujo
// pelo contraste do cartão. Tudo automático.
//
// SISTEMA DE COORDENADAS (o mesmo do rascunho, que a cena C9 usa): origem na face DE FORA do vidro, no eixo da lente;
// x ao longo do aquário, y para dentro do aquário (o vidro ocupa 0…VIDRO, a água fica em y > VIDRO), z para cima.
//
// CONVENÇÕES (as da torre e da C4/C6):
//   LISTA_PECAS = [nome, cópias, "impressa" | "comprada" | "ambiente" | "cabo"]
//   montada(n, k) = cópia k no lugar;  peca(n) = na orientação de impressão (sem suporte)
//   FIXADORES() = [grupo, p, d, Lp, cabeça "esc"|"pan", fim "ins"|"porca", tamanho "M2"|"M2.5"|"M3"]
//     p = centro da cabeça na face da peça, d = direção (para dentro), Lp = espessura apertada até o inserto/porca.
//   Cabos = hull() de duas esferas por trecho (CABOS() dá os pontos para o folga_cabos.py); o flat da câmera é uma fita.
// FONTES: ver LEIAME.md (links). Tudo que não tem fonte está marcado ESTIMADO.

$fn = 48;
// ======================= PAINEL (troque aqui ou com -D) =======================
vista = "montada";            // "montada" | "explodida" | "corte" (corte no plano x = 0, eixo da lente)
PECA = "";                     // "" = conjunto; nome de LISTA_PECAS = peça; "LISTA" = só os echos para os verificadores
MONTADA = false; INST = 0; MARCO = false;
mostrar_vidro = true; mostrar_tubo = true; mostrar_cabos = true; mostrar_fixadores = true; mostrar_tampa = true;

// ======================= INSTALAÇÃO =======================
VIDRO = 12;                    // vidro da frente (ESTIMADO: medir o aquário)
D_LENTE = 60;                  // ponta da lente até a face de fora do vidro
TUBO = 19.05; TUBO_PAREDE = 1.63;   // tubo de alumínio 6063-T6 3/4" × 16 SWG (RS PRO 304-8005: tamanho padrão)
TUBO_Y = -81; TUBO_Z = 36.4;   // eixo do tubo (o mesmo da cena C9)
ESPUMA = [10, 3];              // fita de espuma EPDM preta 10 × 3 adesiva (RS PRO 619-1720)

// ======================= ÓPTICA (Raspberry Pi, product brief do Camera Module 3) =======================
HFOV = 102; VFOV = 67; DFOV = 120;  // Wide: horizontal, vertical, diagonal
F_MM = 2.75; F_N = 2.2;             // distância focal e f/ (Wide)
PUPILA = F_MM / F_N;                // diâmetro da pupila de entrada = f / N = 1,25 mm (posição: na ponta da lente, ESTIMADO)
FOCO_MIN = 50;                      // Wide: foco de 5 cm ao infinito
N_VIDRO = 1.52; N_AGUA = 1.34; N_PMMA = 1.49;   // índices (vidro sodo-cálcico; água do mar 35 ‰; acrílico)
// distorção: 102 × 67 dá 109° na diagonal num quadro retilíneo; a Raspberry diz 120°. Para o capuz uso o quadro
// ESTICADO nos cantos (k = tan 60° / tan diag. retilínea) e, para o cartão, o retilíneo (os dois lados conservadores).
TX = tan(HFOV / 2); TZ = tan(VFOV / 2);
K_CANTO = tan(DFOV / 2) / sqrt(TX * TX + TZ * TZ);

// ======================= PEÇAS COMPRADAS: MEDIDAS DAS FONTES =======================
// Camera Module 3 Wide, desenho mecânico (camera-module-3-wide-mechanical-drawing.pdf): placa 25 × 23,862 × 1,12,
// furos Ø2,2 a 2,0 das bordas laterais, a 2,0 e 14,5 da borda de baixo (21 × 12,5); lente a 14,4 da borda de baixo, no
// meio; bloco do sensor 10,8 □; ponta da lente 8,3 à frente da placa e cano Ø6,95 × 4,07; conector do flat atrás da
// placa, na borda de cima, 5,71 de altura, profundidade total 12 (→ 2,58 atrás da placa). Largura do conector:
// ESTIMADO 16,5 (o flat de 15 vias tem 16). A câmera vai GIRADA 180° (conector para baixo, rumo à Zero); a imagem é
// desvirada no software (libcamera, transform 180).
CAM = [25, 23.862, 1.12]; CAM_LZ = 14.4; CAM_FX = 10.5; CAM_FZ = [2.0, 14.5];
CAM_BLOCO = [10.8, 8.3 - 4.07]; CAM_CANO = [6.95, 4.07]; CAM_CON = [16.5, 5.71, 12 - 8.3 - 1.12];
Y_PONTA = -D_LENTE; Y_PCB = Y_PONTA - 8.3; Y_PCB_T = Y_PCB - CAM[2];
// Pi Zero 2 W (raspberry-pi-zero-2-w-mechanical-drawing.pdf): 65 × 30, furos a 3,5 das bordas (58 × 23), mini HDMI a
// 12,4, USB a 41,4 e USB de energia a 54 da borda esquerda; conector da câmera (22 vias, 0,5 mm) na borda curta da
// direita; barra de 40 pinos (não soldada) centrada na borda de cima. Entrada 5 V 2,5 A (product brief).
// ESTIMADO: espessura 1,0; furo Ø2,75 (M2,5); conector da câmera 17 × 4,5 × 1,5; altura dos componentes.
ZERO = [65, 30, 1.0]; ZERO_F = 3.5; ZERO_FURO = 2.75;
// Pololu D24V22F5 (página do produto #2858): 17,8 × 17,8 × 8, furos Ø2,18 em cantos opostos, 13,21 entre si; entrada
// até 36 V, 5 V 2,5 A. ESTIMADO: placa 1,6 e a ordem dos pinos na borda.
REG = [17.8, 1.6, 8]; REG_F = 13.21;
// Cabo flat Arducam 15 → 22 vias, 38 mm (o curto do kit "Ribbon Cable Set 1.5″/2.87″/5.9″"); entra ~4 mm em cada
// conector (ESTIMADO) → 30 mm livres. Larguras 16 (15 vias × 1,0) e 11,5 (22 vias × 0,5, ESTIMADO).
FLAT = [38, 30, 16, 11.5, 0.3];
// Lapp SKINTOP ST-M 12 × 1,5 (datasheet Lapp): aperta 3,5–7, chave 15, comprimento 30, rosca 8; contraporca chave 17.
PRENSA12 = [12, 15, 30, 8, 17]; H_CONTRA = 5;
// Calibrite ColorChecker Classic Nano (tabela comparativa Calibrite): 24 × 40 mm; espessura 1 (X-Rite); área dos chips
// 22 × 36 (X-Rite).
CARTAO = [40, 24, 1]; CHIPS = [36, 22];
// Janela de acrílico cristal (PMMA) 2 mm, cortada 44 × 28 (chapa padrão; o corte é nosso).
JANELA = [44, 28, 2];
// Ímã de disco supermagnete S-20-05-N: Ø20 × 5 ±0,1, N42, niquelado, 12 g, 6,4 kg encostado. 2 na cápsula + 2 no botão.
IMA = [20, 5];
// Insertos de latão (ruthex): M3 furo Ø4,0 × 5,7; M2 Ø3,2 × 4,0; M2,5 Ø4,0 × 5,7 (os da C4/C6).
function d_ins(t) = t == "M2" ? 3.2 : 4.0;
function l_ins(t) = t == "M2" ? 4.0 : 5.7;
function d_passa(t) = t == "M2" ? 2.4 : t == "M2.5" ? 2.9 : 3.4;
function af_porca(t) = t == "M2" ? 4.0 : 5.5;      // ISO 4032: M2 chave 4 × 1,6; M3 chave 5,5 × 2,4
function h_porca(t) = t == "M2" ? 1.6 : 2.4;

// ======================= CAIXA (osso) =======================
PAR = 3; T_FR = 4;                       // paredes; parede da frente (encosta no capuz)
Y_FR = Y_PCB + 2;                         // face de dentro da frente: a placa da câmera apoia em 4 almofadas de 2
Y_CX_F = Y_FR + T_FR;                     // face de fora da frente (= costas do capuz) = −62,3
Y_CX_B = -80; T_TAMPA = 3;                // boca de trás da caixa (a tampa apoia aqui)
CX_X = 42; CX_Z = [-104, 18];             // metade da largura e altura (por dentro)
Z_TOPO = CX_Z[1] + PAR;                   // face de cima da caixa = 21
// Zero 2 W em pé, embaixo da câmera, conector da câmera para cima (flat reto de 38 mm); face de baixo para a frente
H_COL_Z = 4;                              // colunas da Zero
Y_Z0 = Y_FR - H_COL_Z;                    // face de baixo da Zero (−70,3)
Y_Z1 = Y_Z0 - ZERO[2];                    // face de cima (componentes, conector) (−71,3)
Z0_TOPO = -36;                            // borda de cima da Zero (borda do conector da câmera)
function zp(u, v) = [v - ZERO[1] / 2, Y_Z1, Z0_TOPO - ZERO[0] + u];   // ponto da Zero (u ao longo dos 65, v dos 30) na face de cima
ZERO_FUROS = [for (u = [ZERO_F, ZERO[0] - ZERO_F], v = [ZERO_F, ZERO[1] - ZERO_F]) zp(u, v)];
// barra de 40 pinos: pino 1 a u = 32,5 − 9,5 × 2,54, v = 26,5 − 1,27; pinos pares na fileira de fora (v = 27,77)
PINO2 = zp(32.5 - 9.5 * 2.54, 26.5 + 1.27); PINO6 = zp(32.5 - 7.5 * 2.54, 26.5 + 1.27);
// regulador ao lado da Zero
REG_C = [29, -84];                        // centro (x, z)
Y_R0 = Y_FR - 4;                          // face da placa (sobre ressaltos de 4)
REG_FUROS = [[REG_C[0] + REG_F / 2, REG_C[1] + REG_F / 2], [REG_C[0] - REG_F / 2, REG_C[1] - REG_F / 2]];   // cantos opostos (longe da fila de pinos)
REG_PINOS = [for (i = [0:3]) [REG_C[0] - REG[0] / 2 + 1.3, REG_C[1] + 7 - i * 2.54]];   // VIN, GND, GND, VOUT (ESTIMADO)
// colunas da tampa (6) e do capuz (4): as de cima servem às duas
COL_X = 38; COL_Z = [13.5, -40, -99.5]; CAPUZ_Z = [13.5, -13.5];
PRENSA_P = [30, -60];                     // prensa-cabo M12 na tampa de trás (x, z)
// abraçadeira (osso) em cima da caixa e presilha (tampa da abraçadeira)
ABR_Y = [-99, -63]; ABR_X = 15; ABR_FL = [15, 30]; ABR_FL_Y = [-78, -64]; ABR_FL_H = 4.5;
R_CANAL = TUBO / 2 + 0.25;
PRES_TOPO = TUBO_Z + 13.6;                // topo da presilha (50)
NERV = [[18.5, 27.5], [12.5, CX_Z[1]]];   // nervuras debaixo do teto que recebem os insertos da abraçadeira (x, z)

// ======================= CAPUZ (PETG preto) =======================
Y_HB = Y_CX_F; T_HB = 3; Y_HM = -ESPUMA[1];  // costas do capuz e boca (a espuma vai da boca ao vidro)
HB = [52, 22]; HM = [104, 63];            // metade (x, z) por fora: nas costas e na boca
T_CAPUZ = 2.4; Y_JOELHO = -11;           // parede; daqui até a boca a face de dentro fica reta (forma a aba de 10 da espuma)
function h_fora(y) = HB + (y - Y_HB) / (Y_HM - Y_HB) * (HM - HB);

// ======================= CARTÃO, CÁPSULA E BOTÃO =======================
CARTAO_C = [56.4, -27.4];                 // centro do cartão (x, z) no canto de baixo à direita do quadro
P_IMA = [[120, -21], [120, -50]];         // ímãs (x, z): fora do quadro e fora do capuz
Y_CAP0 = VIDRO; T_CAP = 7; T_CAP_T = 2.4; LABIO = 1.6;
Y_CAP1 = Y_CAP0 + T_CAP;                  // face de trás da cápsula (a tampa cola aqui)
Y_JAN = Y_CAP0 + LABIO;                   // janela de acrílico
Y_CARTAO = Y_JAN + JANELA[2] + 0.1;       // face do cartão
T_BOT = 7; T_BOT_T = 2.4;

// ======================= CORES (paleta A) =======================
C_OSSO = "#dcd6c8"; C_GRAFITE = "#2b2f2e"; C_PRETO = "#1c1d1f"; C_INOX = "#c0c6cc"; C_LATAO = "#c9a227";
C_NYLON = "#ece6d6"; C_ALU = "#b9bfc4"; C_PCB = "#2b2f2e"; C_CABO = "#161616"; C_DET = "#2f6f73";

// ======================= UTILIDADES =======================
module eixo(d) rotate([0, acos(d[2] / norm(d)), atan2(d[1], d[0])]) children();
module caixa_xyz(a, b) translate(a) cube(b - a);
module hex(af, h) cylinder(r = af / sqrt(3), h = h, $fn = 6);
module cabo(pts, d, cor = C_CABO) color(cor) for (i = [0:len(pts) - 2]) hull() { translate(pts[i]) sphere(d = d, $fn = 12); translate(pts[i + 1]) sphere(d = d, $fn = 12); }
module em_xz(y0, h) translate([0, y0, 0]) rotate([90, 0, 0]) linear_extrude(h) children();   // 2D (x, z) → de y0 até y0 − h
module ret_c(c, s) translate([c[0] - s[0] / 2, c[1] - s[1] / 2]) square(s);
function suave(P, r) = concat([P[0]], [for (i = [1:len(P) - 2]) each _canto(P[i - 1], P[i], P[i + 1], r)], [P[len(P) - 1]]);
function _canto(a, b, c, r) = let(d1 = (b - a) / norm(b - a), d2 = (c - b) / norm(c - b), r1 = min(r, norm(b - a) / 2), r2 = min(r, norm(c - b) / 2),
  p0 = b - d1 * r1, p2 = b + d2 * r2) [for (t = [0:0.2:1.001]) (1 - t) * (1 - t) * p0 + 2 * (1 - t) * t * b + t * t * p2];
function comp(P) = len(P) < 2 ? 0 : norm(P[1] - P[0]) + comp([for (i = [1:len(P) - 1]) P[i]]);

// ======================= FIXADORES =======================
// câmera: M2 de nylon pela face de trás da placa, porca M2 de nylon num rebaixo na face de fora da caixa (o capuz cobre)
F_CAM = [for (sx = [-1, 1], zf = CAM_FZ) ["camera-caixa (nylon M2)", [sx * CAM_FX, Y_PCB_T, -(zf - CAM_LZ)], [0, 1, 0], Y_CX_F - h_porca("M2") - 0.1 - Y_PCB_T, "pan", "porca", "M2"]];
F_ZERO = [for (p = ZERO_FUROS) ["zero-coluna (inox M2.5)", p, [0, 1, 0], ZERO[2], "pan", "ins", "M2.5"]];
F_REG = [for (p = REG_FUROS) ["regulador-caixa (nylon M2)", [p[0], Y_R0 - REG[1], p[1]], [0, 1, 0], REG[1], "pan", "ins", "M2"]];
F_CAPUZ = [for (sx = [-1, 1], z = CAPUZ_Z) ["capuz-caixa (inox M3)", [sx * COL_X, Y_HB + T_HB, z], [0, -1, 0], T_HB, "esc", "ins", "M3"]];
F_TAMPA = [for (sx = [-1, 1], z = COL_Z) ["tampa-caixa (inox M3)", [sx * COL_X, Y_CX_B - T_TAMPA, z], [0, 1, 0], T_TAMPA, "esc", "ins", "M3"]];
F_ABR = [for (sx = [-1, 1]) ["abraçadeira-caixa (inox M3)", [sx * (ABR_FL[0] + ABR_FL[1]) / 2, (ABR_FL_Y[0] + ABR_FL_Y[1]) / 2, Z_TOPO + ABR_FL_H], [0, 0, -1], ABR_FL_H, "pan", "ins", "M3"]];
Y_PRES = [TUBO_Y + R_CANAL + 4.2, TUBO_Y - R_CANAL - 4.2];
F_PRES = [for (sx = [-1, 1], y = Y_PRES) ["presilha-abraçadeira (inox M3)", [sx * 7.5, y, PRES_TOPO], [0, 0, -1], PRES_TOPO - TUBO_Z, "pan", "ins", "M3"]];
function FIXADORES() = concat(F_CAM, F_ZERO, F_REG, F_CAPUZ, F_TAMPA, F_ABR, F_PRES);

module furos_passa(L) for (f = L) translate(f[1]) eixo(f[2]) {
  translate([0, 0, -0.01]) cylinder(d = d_passa(f[6]), h = f[3] + 0.02, $fn = 16);
  if (f[4] == "esc") translate([0, 0, -0.01]) cylinder(d1 = 6.9, d2 = 3.4, h = 1.75, $fn = 24);
}
module furos_ins(L) for (f = L) translate(f[1]) eixo(f[2]) translate([0, 0, f[3] - 0.3]) cylinder(d = d_ins(f[6]), h = l_ins(f[6]) + 0.6, $fn = 20);
module furos_porca(L) for (f = L) translate(f[1]) eixo(f[2]) { translate([0, 0, f[3] - 0.01]) rotate(90) hex(af_porca(f[6]) + 0.3, h_porca(f[6]) + 0.2 + 1); cylinder(d = d_passa(f[6]), h = f[3] + 4, $fn = 16); }
module fixadores_vis() for (f = FIXADORES()) let(m = f[6], dc = m == "M2" ? 4 : m == "M2.5" ? 5 : 5.6, nyl = len(search("nylon", f[0])) > 0)
  color(nyl ? C_NYLON : C_INOX) translate(f[1]) eixo(f[2]) {
    if (f[4] == "esc") cylinder(d1 = 6.6, d2 = 3, h = 1.7, $fn = 16); else translate([0, 0, -(m == "M3" ? 2.4 : 1.4)]) cylinder(d = dc, h = m == "M3" ? 2.4 : 1.4, $fn = 16);
    cylinder(d = d_passa(m) - 0.5, h = f[3] + (f[5] == "ins" ? l_ins(m) : h_porca(m)) - 0.3, $fn = 12);
    if (f[5] == "ins") color(C_LATAO) translate([0, 0, f[3]]) difference() { cylinder(d = d_ins(m) + 0.4, h = l_ins(m), $fn = 16); translate([0, 0, -1]) cylinder(d = d_passa(m) - 0.4, h = 9, $fn = 12); }
    else color(C_NYLON) translate([0, 0, f[3]]) rotate(90) hex(af_porca(m), h_porca(m));
  }

// ======================= AMBIENTE =======================
module vidro() caixa_xyz([-300, 0, -260], [300, VIDRO, 140]);
TUBO_L = 320;                  // trecho desenhado (o tubo real corre a frente do aquário)
module tubo() color(C_ALU) translate([-TUBO_L / 2, TUBO_Y, TUBO_Z]) rotate([0, 90, 0]) difference() { cylinder(d = TUBO, h = TUBO_L); translate([0, 0, -1]) cylinder(d = TUBO - 2 * TUBO_PAREDE, h = TUBO_L + 2); }

// ======================= 1. CAIXA =======================
// Bandeja: frente (encosta no capuz) + 4 paredes, aberta atrás (a tampa fecha). Impressa de FRENTE NA MESA.
module perfil_cx(off) translate([-CX_X, CX_Z[0]]) offset(r = off) square([2 * CX_X, CX_Z[1] - CX_Z[0]]);
module caixa() difference() {
  union() {
    difference() { em_xz(Y_CX_F, Y_CX_F - Y_CX_B) perfil_cx(PAR); em_xz(Y_FR, Y_FR - Y_CX_B + 1) perfil_cx(0); }
    // almofadas da câmera (Ø4,7: cabem no anel Ø4,75 livre de componentes da placa)
    for (f = F_CAM) translate([f[1][0], Y_FR + 0.01, f[1][2]]) rotate([90, 0, 0]) cylinder(d = 4.7, h = Y_FR - Y_PCB + 0.01, $fn = 24);
    // colunas da Zero, ressaltos do regulador
    for (p = ZERO_FUROS) translate([p[0], Y_FR + 0.01, p[2]]) rotate([90, 0, 0]) cylinder(d = 8.2, h = H_COL_Z + 0.01, $fn = 32);
    for (p = REG_FUROS) translate([p[0], Y_FR + 0.01, p[1]]) rotate([90, 0, 0]) cylinder(d = 7.4, h = Y_FR - Y_R0 + 0.01, $fn = 32);
    // colunas da tampa (do fundo até a boca) e ressaltos de baixo do capuz
    for (sx = [-1, 1], z = COL_Z) translate([sx * COL_X, Y_FR + 0.01, z]) rotate([90, 0, 0]) cylinder(d = 8.4, h = Y_FR - Y_CX_B + 0.01, $fn = 32);
    for (sx = [-1, 1]) translate([sx * COL_X, Y_FR + 0.01, CAPUZ_Z[1]]) rotate([90, 0, 0]) cylinder(d = 8.4, h = 4.01, $fn = 32);
    // nervuras do teto (insertos da abraçadeira)
    for (sx = [-1, 1]) translate([0, 0, 0]) mirror([sx < 0 ? 1 : 0, 0, 0]) caixa_xyz([NERV[0][0], Y_CX_B, NERV[1][0]], [NERV[0][1], Y_FR + 0.01, NERV[1][1] + 0.01]);
  }
  // janela do bloco do sensor (10,8 □) e do cano
  translate([0, Y_CX_F + 0.01, 0]) rotate([90, 0, 0]) translate([-5.8, -5.8, 0]) cube([11.6, 11.6, T_FR + 0.03]);
  furos_porca(F_CAM); furos_ins(F_ZERO); furos_ins(F_REG); furos_ins(F_CAPUZ); furos_ins(F_TAMPA); furos_ins(F_ABR);
}
// tampa de trás: escareados M3, canal do cordão de silicone Ø2 sobre a parede, furo do prensa-cabo M12
module tampa_caixa() difference() {
  em_xz(Y_CX_B, T_TAMPA) perfil_cx(PAR);
  em_xz(Y_CX_B + 0.01, 1.6) difference() { perfil_cx(PAR - 0.5); perfil_cx(0.5); }
  furos_passa(F_TAMPA);
  translate([PRENSA_P[0], Y_CX_B + 1, PRENSA_P[1]]) rotate([90, 0, 0]) cylinder(d = PRENSA12[0] + 0.3, h = T_TAMPA + 2);
  // título no meio, acima do prensa (T99: em x −12, z −60 ele ia de x −45,3 a 20,9: passava da borda da tampa e quase tocava o furo do prensa)
  translate([0, Y_CX_B - T_TAMPA - 0.01, -25]) rotate([-90, 0, 0]) linear_extrude(0.6) mirror([0, 1, 0]) text("AutoReefLab · C7", size = 6, halign = "center", valign = "center");
}
module cordao() color(C_GRAFITE) em_xz(Y_CX_B + 0.01 - 0.01, 1.58) difference() { perfil_cx(PAR - 0.55); perfil_cx(0.55); }

// ======================= 2. CAPUZ =======================
module laje(h, y, t = 0.01) translate([-h[0], y, -h[1]]) cube([2 * h[0], t, 2 * h[1]]);
module capuz() difference() {
  hull() { laje(HB, Y_HB); laje(HM, Y_HM - 0.01); }
  hull() { laje(h_fora(Y_HB + T_HB) - [T_CAPUZ + 0.4, T_CAPUZ + 0.2], Y_HB + T_HB); laje(h_fora(Y_JOELHO) - [T_CAPUZ + 0.4, T_CAPUZ + 0.2], Y_JOELHO); }
  hull() { laje(h_fora(Y_JOELHO) - [T_CAPUZ + 0.4, T_CAPUZ + 0.2], Y_JOELHO); laje(HM - [ESPUMA[0], ESPUMA[0]], Y_HM + 1); }
  // furo da lente e alívio das pontas dos parafusos M2 da câmera
  translate([0, Y_HB - 0.01, 0]) rotate([-90, 0, 0]) cylinder(d = 14, h = T_HB + 0.02);
  for (f = F_CAM) translate([f[1][0], Y_HB - 0.01, f[1][2]]) rotate([-90, 0, 0]) cylinder(d = 3.2, h = 1.6, $fn = 16);
  furos_passa(F_CAPUZ);
}
module espuma() color("#111") translate([0, Y_HM, 0]) rotate([-90, 0, 0]) linear_extrude(ESPUMA[1]) difference() { square([2 * HM[0], 2 * HM[1]], center = true); square([2 * (HM[0] - ESPUMA[0]), 2 * (HM[1] - ESPUMA[0])], center = true); }

// ======================= 3. ABRAÇADEIRA E PRESILHA =======================
// Base em cima da caixa (2 abas com M3 nos insertos das nervuras do teto) com o canal de baixo do tubo; a presilha fecha
// por cima com 4 M3 nos insertos da base (fica 1 mm de folga entre as duas: é o aperto no tubo).
module canal() translate([-50, TUBO_Y, TUBO_Z]) rotate([0, 90, 0]) cylinder(r = R_CANAL, h = 100, $fn = 64);
module abracadeira() difference() {
  union() {
    caixa_xyz([-ABR_X, ABR_Y[0], Z_TOPO], [ABR_X, ABR_Y[1], TUBO_Z]);
    for (sx = [-1, 1]) mirror([sx < 0 ? 1 : 0, 0, 0]) caixa_xyz([ABR_FL[0] - 0.01, ABR_FL_Y[0], Z_TOPO], [ABR_FL[1], ABR_FL_Y[1], Z_TOPO + ABR_FL_H]);
  }
  canal(); furos_passa(F_ABR); furos_ins(F_PRES);
}
module presilha() difference() {
  caixa_xyz([-ABR_X, ABR_Y[0], TUBO_Z + 1], [ABR_X, ABR_Y[1], PRES_TOPO]);
  canal(); furos_passa(F_PRES);
}

// ======================= 4. CÁPSULA DO CARTÃO (PETG preto, dentro da água) E BOTÃO (osso, por fora) =======================
// Cápsula: janela de acrílico colada por dentro, cartão seco atrás dela, 2 ímãs em bolsos; a tampa fecha tudo, colada
// com silicone de aquário (sem metal na água; para trocar o cartão, corta-se o silicone e imprime-se outra tampa).
// O lábio de 1,6 encosta no vidro; a abertura deixa ver os chips do cartão.
SEDE = [JANELA[0] + 0.4, JANELA[1] + 0.4];
module perfil_capsula(off) hull() { offset(r = off) ret_c(CARTAO_C, SEDE); for (p = P_IMA) translate(p) circle(d = IMA[0] + 0.4 + 2 * off, $fn = 64); }
module perfil_botao(off) hull() for (p = P_IMA) translate(p) circle(d = IMA[0] + 0.4 + 2 * off, $fn = 64);
module em_xz_mais(y0, h) translate([0, y0, 0]) rotate([-90, 0, 0]) mirror([0, 1, 0]) linear_extrude(h) children();   // 2D (x, z) → de y0 até y0 + h
module capsula() difference() {
  em_xz_mais(Y_CAP0, T_CAP) perfil_capsula(3);
  hull() { em_xz_mais(Y_CAP0 - 0.01, 0.01) ret_c(CARTAO_C, CHIPS + [2 + 2 * LABIO, 2 * LABIO]); em_xz_mais(Y_JAN, 0.01) ret_c(CARTAO_C, CHIPS + [2, 0]); }   // abertura 38 × 22 com chanfro de 45° para o vidro: o lábio não faz sombra nos 36 × 20 de chips que a câmera lê
  em_xz_mais(Y_JAN, JANELA[2] + 0.1) ret_c(CARTAO_C, SEDE);                               // sede da janela
  em_xz_mais(Y_CARTAO - 0.01, Y_CAP1 - Y_CARTAO + 0.02) ret_c(CARTAO_C, [CARTAO[0] + 0.6, CARTAO[1] + 0.6]);
  for (p = P_IMA) em_xz_mais(Y_JAN, T_CAP - LABIO + 0.01) translate(p) circle(d = IMA[0] + 0.4, $fn = 64);
}
module tampa_capsula() union() {
  em_xz_mais(Y_CAP1, T_CAP_T) perfil_capsula(3);
  em_xz_mais(Y_CARTAO + CARTAO[2] + 0.1, Y_CAP1 - Y_CARTAO - CARTAO[2] - 0.1 + 0.01) ret_c(CARTAO_C, [CARTAO[0] - 2, CARTAO[1] - 2]);   // calço do cartão
}
module botao() difference() {
  em_xz(0, T_BOT) perfil_botao(3);
  for (p = P_IMA) em_xz(-LABIO, T_BOT - LABIO + 0.01) translate(p) circle(d = IMA[0] + 0.4, $fn = 64);
}
module tampa_botao() em_xz(-T_BOT, T_BOT_T) perfil_botao(3);
module ima(k) color(C_INOX) let(p = P_IMA[k % 2], y0 = k < 2 ? Y_JAN + 0.05 : -LABIO - 0.05 - IMA[1]) translate([p[0], y0, p[1]]) rotate([-90, 0, 0]) cylinder(d = IMA[0], h = IMA[1], $fn = 64);
module janela() color("#cfe8ee", 0.6) em_xz_mais(Y_JAN + 0.05, JANELA[2] - 0.05) ret_c(CARTAO_C, [JANELA[0], JANELA[1]]);
module cartao() em_xz_mais(Y_CARTAO, CARTAO[2]) {
  color(C_GRAFITE) ret_c(CARTAO_C, [CARTAO[0], CARTAO[1]]);
}
module cartao_chips() let(c = ["#735244", "#c29682", "#627a9d", "#576c43", "#8580b1", "#67bdaa", "#d67e2c", "#505ba6", "#c15a63", "#5e3c6c", "#9dbc40", "#e0a32e",
  "#383d96", "#469449", "#af363c", "#e7c71f", "#bb5695", "#0885a1", "#f3f3f2", "#c8c8c8", "#a0a0a0", "#7a7a79", "#555555", "#343434"])
  for (i = [0:5], j = [0:3]) color(c[j * 6 + i]) translate([CARTAO_C[0] - CHIPS[0] / 2 + 0.4 + i * 6, Y_CARTAO - 0.02, CARTAO_C[1] + CHIPS[1] / 2 - 0.4 - (j + 1) * 5.5 + 0.6]) cube([5.2, 0.02, 4.7]);

// ======================= COMPRADAS =======================
// câmera: desenhada como no desenho (conector em cima) e girada 180° em volta de y
module camera() rotate([0, 180, 0]) {
  color(C_PCB) difference() {
    translate([-CAM[0] / 2, Y_PCB_T, -CAM_LZ]) cube([CAM[0], CAM[2], CAM[1]]);
    for (sx = [-1, 1], zf = CAM_FZ) translate([sx * CAM_FX, Y_PCB_T - 1, zf - CAM_LZ]) rotate([-90, 0, 0]) cylinder(d = 2.2, h = 4, $fn = 16);
  }
  color("#111") translate([-CAM_BLOCO[0] / 2, Y_PCB - 0.01, -CAM_BLOCO[0] / 2]) cube([CAM_BLOCO[0], CAM_BLOCO[1] + 0.01, CAM_BLOCO[0]]);
  color("#111") translate([0, Y_PCB + CAM_BLOCO[1] - 0.01, 0]) rotate([-90, 0, 0]) cylinder(d = CAM_CANO[0], h = CAM_CANO[1] + 0.01);
  color("#555") translate([0, Y_PONTA - 0.2, 0]) rotate([-90, 0, 0]) cylinder(d = 3.4, h = 0.2);
  color("#e8e2c8") translate([-CAM_CON[0] / 2, Y_PCB_T - CAM_CON[2], CAM[1] - CAM_LZ - CAM_CON[1]]) cube([CAM_CON[0], CAM_CON[2] + 0.01, CAM_CON[1]]);
}
module zero() {
  color(C_PCB) difference() {
    translate([-ZERO[1] / 2, Y_Z1, Z0_TOPO - ZERO[0]]) cube([ZERO[1], ZERO[2], ZERO[0]]);
    for (p = ZERO_FUROS) translate(p + [0, -1, 0]) rotate([-90, 0, 0]) cylinder(d = ZERO_FURO, h = 4, $fn = 16);
    for (p = [PINO2, PINO6]) translate(p + [0, -1, 0]) rotate([-90, 0, 0]) cylinder(d = 1.0, h = 4, $fn = 12);
  }
  // componentes na face de cima (ESTIMADO): SiP, conector da câmera, mini HDMI, 2 micro USB, microSD
  color("#222") translate(zp(32.5 - 7, 8) + [-0, -1.3, 0]) cube([14, 1.3, 14]);
  color("#e8e2c8") translate(zp(ZERO[0] - 4.5, 6.5) + [0, -1.5, 0]) cube([17, 1.5, 4.5]);
  for (u = [[12.4, 11.2, 3.2], [41.4, 8, 2.6], [54, 8, 2.6]]) color("#9aa0a6") translate(zp(u[0] - u[1] / 2, -0.8) + [0, -u[2], 0]) cube([6, u[2], u[1]]);
  color("#9aa0a6") translate(zp(-1.5, 9) + [0, -1.3, 0]) cube([12, 1.3, 12]);
}
module regulador() {
  color("#1d4fa0") difference() {
    translate([REG_C[0] - REG[0] / 2, Y_R0 - REG[1], REG_C[1] - REG[0] / 2]) cube([REG[0], REG[1], REG[0]]);
    for (p = REG_FUROS) translate([p[0], Y_R0 - 3, p[1]]) rotate([-90, 0, 0]) cylinder(d = 2.18, h = 6, $fn = 16);
  }
  color("#333") translate([REG_C[0] - 4.5, Y_R0 - REG[2], REG_C[1] - 4.5]) cube([9, REG[2] - REG[1] + 0.01, 9]);   // indutor e CI no meio (ESTIMADO); os furos ficam livres para a cabeça
}
// prensa-cabo M12 na tampa: rosca atravessa a tampa (3) e sobra 5 dentro; contraporca por dentro; corpo e cúpula por fora
module prensa_m12() translate([PRENSA_P[0], Y_CX_B - T_TAMPA, PRENSA_P[1]]) rotate([-90, 0, 0]) color("#7d848a") difference() {
  union() {
    cylinder(d = PRENSA12[0], h = PRENSA12[3]);
    translate([0, 0, T_TAMPA]) rotate(30) hex(PRENSA12[4], H_CONTRA);
    translate([0, 0, -6]) hex(PRENSA12[1], 6);
    translate([0, 0, -(PRENSA12[2] - PRENSA12[3])]) cylinder(d1 = PRENSA12[1] * 0.55, d2 = PRENSA12[1] * 1.05, h = PRENSA12[2] - PRENSA12[3] - 6);
  }
  translate([0, 0, -50]) cylinder(d = 5.1, h = 100, $fn = 24);
  translate([0, 0, -(PRENSA12[2] - PRENSA12[3]) + 6]) cylinder(d = PRENSA12[0] * 0.68, h = 100);
}

// ======================= CABOS =======================
// flat: sai do conector da câmera (borda de baixo, a 9,46 do eixo), desce com uma barriga para trás e entra no
// conector da Zero (borda de cima). Fita no plano x-z.
Z_CON_CAM = -(CAM[1] - CAM_LZ);
Y_FLAT_CAM = Y_PCB_T - CAM_CON[2] / 2;
Y_FLAT_ZERO = Y_Z1 - 0.75;
FLAT_PTS = [[0, Y_FLAT_CAM, Z_CON_CAM - 0.05], [0, Y_FLAT_CAM, Z_CON_CAM - 3], [0, Y_FLAT_CAM - 3.2, Z_CON_CAM - 8.5], [0, Y_FLAT_CAM - 3.2, Z_CON_CAM - 15],
  [0, Y_FLAT_ZERO, Z0_TOPO + 4], [0, Y_FLAT_ZERO, Z0_TOPO + 0.05]];
module flat() color("#c8b26a") for (i = [0:len(FLAT_PTS) - 2]) hull() for (p = [FLAT_PTS[i], FLAT_PTS[i + 1]])
  let(w = p[2] > Z0_TOPO + 8 ? FLAT[2] : FLAT[3]) translate(p - [w / 2, FLAT[4] / 2, 0]) cube([w, FLAT[4], 0.01]);
// 24 V: do teto pelo tubo, desce atrás, faz o laço de gotejamento e sobe ao prensa-cabo da tampa; dentro vira um par
// (VIN, GND) até o regulador. 5 V e GND do regulador aos pinos 2 e 6 da Zero (soldados direto, sem barra).
Y_PR_FORA = Y_CX_B - T_TAMPA - (PRENSA12[2] - PRENSA12[3]);
C24_FORA = suave([[160, -118, TUBO_Z], [55, -118, TUBO_Z], [55, -118, -140], [PRENSA_P[0], -118, -140], [PRENSA_P[0], -118, PRENSA_P[1] - 12],
  [PRENSA_P[0], Y_PR_FORA - 9, PRENSA_P[1]], [PRENSA_P[0], Y_PR_FORA - 3, PRENSA_P[1]], [PRENSA_P[0], Y_CX_B - T_TAMPA + PRENSA12[3] + 1.5, PRENSA_P[1]]], 10);
C24_PAR = suave([[PRENSA_P[0], Y_CX_B + 5.5, PRENSA_P[1]], [PRENSA_P[0], -73, PRENSA_P[1]], [18.6, -73.5, PRENSA_P[1] - 6], [18.6, -74.5, REG_PINOS[0][1]],
  [REG_PINOS[0][0], Y_R0 - REG[1] - 1.7, REG_PINOS[0][1] - 1.2]], 4);
C5V = suave([[REG_PINOS[3][0], Y_R0 - REG[1] - 1.5, REG_PINOS[3][1]], [REG_PINOS[3][0], -75, REG_PINOS[3][1]], [PINO2[0], -75, PINO2[2]], [PINO2[0], Y_Z1 - 1.2, PINO2[2]]], 3);
CGND = suave([[REG_PINOS[2][0], Y_R0 - REG[1] - 1.5, REG_PINOS[2][1]], [REG_PINOS[2][0], -77.6, REG_PINOS[2][1]], [PINO6[0], -77.6, PINO6[2]], [PINO6[0], Y_Z1 - 1.2, PINO6[2]]], 3);
// [nome, Ø, pontos, limite]: limite > 0 = cabo comprado (caminho ≤ limite − 40); 0 = cortado na medida;
// < 0 = flat de comprimento fixo |limite| livre (caminho entre 0,85 e 1,0 × |limite|)
function CABOS() = [["flat da câmera (Arducam 38 mm)", FLAT[2], FLAT_PTS, -FLAT[1]], ["cabo 24 V (2 × 0,5 mm², Ø5 ESTIMADO)", 5, C24_FORA, 0],
  ["cabo 24 V (2 × 0,5 mm², Ø5 ESTIMADO)", 3.2, C24_PAR, 0], ["fio 5 V (22 AWG, Ø1,6 ESTIMADO)", 1.6, C5V, 0], ["fio GND (22 AWG, Ø1,6 ESTIMADO)", 1.6, CGND, 0]];
module cabos() { flat(); for (c = [for (i = [1:len(CABOS()) - 1]) CABOS()[i]]) cabo(c[2], c[1], c[1] <= 1.6 ? (c[0][4] == "5" ? "#c0392b" : "#222") : C_CABO); }

// ======================= LISTA DE PEÇAS, MONTADA, PEÇA =======================
LISTA_PECAS = [
  ["vidro", 1, "ambiente"], ["tubo", 1, "ambiente"],
  ["caixa", 1, "impressa"], ["tampa_caixa", 1, "impressa"], ["capuz", 1, "impressa"], ["abracadeira", 1, "impressa"], ["presilha", 1, "impressa"],
  ["capsula", 1, "impressa"], ["tampa_capsula", 1, "impressa"], ["botao", 1, "impressa"], ["tampa_botao", 1, "impressa"],
  ["camera", 1, "comprada"], ["zero", 1, "comprada"], ["regulador", 1, "comprada"], ["prensa_m12", 1, "comprada"], ["espuma", 1, "comprada"],
  ["cordao", 1, "comprada"], ["janela", 1, "comprada"], ["cartao", 1, "comprada"], ["ima", 4, "comprada"],
  ["cabos", 1, "cabo"]];
module montada(n, k = 0) {
  if (MARCO) { cube(1); translate([100, 0, 0]) cube(2); translate([0, 100, 0]) cube(3); translate([0, 0, 100]) cube(4); } else
  if (n == "vidro") vidro();
  else if (n == "tubo") tubo();
  else if (n == "caixa") caixa();
  else if (n == "tampa_caixa") tampa_caixa();
  else if (n == "capuz") capuz();
  else if (n == "abracadeira") abracadeira();
  else if (n == "presilha") presilha();
  else if (n == "capsula") capsula();
  else if (n == "tampa_capsula") tampa_capsula();
  else if (n == "botao") botao();
  else if (n == "tampa_botao") tampa_botao();
  else if (n == "camera") camera();
  else if (n == "zero") zero();
  else if (n == "regulador") regulador();
  else if (n == "prensa_m12") prensa_m12();
  else if (n == "espuma") espuma();
  else if (n == "cordao") cordao();
  else if (n == "janela") janela();
  else if (n == "cartao") cartao();
  else if (n == "ima") ima(k);
  else if (n == "cabos") cabos();
}
// para imprimir: na mesa (z = 0), sem suporte
module peca(n) {
  if (n == "caixa") translate([0, 0, Y_CX_F]) rotate([-90, 0, 0]) montada(n);              // frente na mesa, boca para cima
  else if (n == "tampa_caixa") translate([0, 0, -(Y_CX_B - T_TAMPA)]) rotate([90, 0, 0]) montada(n);   // face de fora na mesa
  else if (n == "capuz") translate([0, 0, -Y_HB]) rotate([90, 0, 0]) montada(n);            // costas na mesa, boca para cima
  else if (n == "abracadeira") translate([0, 0, -Z_TOPO]) montada(n);                        // fundo na mesa, canal para cima
  else if (n == "presilha") translate([0, 0, PRES_TOPO]) rotate([180, 0, 0]) montada(n);    // topo na mesa, canal para cima
  else if (n == "capsula") translate([0, 0, -Y_CAP0]) rotate([90, 0, 0]) montada(n);        // face do vidro na mesa
  else if (n == "tampa_capsula") translate([0, 0, Y_CAP1 + T_CAP_T]) rotate([-90, 0, 0]) montada(n);   // face de fora na mesa, calço para cima
  else if (n == "botao") rotate([-90, 0, 0]) montada(n);                                     // face do vidro na mesa
  else if (n == "tampa_botao") translate([0, 0, T_BOT + T_BOT_T]) rotate([90, 0, 0]) montada(n);
}

// ======================= CONJUNTO =======================
EXP = vista == "explodida" ? 1 : 0;
module c7_unidade() {
  translate([0, -60 * EXP, 0]) {
    color(C_OSSO) caixa();
    translate([0, -25 * EXP, 0]) { camera(); }
    translate([0, -45 * EXP, 0]) { zero(); regulador(); }
    if (mostrar_tampa) translate([0, -110 * EXP, 0]) { color(C_OSSO) tampa_caixa(); cordao(); prensa_m12(); }
    translate([0, 0, 40 * EXP]) color(C_OSSO) abracadeira();
    translate([0, 0, 80 * EXP]) color(C_OSSO) presilha();
  }
  translate([0, -10 * EXP, 0]) { color(C_PRETO) capuz(); translate([0, 12 * EXP, 0]) espuma(); }
  translate([0, 40 * EXP, 0]) {
    color(C_PRETO) capsula(); translate([0, 20 * EXP, 0]) color(C_PRETO) tampa_capsula();
    translate([0, -15 * EXP, 0]) janela(); translate([0, 8 * EXP, 0]) { cartao(); cartao_chips(); }
    translate([0, 12 * EXP, 0]) { ima(0); ima(1); }
  }
  translate([0, -30 * EXP, 0]) { color(C_OSSO) botao(); translate([0, -15 * EXP, 0]) color(C_OSSO) tampa_botao(); translate([0, -8 * EXP, 0]) { ima(2); ima(3); } }
  if (mostrar_cabos && EXP == 0) cabos();
  if (mostrar_fixadores && EXP == 0) fixadores_vis();
}
module c7_conjunto() {
  c7_unidade();
  if (mostrar_tubo) tubo();
  if (mostrar_vidro) color("#bfe3ea", 0.3) vidro();
}
// corte no plano x = 0 (eixo da lente), com o campo vertical desenhado
module meia() intersection() { children(); translate([-400, -400, -400]) cube([400, 800, 800]); }
module c7_corte() {
  color(C_OSSO) meia() caixa(); color(C_OSSO) meia() tampa_caixa(); meia() camera(); meia() zero(); meia() flat();
  color(C_OSSO) meia() abracadeira(); color(C_OSSO) meia() presilha(); meia() tubo();
  color(C_PRETO) meia() capuz(); meia() espuma(); meia() fixadores_vis();
  color("#bfe3ea", 0.35) meia() intersection() { vidro(); translate([-300, -1, -130]) cube([600, 50, 210]); }
  // campo vertical (67°) até o vidro e, refratado, na água
  for (s = [-1, 1]) color("#e0a32e") {
    a = [0, Y_PONTA, 0]; b = [0, 0, s * D_LENTE * TZ];
    tg = sin(VFOV / 2) / N_VIDRO / sqrt(1 - pow(sin(VFOV / 2) / N_VIDRO, 2)); c = b + [0, VIDRO, s * VIDRO * tg];
    tw = sin(VFOV / 2) / N_AGUA / sqrt(1 - pow(sin(VFOV / 2) / N_AGUA, 2)); d = c + [0, 70, s * 70 * tw];
    for (q = [[a, b], [b, c], [c, d]]) hull() { translate(q[0]) sphere(d = 0.8, $fn = 8); translate(q[1]) sphere(d = 0.8, $fn = 8); }
  }
}
module c7_modelo() c7_unidade();   // ponto de entrada da cena C9 (sem vidro e sem tubo: a cena tem os dela)

// ======================= CONFERÊNCIAS E ECHOS =======================
// quadro (meia largura, meia altura) a uma distância dw dentro da água, a partir da face de dentro do vidro
function _tr(t, n) = let(s = sin(atan(t)) / n) s / sqrt(1 - s * s);
function quadro(dw) = [D_LENTE * TX + VIDRO * _tr(TX, N_VIDRO) + dw * _tr(TX, N_AGUA), D_LENTE * TZ + VIDRO * _tr(TZ, N_VIDRO) + dw * _tr(TZ, N_AGUA)];
AQ = [1840, 500, 12];                     // aquário: largura, fundo (por fora), vidro dos fundos (ESTIMADO 12)
X_CAMS = [470, 1370];                     // eixo das 2 câmeras a partir da ponta esquerda (cena C9: 3500 e 4400 − 3030)
FUNDO_AGUA = AQ[1] - VIDRO - AQ[2];       // 476: da face de dentro do vidro da frente à do vidro de trás
CONTA = [for (d = [0, 250, FUNDO_AGUA]) let(q = quadro(d), cob = min(AQ[0] - 2 * VIDRO, max(0, min(X_CAMS[0] + q[0], AQ[0] - VIDRO) - max(X_CAMS[0] - q[0], VIDRO)) +
  max(0, min(X_CAMS[1] + q[0], AQ[0] - VIDRO) - max(X_CAMS[1] - q[0], VIDRO)) - max(0, min(X_CAMS[0] + q[0], AQ[0] - VIDRO) - max(X_CAMS[1] - q[0], VIDRO))))
  [d, round(2 * q[0]), round(2 * q[1]), round(cob), round(100 * cob / (AQ[0] - 2 * VIDRO))]];
// cartão: retângulo visível (a abertura) no plano do cartão; peças opacas para o teste do campo
ABERTURA = [CARTAO_C[0] - CHIPS[0] / 2, CARTAO_C[1] - (CHIPS[1] - 2) / 2, CARTAO_C[0] + CHIPS[0] / 2, CARTAO_C[1] + (CHIPS[1] - 2) / 2];
if (PECA == "LISTA") {
  echo(LISTA = LISTA_PECAS); echo(FIX = FIXADORES()); echo(TRAVAS = []);
  echo(CABOS = [for (c = CABOS()) [c[0], c[1], c[2], c[3]]]);
  echo(CAMPO = [[0, Y_PONTA, 0], PUPILA, HFOV, VFOV, DFOV, D_LENTE, VIDRO, [N_VIDRO, N_AGUA, N_PMMA], LABIO, JANELA[2], Y_CARTAO, ABERTURA, Y_HM, X_CAMS, AQ, FUNDO_AGUA, CONTA, FOCO_MIN]);
} else if (PECA != "") { if (MONTADA) montada(PECA, INST); else peca(PECA); }
else if (vista == "corte") c7_corte();
else c7_conjunto();

echo(str("C7: quadro no vidro de dentro ", CONTA[0][1], " × ", CONTA[0][2], " · a 250 mm ", CONTA[1][1], " × ", CONTA[1][2], " · no fundo ", CONTA[2][1], " × ", CONTA[2][2],
  " · 2 câmeras cobrem ", CONTA[1][4], " % a 250 mm e ", CONTA[2][4], " % no fundo"));
