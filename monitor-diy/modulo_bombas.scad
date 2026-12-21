// modulo_bombas.scad — MÓDULO DE 4 BOMBAS PRONTAS PENGPU P40SMD (rodada 12, 03/12/2026)
// Pedido do usuário: trocar a HiPeristaltic (36 peças em resina por bomba) por bomba peristáltica pronta com motor de passo.
// Escolhida: PENGPU P40SMD (AliExpress 1005002247610722, ~R$60), versão S1 = mangueira de silicone 3,2 × 1 mm.
//
// FONTE: catálogo PENGPU (modulo_bombas/referencia/pengpu_p40_catalogo.pdf, pág. 113; desenho em p40smd_desenho.png):
//   cabeça 52 de largura (59,4 com as orelhas; furos Ø3,3 a 52 entre centros, ressalto Ø7,4), Ø45,3 da tampa,
//   21,5 de cabeça na frente do suporte, motor 44,5 atrás; suporte NEMA 17 44 × 44 (motor 42); 2 mangueiras saindo
//   a 21,3 entre centros. 3 roletes. S1: 0–15 mL/min (água) a 0–400 rpm → ~37 µL/volta (~0,19 µL por passo inteiro).
//   Motor: híbrido 2 fases 1,8°, 1,7 A/fase, 1,5 Ω, 2,8 mH, 24 V de acionamento (= TMC2209 das placas).
//   Bicos (S1): Ø1,6 / Ø2,8 (pág. 110) → mangueira de ligação ID ~1,6.
// SEM FONTE (estimado na foto): altura do bloco das mangueiras (28 acima do eixo) e ponta dos bicos (46 acima do eixo).
//
// SISTEMA DO MÓDULO: x = largura (0 no meio), y = profundidade (0 = face da FRENTE do painel; bombas para −y, motores
// para +y), z = altura (0 = face de baixo da base, em cima da prateleira).
// Canais do módulo (c = 0..3): 0 baixo-esquerda, 1 baixo-direita, 2 cima-esquerda, 3 cima-direita (olhando de frente).
// Bico da ESQUERDA = entrada (vem do frasco), da DIREITA = saída (vai para a câmara): rotor girando no sentido horário
// visto de frente (sentido do motor invertível no firmware se a P40 vier ao contrário).
//
// PEÇA IMPRESSA: só o CHASSI em U (painel + base + traseira + 4 esquadros + 4 colunas da placa), PETG, 1 por módulo,
// impresso na posição de uso (base na mesa), sem suportes: as janelas dos motores fazem ponte de 44 mm (ok no PETG).
// A placa (placa_bomba ou BTT SKR Mini E3 V3) vai na traseira, nos 4 furos M3 da SKR (os mesmos da placa_bomba).

MB_W = 144;              // largura do módulo
MB_T = 5;                // parede
MB_D = 118;              // profundidade (frente do painel até as costas da traseira)
MB_H = 200;              // altura do painel
MB_HR = 125;             // altura da traseira
PX = [-33, 33, -33, 33]; // eixo de cada bomba (passo 66: orelhas de 59,4 + 6,6 de folga)
PZ = [52, 52, 164, 164]; // passo 112: bico de baixo (z 98) fica 44 abaixo do suporte da bomba de cima (z 142)

// P40SMD
P_SUP = 44; P_SUP_T = 4;            // suporte preto 44 × 44, 4 de espessura (orelhas no meio da altura)
P_FURO = 52; P_OREL = 7.4;          // furos das orelhas a 52 entre centros
P_CAB = 21.5;                       // cabeça na frente do suporte
P_TAMPA = 45.3;                     // Ø da tampa
P_MOT = 42.3; P_MOT_L = 44.5 - P_SUP_T;   // motor NEMA 17 atrás do suporte
P_BX = 21.3 / 2;                    // mangueiras a ±10,65 do eixo
P_BZ = 46;                          // ponta do bico acima do eixo (estimado)
P_YC = -P_SUP_T - (P_CAB - P_SUP_T) / 2;   // meio da cabeça em y (−12,75)

function mb_dim() = [MB_W, MB_D, MB_H];
function mb_eixo(c) = [PX[c], 0, PZ[c]];
function mb_bico(c, lado) = [PX[c] + lado * P_BX, P_YC, PZ[c] + P_BZ];   // lado −1 = entrada, +1 = saída
function mb_etiqueta(c) = [PX[c], 0, PZ[c] - P_SUP / 2 - 11];            // no painel, embaixo do suporte da bomba

// ---------------- bomba P40SMD (origem: eixo do rotor na face de trás do suporte = face da frente do painel) ----------------
module p40smd(ang = 0, tampa = true) {
  // motor (atrás, +y)
  color("#b9bec4") for (y0 = [0, P_MOT_L - 6]) translate([0, y0, 0]) mot_quad(6);
  color("#1d1d1d") translate([0, 6, 0]) mot_quad(P_MOT_L - 12);
  color("#e8e8e8") translate([-8, P_MOT_L, -P_MOT/2 + 2]) cube([16, 6, 7]);            // conector
  for (i = [0:3]) color(["#1a1a1a", "#2e9e44", "#c0392b", "#2f6fd1"][i])
    translate([-4.5 + 3 * i, P_MOT_L + 6, -P_MOT/2 + 5.5]) rotate([-90, 0, 0]) cylinder(d = 1.6, h = 14, $fn = 8);
  // suporte preto com as 2 orelhas
  color("#2a2a2a") translate([0, -P_SUP_T, 0]) rotate([-90, 0, 0]) difference() {
    linear_extrude(P_SUP_T) {
      offset(r = 3) square(P_SUP - 6, center = true);
      for (s = [-1, 1]) hull() { translate([s * P_FURO / 2, 0]) circle(d = P_OREL, $fn = 24); translate([s * 18, 0]) square([2, 12], center = true); }
    }
    for (s = [-1, 1]) translate([s * P_FURO / 2, 0, -1]) cylinder(d = 3.3, h = P_SUP_T + 2, $fn = 16);
  }
  // rotor branco com 3 roletes (gira em torno de y)
  translate([0, P_YC, 0]) rotate([0, ang, 0]) {
    color("#f4f4f4") rotate([90, 0, 0]) cylinder(d = 30, h = 3, center = true, $fn = 48);
    for (i = [0:2]) color("#d0d0d0") rotate([0, 120 * i, 0]) translate([12, 0, 0]) rotate([90, 0, 0]) cylinder(d = 8, h = 8, center = true, $fn = 24);
    color("#bdbdbd") rotate([90, 0, 0]) cylinder(d = 7, h = 12, center = true, $fn = 20);
  }
  // mangueira da bomba (silicone bege) apertada nos roletes: entra pela esquerda, dá a volta por baixo e sai pela direita
  color("#f1dfb8") translate([0, P_YC, 0]) {
    rotate([90, 0, 0]) rotate([0, 0, 118]) rotate_extrude(angle = 304, $fn = 48) translate([17.6, 0]) circle(d = 3.2, $fn = 12);
    for (s = [-1, 1]) hull() { translate([s * 17.6 * cos(62), 0, 17.6 * sin(62)]) sphere(d = 3.2, $fn = 12); translate([s * P_BX, 0, 26]) sphere(d = 3.2, $fn = 12); }
  }
  // bicos: luva bege + espigão
  for (s = [-1, 1]) translate([s * P_BX, P_YC, 0]) {
    color("#e9d7a8") translate([0, 0, 24]) cylinder(d = 5, h = 12, $fn = 20);
    color("#f7f7f7") translate([0, 0, 36]) { cylinder(d = 2.8, h = 6, $fn = 16); translate([0, 0, 6]) cylinder(d1 = 2.8, d2 = 1.6, h = P_BZ - 42, $fn = 16); }
  }
  // tampa transparente (por último por causa da transparência)
  if (tampa) color("#dff3ff", 0.35) translate([0, -P_SUP_T, 0]) rotate([90, 0, 0]) linear_extrude(P_CAB - P_SUP_T)
    hull() { circle(d = P_TAMPA, $fn = 64); translate([-13, 0]) square([26, 28]); }
}
module mot_quad(h) let(m = P_MOT / 2, k = 4) rotate([-90, 0, 0]) linear_extrude(h)   // quadrado do NEMA 17 com cantos chanfrados
  polygon([[-m + k, -m], [m - k, -m], [m, -m + k], [m, m - k], [m - k, m], [-m + k, m], [-m, m - k], [-m, -m + k]]);

// ---------------- placa na traseira ----------------
// A placa_bomba (73 × 124) e a SKR Mini E3 V3 usam os mesmos 4 furos M3 (placa_bomba/circuito.py: FUROS_CAIXA, medidos no
// STL da caixa de eletrônica original). Sistema da CAIXA (x, y no plano da placa; z = para fora, face de baixo da placa a
// z 18,5) → módulo: X = −y + 8,5 · Y = traseira − 8 (colunas) − (z − 18,5) · Z = x + 16 + MB_ZPC. Peças voltadas para os motores.
FUROS_SKR = [[-48.49, 51.65], [-48.49, -10.50], [-10.83, 3.38], [16.01, 67.26]];
MB_COL = 8;                                   // altura das colunas da placa
MB_ZPC = 66;                                  // altura do meio da placa
MB_YPL = MB_D - MB_T - MB_COL;                // face de baixo da placa (y)
M_CAIXA = [[0, -1, 0, 8.5], [0, 0, -1, MB_YPL + 18.5], [1, 0, 0, 16 + MB_ZPC], [0, 0, 0, 1]];
function mb_furo(f) = [-f[1] + 8.5, MB_YPL, f[0] + 16 + MB_ZPC];
module placa_modulo(placa) multmatrix(M_CAIXA) {
  if (placa == "placa_bomba") color("#0b5d3b") translate([-152.5, 120.5, 18.5]) import("placa_bomba/placa_bomba.stl");
  else if (placa == "skr") {
    // BTT SKR Mini E3 V3 (101,85 × 70,25), contorno APROXIMADO em volta dos furos; 4 TMC2209 na placa, USB-C na borda
    color("#1f3f8f") translate([-51.4, -22.5, 18.5]) cube([70.3, 101.85, 1.6]);
    color("#111") for (i = [0:3]) translate([-40 + 15 * i, 40, 20.1]) cube([8, 8, 1.2]);
    color("#f2f2f2") for (i = [0:3]) translate([-44 + 15 * i, 62, 20.1]) cube([12, 5.8, 7]);          // JST XH dos motores
    color("#c9c9c9") translate([10, -22.5, 20.1]) cube([8.9, 7.5, 3.2]);                               // USB
    color("#2d6a2d") translate([-50, -18, 20.1]) cube([10, 15, 10]);                                   // borne da fonte
  }
}

// ---------------- placa suporte + TMC2209 (circuito simples, circuito_simples/LEIAME.md) ----------------
// "42 stepper driver expansion board" do AliExpress (1005002915948304) com BTT TMC2209 V1.3 espetado.
// MEDIDAS ESTIMADAS (o anúncio não traz desenho): placa 52 × 44, furos M3 a 3 dos cantos; StepStick 15,2 × 20,3 em pé
// (pinos 11) + dissipador 9 de altura → ~28 da face da placa. MEDIR quando chegar e corrigir SUP_*.
SUP = [52, 44]; SUP_F = 3; SUP_COL = 5;            // placa, furo até a borda, colunas
// sistema da placa: centro da placa, placa no plano XZ, peças para −y (para dentro do módulo), face de trás em y = 0
module placa_suporte() {
  color("#1d4f9a") translate([-SUP[0]/2, -1.6, -SUP[1]/2]) difference() {
    cube([SUP[0], 1.6, SUP[1]]);
    for (x = [SUP_F, SUP[0] - SUP_F], z = [SUP_F, SUP[1] - SUP_F]) translate([x, -1, z]) rotate([-90, 0, 0]) cylinder(d = 3.2, h = 4, $fn = 12);
  }
  color("#2ea44f") { translate([-SUP[0]/2 + 4, -10, SUP[1]/2 - 9]) cube([20, 8.4, 8]); translate([SUP[0]/2 - 14, -10, SUP[1]/2 - 9]) cube([10, 8.4, 8]); }   // bornes motor / 12 V
  color("#c0392b") translate([-SUP[0]/2 + 4, -5, -4]) cube([9, 3.5, 7]);                            // chaves de micropasso
  color("#111") translate([-4, -3, -SUP[1]/2 + 2]) cube([14, 3, 2.6]);                              // pinos de sinal
  translate([4, 0, 2]) {                                                                            // TMC2209 (StepStick) + dissipador
    color("#5b2c83") translate([-7.6, -13, -10.2]) cube([15.2, 1.6, 20.3]);
    color("#c9ccd0") translate([-4.5, -22, -4.5]) cube([9, 9, 9]);
    color("#222") for (x = [-6.35, 6.35]) translate([x - 1.2, -11.4, -10]) cube([2.4, 11, 20]);
  }
}
// 4 placas suporte em 2 × 2, coladas na face de dentro da traseira (y = yt), centro em z = zc
SUP_X = [-28, 28, -28, 28]; SUP_DZ = [-24, -24, 24, 24];
function sup_furos(zc) = [for (i = [0:3], fx = [-1, 1], fz = [-1, 1]) [SUP_X[i] + fx * (SUP[0]/2 - SUP_F), zc + SUP_DZ[i] + fz * (SUP[1]/2 - SUP_F)]];
module placas_suporte(yt, zc) for (i = [0:3]) translate([SUP_X[i], yt - SUP_COL, zc + SUP_DZ[i]]) placa_suporte();
module colunas_suporte(yt, zc, furo = false) for (f = sup_furos(zc)) translate([f[0], yt - SUP_COL - (furo ? 1 : 0), f[1]]) rotate([-90, 0, 0])
  cylinder(d = furo ? 2.6 : 6.5, h = SUP_COL + (furo ? 3.5 : 0.5), $fn = 20);

// ---------------- chassi impresso da P40 (PETG) ----------------
// placa "placa_bomba"/"skr": 4 colunas nos furos da SKR · "suporte": 16 colunas das 4 placas suporte (centro z 66)
SUP_ZC_P40 = 66;
module mb_chassi(placa = "suporte") difference() {
  union() {
    translate([-MB_W/2, 0, 0]) cube([MB_W, MB_T, MB_H]);                       // painel da frente
    translate([-MB_W/2, 0, 0]) cube([MB_W, MB_D, MB_T]);                       // base
    translate([-MB_W/2, MB_D - MB_T, 0]) cube([MB_W, MB_T, MB_HR]);            // traseira
    for (x = [-MB_W/2, MB_W/2 - 4]) translate([x, 0, 0]) rotate([90, 0, 90]) linear_extrude(4) {   // esquadros
      polygon([[MB_T, MB_T], [MB_T + 50, MB_T], [MB_T, MB_T + 70]]);
      polygon([[MB_D - MB_T, MB_T], [MB_D - MB_T - 40, MB_T], [MB_D - MB_T, MB_T + 60]]);
    }
    if (placa == "suporte") colunas_suporte(MB_D - MB_T, SUP_ZC_P40);
    else for (f = FUROS_SKR) let(p = mb_furo(f)) translate([p[0], MB_YPL, p[2]]) rotate([-90, 0, 0]) cylinder(d = 7.5, h = MB_COL + 0.5, $fn = 24);
  }
  for (c = [0:3]) {
    translate([PX[c], MB_T / 2, PZ[c]]) cube([P_MOT + 1.3, MB_T + 2, P_MOT + 1.3], center = true);   // janela do motor
    for (s = [-1, 1]) translate([PX[c] + s * P_FURO / 2, -1, PZ[c]]) rotate([-90, 0, 0]) cylinder(d = 3.4, h = MB_T + 2, $fn = 16);   // M3 + porca atrás
  }
  if (placa == "suporte") colunas_suporte(MB_D - MB_T, SUP_ZC_P40, true);
  else for (f = FUROS_SKR) let(p = mb_furo(f)) translate([p[0], MB_YPL - 1, p[2]]) rotate([-90, 0, 0]) cylinder(d = 2.6, h = MB_COL + MB_T - 1.5, $fn = 16);   // M3 autoatarraxante
  translate([-12, MB_D - MB_T - 1, MB_T + 2]) cube([24, MB_T + 2, 10]);       // passa-cabo (sinais + 24 V) na traseira
  for (x = [-MB_W/2 + 12, MB_W/2 - 12], y = [MB_T + 60, MB_D - MB_T - 50]) translate([x, y, -1]) cylinder(d = 4.5, h = MB_T + 2, $fn = 20);   // fixação na prateleira
  translate([0, 0, MB_H - 6]) for (x = [-MB_W/2 + 20, MB_W/2 - 20]) translate([x, -1, 0]) rotate([-90, 0, 0]) cylinder(d = 3.4, h = MB_T + 2, $fn = 16);   // reserva (tampa/guia de mangueiras)
}

// placa: "suporte" (circuito simples: 4 placas suporte + TMC2209) | "placa_bomba" (Pico 2 W + 4 TMC2209) |
//        "skr" (BTT SKR Mini E3 V3) | "nenhuma"
module modulo_p40(placa = "suporte", ang = [0, 0, 0, 0], tampa = true) {
  color("#3b3f44") mb_chassi(placa == "suporte" ? "suporte" : "skr");
  if (placa == "suporte") placas_suporte(MB_D - MB_T, SUP_ZC_P40);
  else if (placa != "nenhuma") placa_modulo(placa);
  for (c = [0:3]) translate(mb_eixo(c)) p40smd(ang[c], tampa);
}

// =====================================================================================================================
// MINI 8 mm DE PASSO (AliExpress 1005009192380218, ~R$9): caixinha de metal com a mangueira de silicone por dentro,
// motor de passo Ø8 com redução do lado, 4 fios + conector JST 1,25. Mangueira NÃO substituível (rebitada).
// MEDIDAS ESTIMADAS pelas fotos (sem desenho no anúncio): caixa 14 × 14 × 16 (mangueira na vertical), motor Ø10 × 12
// do lado (+x), pontas da mangueira 6 para fora. CONFERIR na peça e corrigir MI_*.
// Fixação SEM depender de furo da peça: berço com borda de 1,5 no painel + abraçadeira de 2,5 mm por 2 rasgos.
// r17: mini DC (anúncio comprado, 03/12/2026): motorredutor planetário M20 Ø10, 3–3,7 V, 30–38 mA, ≤ 1 mL/min, cabeça de metal
// com 3 roletes; 11,7 × 14,5 × 31,8 CONTANDO o motor. A divisão cabeça/motor (12 + 19,8) é ESTIMADA: medir quando chegar.
MI_C = [12, 11.7, 14.5]; // cabeça (x ao longo do eixo, y profundidade, z altura)
MI_MD = 10; MI_ML = 31.8 - 12;  // motorredutor M20 Ø10
MI_P = 6;                // ponta da mangueira para fora da caixa (cima e baixo)
MI_TUBO = 3;             // OD da mangueira da bomba
// origem: meio da face de trás da caixa (= face da frente do painel), caixa para −y, mangueira em z, motor para +x
module mini8(ang = 0) {
  color("#c9ccd0") translate([-MI_C[0]/2, -MI_C[1], -MI_C[2]/2]) difference() {
    cube(MI_C); translate([2, -1, 2]) cube([MI_C[0] - 4, MI_C[1] - 2, MI_C[2] - 4]);
  }
  color("#b0a07a") translate([MI_C[0]/2, -MI_C[1]/2, 0]) rotate([0, 90, 0]) cylinder(d = MI_MD, h = MI_ML, $fn = 32);    // motor
  color("#e7e7e7") translate([MI_C[0]/2 + MI_ML, -MI_C[1]/2, 0]) rotate([0, 90, 0]) cylinder(d = MI_MD - 2, h = 1.5, $fn = 24);
  color("#f4f4f4") translate([0, -MI_C[1]/2, 0]) rotate([0, 90, 0]) rotate([0, 0, ang]) cylinder(d = 8, h = MI_C[0] - 4.2, center = true, $fn = 6);   // rotor
  color("#f1f1f1", 0.9) translate([0, -MI_C[1]/2, -MI_C[2]/2 - MI_P]) cylinder(d = MI_TUBO, h = MI_C[2] + 2 * MI_P, $fn = 16);   // mangueira
  for (i = [0:1]) color(["#c0392b", "#111"][i])                                            // r17: 2 fios (motor DC) para trás, pelo furo
    translate([MI_C[0]/2 + MI_ML - 2, -MI_C[1]/2 + 2, -1 + 2 * i]) rotate([-90, 0, 0]) cylinder(d = 1.1, h = MI_C[1]/2 + 12, $fn = 6);
}

// módulo de 4 minis em 2 × 2 (como o da P40): 64 × 50 × 195. As 4 placas suporte ficam EMPILHADAS na traseira
// (é a placa suporte de 52 que define a largura). Passo 30 na horizontal (caixa 14 + motor 12 + folga), 70 na vertical
// (mangueira entra por baixo e sai por cima, 14 + 18 de curva de cada lado).
MM_W = 64; MM_D = 50; MM_H = 195; MM_T = 4;
MPX = [-21, 9, -21, 9];     // caixa de cada bomba (motor para +x: cada bomba ocupa x −7 … +19) → módulo −28 … +28
MPZ = [52, 52, 122, 122];
SUP_Z_MINI = [30, 77, 124, 171];   // centro de cada placa suporte (passo 47)
function mm_bico(c, lado) = [MPX[c], -MI_C[1]/2, MPZ[c] + lado * (MI_C[2]/2 + MI_P)];   // lado −1 = entrada (EMBAIXO), +1 = saída (em cima)
function mm_etiqueta(c) = [MPX[c] - 13, 0, MPZ[c] - 22];
function sup_furos_col(yt) = [for (zc = SUP_Z_MINI, fx = [-1, 1], fz = [-1, 1]) [fx * (SUP[0]/2 - SUP_F), zc + fz * (SUP[1]/2 - SUP_F)]];
module mm_chassi() difference() {
  union() {
    translate([-MM_W/2, 0, 0]) cube([MM_W, MM_T, MM_H]);                       // painel
    translate([-MM_W/2, 0, 0]) cube([MM_W, MM_D, MM_T]);                       // base
    translate([-MM_W/2, MM_D - MM_T, 0]) cube([MM_W, MM_T, MM_H]);             // traseira
    for (x = [-MM_W/2, MM_W/2 - 3]) translate([x, 0, 0]) rotate([90, 0, 90]) linear_extrude(3)   // laterais vazadas (rigidez)
      difference() { square([MM_D, MM_H]); translate([MM_T + 6, MM_T + 10]) square([MM_D - 2 * MM_T - 12, MM_H - 2 * MM_T - 20]); }
    for (c = [0:3]) translate([MPX[c], 0, MPZ[c]]) difference() {             // berço: borda de 1,5 em volta da caixa
      translate([-MI_C[0]/2 - 1.5, -2, -MI_C[2]/2 - 1.5]) cube([MI_C[0] + 3, 2, MI_C[2] + 3]);
      translate([-MI_C[0]/2 - 0.2, -3, -MI_C[2]/2 - 0.2]) cube([MI_C[0] + 0.4, 3, MI_C[2] + 0.4]);
    }
    for (f = sup_furos_col(0)) translate([f[0], MM_D - MM_T - SUP_COL, f[1]]) rotate([-90, 0, 0]) cylinder(d = 6.5, h = SUP_COL + 0.5, $fn = 20);
  }
  for (c = [0:3]) translate([MPX[c], 0, MPZ[c]]) {
    for (z = [-4, 4]) translate([-MI_C[0]/2 - 4.5, -3, z - 1.5]) cube([3, MM_T + 4, 3]);   // rasgos da abraçadeira (esquerda)
    for (z = [-4, 4]) translate([MI_C[0]/2 + 1.5, -3, z - 1.5]) cube([3, MM_T + 4, 3]);    // e direita (entre a caixa e o motor)
    translate([MI_C[0]/2 + MI_ML - 1, -1, 0]) rotate([-90, 0, 0]) cylinder(d = 7, h = MM_T + 2, $fn = 20);   // passagem dos fios
  }
  for (f = sup_furos_col(0)) translate([f[0], MM_D - MM_T - SUP_COL - 1, f[1]]) rotate([-90, 0, 0]) cylinder(d = 2.6, h = SUP_COL + 3.5, $fn = 16);
  translate([-12, MM_D - MM_T - 1, MM_T + 2]) cube([24, MM_T + 2, 8]);        // passa-cabo (10 vias)
  for (x = [-MM_W/2 + 10, MM_W/2 - 10]) translate([x, MM_D / 2, -1]) cylinder(d = 4.5, h = MM_T + 2, $fn = 20);   // fixação na prateleira
}
module modulo_mini(placa = "suporte", ang = [0, 0, 0, 0]) {
  color("#3b3f44") mm_chassi();
  if (placa == "suporte") for (zc = SUP_Z_MINI) translate([0, MM_D - MM_T - SUP_COL, zc]) placa_suporte();
  for (c = [0:3]) translate([MPX[c], 0, MPZ[c]]) mini8(ang[c]);
  color("#111") for (c = [0:3]) translate([MPX[c] - MI_C[0]/2 - 3, -MI_C[1] - 0.5, MPZ[c] - 4.6]) cube([MI_C[0] + 6, 1, 2.5]);   // abraçadeira
}

// ---------------- interface genérica (t = "p40" | "mini") ----------------
function mod_dim(t) = t == "p40" ? [MB_W, MB_D, MB_H] : [MM_W, MM_D, MM_H];
function mod_bico(t, c, lado) = t == "p40" ? mb_bico(c, lado) : mm_bico(c, lado);
function mod_etiqueta(t, c) = t == "p40" ? mb_etiqueta(c) : mm_etiqueta(c);
function mod_entrada_baixo(t) = t == "mini";         // mini: a mangueira entra por BAIXO
module modulo(t, placa = "suporte", ang = [0, 0, 0, 0]) {
  if (t == "p40") modulo_p40(placa, ang);
  else modulo_mini(placa == "nenhuma" ? "nenhuma" : "suporte", ang);
}

// ---------------- caixa do Pico W (circuito simples): Pico W, step-down, fusível, entrada 24 V, barramento ----------------
CP = [96, 70, 42]; CP_T = 2.5;
function caixa_pico_dim() = CP;
module caixa_pico(transparente = true) {
  color("#3b3f44", transparente ? 0.35 : 1) difference() {
    cube(CP); translate([CP_T, CP_T, CP_T]) cube(CP - [2 * CP_T, 2 * CP_T, 0]);
    translate([-1, 20, 14]) rotate([0, 90, 0]) cylinder(d = 8, h = CP_T + 2, $fn = 20);        // entrada 24 V (P4)
    translate([CP[0] - CP_T - 1, 12, CP_T + 3]) cube([CP_T + 2, 46, 10]);                     // saída do cabo para os módulos
  }
  translate([8, 40, CP_T]) { color("#1f7a3a") cube([51, 21, 1.2]); color("#111") translate([20, 7, 1.2]) cube([7, 7, 1]); color("#cfd3d6") translate([38, 5, 1.2]) cube([11, 11, 1.5]); }   // Pico W
  color("#1d3f8a") translate([8, 8, CP_T]) cube([22, 17, 6]);                                 // step-down MP1584
  color("#d9c27a") translate([36, 8, CP_T]) cube([50, 26, 1.6]);                              // placa perfurada: barramento
  color("#111") translate([64, 40, CP_T]) cube([22, 8, 10]);                                  // porta-fusível
}

// =====================================================================================================================
// RODADA 16 (03/12/2026): VAGAS UNIVERSAIS + CARTUCHOS (pedido do usuário: "o importante é criar algo fácil de trocar
// posteriormente"; "o ponto é o valor da mini e não o tamanho"). Toda vaga tem o tamanho de uma bomba NEMA 17 (P40):
// QUALQUER bomba entra numa vaga presa num CARTUCHO impresso (4 × M3 em insertos da vaga) e liga num JST XH 4 vias atrás
// da vaga. Trocar de modelo = imprimir outro cartucho + calibrar. O painel, a fiação e o resto não mudam.
// PAINEL DE 6 VAGAS (2 colunas × 3 fileiras), 132 × 254, cabe na A1; o monitor usa 4 painéis iguais (24 vagas, 20 em uso).
// Sistema do painel: x = largura (0 no meio), y = 0 na face da frente (cartuchos para −y), z = 0 na prateleira.
PN_W = 132; PN_H = 254; PN_T = 4; PN_PE = 34;
VG_X = [-33, 33]; VG_Z = [44, 128, 212];      // centro das vagas (passo 66 × 84)
VG_JAN = 46;                                  // janela da vaga (motor NEMA 17 passa)
CT = [64, 80, 4]; CT_F = [28, 36];            // cartucho 64 × 80 × 4, furos M3 a ±28 / ±36
function pv_vaga(j) = [VG_X[j % 2], 0, VG_Z[floor(j / 2)]];          // j = 0..5 (0–1 embaixo, 4–5 em cima)
function pn_dim() = [PN_W, PN_PE, PN_H];
// tudo abaixo é relativo ao CENTRO da vaga, com a face da frente do painel em y = 0
function ct_bico(t, lado) = t == "p40" ? [lado * P_BX, -CT[2] + P_YC, P_BZ]                        // P40: 2 bicos em cima
                          : t == "mini" ? [-6, -CT[2] - MI_C[1]/2, lado * (MI_C[2]/2 + MI_P)]        // mini: entra embaixo, sai em cima
                          : [0, -CT[2], 0];
function ct_entra_baixo(t) = t == "mini";
function ct_etq(t) = [-22, -CT[2] - 0.2, -28];                                                      // etiqueta no canto do cartucho
function ct_motor(t) = t == "p40" ? [0, P_MOT_L, -P_MOT/2 + 5] : [13, PN_T + 2, 0];                // saída dos fios do motor, atrás
JST_V = [18, PN_T, -30];                                                                            // conector JST XH 4 da vaga (atrás)
function ct_jst() = JST_V + [0, 6, 0];                                                              // de onde sai o cabo do motor (atrás da vaga)

module pn_chassi() difference() {
  union() {
    translate([-PN_W/2, 0, 0]) cube([PN_W, PN_T, PN_H]);                       // painel
    translate([-PN_W/2, 0, 0]) cube([PN_W, PN_PE, PN_T]);                      // pé (para trás)
    for (x = [-PN_W/2, PN_W/2 - 4]) translate([x, 0, 0]) rotate([90, 0, 90]) linear_extrude(4) polygon([[PN_T, PN_T], [PN_PE, PN_T], [PN_T, 90]]);   // esquadros
    for (j = [0:5]) translate(pv_vaga(j) + JST_V) translate([-7, 0, -4]) cube([14, 6, 8]);         // berço do JST atrás
  }
  for (j = [0:5]) translate(pv_vaga(j)) {
    translate([0, PN_T / 2, 0]) cube([VG_JAN, PN_T + 2, VG_JAN], center = true);                  // janela
    for (fx = [-1, 1], fz = [-1, 1]) translate([fx * CT_F[0], -1, fz * CT_F[1]]) rotate([-90, 0, 0]) cylinder(d = 4.2, h = PN_T + 2, $fn = 16);   // inserto M3
    translate(JST_V + [0, 0, 0]) translate([-5, -1, -2]) cube([10, 9, 4]);                        // passagem do JST
  }
  for (x = [-PN_W/2 + 14, PN_W/2 - 14]) translate([x, PN_PE - 12, -1]) cylinder(d = 4.5, h = PN_T + 2, $fn = 20);   // M4 na prateleira
  for (x = [-PN_W/2 + 10, PN_W/2 - 10]) translate([x, -1, PN_H - 6]) rotate([-90, 0, 0]) cylinder(d = 3.4, h = PN_T + 2, $fn = 16);   // M3 na travessa de cima
}

// cartuchos (placa 64 × 80 × 4 na frente da vaga, y −4 … 0). t = "mini" | "p40" | "cego" (vaga livre)
module ct_placa() difference() {
  translate([-CT[0]/2, -CT[2], -CT[1]/2]) cube([CT[0], CT[2], CT[1]]);
  for (fx = [-1, 1], fz = [-1, 1]) translate([fx * CT_F[0], -CT[2] - 1, fz * CT_F[1]]) rotate([-90, 0, 0]) {
    cylinder(d = 3.4, h = CT[2] + 2, $fn = 16); cylinder(d1 = 6.6, d2 = 3.4, h = 2.6, $fn = 16);     // M3 escareado
  }
}
module cartucho_chassi(t) difference() {
  union() {
    ct_placa();
    if (t == "mini") translate([-6, -CT[2], 0]) difference() {                                       // berço da mini
      translate([-MI_C[0]/2 - 1.5, -2, -MI_C[2]/2 - 1.5]) cube([MI_C[0] + 3, 2, MI_C[2] + 3]);
      translate([-MI_C[0]/2 - 0.2, -3, -MI_C[2]/2 - 0.2]) cube([MI_C[0] + 0.4, 3, MI_C[2] + 0.4]);
    }
  }
  if (t == "mini") translate([-6, 0, 0]) {
    for (sx = [-MI_C[0]/2 - 4.5, MI_C[0]/2 + 1.5], z = [-4, 4]) translate([sx, -CT[2] - 3, z - 1.5]) cube([3, CT[2] + 4, 3]);   // abraçadeira
    translate([MI_C[0]/2 + MI_ML - 1, -CT[2] - 1, 0]) rotate([-90, 0, 0]) cylinder(d = 7, h = CT[2] + 2, $fn = 20);             // fios
  }
  if (t == "p40") {
    translate([0, -CT[2] / 2, 0]) cube([P_MOT + 1.3, CT[2] + 2, P_MOT + 1.3], center = true);      // janela do motor
    for (s = [-1, 1]) translate([s * P_FURO / 2, -CT[2] - 1, 0]) rotate([-90, 0, 0]) cylinder(d = 3.4, h = CT[2] + 2, $fn = 16);
  }
  if (t == "cego") translate([0, -CT[2] - 0.01, 0]) rotate([90, 0, 0]) linear_extrude(0.6) text("LIVRE", size = 8, halign = "center", valign = "center");
}
module cartucho(t, ang = 0) {
  color(t == "cego" ? "#555a60" : "#4a5058") cartucho_chassi(t);
  if (t == "mini") translate([-6, -CT[2], 0]) { mini8(ang); color("#111") translate([-MI_C[0]/2 - 3, -MI_C[1] - 0.5, -4.6]) cube([MI_C[0] + 6, 1, 2.5]); }
  if (t == "p40") translate([0, -CT[2], 0]) p40smd(ang);
}
module jst_vaga() color("#f2f2f2") translate(JST_V + [-5, 0, -2.5]) cube([10, 6, 5]);
// painel montado: tipos = 6 tipos de cartucho ("mini" | "p40" | "cego"), ang = 6 ângulos (animação)
module painel_vagas(tipos = ["p40", "p40", "mini", "mini", "mini", "mini"], ang = [0, 0, 0, 0, 0, 0]) {
  color("#3b3f44") pn_chassi();
  for (j = [0:5]) translate(pv_vaga(j)) { cartucho(tipos[j], ang[j]); jst_vaga(); }
}

// r17: PLACA DC = placa perfurada 52 × 44 nas MESMAS 4 colunas da placa suporte, com 1 DRV8833 (2 minis DC: IN1/IN2 e
// IN3/IN4) e 2 JST XH de 2 vias. PLACA BUS = idem com o MCP23017 do lado (U2/U3) e o step-down 24 → 3,6 V (VM das minis).
module placa_perfurada(cor = "#d9c27a") color(cor) translate([-SUP[0]/2, -1.6, -SUP[1]/2]) difference() {
  cube([SUP[0], 1.6, SUP[1]]);
  for (x = [SUP_F, SUP[0] - SUP_F], z = [SUP_F, SUP[1] - SUP_F]) translate([x, -1, z]) rotate([-90, 0, 0]) cylinder(d = 3.2, h = 4, $fn = 12);
}
module placa_dc() {
  placa_perfurada();
  color("#6a3d9a") translate([-9, -4.2, -8]) cube([18.5, 1.6, 16.5]);                              // módulo DRV8833
  color("#111") translate([-9, -6.7, -9.5]) cube([18.5, 2.5, 2.5]);                                // pinos
  color("#f2f2f2") for (z = [-12, 8]) translate([14, -7.6, z]) cube([8, 6, 5]);                    // 2 × JST XH 2 vias (minis)
  color("#111") translate([-22, -4, 12]) cube([12, 2.5, 2.5]);                                      // entrada IN1–4, VM, GND
}
module placa_bus() {
  placa_perfurada();
  color("#1d4f9a") translate([-22, -3.2, -6]) cube([26, 1.6, 20]);                                  // módulo MCP23017
  color("#1d3f8a") translate([8, -6, -12]) cube([17, 4.5, 22]);                                     // step-down 3,6 V (MP1584)
  color("#f2f2f2") translate([-20, -8.6, -18]) cube([24, 7, 5]);                                    // conector do barramento
}

// placa de drivers: 10 POSIÇÕES universais (2 colunas × 5) com as mesmas 4 colunas, numa placa impressa presa na parede de
// trás do compartimento seco. Sistema: x no meio, y = 0 na face de TRÁS (encostada na parede), peças para −y, z = 0 embaixo.
// r17: tipos[j] = tipo da bomba da vaga j: "p40" → placa suporte + TMC2209; "mini" (DC) → 1 placa DC para cada 2 minis
// seguidas (na 1ª da dupla; a 2ª posição fica vazia); a posição 9 leva a placa bus. Trocar de tipo = trocar a plaquinha.
PD = [116, 3, 240]; PD_X = [-29, 29]; PD_Z = [26, 73, 120, 167, 214];
function pd_suporte(j) = [PD_X[j % 2], -PD[1] - SUP_COL, PD_Z[floor(j / 2)]];     // centro da posição j = 0..9
function pd_dupla(tipos, j) = j > 0 && tipos[j - 1] == "mini" && !pd_dupla(tipos, j - 1);   // 2ª mini de uma dupla
function pd_placa_da_vaga(tipos, j) = tipos[j] == "mini" && pd_dupla(tipos, j) ? j - 1 : j; // posição da placa que aciona a vaga j
module placa_drivers(suportes = true, tipos = ["p40", "p40", "mini", "mini", "mini", "mini", "mini", "mini", "mini", "mini"]) {
  color("#3b3f44") difference() {
    union() {
      translate([-PD[0]/2, -PD[1], 0]) cube(PD);
      for (j = [0:9], fx = [-1, 1], fz = [-1, 1]) translate(pd_suporte(j) + [fx * (SUP[0]/2 - SUP_F), 0, fz * (SUP[1]/2 - SUP_F)]) rotate([-90, 0, 0]) cylinder(d = 6.5, h = SUP_COL + 0.5, $fn = 20);
    }
    for (j = [0:9], fx = [-1, 1], fz = [-1, 1]) translate(pd_suporte(j) + [fx * (SUP[0]/2 - SUP_F), -1, fz * (SUP[1]/2 - SUP_F)]) rotate([-90, 0, 0]) cylinder(d = 2.6, h = SUP_COL + 3, $fn = 16);
    for (x = [-PD[0]/2 + 6, PD[0]/2 - 6], z = [6, PD[2] - 6]) translate([x, -PD[1] - 1, z]) rotate([-90, 0, 0]) cylinder(d = 3.4, h = PD[1] + 2, $fn = 16);   // M3 na parede
  }
  if (suportes) for (j = [0:9]) translate(pd_suporte(j)) {
    if (tipos[j] == "p40") placa_suporte();
    else if (tipos[j] == "mini" && !pd_dupla(tipos, j)) placa_dc();
    else if (j == 9) placa_bus();
  }
}

// placa principal: placa perfurada 100 × 70 com o Pico W, 2 × MCP23017 (EN1–EN20), step-down 24 → 5 V, NAU7802 e os 2 carriers
// isolados dos EZO (pH, EC). Placa impressa 140 × 110 × 3 presa na parede de trás. Mesmo sistema da placa de drivers.
PC = [140, 3, 110];
module placa_principal(componentes = true) {
  color("#3b3f44") difference() {
    translate([-PC[0]/2, -PC[1], 0]) cube(PC);
    for (x = [-PC[0]/2 + 6, PC[0]/2 - 6], z = [6, PC[2] - 6]) translate([x, -PC[1] - 1, z]) rotate([-90, 0, 0]) cylinder(d = 3.4, h = PC[1] + 2, $fn = 16);
  }
  if (componentes) translate([0, -PC[1] - 6, 0]) {
    color("#d9c27a") translate([-50, -1.6, 8]) cube([100, 1.6, 70]);                                       // placa perfurada
    color("#1f7a3a") translate([-46, -3, 50]) cube([51, 1.4, 21]);                                         // Pico W
    color("#cfd3d6") translate([-12, -4.5, 54]) cube([11, 1.5, 11]);
    color("#1d4f9a") for (x = [12, 32]) translate([x, -3, 46]) cube([16, 1.6, 27]);                        // 2 × MCP23017
    color("#1d3f8a") translate([-46, -7, 14]) cube([22, 6, 17]);                                           // step-down
    color("#c0392b") translate([-18, -3, 14]) cube([25, 1.6, 18]);                                         // NAU7802
    color("#111") for (x = [14, 34]) translate([x, -20, 12]) cube([16, 18, 28]);                           // carriers EZO-pH / EZO-EC
    color("#f2f2f2") for (i = [0:5]) translate([-48 + 16 * i, -9, 80]) cube([12, 7, 6]);                  // conectores (bus das bombas, sensores)
  }
}

// aberto sozinho: um painel de 6 vagas com 2 P40 e 4 minis
painel_vagas();
