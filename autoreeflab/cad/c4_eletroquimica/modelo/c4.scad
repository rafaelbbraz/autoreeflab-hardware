// c4.scad — AutoReefLab · C4 Eletroquímica · MODELO DETALHADO (rodada C4b, 05/12/2026)
// Substitui o rascunho de blocos (../eletroquimica.scad, que agora só chama este arquivo no mod_c4()).
//
// DECISÃO DO USUÁRIO: só sondas FIXAS no sump (pH, ORP e temperatura) num suporte pendurado no vidro, e uma CAIXA DE
// ELETRÔNICA pendurada POR FORA do vidro, ao lado: Raspberry Pi Pico W (Wi-Fi direto ao Core) + Atlas EZO-pH,
// EZO-ORP e EZO-RTD, cada uma no seu carrier isolado ISCCB-2 (Gen 2). Sem calibração aqui (outro equipamento calibra).
//
// REGRA DE MATERIAIS (recife): no que toca água, respingo ou névoa salina só entra PETG, silicone, nylon (PA 6.6), vidro,
// e o que a Atlas declara para a sonda (PVC, PE, ABS, PC, Delrin, resina, vidro, silicone, TiN, platina). Por isso a
// sonda de temperatura é a Atlas MICRO PT-1000 (sem inox; a PT-1000 de laboratório, a industrial e a DS18B20 comum
// têm inox 304/430 em contato com a água). Inserto de latão e parafuso de inox SÓ na caixa e no gancho dela, por fora
// do vidro, fechados entre peças.
//
// SISTEMA DE COORDENADAS (o mesmo do rascunho, que a cena C9 usa): origem na BORDA de cima do vidro, na face DE FORA;
// x = para dentro do sump (o vidro ocupa 0…VIDRO, a água fica em x > VIDRO), y = ao longo do vidro, z = para cima.
//
// CONVENÇÕES (iguais às da torre de reagentes, monitor-diy/torre_tc/torre.scad):
//   LISTA_PECAS = [nome, cópias, "impressa" | "comprada" | "ambiente" | "cabo"]
//   montada(n, k) = cópia k no lugar;  peca(n) = deitada na mesa para imprimir (sem suporte)
//   FIXADORES() = [grupo, p, d, Lp, cabeça "esc"|"pan", fim "ins"|"porca", tamanho "M2"|"M2.5"|"M3"]
//     p = centro da cabeça na face da peça, d = direção (para dentro), Lp = espessura apertada até o inserto/porca.
//   Cabos = hull() de duas esferas por trecho (CABOS() dá os pontos para o folga_cabos.py).
// FONTES: ver LEIAME.md (links). Tudo que não tem fonte está marcado ESTIMADO.

$fn = 48;
// ======================= PAINEL (troque aqui ou com -D) =======================
vista = "montada";            // "montada" | "explodida" | "corte" (sondas cortadas no plano x = X_S; caixa sem tampa)
PECA = "";                     // "" = conjunto; nome de LISTA_PECAS = peça; "LISTA" = só os echos para os verificadores
MONTADA = false; INST = 0; MARCO = false;
mostrar_vidro = true; mostrar_agua = true; mostrar_sondas = true; mostrar_eletronica = true;
mostrar_cabos = true; mostrar_fixadores = true; mostrar_tampa = true;

// ======================= MEDIDAS DO SUMP (ESTIMADO: medir o sump real) =======================
VIDRO = 10;                    // espessura do vidro (ESTIMADO); o gancho aceita 6–12 (o parafuso de nylon tira a folga)
ALT_AGUA = 140;                // nível da água abaixo da borda (ESTIMADO)
assert(VIDRO >= 6 && VIDRO <= 12, "VIDRO fora da faixa do gancho (6–12 mm)");
assert(ALT_AGUA >= 90 && ALT_AGUA <= 200, "ALT_AGUA fora da faixa (90–200 mm)");
Z_AGUA = -ALT_AGUA;
SUB_MIN = 40;                  // submersão mínima pedida para a ponta de cada sonda

// ======================= PEÇAS COMPRADAS: MEDIDAS DAS FONTES =======================
// Atlas Lab Grade pH probe Gen 3 (ENV-40-pH), datasheet V5.1 p. 3: tubo Ø12 × 115 abaixo da capa, capa 36,2, total 153,
// cabo Ø2,8 × 1 m, SMA macho Ø8. Ø da capa: ESTIMADO 17 (proporção do desenho; a Atlas não cota).
PH_TUBO = [12, 115]; PH_CAPA = [17, 36.2];
// Atlas Lab Grade ORP probe (ENV-40-ORP), datasheet p. 3: tubo Ø12 × 115, capa 35, alívio do cabo 26, cabo Ø2,8 × 1 m.
// Ø da capa ESTIMADO 15 e do alívio ESTIMADO 8 → 5 (proporção do desenho).
ORP_TUBO = [12, 115]; ORP_CAPA = [15, 35]; ORP_ALIVIO = [8, 5, 26];
CABO_SONDA = 2.8; CABO_SONDA_L = 1000;
// Atlas Micro PT-1000 (ENV-10-TMP), datasheet Gen 3 V1.5 p. 2: cone 10, sextavado 16,5, rosca 1/4"-28 UNF × 10, ponta
// 5 mm além da rosca, cabo Ø2,7, SMA macho Ø8. Cabo: a p. 2 diz 1 m e a tabela da p. 4 diz 61 cm → uso 610 (o menor).
// Sextavado ESTIMADO 11,1 entre faces (7/16", proporção do desenho); Ø da ponta ESTIMADO 5.
PT_CONE = 10; PT_HEX = [11.1, 16.5]; PT_ROSCA = [6.35, 10]; PT_PONTA = [5, 5]; CABO_PT = 2.7; CABO_PT_L = 610;
// SMA macho na ponta do cabo das sondas: Ø8 (Atlas); comprimento com alívio ESTIMADO 20, entra 5 na rosca da fêmea (ESTIMADO).
SMA_PLUG = [8, 20, 5];
// Atlas Electrically Isolated EZO Carrier Board Gen 2 (ISCCB-2), datasheet V1.6 p. 2: placa 32 × 42, furos 24 × 34
// (#4-40), SMA fêmea 1/4"-36 UNS Ø6,2 saindo 14,2 da borda (56,2 − 42), espaçadores de 11. Espessura da placa,
// altura da EZO (ESTIMADO 7 acima da placa, cota "7mm" do desenho) e Ø dos furos (ESTIMADO 3,0) não têm cota exata.
ISC = [32, 42, 1.6]; ISC_FUROS = [24, 34]; ISC_SMA = [6.2, 14.2];
EZO = [13.97, 20.16, 1.6];      // EZO-pH / EZO-ORP / EZO-RTD: 13,97 × 20,16 (datasheets EZO, "circuit dimensions")
// Raspberry Pi Pico W, datasheet (figura 3): 51 × 21 × 1, furos Ø2,1 a 47 × 11,4 (2 mm das pontas), USB 8 de largura
// saindo 1,3; antena na ponta oposta ao USB, recorte 14 × 9, "nada deve invadir esse espaço".
PICO = [21, 51, 1]; PICO_FUROS = [11.4, 47]; PICO_ANT = [14, 9];
// Pololu D24V10F5 (5 V, 1 A, entrada até 36 V): 18 × 13 × 3,5 (página do produto); placa ESTIMADO 1,0 de espessura.
REG = [13, 18, 1.0, 3.5];
// Lapp SKINTOP ST-M (datasheet Lapp, tabela): M16 × 1,5 aperta 4–10, chave 19, comprimento 34, rosca 8;
// M12 × 1,5 aperta 3,5–7, chave 15, comprimento 30, rosca 8. Contraporca SKINTOP GMP-GL-M: M16 chave 22, M12 chave 17.
// Altura da contraporca (5) e do sextavado (6/5) e Ø da cúpula: ESTIMADO.
PRENSA16 = [16, 19, 34, 8, 22]; PRENSA12 = [12, 15, 30, 8, 17]; H_CONTRA = 5;
// Insertos de latão (ruthex): M3 furo Ø4,0 × 5,7 (o da torre); M2 furo Ø3,2 × 4,0 (tabela ruthex); M2,5 furo Ø4,0 × 5,7
// (broca ruthex para M2,5: 4 mm; o comprimento 5,7 é o do RX-M2,5x5,7).
function d_ins(t) = t == "M2" ? 3.2 : 4.0;
function l_ins(t) = t == "M2" ? 4.0 : 5.7;
function d_passa(t) = t == "M2" ? 2.4 : t == "M2.5" ? 2.9 : 3.4;
function af_porca(t) = t == "M2" ? 4.0 : 5.5;      // ISO 4032: M2 chave 4 × 1,6; M3 chave 5,5 × 2,4
function h_porca(t) = t == "M2" ? 1.6 : 2.4;
// Parafusos: ISO 7045 cabeça panela (M2 Ø4 × 1,3; M2,5 Ø5 × 1,6; M3 Ø5,6 × 2,4), ISO 10642 escareado M3; porca ISO 4032
// M3 chave 5,5 × 2,4 e M4 chave 7 × 3,2 (nylon PA 6.6); M4 nylon cabeça panela Ø8 × 3,1 (DIN 7985).

// ======================= GANCHOS NO VIDRO =======================
ABRE = 13;                      // vão do U: 12 (vidro máximo) + 1
T_PONTE = 4; T_FORA = 9; T_DENTRO = 5;
X_FORA = VIDRO - ABRE;          // face de dentro da perna de fora (do lado do vidro)
XB = X_FORA - T_FORA;           // face de fora da perna de fora (aqui encostam a presilha e as costas da caixa)
Z_TRAVA = -14;                  // altura dos parafusos de nylon M4 que travam no vidro
L_TRAVA = 16;                   // M4 × 16: alcança vão de 13 − VIDRO (1 a 7)

// ---- suporte das sondas
GS_L = 80;                      // largura do gancho das sondas (ao longo do vidro)
Y_ORP = 14; Y_PH = 40; Y_T = 66; // as 3 sondas numa fila paralela ao vidro
X_S = VIDRO + T_DENTRO + 22;    // centro das sondas
Z_TP = Z_AGUA + 65;             // topo da tampa da régua (a capa das sondas apoia aqui)
Z_RB = Z_TP - 11;               // fundo da régua (régua 8 + tampa 3)
Z_PE = Z_RB - 6;                // fundo do pé do gancho
RG_X = [VIDRO + T_DENTRO, X_S + 15];
Y_PAR_S = [27, 53];             // y dos parafusos (régua, presilha, travas): entre as sondas
FURO_SONDA = 12.6; REB_SONDA = [16.4, 2.0];   // anel de silicone 11 × 2 (estica para Ø12 na sonda)
FURO_HASTE = 18.6; REB_HASTE = [22.4, 2.0];   // anel de silicone 17 × 2 na haste Ø18
HASTE = [18, 13.6]; HASTE_ABA = [24, 3];
AJ = [0, 0, 0];                 // ajuste de altura (quanto cada sonda foi levantada no anel): ORP, pH, haste da temperatura
Z_HB = Z_TP - 105 + AJ[2];      // fundo da haste da temperatura
ABA_Z = [-40, -35]; PR_Z = [-35, -23]; X_PENTE = XB - 16;   // prateleira e presilha dos cabos (laço de gotejamento)

// ---- caixa da eletrônica (por fora do vidro)
PAR = 3; W_IN = 156; H_IN = 98; D_IN = 41; ABA_CX = 8; T_TAMPA = 4;
Y_CX0 = 96;                     // costas da parede esquerda (y) — a aba começa 8 antes
Z_CT = -30;                     // topo da caixa
Z_CB = Z_CT - H_IN - 2 * PAR;   // fundo da caixa
X_BOCA = XB - PAR - D_IN;       // face da boca (onde a tampa apoia)
function cx(u, v, w) = [XB - PAR - w, Y_CX0 + PAR + u, Z_CB + PAR + v];   // u ao longo, v para cima, w da parede de trás para a frente
U_CAR = [20, 56, 92];           // centros dos 3 ISCCB-2: 0 = RTD (temperatura), 1 = pH, 2 = ORP
V_CAR = 57;                     // centro vertical das placas (placa v 36…78)
W_COL_C = 13.5;                 // altura das colunas dos carriers: eixo do SMA a 14,3 da parede (a contraporca M16, Ø25,4, cabe)
W_SMA = W_COL_C + ISC[2] / 2;
U_PICO = 124.5; V_PICO = [42, 93]; W_COL_P = 8;
U_REG = 146; V_REG = [12, 30]; W_REG = 5.5;
U_M12 = 146;
U_DRENO = 118;
TAMPA_UV = [[-5, -5], [W_IN + 5, -5], [-5, H_IN + 5], [W_IN + 5, H_IN + 5], [52, H_IN + 7], [104, H_IN + 7], [74, -7]];   // na aba (cantos a 7,1 do canto de dentro)
U_CX_GANCHO = [30, 75]; V_CX_GANCHO = 93;
GC_Y = [Y_CX0 + PAR + 52.5 - 30, Y_CX0 + PAR + 52.5 + 30];   // gancho da caixa (60 de largura)
GC_ZB = -90;

// ======================= CORES =======================
C_OSSO = "#dcd6c8"; C_GRAF = "#2b2f2e"; C_DET = "#2f6f73";   // LOOP 115 (usuário, 11/12): paleta dos equipamentos: casco osso, estrutura grafite, verde só de detalhe (era C_PETG #2f6f73 / C_PETG2 #3f8f93)
C_PETG = C_GRAF; C_PETG2 = C_OSSO; C_TAMPA = "#cfd8dc"; C_NYLON = "#ece6d6"; C_INOX = "#c0c6cc"; C_LATAO = "#c9a227";
C_SILICONE = "#e8e2c8"; C_CABO = "#161616"; C_PCB_ATLAS = "#5b2a86"; C_PICO = "#1e7d3a"; C_REG = "#1d4fa0"; C_PRENSA = "#7d848a";

// ======================= UTILIDADES =======================
module eixo(d) rotate([0, acos(d[2] / norm(d)), atan2(d[1], d[0])]) children();
module caixa_xyz(a, b) translate(a) cube(b - a);
module ret_r(w, h, r) offset(r = r) square([w, h]);            // retângulo do interior, crescido r (cantos redondos)
module hex(af, h) cylinder(r = af / sqrt(3), h = h, $fn = 6);
module gota(d, corte, h) linear_extrude(h) intersection() {    // furo em gota truncada, ponta para −x (para cima na impressão)
  hull() { circle(d = d); translate([-d / 2 * sqrt(2), 0]) square(0.01, center = true); }
  translate([-corte, -d]) square([2 * d, 2 * d]);
}
module cabo(pts, d, cor = C_CABO) color(cor) for (i = [0:len(pts) - 2]) hull() { translate(pts[i]) sphere(d = d, $fn = 12); translate(pts[i + 1]) sphere(d = d, $fn = 12); }
// curva os cantos de uma polilinha (Bézier quadrática em cada vértice, raio r)
function _canto(a, b, c, r) = let(d1 = (b - a) / norm(b - a), d2 = (c - b) / norm(c - b), r1 = min(r, norm(b - a) / 2), r2 = min(r, norm(c - b) / 2),
  p0 = b - d1 * r1, p2 = b + d2 * r2) [for (t = [0:0.2:1.001]) (1 - t) * (1 - t) * p0 + 2 * (1 - t) * t * b + t * t * p2];
function suave(P, r) = concat([P[0]], [for (i = [1:len(P) - 2]) each _canto(P[i - 1], P[i], P[i + 1], r)], [P[len(P) - 1]]);
function comp(P) = len(P) < 2 ? 0 : norm(P[1] - P[0]) + comp([for (i = [1:len(P) - 1]) P[i]]);

// ======================= FIXADORES =======================
// [grupo, p, d, Lp, cabeça, fim, tamanho]. Os furos de cada peça saem destas listas.
F_PRESILHA = [for (y = Y_PAR_S) ["presilha-aba (nylon M3)", [XB - 6.5, y, PR_Z[0] + 6], [0, 0, -1], 6 + (ABA_Z[1] - ABA_Z[0] - 2.6), "pan", "porca", "M3"]];
// régua: o parafuso entra POR BAIXO do pé (por cima a ponte do gancho tapa a chave) e a porca de nylon fica num ressalto
// da tampa da régua (3 + 3)
RESSALTO = [10, 3];
F_REGUA = [for (y = Y_PAR_S) ["régua-pé (nylon M3)", [VIDRO + 10, y, Z_PE], [0, 0, 1], 6 + 8 + (3 + RESSALTO[1] - 2.6), "pan", "porca", "M3"]];
F_CX_GANCHO = [for (u = U_CX_GANCHO) ["caixa-gancho (inox M3)", cx(u, V_CX_GANCHO, 0), [1, 0, 0], PAR, "pan", "ins", "M3"]];
F_TAMPA = [for (q = TAMPA_UV) ["tampa-caixa (inox M3)", [X_BOCA - T_TAMPA, Y_CX0 + PAR + q[0], Z_CB + PAR + q[1]], [1, 0, 0], T_TAMPA, "esc", "ins", "M3"]];
// Pico W: na ponta do USB a cabeça de um M2 (Ø3,8) encostaria no conector (furo a 5,7 do centro, USB de 8): lá entram 2
// PINOS de posição impressos; na ponta da antena, 2 parafusos de NYLON M2 com porca de nylon pela face de trás (nada de
// metal perto da antena: o datasheet pede a área livre).
PINOS_PICO = [for (du = [-1, 1]) cx(U_PICO + du * PICO_FUROS[0] / 2, V_PICO[0] + 2, W_COL_P)];
F_PICO = [for (du = [-1, 1]) ["pico-coluna (nylon M2)", cx(U_PICO + du * PICO_FUROS[0] / 2, V_PICO[1] - 2, W_COL_P + PICO[2]), [1, 0, 0], PICO[2] + W_COL_P + PAR - 1.8, "pan", "porca", "M2"]];
F_ISC = [for (c = [0:2], du = [-1, 1], dv = [-1, 1]) ["isccb2-coluna (inox M2.5)", cx(U_CAR[c] + du * ISC_FUROS[0] / 2, V_CAR + dv * ISC_FUROS[1] / 2, W_COL_C + ISC[2]), [1, 0, 0], ISC[2], "pan", "ins", "M2.5"]];
function FIXADORES() = concat(F_PRESILHA, F_REGUA, F_CX_GANCHO, F_TAMPA, F_PICO, F_ISC);
function METAL() = concat(F_CX_GANCHO, F_TAMPA, F_ISC);   // parafusos/insertos de metal (para a distância à antena)
// travas no vidro (parafuso de nylon M4 × 16 que aperta o vidro; não é junta entre peças, mas a chave tem de alcançar)
Y_TRAVA = concat([for (y = Y_PAR_S) ["trava-vidro sondas (nylon M4)", y]], [for (y = [GC_Y[0] + 15, GC_Y[1] - 15]) ["trava-vidro caixa (nylon M4)", y]]);
function TRAVAS() = [for (t = Y_TRAVA) [t[0], [-L_TRAVA, t[1], Z_TRAVA], [1, 0, 0], L_TRAVA, "pan", "vidro", "M4"]];

module furos_passa(L) for (f = L) translate(f[1]) eixo(f[2]) {
  translate([0, 0, -0.01]) cylinder(d = d_passa(f[6]), h = f[3] + 0.02, $fn = 16);
  if (f[4] == "esc") translate([0, 0, -0.01]) cylinder(d1 = 6.9, d2 = 3.4, h = 1.75, $fn = 24);
}
module furos_ins(L) for (f = L) translate(f[1]) eixo(f[2]) translate([0, 0, f[3] - 0.3]) cylinder(d = d_ins(f[6]), h = l_ins(f[6]) + 0.6, $fn = 20);
module furos_porca(L) for (f = L) translate(f[1]) eixo(f[2]) { translate([0, 0, f[3] - 0.01]) rotate(90) hex(af_porca(f[6]) + 0.3, h_porca(f[6]) + 0.2 + 1); cylinder(d = d_passa(f[6]), h = f[3] + 4, $fn = 16); }
module fixadores_vis() for (f = FIXADORES()) let(m = f[6], dc = m == "M2" ? 4 : m == "M2.5" ? 5 : 5.6, nyl = f[5] == "porca")   // as juntas de porca são as de nylon
  color(nyl ? C_NYLON : C_INOX) translate(f[1]) eixo(f[2]) {
    if (f[4] == "esc") cylinder(d1 = 6.6, d2 = 3, h = 1.7, $fn = 16); else translate([0, 0, -(m == "M3" ? 2.4 : 1.4)]) cylinder(d = dc, h = m == "M3" ? 2.4 : 1.4, $fn = 16);
    cylinder(d = d_passa(m) - 0.5, h = f[3] + (f[5] == "ins" ? l_ins(m) : 2.4) - 0.3, $fn = 12);
    if (f[5] == "ins") color(C_LATAO) translate([0, 0, f[3]]) difference() { cylinder(d = d_ins(m) + 0.4, h = l_ins(m), $fn = 16); translate([0, 0, -1]) cylinder(d = d_passa(m) - 0.4, h = 9, $fn = 12); }
    else color(C_NYLON) translate([0, 0, f[3]]) rotate(90) hex(af_porca(m), h_porca(m));
  }

// ======================= AMBIENTE =======================
module vidro() caixa_xyz([0, -60, -260], [VIDRO, 360, 0]);
module agua() color("#1c6b8a", 0.12) caixa_xyz([VIDRO + 0.5, -59, -259], [VIDRO + 90, 359, Z_AGUA]);

// ======================= 1. GANCHO DAS SONDAS =======================
// U sobre o vidro: a perna de dentro encosta no vidro e desce até o pé (onde a régua aparafusa); a perna de fora leva
// 2 travas de nylon M4 (porca de nylon presa no rebaixo do lado do vidro) e, embaixo, a prateleira da presilha dos cabos.
// Imprime DEITADO na face y = 0 (o perfil em U fica em cada camada: nada no ar).
module gancho_sondas() difference() {
  union() {
    caixa_xyz([XB, 0, 0], [VIDRO + T_DENTRO, GS_L, T_PONTE]);                     // ponte sobre o vidro
    caixa_xyz([XB, 0, ABA_Z[0]], [X_FORA, GS_L, T_PONTE]);                         // perna de fora
    caixa_xyz([XB - 12, 0, ABA_Z[0]], [XB, GS_L, ABA_Z[1]]);                       // prateleira da presilha
    caixa_xyz([VIDRO, 0, Z_PE], [VIDRO + T_DENTRO, GS_L, T_PONTE]);                // perna de dentro
    caixa_xyz([VIDRO, 0, Z_PE], [VIDRO + 15, GS_L, Z_RB]);                         // pé (a régua apoia em cima)
    // mão-francesa 45° entre a ponte e a perna de dentro (por dentro do sump, acima da régua)
    translate([0, GS_L, 0]) rotate([90, 0, 0]) linear_extrude(GS_L) polygon([[VIDRO + T_DENTRO, T_PONTE], [VIDRO + T_DENTRO + 4, T_PONTE], [VIDRO + T_DENTRO + 4, T_PONTE - 2], [VIDRO + T_DENTRO, -6]]);
  }
  for (t = TRAVAS()) if (t[1][1] < GS_L) trava_furo(t);
  furos_porca(F_PRESILHA); furos_passa(F_REGUA);
}
module trava_furo(t) translate([X_FORA, t[1][1], Z_TRAVA]) {
  rotate([0, -90, 0]) cylinder(d = 4.5, h = T_FORA + 1, $fn = 20);
  translate([-3.4, 0, 0]) rotate([0, 90, 0]) rotate(90) hex(7.2, 3.5);           // porca M4 de nylon (vértice para cima na impressão)
}

// ---- régua (3 furos com rebaixo do anel de silicone) e tampa da régua (segura os anéis)
module furos_sondas(reb) for (s = [[Y_ORP, 0], [Y_PH, 0], [Y_T, 1]]) translate([X_S, s[0], 0]) {
  translate([0, 0, Z_RB - 1]) cylinder(d = s[1] ? FURO_HASTE : FURO_SONDA, h = 20);
  if (reb) translate([0, 0, Z_RB + 8 - REB_SONDA[1]]) cylinder(d = s[1] ? REB_HASTE[0] : REB_SONDA[0], h = 5);
}
module regua() difference() {
  caixa_xyz([RG_X[0], 0, Z_RB], [RG_X[1], GS_L, Z_RB + 8]);
  furos_sondas(true); furos_passa(F_REGUA);
}
module tampa_regua() difference() {
  union() {
    caixa_xyz([RG_X[0], 0, Z_RB + 8], [RG_X[1], GS_L, Z_TP]);
    for (f = F_REGUA) translate([f[1][0], f[1][1], Z_TP - 0.01]) cylinder(d = RESSALTO[0], h = RESSALTO[1] + 0.01);
  }
  for (s = [[Y_ORP, 12.8], [Y_PH, 12.8], [Y_T, 18.8]]) translate([X_S, s[0], Z_RB]) cylinder(d = s[1], h = 20);
  furos_porca(F_REGUA);
  translate([RG_X[1] - 4, GS_L / 2, Z_TP - 0.6]) linear_extrude(1) rotate(90) text("ORP · pH · T", size = 4.5, halign = "center", valign = "center");
}
// ---- presilha dos cabos: 3 canais de pressão (entrada 2,4 → assento Ø3,4) por FORA da prateleira; o cabo desce por
//      ela até abaixo da caixa e sobe para o prensa-cabo (laço de gotejamento).
module presilha() difference() {
  caixa_xyz([XB - 22, 4, PR_Z[0]], [XB, GS_L - 4, PR_Z[1]]);
  for (y = [Y_ORP, Y_PH, Y_T]) translate([X_PENTE, y, PR_Z[0] - 1]) {
    cylinder(d = 3.4, h = 20, $fn = 24);
    translate([-7, -1.2, 0]) cube([7, 2.4, 20]);
    translate([-6.01, 0, 0]) rotate(45) translate([-1.5, -1.5, 0]) cube([3, 3, 20]);   // chanfro de entrada
  }
  furos_passa(F_PRESILHA);
  for (f = F_PRESILHA) translate(f[1]) cylinder(d = 6.5, h = 20);                 // rebaixo da cabeça
}
// ---- haste da sonda de temperatura: tubo de PETG Ø18 que passa no furo da régua como as outras; a Micro PT-1000 desce
//      por dentro, o sextavado apoia na arruela de silicone sobre o fundo e a porca de nylon 1/4"-28 aperta por baixo.
module haste() difference() {
  union() {
    translate([X_S, Y_T, Z_HB]) cylinder(d = HASTE[0], h = Z_TP + AJ[2] - Z_HB);
    translate([X_S, Y_T, Z_TP + AJ[2]]) cylinder(d = HASTE_ABA[0], h = HASTE_ABA[1]);
  }
  translate([X_S, Y_T, Z_HB + 3]) cylinder(d = HASTE[1], h = 200);
  translate([X_S, Y_T, Z_HB - 1]) cylinder(d = 6.6, h = 5);
}

// ======================= 2. GANCHO DA CAIXA =======================
// mesmo U; a perna de fora desce 90 e recebe a caixa (2 insertos M3 de latão; o parafuso entra por dentro da caixa:
// inserto e parafuso ficam presos entre a costa da caixa e o gancho). Travas de nylon acima da caixa.
module gancho_caixa() difference() {
  union() {
    caixa_xyz([XB, GC_Y[0], 0], [VIDRO + T_DENTRO, GC_Y[1], T_PONTE]);
    caixa_xyz([XB, GC_Y[0], GC_ZB], [X_FORA, GC_Y[1], T_PONTE]);
    caixa_xyz([VIDRO, GC_Y[0], -30], [VIDRO + T_DENTRO, GC_Y[1], T_PONTE]);
  }
  for (t = TRAVAS()) if (t[1][1] > GC_Y[0]) trava_furo(t);
  furos_ins(F_CX_GANCHO);
}

// ======================= 3. CAIXA DA ELETRÔNICA =======================
// Bandeja: costas (encosta no gancho) + 4 paredes + ABA na boca (8 para fora, 6 reta + chanfro 45° para imprimir de
// costas na mesa) com 7 insertos M3 para a tampa. No fundo: 3 prensa-cabos M16 (um embaixo de cada SMA) + 1 M12 (24 V) +
// dreno em labirinto. Dentro: colunas M2,5 dos 3 ISCCB-2, colunas M2 do Pico W, trilho do regulador.
module casca_cx() {
  translate([XB, 0, 0]) rotate([0, -90, 0]) translate([Z_CB + PAR, Y_CX0 + PAR, 0]) linear_extrude(D_IN + PAR) ret_r(H_IN, W_IN, PAR);
  // aba: reta de X_BOCA a X_BOCA + 6, chanfro 45° até X_BOCA + 14
  hull() {
    translate([X_BOCA + 6, 0, 0]) rotate([0, -90, 0]) translate([Z_CB + PAR, Y_CX0 + PAR, 0]) linear_extrude(6) ret_r(H_IN, W_IN, PAR + ABA_CX);
    translate([X_BOCA + 14, 0, 0]) rotate([0, -90, 0]) translate([Z_CB + PAR, Y_CX0 + PAR, 0]) linear_extrude(0.01) ret_r(H_IN, W_IN, PAR);
  }
}
module caixa() difference() {
  union() {
    difference() { casca_cx(); translate([XB - PAR + 0.01, 0, 0]) rotate([0, -90, 0]) translate([Z_CB + PAR, Y_CX0 + PAR, 0]) linear_extrude(D_IN + 1) square([H_IN, W_IN]); }
    // colunas dos carriers e do Pico (saem da parede de trás)
    for (f = F_ISC) translate(f[1] + [f[3], 0, 0]) rotate([0, 90, 0]) cylinder(d = 7, h = W_COL_C + 0.01);
    for (f = F_PICO) translate(f[1] + [PICO[2], 0, 0]) rotate([0, 90, 0]) cylinder(d = 6.5, h = W_COL_P + 0.01);
    for (p = PINOS_PICO) translate(p) { rotate([0, 90, 0]) cylinder(d = 6.5, h = W_COL_P + 0.01); rotate([0, -90, 0]) cylinder(d = 1.8, h = PICO[2] + 0.5, $fn = 16); }
    // trilhos do regulador (a placa desliza de cima e para no degrau de baixo)
    for (s = [-1, 1]) let(u0 = s < 0 ? U_REG - REG[0] / 2 - 3.4 : U_REG + REG[0] / 2 - 0.6) translate(cx(u0, V_REG[0] - 2, 0)) mirror([1, 0, 0]) cube([11, 4, V_REG[1] - V_REG[0] + 6]);
  }
  // ranhuras dos trilhos (placa de 1,0 + 0,4 de folga; 0,2 de folga nas bordas)
  for (s = [-1, 1]) translate(cx(U_REG + s * REG[0] / 2 - (s < 0 ? 0.2 : -0.2) - (s < 0 ? 0 : 0.8), V_REG[0], W_REG - 0.2)) mirror([1, 0, 0]) cube([REG[2] + 0.4, 0.8 + 0.2, 40]);
  // prensa-cabos: furo em gota truncada (a ponta para a boca = para cima na impressão; a vedação do prensa cobre)
  for (u = U_CAR) translate(cx(u, -PAR - 1, W_SMA)) gota(PRENSA16[0] + 0.3, 9.0, PAR + 2);
  translate(cx(U_M12, -PAR - 1, W_SMA)) gota(PRENSA12[0] + 0.3, 7.0, PAR + 2);
  // dreno em labirinto: desce pelo fundo, anda 5 dentro da aba e sai por baixo dela
  translate(cx(U_DRENO, -PAR - 4, 38)) { cylinder(d = 3, h = PAR + 4.5, $fn = 16); rotate([-90, 0, 0]) cylinder(d = 3, h = 5, $fn = 16); }
  translate(cx(U_DRENO + 5, -PAR - 9, 38)) cylinder(d = 3, h = 5.1, $fn = 16);
  translate(cx(U_DRENO, -PAR - 4, 38)) sphere(d = 3, $fn = 16); translate(cx(U_DRENO + 5, -PAR - 4, 38)) sphere(d = 3, $fn = 16);
  furos_passa(F_CX_GANCHO); furos_ins(F_TAMPA); furos_porca(F_PICO); furos_ins(F_ISC);
  // marca na face de cima
  translate([XB - 20, Y_CX0 + PAR + W_IN / 2, Z_CT - 0.6]) linear_extrude(1) rotate(90) text("C4 · pH ORP T", size = 5, halign = "center", valign = "center");
}
// tampa da boca: canal da junta de silicone (cordão Ø2) sobre a parede, por dentro da linha dos parafusos
module tampa_caixa() difference() {
  translate([X_BOCA, 0, 0]) rotate([0, -90, 0]) translate([Z_CB + PAR, Y_CX0 + PAR, 0]) linear_extrude(T_TAMPA) ret_r(H_IN, W_IN, PAR + ABA_CX);
  translate([X_BOCA + 0.01, 0, 0]) rotate([0, -90, 0]) translate([Z_CB + PAR, Y_CX0 + PAR, 0]) linear_extrude(1.6) difference() { ret_r(H_IN, W_IN, 2.7); ret_r(H_IN, W_IN, 0.3); }
  furos_passa(F_TAMPA);
  translate([X_BOCA - T_TAMPA + 0.6, Y_CX0 + PAR + W_IN / 2, Z_CB + PAR + 20]) rotate([0, -90, 0]) linear_extrude(1) rotate(-90) text("AutoReefLab · C4", size = 7, halign = "center", valign = "center");
}
module cordao() color(C_SILICONE) translate([X_BOCA - 0.01, 0, 0]) rotate([0, -90, 0]) translate([Z_CB + PAR, Y_CX0 + PAR, 0]) linear_extrude(1.58) difference() { ret_r(H_IN, W_IN, 2.65); ret_r(H_IN, W_IN, 0.35); }

// ======================= COMPRADAS (geometria a partir das medidas das fontes) =======================
module sonda_ph() let(z0 = Z_TP + AJ[1]) translate([X_S, Y_PH, 0]) {
  color("#f2c230", 0.9) translate([0, 0, z0 - PH_TUBO[1]]) cylinder(d = PH_TUBO[0], h = PH_TUBO[1]);
  color("#d9302c") translate([0, 0, z0]) hull() { cylinder(d = PH_CAPA[0], h = PH_CAPA[1] - 5); cylinder(d = 8, h = PH_CAPA[1]); }
}
module sonda_orp() let(z0 = Z_TP + AJ[0]) translate([X_S, Y_ORP, 0]) {
  color("#f2c230", 0.9) translate([0, 0, z0 - ORP_TUBO[1]]) cylinder(d = ORP_TUBO[0], h = ORP_TUBO[1]);
  color("#111") translate([0, 0, z0]) cylinder(d = ORP_CAPA[0], h = ORP_CAPA[1]);
  color("#2a6db0") translate([0, 0, z0 + ORP_CAPA[1]]) cylinder(d1 = ORP_ALIVIO[0], d2 = ORP_ALIVIO[1], h = ORP_ALIVIO[2]);
}
function z_pt() = Z_HB + 3 + 1;                 // fundo do sextavado (sobre a arruela)
module sonda_temp() translate([X_S, Y_T, z_pt()]) color("#9aa0a6") {
  hex(PT_HEX[0], PT_HEX[1]);
  translate([0, 0, PT_HEX[1]]) cylinder(d1 = PT_HEX[0], d2 = CABO_PT, h = PT_CONE);
  translate([0, 0, -PT_ROSCA[1]]) cylinder(d = PT_ROSCA[0], h = PT_ROSCA[1] + 0.01);
  color("#d9e3e8") translate([0, 0, -PT_ROSCA[1] - PT_PONTA[1]]) cylinder(d = PT_PONTA[0], h = PT_PONTA[1] + 0.01);
}
module porca_pt1000() color(C_NYLON) translate([X_S, Y_T, Z_HB - 5.56]) difference() { hex(11.1, 5.56); translate([0, 0, -1]) cylinder(d = PT_ROSCA[0], h = 8); }   // 1/4"-28 nylon (ASME B18.2.2: 7/16" × 7/32")
module arruela_pt1000() color(C_SILICONE) translate([X_S, Y_T, Z_HB + 3]) difference() { cylinder(d = 12, h = 1); translate([0, 0, -1]) cylinder(d = PT_ROSCA[0], h = 3); }
module oring(d_int, z_base, y) color("#c44") translate([X_S, y, z_base + 1]) rotate_extrude($fn = 48) translate([d_int / 2 + 1, 0]) circle(d = 2, $fn = 16);
module oring_12(k) oring(12, Z_RB + 8 - REB_SONDA[1], [Y_ORP, Y_PH][k]);
module oring_18() oring(18, Z_RB + 8 - REB_HASTE[1], Y_T);

module trava_vidro(k) let(t = TRAVAS()[k]) translate([0, t[1][1], Z_TRAVA]) color(C_NYLON) {
  translate([-L_TRAVA, 0, 0]) rotate([0, 90, 0]) cylinder(d = 3.9, h = L_TRAVA, $fn = 20);
  translate([-L_TRAVA - 3.1, 0, 0]) rotate([0, 90, 0]) cylinder(d = 8, h = 3.1, $fn = 24);
  translate([X_FORA - 3.3, 0, 0]) rotate([0, 90, 0]) rotate(90) difference() { hex(7, 3.2); translate([0, 0, -1]) cylinder(d = 4, h = 6, $fn = 16); }
}
// ISCCB-2 com a EZO encaixada e o SMA fêmea; c = 0 RTD, 1 pH, 2 ORP
module isccb2(c) translate(cx(U_CAR[c], V_CAR, W_COL_C)) {
  color(C_PCB_ATLAS) difference() {
    rotate([0, -90, 0]) translate([-ISC[1] / 2, -ISC[0] / 2, 0]) cube([ISC[1], ISC[0], ISC[2]]);
    for (du = [-1, 1], dv = [-1, 1]) translate([1, du * ISC_FUROS[0] / 2, dv * ISC_FUROS[1] / 2]) rotate([0, -90, 0]) cylinder(d = 3.0, h = 5, $fn = 16);
  }
  color("#222") translate([-7, -EZO[0] / 2, -6]) cube([7 - ISC[2] + 0.01, EZO[0], 2.5]);                // barra fêmea (ESTIMADO)
  color(["#333", "#d9302c", "#2a6db0"][c]) translate([-ISC[2] - 7, -EZO[0] / 2, -6 - EZO[1] / 2 + 1.25]) cube([EZO[2], EZO[0], EZO[1]]);   // EZO
  color("#111") translate([-ISC[2] - 1.5, -3, 4]) cube([1.5, 6, 8]);                                               // ADM3260
  color("#111") translate([-ISC[2] - 2.5, -6.35, ISC[1] / 2 - 2.5]) cube([2.5, 12.7, 2.5]);                         // barra de 5 pinos
  color(C_LATAO) for (i = [0:4]) translate([-ISC[2] - 1.25 - 0.32, -5.08 + i * 2.54 - 0.32, ISC[1] / 2 - 2.5]) cube([0.64, 0.64, 10.5]);   // pinos (ESTIMADO 8 acima da borda)
  color(C_LATAO) translate([-ISC[2] / 2, 0, -ISC[1] / 2]) mirror([0, 0, 1]) { cylinder(d = ISC_SMA[0], h = ISC_SMA[1]); translate([-3.2, -3.2, 0]) cube([6.4, 6.4, 3]); }
}
module sma_sonda(c) color("#d4a017") translate(cx(U_CAR[c], V_CAR - ISC[1] / 2 - ISC_SMA[1] + SMA_PLUG[2], W_SMA)) mirror([0, 0, 1]) {
  difference() { hex(7.9, 7); translate([0, 0, -0.01]) cylinder(d = ISC_SMA[0] + 0.2, h = SMA_PLUG[2]); }   // a porca rosca na fêmea (5)
  translate([0, 0, 6.99]) cylinder(d = SMA_PLUG[0] - 1, h = SMA_PLUG[1] - 6 - 7 + 0.02); color("#111") translate([0, 0, SMA_PLUG[1] - 6]) cylinder(d1 = 6, d2 = 4, h = 6);
}
module pico_w() translate(cx(U_PICO, (V_PICO[0] + V_PICO[1]) / 2, W_COL_P)) {
  color(C_PICO) difference() {
    rotate([0, -90, 0]) translate([-PICO[1] / 2, -PICO[0] / 2, 0]) cube([PICO[1], PICO[0], PICO[2]]);
    for (du = [-1, 1], dv = [-1, 1]) translate([1, du * PICO_FUROS[0] / 2, dv * PICO_FUROS[1] / 2]) rotate([0, -90, 0]) cylinder(d = 2.1, h = 5, $fn = 16);
  }
  color("#222") translate([-PICO[2] - 1, -3.5, -3.5]) cube([1, 7, 7]);                         // RP2040
  color(C_INOX) translate([-PICO[2] - 1.6, -5.5, 8]) cube([1.6, 11, 9]);                         // blindagem do CYW43439
  color("#b9c2c8") translate([-PICO[2] - 2.6, -4, -PICO[1] / 2 - 1.3]) cube([2.6, 8, 5.5]);      // micro USB (sai 1,3)
  color("#e6c86e") difference() {                                                             // antena (área livre), na face da placa
    translate([-PICO[2] - 0.01, -PICO_ANT[0] / 2, PICO[1] / 2 - PICO_ANT[1]]) cube([0.2, PICO_ANT[0], PICO_ANT[1]]);
    for (du = [-1, 1]) translate([1, du * PICO_FUROS[0] / 2, PICO_FUROS[1] / 2]) rotate([0, -90, 0]) cylinder(d = 4.2, h = 5, $fn = 16);
  }
}
module regulador() translate(cx(U_REG, V_REG[0], W_REG)) {
  color(C_REG) translate([-REG[2], -REG[0] / 2, 0]) cube([REG[2], REG[0], REG[1]]);
  color("#333") translate([-REG[3], -5, 3]) cube([REG[3] - REG[2], 10, 11]);
}
module prensa(P, u) translate([cx(u, 0, W_SMA)[0], cx(u, 0, W_SMA)[1], Z_CB]) color(C_PRENSA) difference() {
  union() {
    cylinder(d = P[0], h = P[3]);                                           // rosca (atravessa o fundo de 3 e sobra 5 dentro)
    translate([0, 0, PAR]) rotate(30) hex(P[4], H_CONTRA);                  // contraporca por dentro
    translate([0, 0, -6]) hex(P[1], 6);                                     // sextavado do corpo
    translate([0, 0, -(P[2] - P[3])]) cylinder(d1 = P[1] * 0.55, d2 = P[1] * 1.05, h = P[2] - P[3] - 6);   // cúpula (ESTIMADO)
  }
  translate([0, 0, -50]) cylinder(d = 5.1, h = 100, $fn = 24);
  translate([0, 0, -(P[2] - P[3]) + 6]) cylinder(d = P[0] * 0.68, h = 100);
}
module prensa_m16(k) prensa(PRENSA16, U_CAR[k]);
module prensa_m12() prensa(PRENSA12, U_M12);
module luva_sma(k) color(C_SILICONE) translate([cx(U_CAR[k], 0, W_SMA)[0], cx(U_CAR[k], 0, W_SMA)[1], Z_CB - 30]) difference() { cylinder(d = 5, h = 28, $fn = 24); translate([0, 0, -1]) cylinder(d = 3.0, h = 30, $fn = 24); }

// ======================= CABOS =======================
// cada sonda sobe, passa por cima da ponte, desce pela presilha até ABAIXO da caixa (laço de gotejamento) e sobe pelo
// prensa-cabo até o SMA. Quem vai mais longe passa mais baixo (nenhum cruza a descida/subida de outro).
X_G = cx(0, 0, W_SMA)[0];
Z_C = T_PONTE + CABO_SONDA / 2 + 0.3;
SONDAS_CABO = [ // nome, y da sonda, carrier, z da saída do cabo, Ø, limite de comprimento, z do laço
  ["ORP", Y_ORP, 2, Z_TP + AJ[0] + ORP_CAPA[1] + ORP_ALIVIO[2] + 1.4, CABO_SONDA, CABO_SONDA_L, -184],
  ["pH", Y_PH, 1, Z_TP + AJ[1] + PH_CAPA[1] + 1.4, CABO_SONDA, CABO_SONDA_L, -178],
  ["temperatura", Y_T, 0, z_pt() + PT_HEX[1] + PT_CONE + 1.4, CABO_PT, CABO_PT_L, -172]];
function z_sma(c) = cx(0, V_CAR - ISC[1] / 2 - ISC_SMA[1] + SMA_PLUG[2] - SMA_PLUG[1], 0)[2] - 1.5;
function caminho_sonda(s) = let(y = s[1], yg = cx(U_CAR[s[2]], 0, 0)[1], zl = s[6]) suave([
  [X_S, y, s[3]], [X_S, y, Z_C], [X_PENTE, y, Z_C], [X_PENTE, y, PR_Z[0] - 8], [X_G, y, zl], [X_G, yg, zl], [X_G, yg, z_sma(s[2])]], 8);
Y_M12 = cx(U_M12, 0, 0)[1];
CAMINHO_24V = suave([[X_G, Y_M12, cx(0, 8, 0)[2]], [X_G, Y_M12, -178], [X_G, Y_M12 + 60, -178], [X_G, Y_M12 + 100, -230]], 10);
function CABOS() = concat([for (s = SONDAS_CABO) [str("cabo ", s[0]), s[4], caminho_sonda(s), s[5]]], [["cabo 24 V (2 × 0,5 mm², Ø5 ESTIMADO)", 5, CAMINHO_24V, 0]]);
module cabos() for (c = CABOS()) cabo(c[2], c[1], c[1] == 5 ? "#444" : C_CABO);

// ======================= LISTA DE PEÇAS, MONTADA, PEÇA =======================
LISTA_PECAS = [
  ["vidro", 1, "ambiente"],
  ["gancho_sondas", 1, "impressa"], ["regua_sondas", 1, "impressa"], ["tampa_regua", 1, "impressa"], ["presilha_cabos", 1, "impressa"],
  ["haste_temp", 1, "impressa"], ["gancho_caixa", 1, "impressa"], ["caixa", 1, "impressa"], ["tampa_caixa", 1, "impressa"],
  ["sonda_ph", 1, "comprada"], ["sonda_orp", 1, "comprada"], ["sonda_temp", 1, "comprada"], ["porca_pt1000", 1, "comprada"], ["arruela_pt1000", 1, "comprada"],
  ["oring_12", 2, "comprada"], ["oring_18", 1, "comprada"], ["trava_vidro", 4, "comprada"],
  ["isccb2", 3, "comprada"], ["sma_sonda", 3, "comprada"], ["pico_w", 1, "comprada"], ["regulador", 1, "comprada"],
  ["prensa_m16", 3, "comprada"], ["prensa_m12", 1, "comprada"], ["luva_sma", 3, "comprada"], ["cordao_vedacao", 1, "comprada"],
  ["cabos", 1, "cabo"]];
module montada(n, k = 0) {
  if (MARCO) { cube(1); translate([100, 0, 0]) cube(2); translate([0, 100, 0]) cube(3); translate([0, 0, 100]) cube(4); } else
  if (n == "vidro") vidro();
  else if (n == "gancho_sondas") gancho_sondas();
  else if (n == "regua_sondas") regua();
  else if (n == "tampa_regua") tampa_regua();
  else if (n == "presilha_cabos") presilha();
  else if (n == "haste_temp") haste();
  else if (n == "gancho_caixa") gancho_caixa();
  else if (n == "caixa") caixa();
  else if (n == "tampa_caixa") tampa_caixa();
  else if (n == "sonda_ph") sonda_ph();
  else if (n == "sonda_orp") sonda_orp();
  else if (n == "sonda_temp") sonda_temp();
  else if (n == "porca_pt1000") porca_pt1000();
  else if (n == "arruela_pt1000") arruela_pt1000();
  else if (n == "oring_12") oring_12(k);
  else if (n == "oring_18") oring_18();
  else if (n == "trava_vidro") trava_vidro(k);
  else if (n == "isccb2") isccb2(k);
  else if (n == "sma_sonda") sma_sonda(k);
  else if (n == "pico_w") pico_w();
  else if (n == "regulador") regulador();
  else if (n == "prensa_m16") prensa_m16(k);
  else if (n == "prensa_m12") prensa_m12();
  else if (n == "luva_sma") luva_sma(k);
  else if (n == "cordao_vedacao") cordao();
  else if (n == "cabos") cabos();
}
// para imprimir: deitada na mesa (z = 0), sem suporte
module peca(n) {
  if (n == "gancho_sondas") rotate([90, 0, 0]) montada(n);                                  // de lado (face y = 0 na mesa): o U fica em cada camada
  else if (n == "gancho_caixa") rotate([90, 0, 0]) translate([0, -GC_Y[0], 0]) montada(n);
  else if (n == "regua_sondas") translate([0, 0, -Z_RB]) montada(n);
  else if (n == "tampa_regua") translate([0, 0, -Z_RB - 8]) montada(n);   // ressaltos das porcas para cima
  else if (n == "presilha_cabos") translate([0, 0, -PR_Z[0]]) montada(n);
  else if (n == "haste_temp") translate([0, 0, Z_TP + HASTE_ABA[1]]) rotate([180, 0, 0]) montada(n);   // aba na mesa (de cabeça para baixo)
  else if (n == "caixa") translate([0, 0, XB]) rotate([0, 90, 0]) montada(n);                       // costas na mesa, boca para cima
  else if (n == "tampa_caixa") translate([0, 0, -(X_BOCA - T_TAMPA)]) rotate([0, -90, 0]) montada(n); // face de fora na mesa, canal da junta para cima
}

// ======================= CONJUNTO =======================
EXP = vista == "explodida" ? 1 : 0;
module c4_conjunto(com_vidro = true) {
  if (mostrar_sondas) {
    translate([0, 0, 60 * EXP]) { sonda_ph(); sonda_orp(); }
    translate([0, 0, -60 * EXP]) { sonda_temp(); porca_pt1000(); arruela_pt1000(); }
    translate([0, 0, 25 * EXP]) { oring_12(0); oring_12(1); oring_18(); }
  }
  if (mostrar_eletronica) translate([-55 * EXP, 0, 0]) { for (c = [0:2]) { isccb2(c); sma_sonda(c); } pico_w(); regulador(); }
  if (mostrar_cabos && EXP == 0) cabos();
  if (mostrar_fixadores && EXP == 0) fixadores_vis();
  color(C_NYLON) for (k = [0:3]) translate([-20 * EXP, 0, 0]) trava_vidro(k);
  for (k = [0:2]) { translate([0, 0, -30 * EXP]) prensa_m16(k); luva_sma(k); }
  translate([0, 0, -30 * EXP]) prensa_m12();
  color(C_GRAF) gancho_sondas();
  translate([0, 0, 15 * EXP]) color(C_OSSO) regua();
  translate([0, 0, 35 * EXP]) color(C_OSSO) tampa_regua();
  translate([-15 * EXP, 0, 10 * EXP]) color(C_GRAF) presilha();
  translate([0, 0, -25 * EXP]) color(C_GRAF) haste();
  color(C_GRAF) gancho_caixa();
  translate([-15 * EXP, 0, 0]) color(C_OSSO) caixa();
  if (mostrar_tampa) translate([-120 * EXP, 0, 0]) { color(C_TAMPA) tampa_caixa(); cordao(); }
  if (com_vidro && mostrar_vidro) color("#bfe3ea", 0.3) vidro();
  if (com_vidro && mostrar_agua) agua();
}
// corte: o suporte e as sondas cortados no plano das sondas (x = X_S, fica o lado de dentro do sump), a caixa inteira
// sem a tampa (a eletrônica à vista); sem vidro, água, cabos e fixadores. Para a seção "Por dentro" do site.
module meia_s() intersection() { children(); translate([X_S, -500, -500]) cube([500, 1000, 1000]); }
module c4_corte() {
  meia_s() { sonda_ph(); sonda_orp(); sonda_temp(); porca_pt1000(); arruela_pt1000(); oring_12(0); oring_12(1); oring_18(); }
  color(C_GRAF) meia_s() gancho_sondas(); color(C_OSSO) meia_s() regua(); color(C_OSSO) meia_s() tampa_regua();
  color(C_GRAF) meia_s() haste();
  for (c = [0:2]) { isccb2(c); sma_sonda(c); } pico_w(); regulador();
  for (k = [0:2]) { prensa_m16(k); luva_sma(k); } prensa_m12();
  color(C_GRAF) gancho_caixa(); color(C_OSSO) caixa();
}
// ponto de entrada para a cena do laboratório (C9): sem vidro e sem água (a cena tem o sump)
module c4_modelo() c4_conjunto(false);

// ======================= CONFERÊNCIAS NO PRÓPRIO MODELO =======================
SUB = [Z_AGUA - (Z_TP + AJ[0] - ORP_TUBO[1]), Z_AGUA - (Z_TP + AJ[1] - PH_TUBO[1]), Z_AGUA - (z_pt() - PT_ROSCA[1] - PT_PONTA[1])];
assert(min(SUB) >= SUB_MIN, str("sonda com menos de ", SUB_MIN, " mm submersos: ", SUB));
assert(Z_RB - Z_AGUA >= 40, "a régua ficou perto demais da água");
for (c = CABOS()) if (c[3] > 0) assert(comp(c[2]) <= c[3] - 40, str(c[0], ": caminho de ", comp(c[2]), " mm não cabe no cabo de ", c[3]));
// metal perto da antena do Pico W (centro da área livre)
ANT = cx(U_PICO, V_PICO[1] - PICO_ANT[1] / 2, W_COL_P);
DIST_ANT = min([for (f = METAL()) norm(f[1] - ANT)]);

if (PECA == "LISTA") {
  echo(LISTA = LISTA_PECAS); echo(FIX = FIXADORES()); echo(TRAVAS = TRAVAS());
  echo(CABOS = [for (c = CABOS()) [c[0], c[1], c[2], c[3]]]);
  echo(SUB = SUB); echo(DIST_ANT = DIST_ANT);
  echo(COMP = [for (c = CABOS()) [c[0], round(comp(c[2])), c[3]]]);
} else if (PECA != "") { if (MONTADA) montada(PECA, INST); else peca(PECA); }
else if (vista == "corte") c4_corte();
else c4_conjunto();

echo(str("C4: sondas submersas ORP ", SUB[0], " · pH ", SUB[1], " · temperatura ", SUB[2], " mm; metal mais perto da antena: ", round(DIST_ANT), " mm"));
