// c6.scad — AutoReefLab · C6 Fluorímetro + C10 minis próprias · MODELO DETALHADO (rodada C6b, 05/12/2026)
// Substitui o rascunho ../fluorescencia.scad (que continua lá; o mod_c6() dele agora chama c6_modelo() daqui).
//
// O QUE MEDE: AMÔNIA pelo método OPA (excitação ~365 nm, emissão ~420 nm; Holmes et al. 1999, doi 10.1139/f99-128) e
// CLOROFILA a in vivo (excitação ~436 nm, emissão ~680 nm; Welschmeyer 1994). 100 % automático.
//
// DECISÕES DO USUÁRIO (validadas 05/12): 5 minis DC (mini8, as mesmas das torres): AMOSTRA (puxa do sump por PTFE 1/16"
// × 0,8 mm), OPA, PADRÃO de amônio, RO (enxágue e branco), DESCARTE. Frascos âmbar Boston no módulo: OPA 60 mL,
// padrão 30 mL, RO 60 mL (frasco() de monitor-diy/frascos.scad). Referência SÓLIDA fluorescente FIXA num encaixe da
// câmara, para conferir sozinho a clorofila e a deriva do LED/detector. Materiais seguros para recife.
//
// ÓPTICA (um plano só, à altura Z = 15 mm da cubeta, a cota "Z" da Hellma):
//   +x  LED UV 365 (Roithner XSL-365-5E) atrás do filtro de excitação 365/10 (Edmund #65-069)
//   −x  LED azul 437 (Roithner LED430-01) atrás do filtro de excitação 440/10 (Edmund #88-567)
//   +y  OPT101 atrás do filtro de emissão 420/10 (Edmund, página 19732): canal OPA (amônia)
//   −y  OPT101 atrás do passa-longa RG665 (Edmund #54-659): canal da clorofila
//   Cada detector está a 90° dos dois LEDs. Os LEDs se olham, mas cada um está atrás de um passa-banda OD4 que corta a
//   luz do outro (365 não passa no 440/10 e vice-versa); o reflexo volta pelo eixo, longe dos detectores.
//   REFERÊNCIA: esfera de RUBI Ø3,0 (Edmund #43-645, Cr:Al2O3) num poço vertical no quadrante (−x, −y). Dois furinhos
//   Ø1,0 a ligam à abertura do LED azul e à abertura do detector da clorofila: com o LED azul aceso o rubi emite em
//   694 nm (linha R do rubi), que passa no RG665 e soma um sinal FIXO à leitura. Na leitura do branco (cubeta com RO), a
//   cada ciclo, esse sinal confere o canal da clorofila e a deriva do LED + filtro + detector + ADS1220. Não se mexe.
//   O canal OPA é calibrado sozinho pelo padrão de amônio (frasco próprio).
//
// SISTEMA DE COORDENADAS: origem no canto da frente-esquerda-embaixo da BASE (na bancada); x para a direita, y para trás
// (para a caixa da eletrônica), z para cima. A cena C9 usa o mod_c6() do rascunho (que desloca 12 para baixo).
//
// CONVENÇÕES (iguais às da torre e da C4):
//   LISTA_PECAS = [nome, cópias, "impressa" | "comprada" | "cabo"];  montada(n, k) = cópia k no lugar;
//   peca(n) = deitada na mesa (sem suporte);  FIXADORES() = [grupo, p, d, Lp, cabeça, fim, tamanho];
//   CABOS() = mangueiras e cabos como hull() de esferas [nome, Ø, pontos, limite].
// FONTES: LEIAME.md (links). O que não tem cota no documento está marcado ESTIMADO.

$fn = 48;
use <../../../../monitor-diy/modulo_bombas.scad>   // mini8(): a mini DC comprada (a mesma das torres)
use <../../../../monitor-diy/frascos.scad>         // frasco(v, cor): âmbar Boston 30 mL Ø33 × 75, 60 mL Ø42 × 95

// ======================= PAINEL =======================
vista = "montada";            // "montada" | "explodida" | "corte" (corta no plano do feixe)
PECA = ""; MONTADA = false; INST = 0; MARCO = false;
mostrar_casco = true; mostrar_eletronica = true; mostrar_mangueiras = true; mostrar_fixadores = true; mostrar_tampas = true; mostrar_frascos = true;

// ======================= PEÇAS COMPRADAS: MEDIDAS DAS FONTES =======================
// Cubeta de fluxo Hellma 176.766-QS (quartzo, 4 janelas, caminho 10 × 2, centro Z = 15, 220 µL, 35 × 12,5 × 12,5, 2 conexões
// de rosca com tubo FEP). Posição das conexões, Ø/altura delas e Ø do tubo: ESTIMADO (tubo 1,6 como o da Starna 583F).
CUB = [12.5, 35]; CUB_Z = 15; CUB_CAM = [10, 2, 11];   // câmara: x (excitação) × y (emissão) × altura
CUB_CON = [6, 6, 3.5];         // conector: Ø, altura, distância do centro (ESTIMADO)
FEP = 1.6;
// LEDs 5 mm: Roithner XSL-365-5E (corpo Ø5, aba Ø5,7, ponta→aba 7,7, aba ~1,0, terminais 0,5 □ × 24, passo 2,5) e
// LED430-01 (corpo Ø5, aba Ø5,8 × 1,0, corpo 9,0, terminais 0,5 □ × 21). [comprimento do corpo, Ø da aba, terminal]
LED_UV = [7.7, 5.7, 24]; LED_AZ = [9.0, 5.8, 21]; LED_ABA = 1.0;
// Filtros Edmund Ø12,5: 365/10 OD4 (#65-069, aro 5,0), 440/10 OD4 (#88-567, aro 5,0), 420/10 OD4 (pág. 19732, aro 5,0),
// RG665 (#54-659, 3,00 sem aro).
F_D = 12.5; T_EX = 5.0; T_OPA = 5.0; T_CHL = 3.0;
// OPT101P (TI, PDIP-8, MPDI059): corpo 9,14–9,91 × 6,05–6,99, topo→plano de assento 3,05–3,43, fotodiodo 2,29 □ centrado.
OPT = [9.91, 6.99, 3.43]; FD = 2.29;
// Esfera de rubi Edmund #43-645: Ø3,0 ±0,00254.
RUBI = 3.0;
// Pico W (datasheet, fig. 3): 51 × 21 × 1, furos Ø2,1 a 47 × 11,4; antena: área livre 14 × 9 na ponta oposta ao USB.
PICO = [51, 21, 1]; PICO_FUROS = [47, 11.4]; PICO_ANT = [14, 9];
// Pololu DRV8833 #2130: 12,7 × 20,3 × 1,57, sem furo. D24V10F5 #2831: 12,7 × 17,8 × 2,8. D24V5F3 #2842: 10,2 × 12,7 × 1,8.
DRV = [12.7, 20.3, 1.6]; REG5 = [12.7, 17.8, 2.8]; REG3 = [10.2, 12.7, 1.8];
// Lapp SKINTOP ST-M M12 × 1,5: aperta 3,5–7, chave 15, comprimento 30, rosca 8; contraporca GMP-GL-M chave 17.
PRENSA12 = [12, 15, 30, 8, 17]; H_CONTRA = 5;   // altura da contraporca: ESTIMADO
// Mini DC (cópia de monitor-diy/modulo_bombas.scad r17: o `use` não traz variáveis). Divisão cabeça/motor ESTIMADA.
MI_C = [12, 11.7, 14.5]; MI_ML = 31.8 - 12; MI_P = 6; MI_MD = 10;   // motorredutor M20 Ø10
// Tê barbado Nordson T210-1 (barb 210: OD 2,39 para mangueira de 1,6 de ID). Corpo e comprimento do barb: ESTIMADO.
TE_CORPO = 5; TE_BARB = [2.39, 7];
UNIAO = [4, 8];                // união barbada reta entre a mangueira da mini (OD 3) e a de silicone: ESTIMADO (como a torre)
MANG = 3.2;                    // silicone 1,6 × 3,2 (o mesmo da torre)
// JST PH B4B-PH-K (vertical, 4 vias): 9,9 × 4,5 × 6,0 (JST, catálogo PH).
JST = [9.9, 4.5, 6.0];
// Insertos ruthex e parafusos (os mesmos da C4).
function d_ins(t) = t == "M2" ? 3.2 : 4.0;
function l_ins(t) = t == "M2" ? 4.0 : 5.7;
function d_passa(t) = t == "M2" ? 2.4 : t == "M2.5" ? 2.9 : 3.4;
function af_porca(t) = t == "M2" ? 4.0 : 5.5;
function h_porca(t) = t == "M2" ? 1.6 : 2.4;

// ======================= LAYOUT (C6d, 06/12/2026: o miolo reorganizado para caber num casco justo) =======================
// Pedido do usuário: "igual a torre, tudo dentro e fechado e compacto e as garrafas de fora". A câmara à esquerda, a caixa
// da eletrônica à direita; as 5 minis GIRADAS 90° (cabeça na frente do painel, motor para dentro da caixa) a 22 mm uma da
// outra; a eletrônica na TAMPA de trás; o RO vem da linha do laboratório (como na torre) e só o OPA e o padrão ficam em
// frascos, num berço de fora. Origem: canto da frente-esquerda-embaixo da base (= do casco).
TB = 4;                         // espessura da base
BW = 203; BD = 108.5; RIM = [2.5, 10];   // base e borda (bandeja de gota) = contorno do casco
// câmara óptica
CCX = 42.5; CCY = 46;           // centro da cubeta
HB = 25;                         // meia largura do corpo (50 × 50)
FUNDO = 6; HCAM = 36;            // fundo do poço da cubeta; altura do corpo
ZB = FUNDO + CUB_Z;              // plano do feixe (no corpo)
POCO = 13.0;                     // poço da cubeta (0,25 de folga)
AP_LED = 2.0; AP_DET = 3.0;      // aberturas até a cubeta (câmara de 2 de largura no eixo do LED)
R_FEX = 9.5;                     // face do filtro de excitação
R_FEM = 10.0;                    // face do filtro de emissão
SEDE = 12.9;                     // sede dos filtros Ø12,5
BUCHA = [12.6, 5.2, 6.1];        // bucha do LED: OD, furo, rebaixo da aba
QDET = 15;                       // bolso quadrado do espaçador do detector
JAN = [10.4, 7.4, 4.0];          // janela do OPT101 no espaçador (largura, altura, profundidade)
PLACA_DET = [30, 18, 1.6];       // placa do detector (PRÓPRIA): tangencial × vertical × espessura
COB = [35, 22.5, 8.5];           // cobertura da placa do detector
CAP = [38, 16, 3];               // tampa do LED
RUBI_C = [-11, -10.5];           // centro do poço do rubi (no corpo)
P1 = [[-7.5, 0], RUBI_C]; P2 = [[0, -8.0], RUBI_C];   // furinhos Ø1,0: LED azul → rubi → detector da clorofila
TAMPA_TOPO = 50;                 // topo da tampa da câmara (no corpo)
SAIA = 3;
// caixa da eletrônica = painel das minis
X_CX0 = CCX + 35; W_CX = 114; CX = [X_CX0, X_CX0 + W_CX];
Y_PF = 58; FW = 5; Y_FI = Y_PF + FW; Y_CT = Y_PF + 42; CZ = [TB, 112]; PAR = 3;
P_MINI = 22; XM = [for (k = [0:4]) X_CX0 + 13 + P_MINI * k]; ZM = 58;   // minis: 0 descarte, 1 amostra, 2 OPA, 3 padrão, 4 RO
NOME_MINI = ["descarte", "amostra", "OPA", "padrão", "RO"];
YH = Y_PF + 2 - MI_C[0] / 2;    // centro da cabeça girada (costas no fundo do berço de 2 mm); as pontas da mangueira ficam aqui
Y_TUBO = YH;
Y_L = YH - 8;                   // coletor (= CCY: entra reto na cubeta)
Z_COL = 98;                     // coletor
X_CAN = BW - 7.5;               // canal das linhas que chegam, entre a caixa e a parede direita do casco
Y_LN = [0, 30, 34, 38, 42]; Z_LN = [0, 21, 25, 29, 33];   // trilhas das entradas (amostra, OPA, padrão, RO) na frente das minis
FRASCOS = [[BW + 30, 34, 60, "OPA", "#7a8a3e", 2], [BW + 30, 80, 30, "padrão NH4+", "#2e86c1", 3]];   // x, y, mL, nome, cor, mini
Z_ENT = [110, 106];             // altura em que cada sucção atravessa a parede direita do casco
function dimf(v) = v >= 60 ? [42, 95] : [33, 75];
// eletrônica na TAMPA de trás (componentes para a frente); w = distância da face de dentro da tampa
W_COL = 8; Y_PLACA = Y_CT - W_COL;
PICO_C = [X_CX0 + 90, 36]; PLACA_A = [50, 40, 1.6]; PLACA_A_C = [X_CX0 + 38, 33]; PLACA_A_F = [44, 34];   // Pico em pé (antena para cima)
PERF = [70, 36, 1.6]; PERF_C = [X_CX0 + 57, 86]; PERF_F = [65, 30];                                       // placa perfurada: ESTIMADO
PRENSA_P = [X_CX0 + 101, 82];  // x, z do prensa-cabo M12 na tampa (sai para trás)
CABO_Y = [Y_PF + 34, Y_PF + 16, CCY + HB + PLACA_DET[2] + COB[2] + 6, Y_PF + 8]; CABO_ZS = [25, 21, 25, 25];   // furos dos cabos da câmara na parede esquerda da caixa: LED azul, det clorofila, det OPA, LED UV

// ======================= CASCO (C6c/C6d) =======================
R_C = 14; W_C = 2.5; Z_C0 = TB + RIM[1]; Z_C1 = 120; CHF = 4; W_TOPO = 3;
JANELA = [20, 183]; JAN_Z = 100; JAN_R = 8;           // visor (abre embaixo), fechado pelo acrílico
Z_LUZ = [106, 107.6];                                 // filete verde-água
ACR = [[14.5, 2.6, TB + 0.1], [188.5, 4.6, JAN_Z + 6]];   // acrílico fumê 2 mm (comprado, cortado sob medida)
ESP = [W_C - 0.01, 4.8, 6];                           // espessamento da borda de baixo (dentro) e o lábio que entra na bandeja
LABIO = [2.6, 4.7, 4];
// berço dos frascos (de fora, à direita), preso por baixo às abas da base
ZFR = TB; BERCO = [BW + 4, 3, BW + 56, 104]; R_B = 14; ANEL_H = 10;
ABAS_Y = [8, 59]; ABA = [BW - 15, BW + 20]; X_ABA = BW + 10;

// ======================= CORES =======================
C_CASCA = "#eef1ef"; C_ESC = "#2b3335"; C_FUME = [0.07, 0.12, 0.12, 0.62]; C_LUZ = "#19b39f";   // as mesmas da torre
C_PRETO = "#1c1d1f"; C_PRETO2 = "#2b2d30"; C_PETG = "#2f6f73"; C_TAMPA = "#cfd8dc"; C_INOX = "#c0c6cc"; C_LATAO = "#c9a227";
C_NYLON = "#ece6d6"; C_PCB = "#1e6b3a"; C_PICO = "#1e7d3a";

// ======================= UTILIDADES =======================
module eixo(d) rotate([0, acos(d[2] / norm(d)), atan2(d[1], d[0])]) children();
module caixa_xyz(a, b) translate(a) cube(b - a);
module hex(af, h) cylinder(r = af / sqrt(3), h = h, $fn = 6);
module seg(a, b, d, fn = 16) hull() { translate(a) sphere(d = d, $fn = fn); translate(b) sphere(d = d, $fn = fn); }
module cabo(pts, d, cor) color(cor) for (i = [0:len(pts) - 2]) hull() { translate(pts[i]) sphere(d = d, $fn = 12); translate(pts[i + 1]) sphere(d = d, $fn = 12); }
CC3 = [CCX, CCY, TB];
module na_cam() translate(CC3) children();
module braco(a) translate([0, 0, ZB]) rotate([0, 0, a]) rotate([0, 90, 0]) children();   // local +z = para fora; local x = −vertical
function PB(a, r, t, v = 0) = CC3 + [r * cos(a) - t * sin(a), r * sin(a) + t * cos(a), ZB + v];   // ponto no braço a (mundo)
function DENTRO(a) = [-cos(a), -sin(a), 0];
function do_lado(L, a) = [for (f = L) if ((f[1] - CC3) * [cos(a), sin(a), 0] > HB) f];
module rr2d(x0, y0, x1, y1, r) translate([x0 + r, y0 + r]) offset(r = r) square([x1 - x0 - 2 * r, y1 - y0 - 2 * r]);
module rr_casco(i) rr2d(i, i, BW - i, BD - i, R_C - i);   // contorno do casco (e da base) recuado de i
function comp(P) = len(P) < 2 ? 0 : norm(P[1] - P[0]) + comp([for (i = [1:len(P) - 1]) P[i]]);

// ======================= FIXADORES =======================
F_TLED = [for (a = [0, 180], t = [-15, 15]) ["tampa_led-câmara (inox M3)", PB(a, HB + CAP[2], t), DENTRO(a), CAP[2], "pan", "ins", "M3"]];
F_DET = [for (a = [90, 270], t = [-12, 12]) ["cobertura-placa_det-câmara (inox M3)", PB(a, HB + PLACA_DET[2] + COB[2], t), DENTRO(a), PLACA_DET[2] + COB[2], "pan", "ins", "M3"]];
F_TCAM = [for (q = [[19, -19], [-19, 19]]) ["tampa-câmara (inox M3)", [CCX + q[0], CCY + q[1], TB + HCAM + 4], [0, 0, -1], 4, "pan", "ins", "M3"]];
F_BCAM = [for (sx = [-19, 19], sy = [-19, 19]) ["base-câmara (inox M3)", [CCX + sx, CCY + sy, 0], [0, 0, 1], TB, "esc", "ins", "M3"]];
F_BCX = [for (x = [X_CX0 + 30, X_CX0 + 84]) ["base-caixa (inox M3)", [x, Y_FI + 6, 0], [0, 0, 1], TB, "esc", "ins", "M3"]];
TAMPA_XZ = [[X_CX0 + 7.5, 40], [X_CX0 + W_CX - 7.5, 22], [X_CX0 + 7.5, CZ[1] - 7.5], [X_CX0 + W_CX - 7.5, CZ[1] - 7.5]];   // as de baixo acima da borda da bandeja (a chave passa); a da esquerda acima dos cabos da câmara
F_TCX = [for (q = TAMPA_XZ) ["tampa-caixa (inox M3)", [q[0], Y_CT + PAR, q[1]], [0, -1, 0], PAR, "esc", "ins", "M3"]];
F_PLA = [for (sx = [-1, 1], sz = [-1, 1]) ["placa_A-tampa (inox M3)", [PLACA_A_C[0] + sx * PLACA_A_F[0] / 2, Y_PLACA - PLACA_A[2], PLACA_A_C[1] + sz * PLACA_A_F[1] / 2], [0, 1, 0], PLACA_A[2], "pan", "ins", "M3"]];
F_PERF = [for (sx = [-1, 1], sz = [-1, 1]) ["perfurada-tampa (inox M3)", [PERF_C[0] + sx * PERF_F[0] / 2, Y_PLACA - PERF[2], PERF_C[1] + sz * PERF_F[1] / 2], [0, 1, 0], PERF[2], "pan", "ins", "M3"]];
// Pico W em pé (antena para cima): 2 pinos impressos do lado do USB (embaixo); do lado da antena 2 parafusos de NYLON M2
// com porca de nylon no rebaixo da face de fora da tampa
PINOS_PICO = [for (s = [-1, 1]) [PICO_C[0] + s * PICO_FUROS[1] / 2, Y_PLACA, PICO_C[1] - PICO_FUROS[0] / 2]];
F_PICO = [for (s = [-1, 1]) ["pico-tampa (nylon M2)", [PICO_C[0] + s * PICO_FUROS[1] / 2, Y_PLACA - PICO[2], PICO_C[1] + PICO_FUROS[0] / 2], [0, 1, 0], PICO[2] + W_COL + PAR - 1.8, "pan", "porca", "M2"]];
T_PRES = 18; PRES_COL = [XM[0] + 7, 172, Z_COL - 6, Z_COL + 10];   // presilha do coletor: x0, x1, z0, z1
F_COL = [for (k = [1:3]) ["presilha_coletor-caixa (inox M3)", [XM[k] + 11, Y_PF - T_PRES, Z_COL + 6], [0, 1, 0], T_PRES + FW, "pan", "ins", "M3"]];
Y_RG = YH - MI_C[0] / 2 - 4; RG = [XM[0] - 6.5, XM[4] + 7];       // régua das minis: aperta as 5 cabeças nos berços
F_MIN = [for (k = [0:3]) ["regua_minis-caixa (inox M3)", [XM[k] + P_MINI / 2, Y_RG, ZM], [0, 1, 0], Y_PF - Y_RG + FW, "pan", "ins", "M3"]];
F_CASCO = [for (p = [[7.2, 22], [35, BD - 7.2], [65, BD - 7.2], [BW - 7.2, 18]]) ["base-casco (inox M3)", [p[0], p[1], 0], [0, 0, 1], TB, "esc", "ins", "M3"]];
F_BERCO = [for (y = ABAS_Y) ["base-suporte_frascos (inox M3)", [X_ABA, y, 0], [0, 0, 1], TB, "esc", "ins", "M3"]];
function FIXADORES() = concat(F_TLED, F_DET, F_TCAM, F_BCAM, F_BCX, F_TCX, F_PLA, F_PERF, F_PICO, F_COL, F_MIN, F_CASCO, F_BERCO);
function METAL() = concat(F_TCX, F_PLA, F_PERF, F_COL, F_BCX, F_MIN);

module furos_passa(L) for (f = L) translate(f[1]) eixo(f[2]) {
  translate([0, 0, -0.01]) cylinder(d = d_passa(f[6]), h = f[3] + 0.02, $fn = 16);
  if (f[4] == "esc") translate([0, 0, -0.01]) cylinder(d1 = 6.9, d2 = 3.4, h = 1.75, $fn = 24);
}
module furos_ins(L) for (f = L) translate(f[1]) eixo(f[2]) translate([0, 0, f[3] - 0.3]) cylinder(d = d_ins(f[6]), h = l_ins(f[6]) + 0.6, $fn = 20);
module furos_porca(L) for (f = L) translate(f[1]) eixo(f[2]) { translate([0, 0, f[3] - 0.01]) rotate(90) hex(af_porca(f[6]) + 0.3, h_porca(f[6]) + 0.2 + 1); cylinder(d = d_passa(f[6]), h = f[3] + 4, $fn = 16); }
module fixadores_vis() for (f = FIXADORES()) let(m = f[6], dc = m == "M2" ? 4 : 5.6, nyl = f[5] == "porca")
  color(nyl ? C_NYLON : C_INOX) translate(f[1]) eixo(f[2]) {
    if (f[4] == "esc") cylinder(d1 = 6.6, d2 = 3, h = 1.7, $fn = 16); else translate([0, 0, -(m == "M3" ? 2.4 : 1.4)]) cylinder(d = dc, h = m == "M3" ? 2.4 : 1.4, $fn = 16);
    cylinder(d = d_passa(m) - 0.5, h = f[3] + (f[5] == "ins" ? l_ins(m) : 2.4) - 0.3, $fn = 12);
    if (f[5] == "ins") color(C_LATAO) translate([0, 0, f[3]]) difference() { cylinder(d = d_ins(m) + 0.4, h = l_ins(m), $fn = 16); translate([0, 0, -1]) cylinder(d = d_passa(m) - 0.4, h = 9, $fn = 12); }
    else color(C_NYLON) translate([0, 0, f[3]]) rotate(90) hex(af_porca(m), h_porca(m));
  }

// ======================= 1. BASE (bandeja de gota, grafite) =======================
// placa de 4 + borda de 10 (segura um vazamento), cantos R14 (o contorno do casco); parafusos escareados por baixo na
// câmara, na caixa e no casco; 2 abas à direita seguram o berço dos frascos.
module aba2d(y) hull() { translate([ABA[0], y - 8]) square([1, 16]); translate([ABA[1] - 4, y]) circle(r = 8, $fn = 32); }
module base() difference() {
  union() {
    linear_extrude(TB) rr_casco(0);
    difference() { linear_extrude(TB + RIM[1]) rr_casco(0); translate([0, 0, TB]) linear_extrude(RIM[1] + 1) rr_casco(RIM[0]); }
    for (y = ABAS_Y) linear_extrude(TB) aba2d(y);
  }
  furos_passa(F_BCAM); furos_passa(F_BCX); furos_passa(F_CASCO); furos_passa(F_BERCO);
}

// ======================= 2. CÂMARA ÓPTICA (PETG preto) =======================
// Bloco 50 × 50 × 36 com o poço da cubeta no centro e a cruz de braços no plano do feixe. LED: abertura Ø2 → sede do filtro
// de excitação → bucha impressa com o LED → tampa. Detector: abertura Ø3 → sede do filtro de emissão → bolso quadrado do
// espaçador → placa do detector na face → cobertura. Poço do rubi e os 2 furinhos no quadrante (−x, −y).
module corpo_cam_local() difference() {
  translate([-HB, -HB, 0]) cube([2 * HB, 2 * HB, HCAM]);
  translate([-POCO / 2, -POCO / 2, FUNDO]) cube([POCO, POCO, HCAM]);
  for (a = [0, 180]) braco(a) { translate([0, 0, -1]) cylinder(d = AP_LED, h = R_FEX + 1.01, $fn = 20); translate([0, 0, R_FEX]) cylinder(d = SEDE, h = HB); }
  for (q = [[90, T_OPA], [270, T_CHL]]) braco(q[0]) {
    translate([0, 0, -1]) cylinder(d = AP_DET, h = R_FEM + 1.01, $fn = 24);
    translate([0, 0, R_FEM]) cylinder(d = SEDE, h = q[1] + 0.01);
    translate([-QDET / 2, -QDET / 2, R_FEM + q[1]]) cube([QDET, QDET, HB]);
  }
  translate([RUBI_C[0], RUBI_C[1], ZB - RUBI / 2 - 0.2]) cylinder(d = RUBI + 0.4, h = HCAM, $fn = 24);   // poço do rubi
  for (p = [P1, P2]) seg([p[0][0], p[0][1], ZB], [p[1][0], p[1][1], ZB], 1.0, 12);                       // furinhos
}
module camara() difference() { na_cam() corpo_cam_local(); furos_ins(F_TLED); furos_ins(F_DET); furos_ins(F_TCAM); furos_ins(F_BCAM); }

// bucha do LED: desliza na sede Ø12,9 até o filtro; a aba do LED fica no rebaixo da ponta de fora; a tampa aperta as duas
L_BUCHA = HB - (R_FEX + T_EX) - 0.1;
module bucha_local() difference() {
  cylinder(d = BUCHA[0], h = L_BUCHA);
  translate([0, 0, -1]) cylinder(d = BUCHA[1], h = L_BUCHA + 2, $fn = 32);
  translate([0, 0, L_BUCHA - LED_ABA - 0.05]) cylinder(d = BUCHA[2], h = 2, $fn = 32);
}
module bucha_led(k) na_cam() braco([0, 180][k]) translate([0, 0, R_FEX + T_EX + 0.05]) bucha_local();
// espaçador do detector: tubo quadrado que aperta o filtro; janela do OPT101 na ponta de fora
function L_ESP(tf) = HB - (R_FEM + tf) - 0.1;
module espacador_local(tf) difference() {
  translate([-(QDET - 0.4) / 2, -(QDET - 0.4) / 2, 0]) cube([QDET - 0.4, QDET - 0.4, L_ESP(tf)]);
  translate([0, 0, -1]) cylinder(d = 7.0, h = L_ESP(tf) + 2, $fn = 32);
  translate([-JAN[1] / 2, -JAN[0] / 2, L_ESP(tf) - JAN[2]]) cube([JAN[1], JAN[0], JAN[2] + 1]);   // DIP: comprimento na tangencial
}
module espacador(tf, a) na_cam() braco(a) translate([0, 0, R_FEM + tf + 0.05]) espacador_local(tf);
module espacador_opa() espacador(T_OPA, 90);
module espacador_chl() espacador(T_CHL, 270);
// tampa do LED: chapa de 3 com furo Ø4 dos terminais/cabo
module tampa_led(k) let(a = [0, 180][k]) difference() {
  na_cam() braco(a) translate([-CAP[1] / 2, -CAP[0] / 2, HB]) cube([CAP[1], CAP[0], CAP[2]]);
  na_cam() braco(a) translate([0, 0, HB - 1]) cylinder(d = 4, h = 6, $fn = 20);
  furos_passa(do_lado(F_TLED, a));
}
// cobertura da placa do detector (PETG preto: a placa FR4 deixa passar luz): saia na volta da placa, cavidade dos
// componentes, furo do cabo
module cobertura_det(k) let(a = [90, 270][k]) difference() {
  na_cam() braco(a) translate([-COB[1] / 2, -COB[0] / 2, HB]) cube([COB[1], COB[0], PLACA_DET[2] + COB[2]]);
  na_cam() braco(a) {
    translate([-PLACA_DET[1] / 2 - 0.2, -PLACA_DET[0] / 2 - 0.2, HB - 1]) cube([PLACA_DET[1] + 0.4, PLACA_DET[0] + 0.4, PLACA_DET[2] + 1]);
    translate([-6, -7.5, HB]) cube([12, 15, PLACA_DET[2] + COB[2] - 2]);
    translate([0, 0, HB]) cylinder(d = 4.5, h = 20, $fn = 20);
  }
  furos_passa(do_lado(F_DET, a));
}
// tampa da câmara: bloco que fecha a cubeta e o poço do rubi, saia de 3 por fora do corpo (labirinto de luz), pino que
// segura o rubi, 2 furos Ø1,8 dos tubos FEP (a luz não entra: tubo justo + manga de silicone preto)
module tampa_cam_local() union() {
  translate([RUBI_C[0], RUBI_C[1], ZB + RUBI / 2 + 0.05]) cylinder(d = RUBI, h = HCAM - ZB - RUBI / 2, $fn = 24);   // pino do rubi
  tampa_cam_bloco();
}
module tampa_cam_bloco() difference() {
  union() {
    translate([-HB, -HB, HCAM]) cube([2 * HB, 2 * HB, TAMPA_TOPO - HCAM]);
    translate([-HB - 2.2, -HB - 2.2, HCAM - SAIA]) cube([2 * HB + 4.4, 2 * HB + 4.4, SAIA + 2]);   // T79: rebordo de 2 mm (antes SAIA + 0.01: a saia só se ligava ao bloco por uma película de 0,01 mm)
  }
  translate([-HB - 0.2, -HB - 0.2, HCAM - SAIA - 1]) cube([2 * HB + 0.4, 2 * HB + 0.4, SAIA + 1]);
  translate([-6.7, -6.7, HCAM - 1]) cube([13.4, 13.4, FUNDO + CUB[1] - HCAM + 1]);
  hull() for (s = [-1, 1]) translate([s * CUB_CON[2], 0, FUNDO + CUB[1] - 0.01]) cylinder(d = CUB_CON[0] + 0.6, h = CUB_CON[1] + 0.5, $fn = 32);   // os 2 conectores num bolso só
  for (s = [-1, 1]) translate([s * CUB_CON[2], 0, 0]) cylinder(d = FEP + 0.2, h = TAMPA_TOPO + 1, $fn = 16);
  for (q = [[19, -19], [-19, 19]]) translate([q[0], q[1], HCAM + 4]) cylinder(d = 6.5, h = 20);
  translate([12, 12, TAMPA_TOPO - 0.6]) linear_extrude(1) text("C6", size = 6, halign = "center", valign = "center");
}
module tampa_camara() difference() { na_cam() tampa_cam_local(); furos_passa(F_TCAM); }

// ======================= 3. CAIXA DA ELETRÔNICA = PAINEL DAS MINIS (C6d) =======================
// A parede da frente leva as 5 minis GIRADAS: a cabeça num berço de 2 mm na frente, o motor atravessa a parede e fica
// dentro da caixa; uma régua impressa aperta as 5 cabeças. A eletrônica (placa A, placa perfurada, Pico W) vai na
// TAMPA de trás, com os componentes para a frente. Os 4 cabos da câmara entram pela parede esquerda. Imprime com a FRENTE
// na mesa.
module caixa() difference() {
  union() {
    difference() {
      caixa_xyz([CX[0], Y_PF, CZ[0]], [CX[1], Y_CT, CZ[1]]);
      caixa_xyz([CX[0] + PAR, Y_FI, CZ[0] + PAR], [CX[1] - PAR, Y_CT + 1, CZ[1] - PAR]);
    }
    for (q = TAMPA_XZ) caixa_xyz([q[0] - 4.5, Y_FI - 0.01, q[1] - 4.5], [q[0] + 4.5, Y_CT, q[1] + 4.5]);         // colunas da tampa
    for (f = F_BCX) caixa_xyz([f[1][0] - 5, Y_FI - 0.01, CZ[0] + PAR - 0.01], [f[1][0] + 5, f[1][1] + 5, CZ[0] + PAR + 8]);   // ressaltos da base
    for (f = concat(F_COL, F_MIN)) translate([f[1][0], Y_FI - 0.01, f[1][2]]) rotate([-90, 0, 0]) cylinder(d = 9, h = 7.5);  // ressaltos da presilha e da régua
  }
  for (x = XM) {
    caixa_xyz([x - MI_C[1] / 2 - 0.2, Y_PF - 1, ZM - MI_C[2] / 2 - 0.2], [x + MI_C[1] / 2 + 0.2, Y_PF + 2.2, ZM + MI_C[2] / 2 + 0.2]);   // berço da cabeça
    translate([x, Y_PF - 1, ZM]) rotate([-90, 0, 0]) cylinder(d = MI_MD + 0.6, h = FW + 2, $fn = 32);                                     // passagem do motor
  }
  for (i = [0:3]) translate([CX[0] - 1, CABO_Y[i], CABO_ZS[i]]) rotate([0, 90, 0]) cylinder(d = i == 0 || i == 3 ? 3.0 : 4.0, h = PAR + 2, $fn = 20);   // cabos da câmara (vedar com silicone neutro)
  furos_ins(F_TCX); furos_ins(F_BCX); furos_ins(F_COL); furos_ins(F_MIN); furos_passa(F_COL); furos_passa(F_MIN);
  translate([CX[1] - 0.6, (Y_PF + Y_CT) / 2, 90]) rotate([90, 0, 90]) linear_extrude(1) text("C6", size = 6, halign = "center", valign = "center");
}
// tampa de trás = placa da eletrônica: colunas das placas (insertos), colunas e pinos do Pico W, furo do prensa-cabo
module tampa_caixa() difference() {
  union() {
    caixa_xyz([CX[0], Y_CT, CZ[0]], [CX[1], Y_CT + PAR, CZ[1]]);
    for (f = concat(F_PLA, F_PERF)) translate([f[1][0], Y_PLACA, f[1][2]]) rotate([-90, 0, 0]) cylinder(d = 8.4, h = W_COL + 0.01);   // parede de 2,2 em volta do inserto
    for (f = F_PICO) translate([f[1][0], Y_PLACA, f[1][2]]) rotate([-90, 0, 0]) cylinder(d = 6.5, h = W_COL + 0.01);
    for (p = PINOS_PICO) translate(p) rotate([-90, 0, 0]) { cylinder(d = 6.5, h = W_COL + 0.01); translate([0, 0, -PICO[2] - 0.5]) cylinder(d = 1.8, h = PICO[2] + 0.51, $fn = 16); }
  }
  furos_passa(F_TCX); furos_ins(F_PLA); furos_ins(F_PERF); furos_porca(F_PICO);
  translate([PRENSA_P[0], Y_CT - 1, PRENSA_P[1]]) rotate([-90, 0, 0]) cylinder(d = PRENSA12[0] + 0.3, h = PAR + 2);
  translate([(CX[0] + CX[1]) / 2 - 10, Y_CT + PAR - 0.6, 40]) rotate([90, 0, 180]) linear_extrude(1) text("AutoReefLab · C6", size = 6, halign = "center", valign = "center");
}
// presilha do coletor (entrada mais estreita que a mangueira; a mangueira entra pela frente e trava no assento)
module canal_x(x0, x1, z, d, entrada) {
  translate([x0 - 1, Y_L, z]) rotate([0, 90, 0]) cylinder(d = d, h = x1 - x0 + 2, $fn = 24);
  caixa_xyz([x0 - 1, Y_PF - T_PRES - 1, z - entrada / 2], [x1 + 1, Y_L, z + entrada / 2]);
}
TES = [XM[1], XM[2], XM[3]];
module presilha_coletor() difference() {
  caixa_xyz([PRES_COL[0], Y_PF - T_PRES, PRES_COL[2]], [PRES_COL[1], Y_PF, PRES_COL[3]]);
  canal_x(PRES_COL[0], PRES_COL[1], Z_COL, MANG + 0.2, 2.6);
  for (x = TES) {
    caixa_xyz([x - 3.2, Y_PF - T_PRES - 1, Z_COL - 3.2], [x + 3.2, Y_L + 3.2, Z_COL + 3.2]);                               // corpo do tê
    caixa_xyz([x - 1.7, Y_PF - T_PRES - 1, PRES_COL[2] - 1], [x + 1.7, Y_L + 1.7, Z_COL]);                                // barb de baixo
  }
  furos_passa(F_COL);
  for (i = [0:2]) translate([TES[i] + 5.5, Y_PF - T_PRES + 0.6, PRES_COL[3] - 4]) rotate([90, 0, 0]) linear_extrude(1) text(["A", "OPA", "NH4"][i], size = 3, halign = "center", valign = "center");
}
// régua das minis: barra na frente das 5 cabeças + 4 pernas até a parede (entre as minis), 4 M3
module regua_minis() difference() {
  union() {
    caixa_xyz([RG[0], Y_RG, ZM - 4], [RG[1], Y_RG + 4, ZM + 4]);
    for (f = F_MIN) caixa_xyz([f[1][0] - 4, Y_RG + 3.99, ZM - 4], [f[1][0] + 4, Y_PF, ZM + 4]);
  }
  furos_passa(F_MIN);
  for (k = [0:4]) translate([XM[k], Y_RG + 0.6, ZM]) rotate([90, 0, 0]) linear_extrude(1) text(str(k + 1), size = 4, halign = "center", valign = "center");
}

// ======================= 4. CASCO (C6c/C6d, PETG osso + filete verde-água no AMS) =======================
// Capa justa por cima de tudo: paredes de 2,5, cantos R14, chanfro de 4 no topo. Imprime de cabeça para baixo (topo na
// mesa): o visor da frente é um U aberto para baixo (sem ponte); o espessamento de baixo sobe a 45°. Preso à base por 4 M3
// escareados por baixo, em ressaltos com rampa de 45°.
module casco_solido() difference() {
  hull() {
    translate([0, 0, Z_C0]) linear_extrude(Z_C1 - Z_C0 - CHF) rr_casco(0);
    translate([0, 0, Z_C1 - 0.01]) linear_extrude(0.01) rr_casco(CHF);
  }
  hull() {
    translate([0, 0, Z_C0 - 1]) linear_extrude(Z_C1 - W_TOPO - Z_C0 + 1 - CHF) rr_casco(W_C);
    translate([0, 0, Z_C1 - W_TOPO - 0.01]) linear_extrude(0.01) rr_casco(W_C + CHF);
  }
}
module casco_borda() {   // espessamento (45° por dentro) + lábio que entra na bandeja de gota: só nos trechos retos dos lados e de trás
  for (s = [[[ESP[0], R_C], [ESP[1], BD - R_C], 0], [[BW - ESP[1], R_C], [BW - ESP[0], BD - R_C], 0], [[R_C, BD - ESP[1]], [BW - R_C, BD - ESP[0]], 1]]) {
    hull() {
      translate([s[0][0], s[0][1], Z_C0]) cube([s[1][0] - s[0][0], s[1][1] - s[0][1], ESP[2]]);
      if (s[2] == 0) translate([s[0][0] < BW / 2 ? ESP[0] : BW - ESP[0] - 0.01, s[0][1], Z_C0]) cube([0.01, s[1][1] - s[0][1], ESP[2] + (ESP[1] - ESP[0])]);
      else translate([s[0][0], BD - ESP[0] - 0.01, Z_C0]) cube([s[1][0] - s[0][0], 0.01, ESP[2] + (ESP[1] - ESP[0])]);
    }
  }
  for (q = [[[LABIO[0], R_C], [LABIO[1], BD - R_C]], [[BW - LABIO[1], R_C], [BW - LABIO[0], BD - R_C]], [[R_C, BD - LABIO[1]], [BW - R_C, BD - LABIO[0]]]])
    translate([q[0][0], q[0][1], Z_C0 - LABIO[2]]) cube([q[1][0] - q[0][0], q[1][1] - q[0][1], LABIO[2] + 0.01]);
  // ressaltos dos 4 M3 da base: cilindro até o piso da base, com rampa de 45° até a parede (imprime sem suporte)
  for (f = F_CASCO) let(p = f[1], n = p[0] < W_C + 8 ? [-1, 0] : p[0] > BW - W_C - 8 ? [1, 0] : [0, 1]) {
    translate([p[0], p[1], TB + 0.1]) cylinder(d = 9, h = Z_C0 + 6 - TB - 0.1);   // não encosta na borda da bandeja (folga 0,2)
    hull() {
      translate([p[0], p[1], Z_C0 + 6 - 0.1]) cylinder(d = 9, h = 0.1);
      translate([p[0] + (n[0] < 0 ? -5 : n[0] > 0 ? 4.5 : -4.5), p[1] + (n[1] > 0 ? 4.5 : -4.5), Z_C0 + 6]) cube([n[0] != 0 ? 0.5 : 9, n[1] != 0 ? 0.5 : 9, 9]);   // lâmina dentro da parede
    }
  }
}
module casco() difference() {
  union() { casco_solido(); casco_borda(); }
  hull() {   // visor (U aberto para baixo, cantos de cima R8)
    translate([JANELA[0], -1, Z_C0 - LABIO[2] - 1]) cube([JANELA[1] - JANELA[0], W_C + 3, 1]);
    for (x = [JANELA[0] + JAN_R, JANELA[1] - JAN_R]) translate([x, -1, JAN_Z - JAN_R]) rotate([-90, 0, 0]) cylinder(r = JAN_R, h = W_C + 3);
  }
  translate([-1, YH, 106]) rotate([0, 90, 0]) cylinder(d = 5.5, h = ESP[1] + 2, $fn = 24);                                   // descarte (sai à esquerda)
  for (i = [0:1]) translate([BW - ESP[1] - 1, FRASCOS[i][1], Z_ENT[i]]) rotate([0, 90, 0]) cylinder(d = 5.5, h = ESP[1] + 2, $fn = 24);   // sucções dos frascos
  hull() {   // amostra e RO entram por trás, no canto direito (U aberto para baixo)
    translate([X_CAN - 4.5, BD - 12, Z_C0 - LABIO[2] - 1]) cube([BW + 1 - X_CAN + 4.5, 13, 1]);   // até a parede direita: sem lasca no canto
    translate([X_CAN, BD - 12, Z_LN[4]]) rotate([-90, 0, 0]) cylinder(r = 4.5, h = 13);
    translate([BW - 1, BD - 12, Z_LN[4]]) rotate([-90, 0, 0]) cylinder(r = 4.5, h = 13);
  }
  hull() {   // prensa-cabo do 24 V: furo em gota (ponta para baixo = para cima na impressão)
    translate([PRENSA_P[0], BD - 4, PRENSA_P[1]]) rotate([-90, 0, 0]) cylinder(r = 9.6, h = 6);
    translate([PRENSA_P[0], BD - 4, PRENSA_P[1] - 13.6]) rotate([-90, 0, 0]) cylinder(r = 0.1, h = 6);
  }
  furos_ins(F_CASCO);
  translate([BW / 2, 0.6, 112.5]) rotate([90, 0, 0]) linear_extrude(1) text("AutoReefLab · C6", size = 4.5, halign = "center", valign = "center");
}
module faixa_luz() translate([0, 0, Z_LUZ[0]]) linear_extrude(Z_LUZ[1] - Z_LUZ[0]) difference() { offset(1) rr_casco(0); rr_casco(1.0); }
module casco_osso() difference() { casco(); faixa_luz(); }
module casco_luz() intersection() { casco(); faixa_luz(); }

// ======================= 5. BERÇO DOS FRASCOS (PETG osso, de fora, à direita) =======================
module suporte_frascos() difference() {
  union() {
    linear_extrude(ZFR + 4) rr2d(BERCO[0], BERCO[1], BERCO[2], BERCO[3], R_B);
    for (f = FRASCOS) translate([f[0], f[1], ZFR + 4 - 0.01]) cylinder(d = dimf(f[2])[0] + 0.8 + 4.8, h = ANEL_H);
    for (f = F_BERCO) translate([f[1][0], f[1][1], ZFR + 4 - 0.01]) cylinder(d = 9, h = 4.5);   // ressalto do inserto
  }
  for (f = FRASCOS) translate([f[0], f[1], ZFR + 4]) cylinder(d = dimf(f[2])[0] + 0.8, h = ANEL_H + 2);
  for (y = ABAS_Y) translate([0, 0, -1]) linear_extrude(TB + 1.2) offset(0.3) aba2d(y);
  furos_ins(F_BERCO);
  for (f = FRASCOS) translate([BERCO[2] - 0.6, f[1], (ZFR + 4) / 2]) rotate([90, 0, 90]) linear_extrude(1) text(f[3] == "padrão NH4+" ? "NH4" : f[3], size = 3.2, halign = "center", valign = "center");
}
module acrilico() color(C_FUME) caixa_xyz(ACR[0], ACR[1]);


// ======================= COMPRADAS =======================
module cubeta() color("#dfeff7", 0.45) na_cam() translate([0, 0, FUNDO]) {
  difference() {
    translate([-CUB[0] / 2, -CUB[0] / 2, 0]) cube([CUB[0], CUB[0], CUB[1]]);
    translate([-CUB_CAM[0] / 2, -CUB_CAM[1] / 2, CUB_Z - CUB_CAM[2] / 2]) cube(CUB_CAM);
  }
  color("#e8e8e8") for (s = [-1, 1]) translate([s * CUB_CON[2], 0, CUB[1]]) difference() { cylinder(d = CUB_CON[0], h = CUB_CON[1], $fn = 6); translate([0, 0, -1]) cylinder(d = FEP + 0.4, h = 10, $fn = 12); }
}
module rubi() color("#c0103a") na_cam() translate([RUBI_C[0], RUBI_C[1], ZB]) sphere(d = RUBI, $fn = 32);
module led(k) let(a = [0, 180][k], L = [LED_UV, LED_AZ][k]) color(["#7b4fd0", "#2f6ff0"][k], 0.85) na_cam() braco(a) translate([0, 0, HB - 0.05]) {
  translate([0, 0, -LED_ABA]) cylinder(d = L[1], h = LED_ABA, $fn = 32);
  translate([0, 0, -L[0] - LED_ABA + 2.5]) cylinder(d = 5, h = L[0] - 2.5 + 0.01, $fn = 32);
  translate([0, 0, -L[0] - LED_ABA + 2.5]) scale([1, 1, 1]) sphere(d = 5, $fn = 32);
  color("#c0c0c0") for (s = [-1, 1]) translate([-0.25, s * 1.25 - 0.25, 0]) cube([0.5, 0.5, CAP[2] - 0.3]);   // terminais cortados na tampa (soldados ao cabo)
}
module led_uv() led(0);
module led_azul() led(1);
module filtro(a, r0, t, cor) color(cor, 0.6) na_cam() braco(a) translate([0, 0, r0 + 0.05]) cylinder(d = F_D, h = t - 0.1, $fn = 48);
module filtro_ex_uv() filtro(0, R_FEX, T_EX, "#8a6cc8");
module filtro_ex_azul() filtro(180, R_FEX, T_EX, "#4d7fe0");
module filtro_em_opa() filtro(90, R_FEM, T_OPA, "#5f62d8");
module filtro_em_chl() filtro(270, R_FEM, T_CHL, "#b0182a");
// placa do detector (PRÓPRIA, 30 × 18 × 1,6; furos Ø3,2 a ±12): OPT101 do lado de dentro, JST PH de 4 vias por fora
module placa_det(k) let(a = [90, 270][k]) na_cam() braco(a) translate([0, 0, HB]) {
  color(C_PCB) difference() { translate([-PLACA_DET[1] / 2, -PLACA_DET[0] / 2, 0]) cube([PLACA_DET[1], PLACA_DET[0], PLACA_DET[2]]); for (t = [-12, 12]) translate([0, t, -1]) cylinder(d = 3.2, h = 4, $fn = 16); }
  color("#e9e9e0", 0.9) translate([-OPT[1] / 2, -OPT[0] / 2, -OPT[2]]) cube([OPT[1], OPT[0], OPT[2] - 0.4]);
  color("#555") translate([-FD / 2, -FD / 2, -OPT[2] - 0.01]) cube([FD, FD, 0.2]);   // fotodiodo 2,29 □ (face polida)
  color("#f2f2f2") translate([-JST[1] / 2, -JST[0] / 2, PLACA_DET[2]]) cube([JST[1], JST[0], JST[2]]);
}
// mini DC: cópia do mini8() de monitor-diy/modulo_bombas.scad r17 (o original não muda), com os 2 fios saindo pela ponta
// do motor (aqui o motor entra na caixa e os fios seguem para a placa de potência na tampa; no original eles saem de lado)
module mini8_c6() {
  MI_TUBO = 3;
  color("#c9ccd0") translate([-MI_C[0]/2, -MI_C[1], -MI_C[2]/2]) difference() { cube(MI_C); translate([2, -1, 2]) cube([MI_C[0] - 4, MI_C[1] - 2, MI_C[2] - 4]); }
  color("#b0a07a") translate([MI_C[0]/2, -MI_C[1]/2, 0]) rotate([0, 90, 0]) cylinder(d = MI_MD, h = MI_ML, $fn = 32);
  color("#e7e7e7") translate([MI_C[0]/2 + MI_ML, -MI_C[1]/2, 0]) rotate([0, 90, 0]) cylinder(d = MI_MD - 2, h = 1.5, $fn = 24);
  color("#f4f4f4") translate([0, -MI_C[1]/2, 0]) rotate([0, 90, 0]) cylinder(d = 8, h = MI_C[0] - 4.2, center = true, $fn = 6);
  color("#f1f1f1", 0.9) translate([0, -MI_C[1]/2, -MI_C[2]/2 - MI_P]) cylinder(d = MI_TUBO, h = MI_C[2] + 2 * MI_P, $fn = 16);
  for (i = [0:1]) color(["#c0392b", "#111"][i]) translate([MI_C[0]/2 + MI_ML + 1.5, -MI_C[1]/2 - 1 + 2 * i, -1]) rotate([0, 90, 0]) cylinder(d = 1.1, h = 6, $fn = 6);
}
module mini(k) translate([XM[k], YH, ZM]) rotate([0, 0, 90]) translate([0, MI_C[1] / 2, 0]) mini8_c6();   // girada: motor para dentro da caixa (+y)
module frasco_c6(k) let(f = FRASCOS[k]) translate([f[0], f[1], ZFR + 4]) frasco(f[2], f[4]);
module pico_w() translate([PICO_C[0], Y_PLACA, PICO_C[1]]) mirror([0, 1, 0]) rotate([0, -90, 0]) {   // em pé: x do Pico → z (antena em cima)
  color(C_PICO) difference() {
    translate([-PICO[0] / 2, 0, -PICO[1] / 2]) cube([PICO[0], PICO[2], PICO[1]]);
    for (sx = [-1, 1], sz = [-1, 1]) translate([sx * PICO_FUROS[0] / 2, -1, sz * PICO_FUROS[1] / 2]) rotate([-90, 0, 0]) cylinder(d = 2.1, h = 4, $fn = 16);
  }
  color("#222") translate([-3.5, PICO[2], -3.5]) cube([7, 1, 7]);
  color(C_INOX) translate([8, PICO[2], -5.5]) cube([9, 1.6, 11]);
  color("#b9c2c8") translate([-PICO[0] / 2 - 1.3, PICO[2], -4]) cube([5.5, 2.6, 8]);           // micro USB (embaixo)
  color("#e6c86e") translate([PICO[0] / 2 - PICO_ANT[1], PICO[2], -PICO_ANT[0] / 2]) cube([PICO_ANT[1] - 3.2, 0.2, PICO_ANT[0]]);   // área livre da antena (em cima)
}
module placa_a() translate([PLACA_A_C[0], Y_PLACA, PLACA_A_C[1]]) mirror([0, 1, 0]) {   // placa A PRÓPRIA: ADS1220 (TSSOP-16) + 2 fontes de corrente dos LEDs
  color(C_PCB) difference() {
    translate([-PLACA_A[0] / 2, 0, -PLACA_A[1] / 2]) cube([PLACA_A[0], PLACA_A[2], PLACA_A[1]]);
    for (sx = [-1, 1], sz = [-1, 1]) translate([sx * PLACA_A_F[0] / 2, -1, sz * PLACA_A_F[1] / 2]) rotate([-90, 0, 0]) cylinder(d = 3.2, h = 4, $fn = 16);
  }
  color("#222") translate([-2.5, PLACA_A[2], -2.2]) cube([5, 1.2, 4.4]);
  color("#f2f2f2") for (i = [0:3]) translate([-19.8 + i * 10, PLACA_A[2], -PLACA_A[1] / 2 + 6]) cube([JST[0], JST[2], JST[1]]);
}
module placa_potencia() translate([PERF_C[0], Y_PLACA, PERF_C[1]]) mirror([0, 1, 0]) {
  color("#d9c27a") difference() {
    translate([-PERF[0] / 2, 0, -PERF[1] / 2]) cube([PERF[0], PERF[2], PERF[1]]);
    for (sx = [-1, 1], sz = [-1, 1]) translate([sx * PERF_F[0] / 2, -1, sz * PERF_F[1] / 2]) rotate([-90, 0, 0]) cylinder(d = 3.2, h = 4, $fn = 16);
  }
  for (x = [-30, -16, -2]) color("#6a3d9a") translate([x, PERF[2] + 2.5, -DRV[1] / 2]) cube([DRV[0], DRV[2], DRV[1]]);
  color("#1d4fa0") translate([13, PERF[2] + 2.5, -REG5[1] / 2]) cube([REG5[0], REG5[2], REG5[1]]);
  color("#1d4fa0") translate([13, PERF[2] + 2.5, -16.5]) cube([REG3[1], REG3[2], REG3[0]]);
  color("#222") for (m = [[-30, DRV[1]], [-16, DRV[1]], [-2, DRV[1]], [13, REG5[1]]]) translate([m[0] + DRV[0] / 2 - 1.27, PERF[2], -m[1] / 2]) cube([2.54, 2.5, m[1]]);
}
module prensa_m12() translate([PRENSA_P[0], Y_CT + PAR, PRENSA_P[1]]) rotate([-90, 0, 0]) color("#7d848a") difference() {
  union() {
    translate([0, 0, -PRENSA12[3]]) cylinder(d = PRENSA12[0], h = PRENSA12[3] + 0.01);
    translate([0, 0, -PAR - H_CONTRA]) rotate(30) hex(PRENSA12[4], H_CONTRA);
    hex(PRENSA12[1], 6);
    translate([0, 0, 6]) cylinder(d1 = PRENSA12[1] * 1.05, d2 = PRENSA12[1] * 0.55, h = PRENSA12[2] - PRENSA12[3] - 6);
  }
  translate([0, 0, -50]) cylinder(d = 5.4, h = 100, $fn = 24);
}

// ======================= MANGUEIRAS E CABOS =======================
// Mangueiras de silicone 1,6 × 3,2; a amostra chega em PTFE 1/16" (Ø1,6); a cubeta tem tubo FEP (Ø1,6 ESTIMADO).
// AMOSTRA, OPA e PADRÃO entram no coletor por 3 tês; o RO (da linha do laboratório) entra na PONTA do coletor (lava o
// coletor inteiro e a cubeta); o coletor desce na entrada da cubeta; o DESCARTE puxa da saída e sai pela esquerda. As
// entradas (amostra e RO por trás, OPA e padrão pelos frascos à direita) descem no canal da direita e correm na frente
// das minis, cada uma na sua trilha (y e z próprios), até subir na ponta de baixo da sua mini.
function mtop(k) = [XM[k], Y_TUBO, ZM + MI_C[2] / 2 + MI_P + UNIAO[1]];
function mbot(k) = [XM[k], Y_TUBO, ZM - MI_C[2] / 2 - MI_P - UNIAO[1]];
Z_CUBTOPO = TB + FUNDO + CUB[1] + CUB_CON[1];
CUB_IN = [CCX - CUB_CON[2], CCY]; CUB_OUT = [CCX + CUB_CON[2], CCY];
Z_UNC = TB + TAMPA_TOPO + 6;
function ramal(k) = [mtop(k), [XM[k], Y_L, Z_COL - TE_CORPO / 2 - TE_BARB[1]]];
COLETOR = [mtop(4), [XM[4], Y_TUBO, Z_COL - 6], [XM[4] - 6, Y_L, Z_COL], [CUB_IN[0] + 8, Y_L, Z_COL], [CUB_IN[0], Y_L, Z_COL - 8], [CUB_IN[0], Y_L, Z_UNC + UNIAO[1]]];
DESC_IN = [[CUB_OUT[0], CUB_OUT[1], Z_UNC + UNIAO[1]], [CUB_OUT[0], CUB_OUT[1], 75], [XM[0] - 9, CCY, 75], [XM[0] - 9, YH, 75], [XM[0] - 9, YH, 31], [XM[0], YH, 31], mbot(0)];
DESC_OUT = [mtop(0), [XM[0], YH, 106], [-30, YH, 106]];
function trilha(k) = [[X_CAN, Y_LN[k], Z_LN[k]], [XM[k], Y_LN[k], Z_LN[k]], [XM[k], YH, Z_LN[k]], mbot(k)];
AMOSTRA = concat([[X_CAN, BD + 30, Z_LN[1]]], trilha(1));
RO_LINHA = concat([[X_CAN, BD + 30, Z_LN[4]]], trilha(4));
function cap(i) = let(f = FRASCOS[i]) [f[0] - 4.5, f[1], ZFR + 4 + dimf(f[2])[1] + 12 + 1.7];
SUC_OPA = concat([cap(0), cap(0) + [0, 0, 8], [BW + 8, FRASCOS[0][1], Z_ENT[0]], [X_CAN, FRASCOS[0][1], Z_ENT[0]]], trilha(2));
SUC_NH4 = concat([cap(1), [cap(1)[0], FRASCOS[1][1], Z_ENT[1] - 6], [BW + 8, FRASCOS[1][1], Z_ENT[1]], [X_CAN, FRASCOS[1][1], Z_ENT[1]], [X_CAN, Y_LN[3], Z_ENT[1]]], trilha(3));
FEP_IN = [[CUB_IN[0], CUB_IN[1], Z_CUBTOPO], [CUB_IN[0], CUB_IN[1], Z_UNC]];
FEP_OUT = [[CUB_OUT[0], CUB_OUT[1], Z_CUBTOPO], [CUB_OUT[0], CUB_OUT[1], Z_UNC]];
// cabos (Ø: 2 vias 2,5; 4 vias 3,5: ESTIMADO) — da tampa/cobertura até a parede esquerda da caixa
XC_IN = CX[0] + PAR + 6;
CABO_LED_AZ = [PB(180, HB + CAP[2], 0), PB(180, HB + CAP[2] + 8, 0), [CCX - HB - CAP[2] - 8, CABO_Y[0], CABO_ZS[0]], [XC_IN, CABO_Y[0], CABO_ZS[0]]];
CABO_DET_OPA = [PB(90, HB + PLACA_DET[2] + COB[2], 0), PB(90, HB + PLACA_DET[2] + COB[2] + 6, 0), [XC_IN, CABO_Y[2], CABO_ZS[2]]];
CABO_DET_CHL = [PB(270, HB + PLACA_DET[2] + COB[2], 0), [CCX, 7, TB + ZB], [CCX + 32, 7, TB + ZB], [CCX + 32, 7, CABO_ZS[1]], [CCX + 32, CABO_Y[1], CABO_ZS[1]], [XC_IN, CABO_Y[1], CABO_ZS[1]]];
CABO_LED_UV = [PB(0, HB + CAP[2], 0), PB(0, HB + CAP[2] + 4, 0), [CCX + HB + CAP[2] + 4, CABO_Y[3], CABO_ZS[3]], [XC_IN, CABO_Y[3], CABO_ZS[3]]];
CABO_24V = [[PRENSA_P[0], Y_CT + PAR + 25, PRENSA_P[1]], [PRENSA_P[0], BD + 40, PRENSA_P[1]]];
CABO_24V_DENTRO = [[PRENSA_P[0], Y_CT - PAR - 6, PRENSA_P[1]], [PRENSA_P[0], Y_CT - 11, PRENSA_P[1]], [PRENSA_P[0], Y_CT - 11, 70]];
function CABOS() = concat(
  [["coletor (RO → cubeta)", MANG, COLETOR, 0]],
  [for (k = [1:3]) [str("ramal ", NOME_MINI[k]), MANG, ramal(k), 0]],
  [["descarte: cubeta → mini", MANG, DESC_IN, 0], ["descarte: mini → bombona", MANG, DESC_OUT, 0], ["amostra (PTFE 1/16 pol.)", FEP, AMOSTRA, 0], ["RO (linha do laboratório)", MANG, RO_LINHA, 0]],
  [["sucção OPA", MANG, SUC_OPA, 0], ["sucção padrão NH4+", MANG, SUC_NH4, 0]],
  [["FEP entrada", FEP, FEP_IN, 0], ["FEP saída", FEP, FEP_OUT, 0]],
  [["cabo LED azul (2 vias)", 2.5, CABO_LED_AZ, 0], ["cabo detector OPA (4 vias)", 3.5, CABO_DET_OPA, 0], ["cabo detector clorofila (4 vias)", 3.5, CABO_DET_CHL, 0],
   ["cabo LED UV (2 vias)", 2.5, CABO_LED_UV, 0], ["cabo 24 V (fora)", 5, CABO_24V, 0], ["cabo 24 V (dentro)", 5, CABO_24V_DENTRO, 0]]);
module conexoes() {
  color("#f4f4ee") for (x = TES) translate([x, Y_L, Z_COL]) {
    cube(TE_CORPO, center = true);
    for (r = [[0, 90, 0], [0, -90, 0], [180, 0, 0]]) rotate(r) cylinder(d = TE_BARB[0], h = TE_CORPO / 2 + TE_BARB[1], $fn = 16);
  }
  color("#f4f4ee") for (k = [0:4]) { translate(mtop(k) - [0, 0, UNIAO[1]]) cylinder(d = UNIAO[0], h = UNIAO[1], $fn = 20); translate(mbot(k)) cylinder(d = UNIAO[0], h = UNIAO[1], $fn = 20); }
  color("#f4f4ee") for (c = [CUB_IN, CUB_OUT]) translate([c[0], c[1], Z_UNC]) cylinder(d = UNIAO[0], h = UNIAO[1], $fn = 20);
}
CORES_CABO = ["#f2f2f2", "#e8e8e0", "#d8d0a0", "#bfe3ea", "#9a9a9a", "#7a7a7a", "#e0e0ff", "#bfe3ea", "#7a8a3e", "#2e86c1", "#dddddd", "#dddddd", "#2f6ff0", "#333", "#333", "#7b4fd0", "#111", "#111"];
module cabos() { for (i = [0:len(CABOS()) - 1]) cabo(CABOS()[i][2], CABOS()[i][1], CORES_CABO[i]); conexoes(); }

// ======================= LISTA DE PEÇAS, MONTADA, PEÇA =======================
LISTA_PECAS = [
  ["base", 1, "impressa"], ["camara", 1, "impressa"], ["tampa_camara", 1, "impressa"], ["bucha_led", 2, "impressa"],
  ["espacador_opa", 1, "impressa"], ["espacador_chl", 1, "impressa"], ["tampa_led", 2, "impressa"], ["cobertura_det", 2, "impressa"],
  ["caixa", 1, "impressa"], ["tampa_caixa", 1, "impressa"], ["presilha_coletor", 1, "impressa"], ["regua_minis", 1, "impressa"],
  ["casco", 1, "impressa"], ["suporte_frascos", 1, "impressa"], ["acrilico", 1, "comprada"],
  ["cubeta", 1, "comprada"], ["rubi", 1, "comprada"], ["led_uv", 1, "comprada"], ["led_azul", 1, "comprada"],
  ["filtro_ex_uv", 1, "comprada"], ["filtro_ex_azul", 1, "comprada"], ["filtro_em_opa", 1, "comprada"], ["filtro_em_chl", 1, "comprada"],
  ["placa_det", 2, "comprada"], ["mini", 5, "comprada"], ["frasco", 2, "comprada"],
  ["pico_w", 1, "comprada"], ["placa_a", 1, "comprada"], ["placa_potencia", 1, "comprada"], ["prensa_m12", 1, "comprada"],
  ["cabos", 1, "cabo"]];
module montada(n, k = 0) {
  if (MARCO) { cube(1); translate([100, 0, 0]) cube(2); translate([0, 100, 0]) cube(3); translate([0, 0, 100]) cube(4); } else
  if (n == "base") base();
  else if (n == "camara") camara();
  else if (n == "tampa_camara") tampa_camara();
  else if (n == "bucha_led") bucha_led(k);
  else if (n == "espacador_opa") espacador_opa();
  else if (n == "espacador_chl") espacador_chl();
  else if (n == "tampa_led") tampa_led(k);
  else if (n == "cobertura_det") cobertura_det(k);
  else if (n == "caixa") caixa();
  else if (n == "tampa_caixa") tampa_caixa();
  else if (n == "presilha_coletor") presilha_coletor();
  else if (n == "regua_minis") regua_minis();
  else if (n == "suporte_frascos") suporte_frascos();
  else if (n == "casco") casco();
  else if (n == "acrilico") acrilico();
  else if (n == "cubeta") cubeta();
  else if (n == "rubi") rubi();
  else if (n == "led_uv") led_uv();
  else if (n == "led_azul") led_azul();
  else if (n == "filtro_ex_uv") filtro_ex_uv();
  else if (n == "filtro_ex_azul") filtro_ex_azul();
  else if (n == "filtro_em_opa") filtro_em_opa();
  else if (n == "filtro_em_chl") filtro_em_chl();
  else if (n == "placa_det") placa_det(k);
  else if (n == "mini") mini(k);
  else if (n == "frasco") frasco_c6(k);
  else if (n == "pico_w") pico_w();
  else if (n == "placa_a") placa_a();
  else if (n == "placa_potencia") placa_potencia();
  else if (n == "prensa_m12") prensa_m12();
  else if (n == "cabos") cabos();
}
// para imprimir (sem suporte)
module peca(n) {
  if (n == "base") montada(n);
  else if (n == "camara") translate([0, 0, -TB]) montada(n);                                                           // em pé
  else if (n == "tampa_camara") translate([0, 0, TB + TAMPA_TOPO]) rotate([180, 0, 0]) montada(n);                     // de cabeça para baixo
  else if (n == "bucha_led") translate([0, 0, HB - 0.05]) rotate([0, 0, 0]) rotate([0, 90, 0]) translate(-[CCX, CCY, TB + ZB]) montada(n, 0);   // ponta de fora na mesa
  else if (n == "espacador_opa") translate([0, 0, HB - 0.05]) rotate([-90, 0, 0]) translate(-[CCX, CCY, TB + ZB]) montada(n);                 // janela na mesa
  else if (n == "espacador_chl") translate([0, 0, HB - 0.05]) rotate([90, 0, 0]) translate(-[CCX, CCY, TB + ZB]) montada(n);
  else if (n == "tampa_led") translate([0, 0, HB + CAP[2]]) rotate([0, 90, 0]) translate(-[CCX, CCY, TB + ZB]) montada(n, 0);                 // face de fora na mesa
  else if (n == "cobertura_det") translate([0, 0, HB + PLACA_DET[2] + COB[2]]) rotate([-90, 0, 0]) translate(-[CCX, CCY, TB + ZB]) montada(n, 0);   // topo na mesa
  else if (n == "caixa") translate([0, 0, -Y_PF]) rotate([90, 0, 0]) montada(n);                                       // frente na mesa
  else if (n == "tampa_caixa") translate([0, 0, Y_CT + PAR]) rotate([-90, 0, 0]) montada(n);                         // face de fora na mesa (colunas das placas para cima)
  else if (n == "casco") translate([0, 0, Z_C1]) rotate([180, 0, 0]) montada(n);                                        // de cabeça para baixo (topo na mesa)
  else if (n == "presilha_coletor") translate([0, 0, -(Y_PF - T_PRES)]) rotate([90, 0, 0]) montada(n);   // frente na mesa (entrada de pressão para baixo)
  else if (n == "regua_minis") translate([0, 0, -Y_RG]) rotate([90, 0, 0]) montada(n);                  // frente na mesa (pernas para cima)
  else if (n == "suporte_frascos") montada(n);
}

// ======================= CONJUNTO =======================
EXP = vista == "explodida" ? 1 : 0;
module c6_conjunto() {
  // câmara e óptica (explodida: os braços saem para fora)
  translate([0, 0, 60 * EXP]) {
    color(C_PRETO) camara();
    if (mostrar_tampas) translate([0, 0, 45 * EXP]) color(C_PRETO2) tampa_camara();
    translate([0, 0, 25 * EXP]) { cubeta(); rubi(); }
    for (k = [0:1]) let(a = [0, 180][k], d = [cos(a), sin(a), 0] * EXP) {
      translate(d * 25) color(C_PRETO2) bucha_led(k); translate(d * 25) led(k); translate(d * 45) color(C_PRETO2) tampa_led(k);
    }
    for (k = [0:1]) let(a = [90, 270][k], d = [cos(a), sin(a), 0] * EXP) {
      translate(d * 20) placa_det(k); translate(d * 35) color(C_PRETO2) cobertura_det(k);
    }
    translate([18, 0, 0] * EXP) filtro_ex_uv(); translate([-18, 0, 0] * EXP) filtro_ex_azul();
    translate([0, 12, 0] * EXP) { filtro_em_opa(); color(C_PRETO2) espacador_opa(); }
    translate([0, -12, 0] * EXP) { filtro_em_chl(); color(C_PRETO2) espacador_chl(); }
  }
  color(C_ESC) base();
  if (mostrar_casco) translate([0, 0, 190 * EXP]) { color(C_CASCA) casco_osso(); color(C_LUZ) casco_luz(); }
  if (mostrar_casco) translate([0, -60 * EXP, 0]) acrilico();
  translate([0, 30 * EXP, 0]) {
    color(C_PRETO) caixa();
    for (k = [0:4]) translate([0, -30 * EXP, 0]) mini(k);
    translate([0, -55 * EXP, 0]) color(C_PRETO2) regua_minis();
    translate([0, 70 * EXP, 0]) {   // a tampa leva a eletrônica e o prensa-cabo
      if (mostrar_eletronica) { pico_w(); placa_a(); placa_potencia(); }
      prensa_m12();
      if (mostrar_tampas) color(C_TAMPA) tampa_caixa();
    }
    translate([0, -40 * EXP, 20 * EXP]) color(C_PRETO2) presilha_coletor();
  }
  translate([45 * EXP, 0, 0]) { color(C_CASCA) suporte_frascos(); if (mostrar_frascos) translate([0, 0, 70 * EXP]) for (k = [0:1]) frasco_c6(k); }
  if (mostrar_mangueiras && EXP == 0) cabos();
  if (mostrar_fixadores && EXP == 0) fixadores_vis();
}
// corte no plano do feixe: só a câmara e a óptica, cada peça cortada na sua cor (render com Manifold)
module meia() intersection() { children(); translate([-50, -50, -10]) cube([400, 400, TB + ZB + 10]); }
module c6_corte() {
  color(C_PRETO) meia() camara(); color(C_PRETO2) meia() cobertura_det(0); color(C_PRETO2) meia() cobertura_det(1);
  for (k = [0:1]) { color(C_PRETO2) meia() bucha_led(k); color(C_PRETO2) meia() tampa_led(k); meia() led(k); meia() placa_det(k); }
  color(C_PRETO2) meia() espacador_opa(); color(C_PRETO2) meia() espacador_chl();
  meia() filtro_ex_uv(); meia() filtro_ex_azul(); meia() filtro_em_opa(); meia() filtro_em_chl();
  color("#9fd3ea") meia() cubeta(); rubi();
  color(C_ESC) intersection() { base(); translate([CCX - 45, CCY - 45, -1]) cube([90, 90, 30]); }   // LOOP 132: a base é grafite como no conjunto (era o verde-água antigo)
  // feixes (só desenho): excitação e emissão
  color("#b48cff") translate(PB(0, 0, 0)) rotate([0, 90, 0]) cylinder(d = 0.6, h = 16);
  color("#4d8dff") translate(PB(180, 0, 0)) rotate([0, -90, 0]) cylinder(d = 0.6, h = 14.5);
  color("#5f62d8") translate(PB(90, 0, 0)) rotate([-90, 0, 0]) cylinder(d = 0.6, h = 21);
  color("#e03040") translate(PB(270, 0, 0)) rotate([90, 0, 0]) cylinder(d = 0.6, h = 21);
}
// ponto de entrada para a cena do laboratório (C9)
module c6_modelo() c6_conjunto();

// ======================= CONFERÊNCIAS =======================
ANT = [PICO_C[0], Y_PLACA, PICO_C[1] + PICO[0] / 2 - PICO_ANT[1] / 2];   // Pico em pé: antena em cima
DIST_ANT = min([for (f = METAL()) norm(f[1] - ANT)]);
// óptica: [nome, ponto de emissão (centro da ponta do LED), eixo para a cubeta, raio] e [nome, centro do fotodiodo, eixo]
OPTICA_LED = [for (k = [0:1]) let(a = [0, 180][k], L = [LED_UV, LED_AZ][k]) [["LED UV", "LED azul"][k], PB(a, HB - 0.05 - LED_ABA - L[0], 0), DENTRO(a), 2.0]];
OPTICA_DET = [for (k = [0:1]) let(a = [90, 270][k]) [["detector OPA", "detector clorofila"][k], PB(a, HB - OPT[2] - 0.01, 0), DENTRO(a), FD / 2]];
CUBETA_C = [CCX, CCY, TB + ZB]; CUBETA_CAM = [TB + FUNDO + CUB_Z - CUB_CAM[2] / 2, TB + FUNDO + CUB_Z + CUB_CAM[2] / 2];
JUNCOES = [];
if (PECA == "LISTA") {
  echo(LISTA = LISTA_PECAS); echo(FIX = FIXADORES()); echo(TRAVAS = []);
  echo(CABOS = [for (c = CABOS()) [c[0], c[1], c[2], c[3]]]);
  echo(OPTICA = [OPTICA_LED, OPTICA_DET, CUBETA_C, CUBETA_CAM, [for (q = [P1[0], RUBI_C, P2[0]]) CC3 + [q[0], q[1], ZB]]]);
  echo(DIST_ANT = DIST_ANT);
} else if (PECA != "") { if (MONTADA) montada(PECA, INST); else peca(PECA); }
else if (vista == "corte") c6_corte();
else c6_conjunto();
echo(str("C6: feixe a ", TB + ZB, " mm da bancada (Z da cubeta ", CUB_Z, "); metal mais perto da antena: ", round(DIST_ANT), " mm"));
