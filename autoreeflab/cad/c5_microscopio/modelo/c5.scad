// c5.scad — AutoReefLab · C5 Microscopia de FLUXO automática · MODELO DETALHADO (rodada C5b, 05/12/2026)
// Substitui o rascunho ../microscopio.scad (que continua lá; o mod_c5() dele agora chama c5_modelo() daqui).
//
// O QUE FAZ (decisão do usuário, V6): microscopia de fluxo 100 % automática. A mini da AMOSTRA puxa água do sump (PTFE
// 1/16") e enche a célula de fluxo na mesa do microscópio; a mini PARA (a peristáltica fecha a mangueira: o fluxo para);
// o OpenFlexure foca sozinho (autofoco do software dele) e fotografa campos ao longo do canal; volume de cada campo =
// área do campo × altura do canal (conhecida) → células/mL. A IA roda na central de visão. Depois o RO lava a célula e o
// DESCARTE puxa tudo para a bombona (nada volta ao sump). Saiu a câmara de Utermöhl e a Sedgewick-Rafter do rascunho.
//
// BASE: OpenFlexure Microscope v7, versão RMS motorizada (CERN-OHL-S-2.0), peças OFICIAIS geradas pelos .scad do projeto
// sem mudança (../of_stl/ = orientação de impressão; of_montado/ = já montadas, pelo gerar_of.scad + os módulos de
// montagem deles). Mesa XY e foco por flexão com 3 motores 28BYJ-48, Raspberry Pi 4 + Sangaboard v0.5 na gaveta,
// câmera Raspberry Pi v2, iluminação de transmissão (condensador com LED) deles.
// O QUE O AUTOREEFLAB ACRESCENTA: base (bandeja de gota) + 4 travas que prendem o suporte do OF sem furá-lo; berço da
// célula de fluxo na mesa XY (4 M3 nas porcas que a própria mesa do OF já tem) + 2 grampos; caixa das 3 minis e da
// eletrônica de potência; presilha do tê; a célula comprada (ibidi µ-Slide I 0.2 Luer) com 2 conectores Luer.
//
// SISTEMA DE COORDENADAS = o do OpenFlexure, subido TB: x para a direita (lado da gaveta), y para trás (motores e caixa),
// z para cima; eixo óptico em x = y = 0; a base fica em z 0…TB e o suporte do OF começa em z = TB.
// CONVENÇÕES (as da torre, C4 e C6): LISTA_PECAS = [nome, cópias, "impressa" | "of" | "comprada" | "cabo"];
//   montada(n, k) = cópia k no lugar; peca(n) = deitada para imprimir; FIXADORES() = [grupo, p, d, Lp, cabeça, fim, tam];
//   CABOS() = mangueiras e cabos como hull() de esferas [nome, Ø, pontos, limite]. "of" = peça do OpenFlexure (impressa
//   pelos STL oficiais, ou comprada pela lista deles) que entra no modelo e nos verificadores como um conjunto só.
// FONTES: LEIAME.md (links). O que não tem cota publicada está marcado ESTIMADO.

$fn = 48;
use <../../../../monitor-diy/modulo_bombas.scad>   // mini8(): a mini DC comprada (a mesma das torres e da C6)
use <../../../../monitor-diy/frascos.scad>         // frasco(v, cor): âmbar Boston 60 mL Ø42 × 95

// ======================= PAINEL =======================
vista = "montada";            // "montada" | "explodida" | "corte" (corta no plano y = 0, pelo eixo óptico)
PECA = ""; MONTADA = false; INST = 0; MARCO = false;
mostrar_of = true; mostrar_eletronica = true; mostrar_mangueiras = true; mostrar_fixadores = true; mostrar_tampas = true;

// ======================= OPENFLEXURE (parâmetros do projeto, lidos com o gerar_of.scad) =======================
OFD = "of_montado/";
TB = 4;                         // espessura da base: o suporte do OF assenta em z = TB
Z_ST = TB + 150;                // topo da mesa XY = sample_z (75) + base do corpo no suporte (75): medido no STL (150,0)
NUT_TETO = TB + 145;            // teto do alojamento da porca M3 da mesa (vão 141–145 medido no STL; leg_height + 1)
NUT_XY = 24.5 / sqrt(2);        // furos da mesa: leg_r 30 − stage_hole_inset 5,5 = 24,5, a 45° (each_leg)
Z_LENTE_COND = TB + 157.5;      // lente do condensador: condenser_z 110 + 75 − condenser_lens_z 27,5
Z_LED = TB + 187;               // LED da placa de iluminação: topo do condensador (185) + difusor 0,5 + espaçador 1,5
Z_OMBRO = TB + 105;             // ombro da objetiva: objective_shoulder_z 30 + 75; parfocal 45 → foco em Z_ST
Z_SENSOR = TB + 59.55;          // sensor da câmera v2: rms_camera_sensor_z −15,45 + 75
CURSO_Z = 2.05;                 // curso do foco (z_actuator_travel do OF)
// Câmera Raspberry Pi v2 (IMX219): área ativa 3,68 × 2,76 mm. Objetiva RMS plano 20×/0,40, 160 mm, parfocal 45 (a que o
// OF pede: ≥ 20×); lente de tubo f 50 → aumento no sensor 20 × 50/160 = 6,25 → campo de 0,589 × 0,442 mm.
CAMPO = [3.68, 2.76] / (20 * 50 / 160);

// ======================= PEÇAS COMPRADAS: MEDIDAS DAS FONTES =======================
// ibidi µ-Slide I 0.2 Luer (#80166, manual IN_801XX_I_luer v6.3): 25,5 × 75,5 (ISO 8037/1), canal 50 × 5,0 × 0,2 mm
// (50 µL), centro do canal a 37,75 da ponta e 12,75 da borda, Luer fêmea nas 2 pontas do canal (a 50,00 uma da outra),
// fundo ibidi Polymer Coverslip nº 1,5 (180 µm). ESTIMADO: espessura da placa (2,5) e o ressalto Luer (Ø7,5 × 6,5).
LAM = [75.5, 25.5]; H_LAM = 2.5; CANAL = [50, 5.0, 0.2]; FUNDO_LAM = 0.18; LUER_X = 25; LUER_F = [7.5, 6.5];
// Conector Luer macho com trava → barb 1/16" (Nordson MTLL210-1, nylon): colar, corpo e barb ESTIMADOS (desenho não baixou).
LUER_COLAR = [10.5, 7.9, 6]; LUER_CORPO = [7, 4]; TE_BARB = [2.39, 7];
Z_LUER_TOPO = Z_ST + H_LAM + LUER_F[1];             // topo do ressalto Luer
Z_BARB = Z_LUER_TOPO + 0.5 + 2 + LUER_CORPO[1] + TE_BARB[1];   // ponta do barb (onde a mangueira termina)
// Pololu DRV8833 #2130: 12,7 × 20,3 × 1,57. D24V5F3 #2842: 10,2 × 12,7 × 1,8. D24V50F5 #2851: 17,8 × 20,3 × 8,9 (0,7 × 0,8 × 0,35").
DRV = [12.7, 20.3, 1.6]; REG3 = [10.2, 12.7, 1.8]; REG5 = [17.8, 20.3, 8.9];
// Lapp SKINTOP ST-M M12 × 1,5: aperta 3,5–7, chave 15, comprimento 30, rosca 8; contraporca GMP-GL-M chave 17.
PRENSA12 = [12, 15, 30, 8, 17]; H_CONTRA = 5;   // altura da contraporca: ESTIMADO
// Mini DC (cópia de monitor-diy/modulo_bombas.scad r17). Divisão cabeça/motor ESTIMADA.
MI_C = [12, 11.7, 14.5]; MI_ML = 31.8 - 12; MI_P = 6;
TE_CORPO = 5;                  // tê Nordson T210-1: corpo ESTIMADO
UNIAO = [4, 8];                // união barbada reta mini → silicone: ESTIMADO (como a torre)
MANG = 3.2; PTFE = 1.6;        // silicone 1,6 × 3,2; PTFE 1/16"
// Insertos ruthex e parafusos (os mesmos da C4/C6).
function d_ins(t) = 4.0;
function l_ins(t) = 5.7;
function d_passa(t) = 3.4;

// ======================= LAYOUT =======================
BX = [-116, 112]; BY = [-66, 168]; RIM = [2.5, 10];     // base (bandeja de gota)
// a gaveta do Pi (OF) sai em +x a 2 mm da base: nesse trecho a borda baixa para 1,5 (segura ~1,5 mm de lâmina d'água)
GAV_Y = [-45, 85]; RIM_GAV = 1.5;
FRASCO = [-88, 86, 60];                                  // RO: x, y, mL
function dimf(v) = v >= 60 ? [42, 95] : [33, 75];
// travas do suporte: [vértice/ponto da parede de fora (no chão do suporte), [t1, n1], [t2, n2], nome]: t = direção da face
// a partir do ponto, n = normal para fora (do contorno do suporte.stl em z = 30). A trava_fd fica NA QUINA da
// frente-direita e a trava_ef NA QUINA da esquerda (abraçam as 2 faces de cada quina): são elas que não deixam o suporte
// girar em z. A trava_et e a trava_t ficam no meio de uma face (t2 = −t1).
TRAVAS = [[[33.2, -46.5], [[-1, 0], [0, -1]], [[0.506, 0.861], [0.861, -0.506]], "trava_fd"],
          [[-85.2, 42.0], [[0.508, -0.861], [-0.861, -0.508]], [[0.860, 0.510], [-0.510, 0.860]], "trava_ef"],
          [[-47.0, 66.9], [[0.860, 0.510], [-0.510, 0.860]], [[-0.860, -0.510], [-0.510, 0.860]], "trava_et"],
          [[0, 86.7], [[1, 0], [0, 1]], [[-1, 0], [0, 1]], "trava_t"]];
TV = [8, 14, 62];              // comprimento ao longo de cada face, profundidade (para fora), altura da trava
// berço da célula na mesa
BER = [46, 24]; SAIA = [33, 8]; BOLSO = LAM / 2 + [0.2, 0.2];
GR = [31, 45, 22, 3];          // grampo: x0, x1, meia largura, espessura
// caixa das minis + eletrônica
CX = [-92, 92]; Y_PF = 112; FW = 5; Y_FI = Y_PF + FW; Y_CT = 160; CZ = [TB, 118]; PAR = 3;
XM = [-40, 0, 40]; ZM = 64; NOME_MINI = ["RO", "amostra", "descarte"];
Y_MB = Y_PF + 2; Y_TUBO = Y_MB - MI_C[1] / 2;
W_COL = 12;                    // colunas da placa: o fio da mini sai do passa-fio até y 128
PERF = [60, 36, 1.6]; PERF_C = [0, 60]; PERF_F = [55, 30];   // placa perfurada (ESTIMADO, cortada de placa padrão)
PRENSAS = [[136, 40], [136, 85]];                          // y, z na parede direita: 24 V; cabo para a gaveta do Pi
// presilha do tê
T_PRES = 12; Y_L = Y_PF - 6; Z_TE = 100; X_TE = -20; PRES_TE = [-36, -4, 90, 110];

// ======================= CORES (paleta A) =======================
C_OSSO = "#dcd6c8"; C_GRAF = "#2b2f2e"; C_INOX = "#c0c6cc"; C_LATAO = "#c9a227"; C_VIDRO = "#cfe6ee";
C_PCB = "#2b2f2e"; C_DET = "#2f6f73";   // cor só de detalhe

// ======================= UTILIDADES =======================
module eixo(d) rotate([0, acos(d[2] / norm(d)), atan2(d[1], d[0])]) children();
module caixa_xyz(a, b) translate(a) cube(b - a);
module hex(af, h) cylinder(r = af / sqrt(3), h = h, $fn = 6);
module cabo(pts, d, cor) color(cor) for (i = [0:len(pts) - 2]) hull() { translate(pts[i]) sphere(d = d, $fn = 12); translate(pts[i + 1]) sphere(d = d, $fn = 12); }
module of_stl(g) translate([0, 0, TB]) import(str(OFD, g, ".stl"), convexity = 6);
// suporte do OF com folga de 0,15 (0,1 em z) (casca convexa): as travas são recortadas dele e abraçam a parede e o chanfro de cima
module suporte_folga() hull() for (dx = [-0.15, 0.15], dy = [-0.15, 0.15], dz = [0, 0.1]) translate([dx, dy, TB + dz]) import(str(OFD, "suporte.stl"), convexity = 6);
function rot2(v, a) = [v[0] * cos(a) - v[1] * sin(a), v[0] * sin(a) + v[1] * cos(a)];
function tv_pt(t, k, u, v) = let(a = t[k + 1]) [t[0][0] + u * a[1][0] + v * a[0][0], t[0][1] + u * a[1][1] + v * a[0][1]];

// ======================= FIXADORES =======================
F_TRAVA = [for (i = [0:3]) for (k = [0, 1]) let(p = tv_pt(TRAVAS[i], k, 6, 3.8)) [str("base-", TRAVAS[i][3], " (inox M3)"), [p[0], p[1], 0], [0, 0, 1], TB, "esc", "ins", "M3"]];
// berço → mesa do OF: as 4 porcas M3 vão nos alojamentos que a mesa já tem (os das presilhas de lâmina do OF)
F_BER = [for (sx = [-1, 1], sy = [-1, 1]) ["berço-mesa OF (inox M3 + porca do OF)", [sx * NUT_XY, sy * NUT_XY, Z_ST + H_LAM], [0, 0, -1], Z_ST + H_LAM - NUT_TETO, "pan", "porca", "M3"]];
F_GR = [for (s = [1, -1], sy = [-1, 1]) ["grampo-berço (inox M3)", [s * 41, sy * 18, Z_ST + H_LAM + GR[3]], [0, 0, -1], GR[3], "pan", "ins", "M3"]];
F_BCX = [for (x = [-70, 70], y = [128, 150]) ["base-caixa (inox M3)", [x, y, 0], [0, 0, 1], TB, "esc", "ins", "M3"]];
TAMPA_XZ = [[-84.5, 28], [78, 28], [-84.5, 110.5], [84.5, 110.5], [0, 28]];   // as de baixo a z 28: a chave passa por cima da borda da base
F_TCX = [for (q = TAMPA_XZ) ["tampa-caixa (inox M3)", [q[0], Y_CT + PAR, q[1]], [0, -1, 0], PAR, "esc", "ins", "M3"]];
F_PERF = [for (sx = [-1, 1], sz = [-1, 1]) ["perfurada-coluna (inox M3)", [PERF_C[0] + sx * PERF_F[0] / 2, Y_FI + W_COL + PERF[2], PERF_C[1] + sz * PERF_F[1] / 2], [0, -1, 0], PERF[2], "pan", "ins", "M3"]];
F_TE = [for (q = [[-31, 106], [-9, 94]]) ["presilha_te-caixa (inox M3)", [q[0], Y_PF - T_PRES, q[1]], [0, 1, 0], T_PRES + FW, "pan", "ins", "M3"]];
function FIXADORES() = concat(F_TRAVA, F_BER, F_GR, F_BCX, F_TCX, F_PERF, F_TE);

module furos_passa(L) for (f = L) translate(f[1]) eixo(f[2]) {
  translate([0, 0, -0.01]) cylinder(d = d_passa(f[6]), h = f[3] + 0.02, $fn = 16);
  if (f[4] == "esc") translate([0, 0, -0.01]) cylinder(d1 = 6.9, d2 = 3.4, h = 1.75, $fn = 24);
}
module furos_ins(L) for (f = L) translate(f[1]) eixo(f[2]) translate([0, 0, f[3] - 0.3]) cylinder(d = d_ins(f[6]), h = l_ins(f[6]) + 0.6, $fn = 20);
module fixadores_vis() for (f = FIXADORES()) let(m = f[6])
  color(C_INOX) translate(f[1]) eixo(f[2]) {
    if (f[4] == "esc") cylinder(d1 = 6.6, d2 = 3, h = 1.7, $fn = 16); else translate([0, 0, -2.4]) cylinder(d = 5.6, h = 2.4, $fn = 16);
    cylinder(d = d_passa(m) - 0.5, h = f[3] + (f[5] == "ins" ? l_ins(m) : 2.4) - 0.3, $fn = 12);
    if (f[5] == "ins") color(C_LATAO) translate([0, 0, f[3]]) difference() { cylinder(d = d_ins(m) + 0.4, h = l_ins(m), $fn = 16); translate([0, 0, -1]) cylinder(d = d_passa(m) - 0.4, h = 9, $fn = 12); }
    else translate([0, 0, f[3]]) rotate(90) hex(5.5, 2.4);
  }

// ======================= 1. BASE (bandeja de gota) =======================
module base() difference() {
  union() {
    caixa_xyz([BX[0], BY[0], 0], [BX[1], BY[1], TB]);
    difference() { caixa_xyz([BX[0], BY[0], 0], [BX[1], BY[1], TB + RIM[1]]); caixa_xyz([BX[0] + RIM[0], BY[0] + RIM[0], TB], [BX[1] - RIM[0], BY[1] - RIM[0], TB + RIM[1] + 1]); }
    translate([FRASCO[0], FRASCO[1], TB - 0.01]) cylinder(d = dimf(FRASCO[2])[0] + 0.8 + 4.8, h = 10);
  }
  translate([FRASCO[0], FRASCO[1], TB]) cylinder(d = dimf(FRASCO[2])[0] + 0.8, h = 12);   // anel do frasco (folga 0,4)
  caixa_xyz([BX[1] - RIM[0] - 1, GAV_Y[0], TB + RIM_GAV], [BX[1] + 1, GAV_Y[1], TB + RIM[1] + 1]);   // borda baixa na saída da gaveta
  furos_passa(F_TRAVA); furos_passa(F_BCX);
  translate([FRASCO[0], FRASCO[1] - 29, TB - 0.6]) linear_extrude(1) text("RO", size = 4, halign = "center", valign = "center");
  translate([-40, -57, TB - 0.6]) linear_extrude(1) text("AutoReefLab · C5 microscopia de fluxo", size = 3, halign = "center", valign = "center");
}

// ======================= 2. TRAVAS DO SUPORTE (o suporte do OF não é furado) =======================
// Coluna de 14 × 14 × 62 encostada por fora na parede do suporte; a língua de cima assenta no chanfro do suporte e não
// deixa ele subir. As 4 travas juntas não deixam o suporte andar em x, y nem girar. Cada uma: 2 M3 escareados por baixo
// da base, em insertos na coluna. Recortadas da casca do suporte com folga de 0,15.
// cada metade: bloco alinhado com uma face (lados a 90° da face: o recorte não deixa aresta viva fina); a trava é a casca
// convexa das 2 metades (coluna) + a língua com a parte de baixo a 45°, recortadas da casca do suporte
module tv_metade(t, k, y0, y1, z0, z1) let(a = t[k + 1]) translate([t[0][0], t[0][1], TB + z0])
  multmatrix([[a[0][0], a[1][0], 0, 0], [a[0][1], a[1][1], 0, 0], [0, 0, 1, 0]]) translate([0, y0, 0]) cube([TV[0], y1 - y0, z1 - z0]);
module trava(i) let(t = TRAVAS[i]) difference() {
  union() {
    hull() for (k = [0, 1]) tv_metade(t, k, -3, TV[1], 0, TV[2]);
    hull() for (k = [0, 1]) { tv_metade(t, k, -1, TV[1], TV[2] - 12, TV[2] - 11); tv_metade(t, k, -9, TV[1], TV[2] - 4, TV[2]); }
  }
  suporte_folga();
  furos_ins([for (f = F_TRAVA) if (f[0] == str("base-", t[3], " (inox M3)")) f]);
}
module trava_fd() trava(0);
module trava_ef() trava(1);
module trava_et() trava(2);
module trava_t() trava(3);

// ======================= 3. BERÇO DA CÉLULA + GRAMPOS (na mesa XY do OF) =======================
// Placa de H_LAM com o bolso vazado da lâmina (a lâmina assenta direto na mesa: o fundo dela fica no plano focal do OF,
// sample_z). 4 M3 nas porcas dos alojamentos da mesa. Nas pontas (|x| ≥ 33, onde não há nada do corpo embaixo) desce uma
// saia de 8 mm que leva os insertos dos grampos. Imprime de cabeça para baixo (topo na mesa).
module berco() difference() {
  union() {
    caixa_xyz([-BER[0], -BER[1], Z_ST], [BER[0], BER[1], Z_ST + H_LAM]);
    for (s = [-1, 1]) caixa_xyz([s > 0 ? SAIA[0] : -BER[0], -BER[1], Z_ST - SAIA[1]], [s > 0 ? BER[0] : -SAIA[0], BER[1], Z_ST + 0.01]);
  }
  caixa_xyz([-BOLSO[0], -BOLSO[1], Z_ST - 1], [BOLSO[0], BOLSO[1], Z_ST + H_LAM + 1]);
  furos_passa(F_BER); furos_ins(F_GR);
  translate([0, -20.5, Z_ST + H_LAM - 0.6]) linear_extrude(1) text("C5", size = 4, halign = "center", valign = "center");
  translate([-40, 0, Z_ST + H_LAM - 0.6]) linear_extrude(1) text("entra", size = 2.5, halign = "center", valign = "center");
}
// grampo: barra de 3 que aperta a ponta da lâmina (depois do ressalto Luer) contra a mesa; k = 0 em +x, k = 1 em −x
module grampo(k) let(s = k == 0 ? 1 : -1) difference() {
  caixa_xyz([s > 0 ? GR[0] : -GR[1], -GR[2], Z_ST + H_LAM], [s > 0 ? GR[1] : -GR[0], GR[2], Z_ST + H_LAM + GR[3]]);
  furos_passa([for (f = F_GR) if (f[1][0] * s > 0) f]);
}

// ======================= 4. CAIXA DAS MINIS + ELETRÔNICA DE POTÊNCIA (atrás do microscópio) =======================
// Parede da frente com as 3 minis (berço de 2 mm + abraçadeira de nylon, como a torre e a C6); atrás dela, na caixa
// fechada: placa perfurada com 2 DRV8833 e os reguladores. 2 prensa-cabos M12 na parede direita: 24 V do trilho e o cabo
// que leva 5 V + os sinais à gaveta do Pi. Tampa de trás com 5 M3 escareados. Imprime com a FRENTE na mesa.
module caixa() difference() {
  union() {
    difference() {
      caixa_xyz([CX[0], Y_PF, CZ[0]], [CX[1], Y_CT, CZ[1]]);
      caixa_xyz([CX[0] + PAR, Y_FI, CZ[0] + PAR], [CX[1] - PAR, Y_CT + 1, CZ[1] - PAR]);
    }
    for (q = TAMPA_XZ) caixa_xyz([q[0] - 4.5, Y_FI - 0.01, q[1] - 4.5], [q[0] + 4.5, Y_CT, q[1] + 4.5]);
    for (f = F_BCX) caixa_xyz([f[1][0] - 5, Y_FI - 0.01, CZ[0] + PAR - 0.01], [f[1][0] + 5, f[1][1] + 5, CZ[0] + PAR + 8]);
    for (f = F_PERF) translate([f[1][0], Y_FI - 0.01, f[1][2]]) rotate([-90, 0, 0]) cylinder(d = 8.5, h = W_COL + 0.01);
    for (f = F_TE) translate([f[1][0], Y_FI - 0.01, f[1][2]]) rotate([-90, 0, 0]) cylinder(d = 9, h = 7.5);
  }
  for (x = XM) {
    caixa_xyz([x - MI_C[0] / 2 - 0.2, Y_PF - 1, ZM - MI_C[2] / 2 - 0.2], [x + MI_C[0] / 2 + 0.2, Y_MB + 0.2, ZM + MI_C[2] / 2 + 0.2]);
    translate([x + MI_C[0] / 2 - 0.1, Y_TUBO, ZM]) rotate([0, 90, 0]) cylinder(d = 10.6, h = MI_ML + 0.8, $fn = 32);
    caixa_xyz([x + 21.3, Y_PF - 1, ZM - 2.5], [x + 26.3, Y_FI + 1, ZM + 2.5]);                              // passa-fio
    for (z = [ZM + MI_C[2] / 2 - 0.2, ZM - MI_C[2] / 2 - 1.4]) caixa_xyz([x - 5.85, Y_PF - 1, z], [x - 2.65, Y_FI + 1, z + 1.6]);
  }
  for (p = PRENSAS) translate([CX[1] + 1, p[0], p[1]]) rotate([0, -90, 0]) linear_extrude(PAR + 2) hull() { circle(d = PRENSA12[0] + 0.3); translate([0, (PRENSA12[0] + 0.3) / 2 * sqrt(2)]) square(0.01, center = true); }
  furos_ins(F_TCX); furos_ins(F_BCX); furos_ins(F_PERF); furos_ins(F_TE); furos_passa(F_TE);
  translate([CX[1] - 0.6, 148, 110]) rotate([90, 0, 90]) linear_extrude(1) text("C5", size = 6, halign = "center", valign = "center");
  for (i = [0:2]) translate([XM[i], Y_PF + 0.6, ZM + 14]) rotate([90, 0, 0]) linear_extrude(1) text(NOME_MINI[i], size = 3.5, halign = "center", valign = "center");
}
module tampa_caixa() difference() {
  caixa_xyz([CX[0], Y_CT, CZ[0]], [CX[1], Y_CT + PAR, CZ[1]]);
  furos_passa(F_TCX);
  translate([0, Y_CT + PAR - 0.6, 65]) rotate([90, 0, 180]) linear_extrude(1) text("AutoReefLab · C5", size = 8, halign = "center", valign = "center");
}
// presilha do tê: o RO e a amostra entram pelos lados, o coletor sai por cima; tê e mangueiras entram por pressão pela frente
module presilha_te() difference() {
  caixa_xyz([PRES_TE[0], Y_PF - T_PRES, PRES_TE[2]], [PRES_TE[1], Y_PF, PRES_TE[3]]);
  translate([PRES_TE[0] - 1, Y_L, Z_TE]) rotate([0, 90, 0]) cylinder(d = MANG + 0.2, h = PRES_TE[1] - PRES_TE[0] + 2, $fn = 24);
  caixa_xyz([PRES_TE[0] - 1, Y_PF - T_PRES - 1, Z_TE - 1.3], [PRES_TE[1] + 1, Y_L, Z_TE + 1.3]);                  // entrada de pressão
  caixa_xyz([X_TE - 3.2, Y_PF - T_PRES - 1, Z_TE - 3.2], [X_TE + 3.2, Y_L + 3.2, Z_TE + 3.2]);                      // corpo do tê
  caixa_xyz([X_TE - 1.7, Y_PF - T_PRES - 1, Z_TE], [X_TE + 1.7, Y_L + 1.7, PRES_TE[3] + 1]);                        // barb de cima
  furos_passa(F_TE);
}

// ======================= COMPRADAS =======================
// célula de fluxo ibidi µ-Slide I 0.2 Luer: placa + canal (vão) + 2 ressaltos Luer fêmea
module lamina() color(C_VIDRO, 0.55) difference() {
  union() {
    translate([-LAM[0] / 2, -LAM[1] / 2, Z_ST]) cube([LAM[0], LAM[1], H_LAM]);
    for (s = [-1, 1]) translate([s * LUER_X, 0, Z_ST + H_LAM - 0.01]) cylinder(d = LUER_F[0], h = LUER_F[1] + 0.01);
  }
  translate([-CANAL[0] / 2, -CANAL[1] / 2, Z_ST + FUNDO_LAM]) cube(CANAL);
  for (s = [-1, 1]) translate([s * LUER_X, 0, Z_ST + FUNDO_LAM + 0.05]) cylinder(d = 4.3, h = 20, $fn = 24);   // cone Luer (Ø ISO 80369-7 ~4,3)
}
// conector Luer macho com trava → barb 1/16" (k = 0 entrada em −x, k = 1 saída em +x)
module luer(k) let(x = [-1, 1][k] * LUER_X) color(C_GRAF) translate([x, 0, Z_LUER_TOPO]) {
  difference() { translate([0, 0, -LUER_COLAR[2] + 0.5]) cylinder(d = LUER_COLAR[0], h = LUER_COLAR[2], $fn = 6); translate([0, 0, -LUER_COLAR[2]]) cylinder(d = LUER_COLAR[1], h = LUER_COLAR[2] + 0.5, $fn = 32); }
  translate([0, 0, 0.5]) cylinder(d = LUER_COLAR[0], h = 2, $fn = 6);
  translate([0, 0, 2.5]) cylinder(d = LUER_CORPO[0], h = LUER_CORPO[1], $fn = 6);
  translate([0, 0, 2.5 + LUER_CORPO[1] - 0.01]) cylinder(d = TE_BARB[0], h = TE_BARB[1] + 0.01, $fn = 16);
}
module abracadeira(k) let(x = XM[k] - 4.25, z0 = ZM - MI_C[2] / 2, z1 = ZM + MI_C[2] / 2, yf = Y_MB - MI_C[1]) color("#f1efe6") {
  caixa_xyz([x - 1.25, yf - 1, z0 - 1], [x + 1.25, yf, z1 + 1]);
  caixa_xyz([x - 1.25, yf - 1, z1], [x + 1.25, Y_FI + 1, z1 + 1]);
  caixa_xyz([x - 1.25, yf - 1, z0 - 1], [x + 1.25, Y_FI + 1, z0]);
  caixa_xyz([x - 1.25, Y_FI, z0 - 1], [x + 1.25, Y_FI + 1, z1 + 1]);
  caixa_xyz([x - 1.75, Y_FI + 1, ZM - 2.5], [x + 1.75, Y_FI + 4, ZM + 2.5]);
}
module mini(k) translate([XM[k], Y_MB, ZM]) mini8();
module frasco_ro() translate([FRASCO[0], FRASCO[1], TB]) frasco(FRASCO[2], "#bfe3ea");
// placa perfurada: 2 DRV8833 (3 minis; 1 canal de reserva), D24V5F3 (3,3 V: VM das minis), D24V50F5 (5 V 5 A: Pi + Sangaboard + motores)
module placa_potencia() translate([PERF_C[0], Y_FI + W_COL, PERF_C[1]]) {
  color("#d9c27a") difference() {
    translate([-PERF[0] / 2, 0, -PERF[1] / 2]) cube([PERF[0], PERF[2], PERF[1]]);
    for (sx = [-1, 1], sz = [-1, 1]) translate([sx * PERF_F[0] / 2, -1, sz * PERF_F[1] / 2]) rotate([-90, 0, 0]) cylinder(d = 3.2, h = 4, $fn = 16);
  }
  color(C_GRAF) {
    for (x = [-29, -15]) translate([x, PERF[2] + 2.5, -DRV[1] / 2]) cube([DRV[0], DRV[2], DRV[1]]);         // 2 DRV8833 em barra de pino
    translate([-0.5, PERF[2] + 2.5, -REG3[1] / 2]) cube([REG3[0], REG3[2], REG3[1]]);                      // D24V5F3
    translate([11, PERF[2] + 0.5, -REG5[1] / 2]) cube([REG5[0], REG5[2], REG5[1]]);                        // D24V50F5 (17,8 × 20,3 × 8,9)
    for (m = [[-29, DRV[1]], [-15, DRV[1]], [-0.5, REG3[1]]]) translate([m[0] + DRV[0] / 2 - 1.27, PERF[2], -m[1] / 2]) cube([2.54, 2.5, m[1]]);
  }
}
module prensa_m12(k) translate([CX[1], PRENSAS[k][0], PRENSAS[k][1]]) rotate([0, 90, 0]) color(C_GRAF) difference() {
  union() {
    translate([0, 0, -PRENSA12[3]]) cylinder(d = PRENSA12[0], h = PRENSA12[3] + 0.01);
    translate([0, 0, -PAR - H_CONTRA]) rotate(30) hex(PRENSA12[4], H_CONTRA);
    hex(PRENSA12[1], 6);
    translate([0, 0, 6]) cylinder(d1 = PRENSA12[1] * 1.05, d2 = PRENSA12[1] * 0.55, h = PRENSA12[2] - PRENSA12[3] - 6);
  }
  translate([0, 0, -50]) cylinder(d = 7, h = 100, $fn = 24);   // passagem até o Ø máximo que o SKINTOP M12 aperta (7)
}

// ======================= MANGUEIRAS E CABOS =======================
// Fluxo: RO (frasco) e AMOSTRA (sump, PTFE 1/16") → minis → tê → COLETOR → Luer de entrada (−x) → canal → Luer de saída
// (+x) → mini do DESCARTE → bombona. As mangueiras da célula são de silicone (a mesa anda ±3,6 mm: a curva absorve).
function mtop(k) = [XM[k], Y_TUBO, ZM + MI_C[2] / 2 + MI_P + UNIAO[1]];
function mbot(k) = [XM[k], Y_TUBO, ZM - MI_C[2] / 2 - MI_P - UNIAO[1]];
Z_ARCO = 192;                    // altura das mangueiras que passam por cima dos motores do OF até a célula
LIN_RO = [mtop(0), [XM[0], Y_TUBO, 92], [XM[0], Y_L, Z_TE], [X_TE - TE_CORPO / 2 - TE_BARB[1], Y_L, Z_TE]];
LIN_AM = [mtop(1), [XM[1], Y_TUBO, 92], [XM[1], Y_L, Z_TE], [X_TE + TE_CORPO / 2 + TE_BARB[1], Y_L, Z_TE]];
COLETOR = [[X_TE, Y_L, Z_TE + TE_CORPO / 2 + TE_BARB[1]], [X_TE, Y_L, Z_ARCO - 6], [-40, 80, Z_ARCO], [-40, 12, Z_ARCO], [-LUER_X, 0, Z_ARCO - 4], [-LUER_X, 0, Z_BARB + 1.7]];
DESC_IN = [[LUER_X, 0, Z_BARB + 1.7], [LUER_X, 0, Z_ARCO - 4], [40, 12, Z_ARCO], [40, 80, Z_ARCO], [70, 100, Z_ARCO - 6], [70, 100, 36], [XM[2], Y_TUBO, 36], mbot(2)];
DESC_OUT = [mtop(2), [XM[2], Y_TUBO, 100], [XM[2] + 4, 106, 120], [150, 106, 120]];
AMOSTRA = [[150, 104, 26], [8, 104, 26], [XM[1], Y_TUBO, 30], mbot(1)];
SUC_RO = let(zt = TB + dimf(FRASCO[2])[1] + 12) [[FRASCO[0] - 4.5, FRASCO[1], zt + 1.7], [FRASCO[0] - 4.5, FRASCO[1], zt + 12], [-54, 100, zt + 12], [-54, 100, 36], [XM[0], Y_TUBO, 36], mbot(0)];
// cabos: 24 V (Ø5) e o cabo da gaveta (5 V + GND + 6 sinais dos DRV8833, Ø6,5: ESTIMADO) — entra na gaveta do OF pela
// abertura das portas USB do Pi e pluga no conector de 40 pinos empilhável da Sangaboard.
P_TIP = CX[1] + PRENSA12[2] - PRENSA12[3];
CABO_24V = [[P_TIP, PRENSAS[0][0], PRENSAS[0][1]], [170, PRENSAS[0][0], PRENSAS[0][1]]];
CABO_PI = [[P_TIP, PRENSAS[1][0], PRENSAS[1][1]], [125, PRENSAS[1][0], PRENSAS[1][1]], [125, 20, 40], [95, 20, 30]];
CABO_24V_DENTRO = [[CX[1] - PAR - 6, PRENSAS[0][0], PRENSAS[0][1]], [60, PRENSAS[0][0], PRENSAS[0][1]], [20, 146, 60]];
CABO_PI_DENTRO = [[CX[1] - PAR - 6, PRENSAS[1][0], PRENSAS[1][1]], [60, PRENSAS[1][0], PRENSAS[1][1]], [-10, 146, 70]];
function CABOS() = [
  ["RO: mini → tê", MANG, LIN_RO, 0], ["amostra: mini → tê", MANG, LIN_AM, 0], ["coletor: tê → célula", MANG, COLETOR, 0],
  ["descarte: célula → mini", MANG, DESC_IN, 0], ["descarte: mini → bombona", MANG, DESC_OUT, 0], ["amostra (PTFE 1/16 pol.) do sump", PTFE, AMOSTRA, 0],
  ["sucção do RO", MANG, SUC_RO, 0], ["cabo 24 V (fora)", 5, CABO_24V, 0], ["cabo da gaveta do Pi (fora)", 6.5, CABO_PI, 0],
  ["cabo 24 V (dentro)", 5, CABO_24V_DENTRO, 0], ["cabo da gaveta (dentro)", 6.5, CABO_PI_DENTRO, 0]];
module conexoes() color("#f4f4ee") {
  translate([X_TE, Y_L, Z_TE]) { cube(TE_CORPO, center = true); for (r = [[0, 90, 0], [0, -90, 0], [0, 0, 0]]) rotate(r) cylinder(d = TE_BARB[0], h = TE_CORPO / 2 + TE_BARB[1], $fn = 16); }
  for (k = [0:2]) { translate(mtop(k) - [0, 0, UNIAO[1]]) cylinder(d = UNIAO[0], h = UNIAO[1], $fn = 20); translate(mbot(k)) cylinder(d = UNIAO[0], h = UNIAO[1], $fn = 20); }
}
CORES_CABO = ["#bfe3ea", "#e8e8e0", "#e8e8e0", "#d8d0a0", "#d8d0a0", "#f2f2f2", "#bfe3ea", C_GRAF, C_GRAF, C_GRAF, C_GRAF];
module cabos() { for (i = [0:len(CABOS()) - 1]) cabo(CABOS()[i][2], CABOS()[i][1], CORES_CABO[i]); conexoes(); }

// ======================= LISTA DE PEÇAS, MONTADA, PEÇA =======================
OF_GRUPOS = ["suporte", "corpo_optica", "iluminacao", "motores", "atuadores", "gaveta"];
LISTA_PECAS = concat(
  [["base", 1, "impressa"], ["trava_fd", 1, "impressa"], ["trava_ef", 1, "impressa"], ["trava_et", 1, "impressa"], ["trava_t", 1, "impressa"],
   ["berco", 1, "impressa"], ["grampo", 2, "impressa"], ["caixa", 1, "impressa"], ["tampa_caixa", 1, "impressa"], ["presilha_te", 1, "impressa"]],
  [for (g = OF_GRUPOS) [str("of_", g), 1, "of"]],
  [["lamina", 1, "comprada"], ["luer", 2, "comprada"], ["mini", 3, "comprada"], ["abracadeira", 3, "comprada"], ["frasco", 1, "comprada"],
   ["placa_potencia", 1, "comprada"], ["prensa_m12", 2, "comprada"], ["cabos", 1, "cabo"]]);
module montada(n, k = 0) {
  if (MARCO) { cube(1); translate([100, 0, 0]) cube(2); translate([0, 100, 0]) cube(3); translate([0, 0, 100]) cube(4); } else
  if (n == "base") base();
  else if (n == "trava_fd") trava_fd();
  else if (n == "trava_ef") trava_ef();
  else if (n == "trava_et") trava_et();
  else if (n == "trava_t") trava_t();
  else if (n == "berco") berco();
  else if (n == "grampo") grampo(k);
  else if (n == "caixa") caixa();
  else if (n == "tampa_caixa") tampa_caixa();
  else if (n == "presilha_te") presilha_te();
  else if (n == "lamina") lamina();
  else if (n == "luer") luer(k);
  else if (n == "mini") mini(k);
  else if (n == "abracadeira") abracadeira(k);
  else if (n == "frasco") frasco_ro();
  else if (n == "placa_potencia") placa_potencia();
  else if (n == "prensa_m12") prensa_m12(k);
  else if (n == "cabos") cabos();
  else for (g = OF_GRUPOS) if (n == str("of_", g)) of_stl(g);
}
// para imprimir (sem suporte)
module peca(n) {
  if (n == "base") montada(n);
  else if (n == "trava_fd" || n == "trava_ef" || n == "trava_et" || n == "trava_t")                                   // em pé, pé na mesa
    let(i = search([n], [for (t = TRAVAS) t[3]])[0], t = TRAVAS[i]) translate([0, 0, -TB]) translate(-[t[0][0], t[0][1], 0]) montada(n);
  else if (n == "berco") translate([0, 0, Z_ST + H_LAM]) rotate([180, 0, 0]) montada(n);                            // topo na mesa
  else if (n == "grampo") translate([-GR[0], 0, -(Z_ST + H_LAM)]) montada(n, 0);                                     // deitado
  else if (n == "caixa") translate([0, 0, -Y_PF]) rotate([90, 0, 0]) montada(n);                                     // frente na mesa
  else if (n == "tampa_caixa") translate([0, 0, Y_CT + PAR]) rotate([-90, 0, 0]) montada(n);                         // face de fora na mesa
  else if (n == "presilha_te") translate([0, 0, -(Y_PF - T_PRES)]) rotate([90, 0, 0]) montada(n);                    // frente na mesa
}

// ======================= CONJUNTO =======================
EXP = vista == "explodida" ? 1 : 0;
module c5_conjunto() {
  color(C_OSSO) base();
  if (mostrar_of) translate([0, 0, 40 * EXP]) {
    color(C_OSSO) { of_stl("suporte"); of_stl("corpo_optica"); of_stl("iluminacao"); of_stl("atuadores"); }
    color(C_GRAF) { of_stl("motores"); translate([90 * EXP, 0, 0]) of_stl("gaveta"); }
  }
  for (i = [0:3]) let(n = TRAVAS[i][1][1] + TRAVAS[i][2][1]) translate([n[0], n[1], 0] / norm(n) * 30 * EXP) color(C_OSSO) trava(i);
  translate([0, 0, 100 * EXP]) {
    color(C_OSSO) berco();
    translate([0, 0, 20 * EXP]) lamina();
    translate([0, 0, 35 * EXP]) for (k = [0:1]) luer(k);
    translate([0, 0, 50 * EXP]) for (k = [0:1]) color(C_OSSO) grampo(k);
  }
  translate([0, 40 * EXP, 0]) {
    color(C_OSSO) caixa();
    for (k = [0:2]) { translate([0, -30 * EXP, 0]) mini(k); abracadeira(k); }
    if (mostrar_eletronica) translate([0, 40 * EXP, 0]) placa_potencia();
    for (k = [0:1]) prensa_m12(k);
    if (mostrar_tampas) translate([0, 80 * EXP, 0]) color(C_OSSO) tampa_caixa();
    translate([0, -40 * EXP, 0]) color(C_OSSO) presilha_te();
  }
  translate([-30 * EXP, 0, 60 * EXP]) frasco_ro();
  if (mostrar_mangueiras && EXP == 0) cabos();
  if (mostrar_fixadores && EXP == 0) fixadores_vis();
}
// corte no plano y = 0 (eixo óptico): mesa, célula, condensador e óptica, cada peça na sua cor
module meia() intersection() { children(); translate([-200, 0, -10]) cube([400, 300, 400]); }
module c5_corte() {
  color(C_OSSO) meia() base();
  color(C_OSSO) meia() { of_stl("suporte"); of_stl("corpo_optica"); of_stl("iluminacao"); of_stl("atuadores"); }
  color(C_GRAF) meia() { of_stl("motores"); of_stl("gaveta"); }
  color(C_OSSO) meia() berco(); meia() lamina(); meia() for (k = [0:1]) luer(k); color(C_OSSO) meia() for (k = [0:1]) grampo(k);
  for (i = [0:3]) color(C_OSSO) meia() trava(i);
  color(C_DET) translate([0, 0, Z_SENSOR]) cylinder(d = 0.8, h = Z_LED - Z_SENSOR);   // eixo óptico (só desenho)
}
module c5_modelo() c5_conjunto();

// ======================= CONFERÊNCIAS =======================
// óptica: LED, lente do condensador (centro, Ø), canal (centro, meias medidas), plano focal, ombro, sensor, campo, curso
OPTICA = [[0, 0, Z_LED], [[0, 0, Z_LENTE_COND], 13], [[0, 0, Z_ST + FUNDO_LAM + CANAL[2] / 2], [CANAL[0] / 2, CANAL[1] / 2, CANAL[2] / 2]],
          Z_OMBRO + 45, Z_OMBRO, Z_SENSOR, CAMPO, CURSO_Z, Z_ST];
if (PECA == "LISTA") {
  echo(LISTA = LISTA_PECAS); echo(FIX = FIXADORES()); echo(TRAVAS = []);
  echo(CABOS = [for (c = CABOS()) [c[0], c[1], c[2], c[3]]]);
  echo(OPTICA = OPTICA);
} else if (PECA != "") { if (MONTADA) montada(PECA, INST); else peca(PECA); }
else if (vista == "corte") c5_corte();
else c5_conjunto();
echo(str("C5: mesa a ", Z_ST, " mm da bancada; campo ", CAMPO[0], " × ", CAMPO[1], " mm; volume por campo ", CAMPO[0] * CAMPO[1] * CANAL[2] * 1000, " nL"));
