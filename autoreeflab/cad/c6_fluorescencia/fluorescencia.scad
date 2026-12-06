// C6 · Fluorescência do AutoReefLab · rodada C6, 05/12/2026
// Só o que a torre não faz (regra 13, doc 08): AMÔNIA por OPA [Holmes 1999] e CLOROFILA a [Welschmeyer 1994].
// Geometria de fluorescência, SEM PEÇA MÓVEL: cruz de 4 furos em volta da cubeta, no mesmo plano.
//   0°   LED UV ~365 nm (OPA; o artigo usa excitação perto de 350–360)   → excita
//   180° LED azul ~436 nm (clorofila; Welschmeyer: excitação 436, emissão 680) → excita
//   90°  OPT101 + filtro ~420 nm (emissão do OPA)                       → lê
//   270° OPT101 + filtro passa-longa ≥ 650 nm (emissão da clorofila, 680) → lê
// Cada detector está a 90° dos dois LEDs: não vê a luz direta, só a fluorescência. Liga-se um LED por vez.
// Cubeta de fluxo de QUARTZO (o PS absorve no UV), 12,5 × 12,5 por fora, 10 mm de caminho, enchida pelas minis dele (C10).
// Eletrônica: a mesma placa óptica A da C3 (ADS1220 + OPT101 + driver de LED), na bandeja de baixo.
// ESTIMADO: filtros redondos Ø12,5 × 2 mm (tamanho comum de filtro de vidro; conferir o comprado), LEDs de 5 mm,
// comprimentos de onda exatos dos filtros (a validação com padrão decide), placa 50 × 40.
$fn = 48;
use <../../../monitor-diy/modulo_bombas.scad>   // mini8(): a mini DC comprada (a mesma das torres)
use <../../../monitor-diy/frascos.scad>         // frasco(v, cor): âmbar Boston 30 mL Ø33 × 75
MOSTRAR = "tudo";
CUB = [12.5, 12.5, 45]; Z_FEIXE = 15;
CAM = [66, 66, 62]; C = CAM[0] / 2;              // câmara quadrada, cubeta no centro
ZF = 8 + Z_FEIXE;
FILTRO = [12.5, 2];                              // Ø × espessura (ESTIMADO)
OPT = [9.8, 6.4, 4];

module cubeta() color([0.88, 0.94, 0.98], 0.45) translate([C - CUB[0] / 2, C - CUB[1] / 2, 8]) difference() { cube(CUB); translate([1.25, 1.25, 1.25]) cube([10, 10, CUB[2]]); }
module bicos() color([0.85, 0.9, 0.95]) for (dx = [-3, 3]) translate([C + dx, C, 8 + CUB[2]]) cylinder(d = 2.5, h = 30);
// um "braço" óptico na direção a (graus): bolso de fora, filtro (se tiver), abertura até a cubeta
module braco(a, d_bolso, prof_bolso, com_filtro)
  translate([C, C, ZF]) rotate([0, 0, a]) translate([C, 0, 0]) rotate([0, -90, 0]) {
    translate([0, 0, -1]) cylinder(d = d_bolso, h = prof_bolso + 1);                          // bolso do LED / detector
    if (!com_filtro) translate([0, 0, -1]) cylinder(d = 6.1, h = 2.2);                          // rebaixo da aba do LED
    if (com_filtro) translate([0, 0, prof_bolso]) cylinder(d = FILTRO[0] + 0.4, h = FILTRO[1] + 0.2);   // assento do filtro
    cylinder(d = 3, h = C - CUB[0] / 2 + 0.5);                                                // abertura até a cubeta
  }
module corpo() color([0.12, 0.13, 0.13]) difference() {
  cube(CAM);
  translate([C - CUB[0] / 2 - 0.25, C - CUB[1] / 2 - 0.25, 8]) cube([CUB[0] + 0.5, CUB[1] + 0.5, CAM[2]]);
  braco(0, 5.2, 11, false); braco(180, 5.2, 11, false);                     // LEDs
  braco(90, 13, 7, true);   braco(270, 13, 7, true);                        // detectores (bolso Ø13 cabe o OPT101 de 9,8)
  for (x = [6, CAM[0] - 6], y = [6, CAM[1] - 6]) translate([x, y, CAM[2] - 10]) cylinder(d = 3.9, h = 11);
}
module tampa() color([0.16, 0.17, 0.17]) translate([0, 0, CAM[2]]) difference() {
  union() { cube([CAM[0], CAM[1], 4]); translate([C - 6.25, C - 6.25, -6]) cube([12.5, 12.5, 6]); }
  for (dx = [-3, 3]) translate([C + dx, C, -7]) cylinder(d = 3, h = 12);
  for (x = [6, CAM[0] - 6], y = [6, CAM[1] - 6]) translate([x, y, -1]) cylinder(d = 3.4, h = 6);
}
module bandeja() color([0.05, 0.36, 0.39]) translate([0, 0, -12]) difference() { cube([CAM[0], CAM[1], 12]); translate([8, 13, 2]) cube([50, 40, 11]); }
module placa_ads() color([0.1, 0.4, 0.2]) translate([8, 13, -10]) cube([50, 40, 1.6]);
// peças compradas nos braços
module led(a, cor) color(cor, 0.85) translate([C, C, ZF]) rotate([0, 0, a]) translate([C - 0.5, 0, 0]) rotate([0, -90, 0]) { cylinder(d = 5, h = 8.6); translate([0, 0, -0.5]) cylinder(d = 5.8, h = 1); }
module filtro(a, cor) color(cor, 0.7) translate([C, C, ZF]) rotate([0, 0, a]) translate([C - 7.1, 0, 0]) rotate([0, -90, 0]) cylinder(d = FILTRO[0], h = FILTRO[1]);
module detector(a) color([0.9, 0.9, 0.85]) translate([C, C, ZF]) rotate([0, 0, a]) translate([C - 2.5, 0, 0]) rotate([0, -90, 0]) translate([-OPT[0] / 2, -OPT[1] / 2, 0]) cube([OPT[0], OPT[1], OPT[2]]);   // atrás do filtro
module compradas() {
  led(0, [0.55, 0.3, 0.9]); led(180, [0.2, 0.45, 0.95]);
  filtro(90, [0.35, 0.5, 1]); filtro(270, [0.85, 0.15, 0.1]);
  detector(90); detector(270);
}

// ======================= C10 · minis próprias (regra 15: cada equipamento com a sua fluídica) =======================
// Painel impresso (PETG preto) ao lado da câmara, com 3 minis DC M20 Ø10 (mini8, as mesmas das torres) a 40 mm uma
// da outra, de baixo para cima: DESCARTE (puxa da cubeta), AMOSTRA (puxa do copo da coleta), OPA (puxa do frasco).
// O OPA entra na linha da amostra por um T logo antes do bico de entrada; a mistura reage na própria cubeta, no escuro,
// pelo tempo do método [Holmes 1999], e a leitura sai depois. Atrás do painel: Pico W (51 × 21, datasheet) e um
// módulo DRV8833 (2 pontes H; ESTIMADO 18,5 × 16 × 1,6: conferir o comprado). Frasco âmbar de 30 mL do OPA na frente.
// Quadro do painel: x ao longo do painel, y = −frente (onde ficam as minis), z para cima; mundo = W(p).
MI_C = [12, 11.7, 14.5]; MI_P = 6;                    // cópia de ../../../monitor-diy/modulo_bombas.scad (r17): o `use` não traz variáveis
PX0 = CAM[0] + 44; PY0 = C; ZP = -12;                 // o pé do painel no mesmo plano do fundo da bandeja (z −12)
function W(p) = [PX0 - p[1], PY0 + p[0], p[2] + ZP];
MZ = [26, 66, 106];                                    // descarte, amostra, OPA (centro da caixa de cada mini)
PAIN = [100, 3, 116];                                  // painel: largura, espessura, altura
FR_OPA = [-32, -26];                                   // frasco do OPA (centro, no quadro do painel)
function m_in(k) = [0, -MI_C[1] / 2, MZ[k] - (MI_C[2] / 2 + MI_P)];   // bico de baixo da mini (entrada)
function m_out(k) = [0, -MI_C[1] / 2, MZ[k] + (MI_C[2] / 2 + MI_P)];  // bico de cima (saída)
BICO_IN = [C - 3, C, 8 + CUB[2] + 27]; BICO_OUT = [C + 3, C, 8 + CUB[2] + 27];   // 3 mm de mangueira por cima do bico
module no_painel() multmatrix([[0, -1, 0, PX0], [1, 0, 0, PY0], [0, 0, 1, ZP], [0, 0, 0, 1]]) children();
module painel_minis() color([0.12, 0.13, 0.13]) no_painel() difference() {
  union() {
    translate([-PAIN[0] / 2, 0, 0]) cube(PAIN);                                         // placa
    translate([-PAIN[0] / 2, -45, 0]) cube([PAIN[0], 45 + 40, 3]);                      // pé (frente: frasco; trás: placas)
    for (k = [0:2]) translate([0, 0, MZ[k]]) difference() {                              // berço de cada mini: borda de 1,5
      translate([-MI_C[0] / 2 - 1.5, -2, -MI_C[2] / 2 - 1.5]) cube([MI_C[0] + 3, 2, MI_C[2] + 3]);
      translate([-MI_C[0] / 2 - 0.2, -3, -MI_C[2] / 2 - 0.2]) cube([MI_C[0] + 0.4, 3, MI_C[2] + 0.4]); }
    translate(FR_OPA) difference() { cylinder(d = 33 + 2 * 2.4, h = 13); translate([0, 0, 3]) cylinder(d = 33.6, h = 11); }   // anel do frasco
    for (x = [-22.5, 22.5], z = [78, 95]) translate([x, PAIN[1], z]) rotate([-90, 0, 0]) cylinder(d = 5, h = 4, $fn = 20);  // colunas do Pico (furos a 47 × 11,4)
    for (x = [-7, 7]) translate([x, PAIN[1], 48]) rotate([-90, 0, 0]) cylinder(d = 5, h = 4, $fn = 20);                       // colunas do DRV8833
  }
  for (k = [0:2]) translate([MI_C[0] / 2 - 0.1, -MI_C[1] / 2, MZ[k]]) rotate([0, 90, 0]) cylinder(d = 10.6, h = 25, $fn = 32);   // folga do motor Ø10 na borda do berço
  for (k = [0:2]) translate([MI_C[0] / 2 + (31.8 - 12) - 4.5, -1, MZ[k] - 2.5]) cube([5, PAIN[1] + 2, 5]);   // passa-fio de cada mini (os 2 fios saem na ponta do motor, x 23,8)
  for (x = [-22.5, 22.5], z = [78, 95]) translate([x, -1, z]) rotate([-90, 0, 0]) cylinder(d = 2.2, h = 9, $fn = 16);
  for (x = [-7, 7]) translate([x, -1, 48]) rotate([-90, 0, 0]) cylinder(d = 2.2, h = 9, $fn = 16);
  for (y = [-30, 25], x = [-40, 40]) translate([x, y, -1]) cylinder(d = 3.4, h = 5, $fn = 16);   // 4 M3 na bancada
}
module minis_c10() no_painel() for (k = [0:2]) translate([0, 0, MZ[k]]) mini8();
module pico_c10() color([0.1, 0.45, 0.2]) no_painel() translate([-25.5, PAIN[1] + 4, 76]) cube([51, 1, 21]);
module drv_c10() color([0.45, 0.2, 0.55]) no_painel() translate([-9.25, PAIN[1] + 4, 40]) cube([18.5, 1.6, 16]);
module frasco_opa() no_painel() translate([FR_OPA[0], FR_OPA[1], 3]) frasco(30, "#7a8a3e");
module tubo(pts, d = 3.2) for (i = [0:len(pts) - 2]) hull() { translate(pts[i]) sphere(d = d, $fn = 12); translate(pts[i + 1]) sphere(d = d, $fn = 12); }
function Wl(l) = [for (p = l) W(p)];
// amostra: do copo (sai para +x, fora do modelo) → mini do meio → T → bico de entrada
module tubo_amostra() color([0.18, 0.53, 0.87]) {
  tubo(Wl([m_in(1), m_in(1) - [0, 0, 3], [0, -45, MZ[1] - 16.25]]));
  tubo(concat(Wl([m_out(1), m_out(1) + [0, 0, 3], [10, -20, MZ[1] + 16.25], [10, -20, 112 - ZP]]), [[BICO_IN[0], BICO_IN[1] + 10, 112], [BICO_IN[0], BICO_IN[1], 104], BICO_IN]));   // chega pelo lado +y: longe da subida do descarte
}
// OPA: frasco → mini de cima → entra no T, 8 mm acima do bico
module tubo_opa_in() color([0.48, 0.54, 0.24]) tubo(Wl([m_in(2), m_in(2) - [0, 0, 3], [-12, -MI_C[1] / 2, MZ[2] - 16.25], [-12, -MI_C[1] / 2, 136 - ZP], [FR_OPA[0], FR_OPA[1], 136 - ZP], [FR_OPA[0], FR_OPA[1], 6]]));
module tubo_opa() color([0.48, 0.54, 0.24]) tubo(concat(Wl([m_out(2), m_out(2) + [0, 0, 3], [0, -28, MZ[2] + 16.25], [0, -28, 120 - ZP]]), [[BICO_IN[0] - 6, BICO_IN[1] + 6, 120], [BICO_IN[0] - 1.2, BICO_IN[1], 96]]));
// descarte: bico de saída → mini de baixo → para fora (bombona de descarte químico, doc 03)
module tubo_descarte() color([0.5, 0.5, 0.5]) {
  tubo(concat([BICO_OUT, [BICO_OUT[0], BICO_OUT[1], 128]], Wl([[-20, -MI_C[1] / 2, 128 - ZP], [-20, -MI_C[1] / 2, MZ[0] - 16.25], [0, -MI_C[1] / 2, MZ[0] - 16.25], m_in(0)])));
  tubo(Wl([m_out(0), m_out(0) + [0, 0, 3], [45, -MI_C[1] / 2, MZ[0] + 16.25]]));
}
module c10() { painel_minis(); minis_c10(); pico_c10(); drv_c10(); frasco_opa(); tubo_amostra(); tubo_opa_in(); tubo_opa(); tubo_descarte(); }
module conjunto() { corpo(); tampa(); bandeja(); placa_ads(); cubeta(); bicos(); compradas(); c10(); }
if (MOSTRAR == "tudo") conjunto();
else if (MOSTRAR == "corte") difference() { conjunto(); translate([-1, -1, ZF]) cube([CAM[0] + 2, CAM[1] + 2, 80]); }

// ponto de entrada com nome único para a cena do laboratório montado (C9).
// Rodada C6b (05/12/2026): a cena usa o MODELO DETALHADO de modelo/c6.scad (este arquivo fica como rascunho histórico).
// O modelo novo tem origem no canto da base, em cima da bancada; o rascunho tinha a bancada em z −12.
use <modelo/c6.scad>
module mod_c6() translate([0, 0, -12]) c6_modelo();
