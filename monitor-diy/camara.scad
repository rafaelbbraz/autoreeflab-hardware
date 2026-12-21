// camara.scad — câmara de reação + ponto óptico + agitador (rodada 2)
// Projeto próprio (o Mastertronic não publica a câmara). Base nos kits:
//   maior amostra = PO4 Red Sea Pro 17 mL; menor = Salifert KH 4 mL (2 mL baixa resolução)
//   o kit PO4 usa frasco de vidro + frasco de controle (branco) -> aqui: mesmo frasco, ler antes do reagente
//   relato de usuário do Mastertronic: Mg travou até descalcificar a câmara -> frasco sai fácil para limpar
// Unidades em mm. Origem = centro do fundo externo do frasco.

$fn = 64;
CORTE = true;   // vista sozinha deste arquivo: corte ao meio (o ver_3d usa camara() sem corte)
use <tubos.scad>   // od_canal(k): diâmetro externo real de cada canal
use <sensores/sensores.scad>   // item 13 (25/11): cada sensor com as medidas reais do produto (fontes em sensores/LEIAME.md)

// ---------- frasco ----------
// rodada 9 (25/11, pedido do usuário): frasco QUADRADO, paredes planas, como a cubeta de um espectrofotômetro —
// não gira nem tomba no poço, e o feixe atravessa 2 faces planas paralelas (sem efeito de lente do tubo redondo).
// Peça escolhida: célula de vidro quadrada de 1" da Hach (colorímetros DR/2000–DR/3000; ref. 1353702 = par não casado de
// 25 mL, 2612602 = par casado 10/25 mL com tampa). A Hach não publica as cotas: externo 25 × 25, parede 1,5 e altura 95
// são ESTIMADOS (1" nominal) -> medir a peça e acertar F_LADO / F_PAR / F_H (o resto do projeto segue estas variáveis).
// Plano B (vidraceiro): caixinha de vidro float 3 mm colada com silicone de aquário 100 % (o mesmo dos aquários, seguro
// para recife depois de curado; aguenta HCl 0,1 M da limpeza) — interno 22 × 22 × 95. Ver modulo_camara/LEIAME.md.
frasco_quadrado = true;   // false = tubo redondo de borossilicato Ø25 × 1,5 (projeto até a rodada 8)
F_LADO = 25;    // quadrado: lado externo (ESTIMADO, Hach 1")
F_OD = frasco_quadrado ? F_LADO : 25;   // lado (quadrado) ou diâmetro (redondo) externo
F_PAR = 1.5;    // parede
F_ID = F_OD - 2*F_PAR;   // 22 mm: quadrado 4,84 mL por cm (2,07 mm por mL); redondo 3,8 mL por cm (2,63 mm por mL)
F_H = 95;       // altura
F_FUNDO = 1.5;
F_R = 1.5;      // raio dos cantos de fora (vidro quadrado); dentro: 0,5
// funções para quem faz `use` (ver_3d, modulo_camara): variáveis não atravessam o `use`
function frasco_quadrado() = frasco_quadrado;
function frasco_ext() = F_OD;
function frasco_alt() = F_H;
function frasco_area() = frasco_quadrado ? F_ID * F_ID - (4 - PI) * 0.25 : PI * pow(F_ID/2, 2);   // mm² por dentro
function altura_ml(ml) = ml * 1000 / frasco_area();      // altura do líquido (mm acima do fundo de dentro)
function ml_ate(h) = h * frasco_area() / 1000;           // volume até a altura h acima do fundo de dentro
module quadrado_r(l, r, h) linear_extrude(h) offset(r = r) square(l - 2 * r, center = true);

// ---------- óptica ----------
OPT_Z = 14;     // eixo óptico acima do fundo externo (≈12,5 mm de líquido = 4,8 mL)
JAN = 6;        // diâmetro das janelas de luz

// ---------- suporte impresso (PETG preto, à prova de luz) ----------
S_OD = 52; S_H = 46; FOLGA = 1.5;   // folga 1,5: o frasco NÃO pode encostar no suporte (está na balança)

VENT_H = 10;    // altura da ventoinha 25×25×10 (agitador)
// item 13: ventoinha 1,5 mm mais baixa que antes — os ímãs (2 mm em cima do cubo) batiam no disco do berço
AG_Z = -13.5;   // base da ventoinha: ímãs em −3,5…−1,5; disco do berço em −1…0 (folga 0,5); ponte do berço até −14 (folga 0,5)
// posições dos sensores ópticos (item 13): face do LED a 2 mm do vidro; chip do AS7341 a 24 do eixo (túnel Ø6 de 10 mm = colimador)
LED_X = F_OD/2 + 2 + led_alt();   // face da placa do LED (LED 5 mm tem 8,6 de altura)
AS_X = 24;                  // face dos componentes da placa Waveshare (chip)
DS_Y = -(F_OD/2 + 1 + 3);   // DS18B20 Ø6 com 1 mm de ar até o vidro (o frasco está na balança: nada pode encostar)

// ---------- balança (rodada 8: pedido do usuário) ----------
// Célula de carga de barra 100 g embaixo do frasco: pesa tudo o que entra (amostra, reagente, titulante).
// O frasco fica "flutuando" num berço sobre a célula: não toca suporte, tampa nem mangueiras.
BAL_H = 12;                 // quanto o suporte desce para caber a célula
CEL = [12, 47, 6];          // célula 100 g tipo TAL221: 47 × 12 × 6 mm, 4 furos M3 (SparkFun SEN-14727)
CEL_Z = -VENT_H - 4 - BAL_H + 4;   // base da célula (pé de 4 mm rente ao fundo do suporte)
TAMPA_Z = F_H + 2;          // tampa fixa no suporte, 2 mm acima da boca do frasco
BALANCA = true;
// rodada 9: PORTINHA = vão na parede do suporte do lado +y (o antigo rasgo dos dedos, agora da altura toda): com a sonda de
// pH e o tubo de descarte levantados, o frasco sai DE LADO, deslizando para +y (porta da frente do módulo da câmara).
// Os pilares do bloco de bicos saíram de 30°/150° para 0°/180° (fora do caminho do frasco) e o de 270° para 240° (estava em
// cima do furo do DS18B20).
PORTINHA = true;
PIL_A = [0, 180, 240];
PIL_R = F_OD/2 + 4;         // 16,5: pilar Ø5 entre o frasco (12,5, folga 1,5 para passar) e o cabo do AS7341 (x 20,5)

// ---------- tampa com portas ----------
PORTAS = [1, 2, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20];   // V2: 19 canais (todos menos o descarte, que vai no centro)
N_PORT = len(PORTAS) + 1;   // + respiro
R_PORTA = 19;                // V2: raio do círculo de ENCAIXE dos tubos em cima do bloco de bicos (Ø44)
function porta_xy(j) = [R_PORTA * cos(j * 360 / N_PORT), R_PORTA * sin(j * 360 / N_PORT)];
TAMPA_TOPO = F_H + 2 + 22;   // V2: bloco de bicos de 22 mm   // z do topo da tampa (fixa nos pilares, não encosta no frasco)
T_H = 14;

module frasco() {
  color("#cfe8ff", 0.35) difference() {
    if (frasco_quadrado) quadrado_r(F_OD, F_R, F_H); else cylinder(d = F_OD, h = F_H);
    translate([0, 0, F_FUNDO]) if (frasco_quadrado) quadrado_r(F_ID, 0.5, F_H); else cylinder(d = F_ID, h = F_H);
  }
}
module liquido(ml = 17) {   // nível para um volume em mL
  h = altura_ml(ml);
  color("#3b6fd8", 0.55) translate([0, 0, F_FUNDO]) if (frasco_quadrado) quadrado_r(F_ID - 0.2, 0.4, h); else cylinder(d = F_ID - 0.2, h = h);
}
module barra_agitadora() translate([0, 0, F_FUNDO]) rotate(30 + anim_agit()) barra_ptfe(10, 3);   // rodada 10: gira com $agit   // PTFE 10 × 3 mm, no fundo (sensores.scad)

// agitador magnético: ventoinha 25 mm 12 V com 2 ímãs de neodímio no cubo
// item 13: Sunon MF25101V1 25×25×10 detalhada (furos 20×20, cubo, pás) + 2 ímãs Ø5×2 no cubo a r = 3 (sensores.scad)
module agitador() translate([0, 0, AG_Z]) ventoinha_2510(imas = true, fios = 20);

module suporte() {
  color("#2a2a2a") difference() {
    translate([0, 0, -VENT_H - 4 - BAL_H]) cylinder(d = S_OD, h = S_H + VENT_H + 4 + BAL_H);
    // r18f (torre): 3 insertos M3 embaixo, a câmara aparafusa por baixo do deck, através da bandeja de gota (R22,5 a 0/135/225°)
    for (a = [0, 135, 225]) rotate(a) translate([22.5, 0, -VENT_H - 4 - BAL_H - 0.01]) cylinder(d = 4, h = 7, $fn = 20);
    // poço do frasco (com folga) + espaço do berço
    translate([0, 0, -2]) if (frasco_quadrado) quadrado_r(F_OD + 2*FOLGA, 1, S_H + 3); else cylinder(d = F_OD + 2*FOLGA, h = S_H + 3);
    // alojamento da ventoinha + passagem das 2 colunas do berço (x ±15)
    translate([-18, -13, -VENT_H - 5 - BAL_H]) cube([36, 26, VENT_H + 3 + BAL_H]);
    // canal da célula de carga (sai pelo +Y até o pé de fixação)
    translate([-CEL[0]/2 - 1, -15, CEL_Z - 3]) cube([CEL[0] + 2, S_OD, CEL[2] + 4]);
    // canal óptico: LED (−X) e sensor (+X), mais 90° (+Y) para turbidez/fluorescência futura
    for (a = [0, 180, 270]) rotate(a) translate([0, 0, OPT_Z]) rotate([0, 90, 0]) cylinder(d = JAN, h = S_OD);   // V2: 3ª janela em −y (a sonda de pH fica em +y)
    // bolsos das plaquinhas
    rotate(180) translate([LED_X - 0.4, -7.5, OPT_Z - 7.5]) cube([10, 15, 15]);  // LED: plaquinha 14 × 14 (item 13: recuada, LED de 8,6)
    // AS7341 Waveshare (item 13, desenho oficial): placa 23 × 30,5 em pé com o chip (a 3,3 da borda) no eixo e o conector PH2.0 em cima
    translate([AS_X - 0.4, -12, OPT_Z - 4.3]) cube([10, 24, 32.5]);               // fenda da placa (abre para fora)
    translate([AS_X - 1.5, -9, OPT_Z - 3]) cube([2, 18, 22]);                     // componentes SMD (≤ 1,1)
    translate([AS_X - 6.2, -8.6, OPT_Z + 18.5]) cube([7, 17.2, 9.6]);              // conector PH2.0 (saliente 5,6)
    // furo da sonda DS18B20 Ø6 (item 13: era Ø5): 1 mm de ar até o vidro
    translate([0, DS_Y, OPT_Z + 10]) cylinder(d = 6.4, h = S_H, $fn = 20);
    // saída dos fios da ventoinha (−x)
    translate([-S_OD/2 - 1, 8.3, AG_Z + 1]) cube([S_OD/2 - 10, 4, 3]);
    // rasgo para tirar o frasco com os dedos; rodada 9: PORTINHA (vão da altura toda, o frasco sai de lado para +y)
    if (PORTINHA) translate([-(F_OD/2 + FOLGA), 0, -2]) cube([F_OD + 2*FOLGA, S_OD, S_H + 3]);
    else translate([-7, 0, 20]) cube([14, S_OD, S_H]);
  }
}

module led() {          // LED branco 5 mm + resistor numa plaquinha 14×14 + JST-XH 2 atrás (sensores.scad: led_placa)
  rotate(180) translate([LED_X, 0, OPT_Z]) rotate([0, -90, 0]) led_placa();
}
AS_PL = [23, 30.5];     // placa AS7341 Waveshare: 23 × 30,5 × 1,6, 2 furos Ø2 (desenho oficial; Adafruit 4698 = alternativa, 25,4 × 17,8)
// chip na face voltada para o frasco, no eixo óptico; conector PH2.0 6 vias em cima, cabo sobe (os 2 LEDs da placa ficam DESLIGADOS)
module sensor() translate([AS_X, 0, OPT_Z]) rotate([0, -90, 0]) rotate(90) as7341_waveshare(leds = true, plugue = true, cabo = cabo_curto() ? 6 : 25);
// $cabo_curto = true (modulo_camara): só o começo dos cabos; o chicote é desenhado pelo módulo
function cabo_curto() = !is_undef($cabo_curto) && $cabo_curto;

// TAL221 (datasheet HTC): furos 40 entre pontas; ponta livre = Ø3,2 em y −6,5 (sob o frasco, ponte do berço);
// ponta fixa = M3 em y 33,5 (pé), de onde saem os 4 fios Ø0,6 × 110 para o NAU7802
module celula_carga() {
  translate([0, CEL[1]/2 - 10, CEL_Z]) rotate(-90) tal221(fios = cabo_curto() ? 9 : 110);
  color("#2a2a2a") translate([-12, CEL[1] - 10 - 14, CEL_Z - 4]) cube([24, 18, 4]);   // pé de fixação da ponta fixa (2 M3)
}
module berco() {          // berço que carrega o frasco: disco + 2 colunas + ponte sobre a célula (PETG)
  color("#e67e22") {
    translate([0, 0, -1]) if (frasco_quadrado) quadrado_r(F_OD - 1, 1, 1); else cylinder(d = F_OD - 1, h = 1);   // disco sob o frasco (item 13: 1 mm, folga para os ímãs)
    // rodada 9: 2 batentes no lado −y (contra a portinha): o frasco empurrado até eles fica centrado no eixo óptico (chave)
    if (frasco_quadrado) for (x = [-7, 7]) translate([x - 2, -F_OD/2 - 1.2, -1]) cube([4, 1.2, 3]);
    for (x = [-15, 15]) hull() { translate([x, 0, -1]) cylinder(d = 3.5, h = 1); translate([x * 0.7, 0, -1]) cylinder(d = 3.5, h = 1); }   // braços até as colunas
    for (x = [-15, 15]) translate([x, 0, CEL_Z + CEL[2] + 2]) cylinder(d = 3.5, h = -1.5 - (CEL_Z + CEL[2] + 2));  // colunas
    translate([-18, -10, CEL_Z + CEL[2]]) cube([36, 13, 2]);                        // ponte (2 M3 na ponta livre da célula)
  }
}

module tampa() {
  // 3 pilares do suporte até a tampa (a tampa NÃO encosta no frasco: ele está na balança)
  for (a = PIL_A) color("#2a2a2a") rotate(a) translate([PIL_R, 0, S_H]) cylinder(d = 5, h = TAMPA_Z - S_H);
  translate([0, 0, TAMPA_Z]) color("#f2f2f2") difference() {
    union() {
      cylinder(d = F_OD + 6, h = T_H);                  // chapéu (2 mm acima da boca)
      for (a = PIL_A) rotate(a) hull() { cylinder(d = 10, h = 4); translate([PIL_R, 0, 0]) cylinder(d = 8, h = 4); }   // orelhas dos pilares
    }
    // 14 portas em anel + 1 no centro (descarte até o fundo)
    for (j = [0:N_PORT-2]) translate([each porta_xy(j), -9]) cylinder(d = od_canal(PORTAS[j]) + 0.3, h = 30, $fn = 16);
    translate([each porta_xy(N_PORT-1), -9]) cylinder(d = 3, h = 30, $fn = 16);       // respiro
    translate([0, 0, -9]) cylinder(d = od_canal(3) + 0.3, h = 30, $fn = 16);              // descarte
  }
}
module tubos() {   // trechos dentro do frasco (o resto do trajeto é desenhado no ver_3d)
  // descarte: tubo rígido PTFE até 1 mm do fundo
  color("#7a4a24") translate([0, 0, F_FUNDO + 2]) cylinder(d = od_canal(3), h = TAMPA_TOPO - F_FUNDO - 2);   // 2 mm do fundo: não encosta
  // demais: terminam 10 mm abaixo da tampa (pingam sem tocar o líquido)
  for (j = [0:N_PORT-2]) translate([each porta_xy(j), F_H - 22]) color(cor_canal(PORTAS[j])) cylinder(d = od_canal(PORTAS[j]), h = TAMPA_TOPO - (F_H - 22), $fn = 16);
}


// ---------- caixa de eletrônica da câmara (rodada 7: pedido do usuário) ----------
// O sensor sozinho não basta: um ESP32 colado na câmara lê o AS7341 (I²C curto, < 10 cm),
// liga o LED, controla os 3 agitadores, lê temperatura e os 2 sensores de nível, e conversa com o
// computador mestre (USB ou Wi-Fi). Mesmo padrão do rolo-diy (ESP32 DOIT DevKit V1, 30 pinos).
// Caixa PETG presa no lado −Y do suporte, tampa com cordão de vedação (padrão do rolo), prensa-cabos.
CX_E = [80, 66, 36];                      // caixa externa (x, y, z)
TAMPA_CAIXA = true;                       // false = ver o miolo da caixa
CX_Y = -S_OD/2 - CX_E[1] + 2;             // encosta no suporte
CX_Z = -VENT_H - 4 - BAL_H;

module esp32_devkit() {                   // DOIT ESP32 DevKit V1: 51,5 × 28,3 × ~13 (com pinos)
  color("#1b1b1b") cube([51.5, 28.3, 1.6]);
  color("#c0c0c0") translate([14, 6, 1.6]) cube([25.5, 18, 3.2]);            // módulo WROOM (blindagem)
  color("#d4b000") for (i = [0:14]) for (y = [1.2, 25.6]) translate([3 + i * 2.54, y, -8]) cube([0.64, 0.64, 9.6]);
  color("#aaa") translate([-1.5, 10, 1.6]) cube([6, 8, 3]);                  // micro-USB
}
module buck() { color("#1f4fa8") cube([22, 17, 1.6]); color("#333") translate([6, 4, 1.6]) cube([9, 9, 4]); }
module mosfet3() { color("#7b1f1f") cube([24, 19, 1.6]); for (i = [0:2]) color("#222") translate([2 + i * 7.5, 6, 1.6]) cube([5, 6, 1.5]); }   // placa perfurada 24 × 19 com 3 AO3400
module borne(n) color("#2e7d32") cube([n * 5, 7.5, 10]);
module prensa_cabo() { color("#222") rotate([90, 0, 0]) { cylinder(d = 15, h = 3, $fn = 6); cylinder(d = 10, h = 12); } }

module caixa_eletronica_camara(corte = false) {
  translate([-CX_E[0]/2, CX_Y, CX_Z]) {
    color("#2a2a2a", corte ? 0.25 : 1) difference() {
      cube(CX_E);
      translate([2, 2, 2]) cube(CX_E - [4, 4, 0]);
    }
    if (TAMPA_CAIXA) color("#3a3a3a", corte ? 0.25 : 1) translate([0, 0, CX_E[2]]) cube([CX_E[0], CX_E[1], 3]);    // tampa (4 M3 nylon + cordão Ø2,5)
    // medidas reais: ESP32 DOIT 51,5 × 28,3 · MP1584 22 × 17 × 4 · NAU7802 Adafruit 25,3 × 23 · borne 6 vias 30 × 7,5
    translate([3, 3, 12]) esp32_devkit();              // fileira de cima, sobre espaçadores 10 mm
    translate([56, 3, 4]) buck();                      // 24 V -> 12 V
    translate([56, 22, 4]) buck();                     // 12 V -> 5 V
    translate([3 + 12.7, 35 + 11.43, 4]) nau7802_adafruit(qwiic = false);   // NAU7802 Adafruit 4538 (célula de carga, I²C 0x2A)
    translate([30, 35, 4]) mosfet3();                  // 3 × AO3400 (agitadores)
    translate([30, 56, 4]) borne(6);                   // 24 V, GND, XKC1, XKC2, DS18B20, UART
    for (x = [14, 39, 64]) translate([x, 0, 16]) prensa_cabo();   // entradas: alimentação/USB, sensores de nível, ventoinhas
  }
}

// fios curtos da óptica até a caixa (por fora do suporte)
module fios_optica() {
  // AS7341 (+X): 5 fios (3V3, GND, SDA, SCL, INT) — LED ligado no pino LDR do próprio AS7341
  color("#2b6cb0") for (i = [0:4]) translate([S_OD/2 - 3, -6 + i * 3, OPT_Z - 10])
    hull() { sphere(d = 1.4, $fn = 8); translate([0, CX_Y + CX_E[1] - 3 - (-6 + i * 3), -10]) sphere(d = 1.4, $fn = 8); }
  // LED (−X): 2 fios
  color("#c0392b") for (i = [0:1]) translate([-S_OD/2 + 3, -2 + i * 3, OPT_Z - 6])
    hull() { sphere(d = 1.4, $fn = 8); translate([0, CX_Y + CX_E[1] - 3 - (-2 + i * 3), -14]) sphere(d = 1.4, $fn = 8); }
  // ventoinha do agitador (embaixo): 2 fios
  color("#111") for (i = [0:1]) translate([-2 + i * 3, -12.5, -VENT_H]) hull() { sphere(d = 1.4, $fn = 8); translate([0, CX_Y + CX_E[1] + 10, 4]) sphere(d = 1.4, $fn = 8); }
}
// sonda de temperatura DS18B20 Ø5 num furo do suporte, encostada POR FORA no vidro (não toca o líquido):
// a cor dos kits depende da temperatura e do tempo -> registrar junto com cada leitura
// item 13: sonda inox Ø6 × 50 real; ponta no fundo do furo (z = OPT_Z + 10), 1 mm de ar até o vidro
module ds18b20() translate([0, DS_Y, OPT_Z + 10]) ds18b20_inox(cabo = cabo_curto() ? 6 : 30);


// ======================= V2-3 (25/11): bloco de bicos + sonda de pH + condutividade + vazamento =======================
// Fontes: Mastertronic p6 ("Mult-pipette Assembly": bicos separados, sem contaminação, p10–11), Alkatronic p14–15/p38
// (ponta da sonda acima do fundo, sem tocar a barra nem o vidro, sempre molhada), Mastertronic p19/p25 (vazamento sob a câmara).
// Bloco de bicos impresso em RESINA (canais de 0,6 mm não saem em FDM): 19 tubos encaixam num círculo de Ø38 em cima e os canais
// descem convergindo para 19 bicos agrupados numa área de Ø13 deslocada para −y; a sonda de pH (micro, Ø6) entra em +y,
// FORA do feixe óptico (o feixe vai em x, Ø6 em y = 0) — por isso a janela de 90° (turbidez) passou para −y.
BB_H = 22; BB_D = 46;
function bico_xy(j) = j < 12 ? [4.6 * cos(j * 30), -2.5 + 4.6 * sin(j * 30)] : [2.0 * cos((j - 12) * 360 / 7), -2.5 + 2.0 * sin((j - 12) * 360 / 7)];
PH_D = 6; PH_XY = [0, 7.2]; PH_PONTA = F_FUNDO + 8;   // eletrodo Sigma-Aldrich Z266280: haste Ø6 × 183, BNC (item 13); ponta 8 mm acima do fundo
module bloco_bicos() {
  translate([0, 0, TAMPA_Z]) {
    color("#e8e2d0") difference() {
      cylinder(d = BB_D, h = BB_H);
      for (j = [0:len(PORTAS)-1]) hull() {     // canal de cada líquido: do encaixe em cima ao bico embaixo (Ø0,6; aqui exagerado para ver)
        translate([each porta_xy(j), BB_H - 6]) cylinder(d = 1.2, h = 6.1, $fn = 8);
        translate([each bico_xy(j), -0.1]) cylinder(d = 1.2, h = 0.2, $fn = 8);
      }
      for (j = [0:len(PORTAS)-1]) translate([each porta_xy(j), BB_H - 6]) cylinder(d = od_canal(PORTAS[j]) + 0.3, h = 7, $fn = 16);   // encaixe do tubo
      translate([PH_XY[0], PH_XY[1], -1]) cylinder(d = PH_D + 0.4, h = BB_H + 2);          // passagem da sonda de pH
      translate([0, -2.5, -1]) cylinder(d = od_canal(3) + 0.3, h = BB_H + 2, $fn = 16);    // descarte (centro do grupo de bicos)
      translate([-7, 7, -1]) cylinder(d = 2.5, h = BB_H + 2, $fn = 12);                     // respiro
    }
    for (a = PIL_A) color("#e8e2d0") rotate(a) hull() { cylinder(d = 10, h = 4); translate([PIL_R, 0, 0]) cylinder(d = 8, h = 4); }
    for (a = PIL_A) color("#2a2a2a") rotate(a) translate([PIL_R, 0, S_H - TAMPA_Z]) cylinder(d = 5, h = TAMPA_Z - S_H);   // pilares (suporte → bloco)
  }
}
// item 13: haste Ø6 × 183 (passa inteira pelo bloco de bicos: topo da haste a z 192,5, bloco até 119); cabeça Ø12 por cima
module sonda_ph() translate([PH_XY[0], PH_XY[1], PH_PONTA]) sonda_ph_z266280(cabo = cabo_curto() ? 3 : 25);
// condutividade (salinidade): célula de fluxo NA LINHA DA AMOSTRA (canal 1), ao lado da câmara: a amostra passa por ela a cada
// teste e a linha fica cheia entre os testes (sonda sempre molhada). K = 10 (água do mar ~53 mS/cm). Medidas da sonda a confirmar.
// item 13: sonda Atlas K 1.0 real (Ø12 × 112,7 + capa Ø16 × 37,6; área sensora 15,5 na ponta) — K 1.0 e não K 10: mede até
// 200 000 µS/cm e a área sensora curta (15,5 contra 43,5 da K 10) cabe numa célula pequena. Bloco cresceu de 24 × 24 para
// 26 × 36: ao lado, o 2º DS18B20 (compensação de temperatura do EZO-EC) num furo CEGO com 1 mm de parede (inox não toca a amostra).
EC_BLOCO = [26, 36, 34];
module celula_ec() {
  translate([S_OD/2 + 22, -6, 20]) {
    color("#2a2a2a") difference() {
      cube(EC_BLOCO);
      translate([13, 12, 4]) cylinder(d = ec_d() + 1, h = 40);                                           // câmara da sonda (Ø13)
      translate([13, 12, EC_BLOCO[2] - 3]) cylinder(d = 16, h = 4);                                    // alojamento do O-ring
      translate([13, 12 + ec_d()/2 + 0.5 + 1 + 3.2, 6]) cylinder(d = 6.4, h = 40, $fn = 20);             // furo cego do DS18B20
      for (z = [8, 28]) translate([-1, 12, z]) rotate([0, 90, 0]) cylinder(d = od_canal(1) + 0.3, h = 14, $fn = 12);
    }
    translate([13, 12, 6]) sonda_ec_k1(cabo = 25);                                                     // ponta 2 mm acima do fundo
    translate([13, 12 + ec_d()/2 + 0.5 + 1 + 3.2, 6]) ds18b20_inox(cabo = 25);
    color("#8ec9ff") for (z = [8, 28]) translate([0, 12, z]) rotate([0, -90, 0]) cylinder(d = od_canal(1), h = 14, $fn = 12);   // entra/sai a amostra
  }
}
// interfaces isoladas (item 13): 2 × Atlas Electrically Isolated EZO Carrier (18,4 × 39,2; 63,1 com o BNC) com EZO-pH e EZO-EC,
// em espaçadores de 4 mm numa placa impressa no lado −x do suporte; BNC para +y. I²C sai pelos 5 pinos (VCC OFF GND SDA SCL).
IF_X = -S_OD/2 - 1;   // face de fora da placa de apoio
IF_Y = 30.5;          // centro das placas em y: deslocadas para +y para não cobrir o LED (y ±7) nem a caixa do ESP32 da V1 (−y)
module interfaces_ph_ec() {
  color("#2a2a2a") translate([IF_X - 3, IF_Y - 21.5, -VENT_H - 4 - BAL_H]) cube([3, 67, 41]);         // placa de apoio (presa no suporte)
  for (c = [[-15, "#c0392b", "pH"], [4.5, "#f1c40f", "EC"]]) {
    translate([IF_X - 3 - 4, IF_Y, c[0]]) rotate([0, -90, 0]) rotate(180) carrier_isolado(c[1], c[2]);
    color("#c9ccd1") for (y = [-14, 14]) translate([IF_X - 3, IF_Y + y, c[0]]) rotate([0, -90, 0]) cylinder(d = 4, h = 4, $fn = 6);   // espaçadores
  }
  // BNC macho dos cabos encaixados nos BNC fêmea das placas + cabo até as sondas (trajeto ilustrativo)
  for (c = [[-15, [PH_XY[0], PH_XY[1], PH_PONTA + ph_haste() + ph_cabeca() + 25]], [4.5, [S_OD/2 + 22 + 13, 6, 20 + 6 + ec_total() + 25]]]) {
    b = [IF_X - 3 - 4 - carrier_bnc()[1], IF_Y + carrier_bnc()[0], c[0]];
    translate(b) rotate([-90, 0, 0]) bnc_macho();
    fio([b + [0, 32, 0], b + [0, 45, 0], [b[0], b[1] + 45, c[1][2] + 20], [c[1][0], c[1][1], c[1][2] + 20], c[1]], c[0] < 0 ? 3.5 : 2.6, "#222");
  }
}
// sensor de vazamento: placa de 2 pentes de cobre (ENIG) sob o pé da câmara, na prateleira; molhou → trava tudo (GPIO 3 da placa principal)
// item 13: pentes intercalados desenhados (barramento A fora, B dentro, 56 dedos de 0,8) + aba de 12 × 10 com JST-XH 2 em −y
module sensor_vazamento(z = -60) translate([0, 0, z]) pente_vazamento();   /* em cima da prateleira (o pé da câmara tem 60 mm no ver_3d) */

module camara(corte = false, ml = 17, eletronica = true, interfaces = true, z_vazamento = -60, sem_ec = false) {
  difference() {
    union() { suporte(); }
    if (corte) translate([-100, -200, -50]) cube([200, 200, 300]);
  }
  // rodada 10: ordem = o que fica DENTRO do frasco antes (o preview do OpenSCAD esconde o que é desenhado depois, atrás de
  // uma peça transparente): barra → gota → líquido → frasco. Antes o líquido e a barra não apareciam no F5.
  barra_agitadora(); gota_anim(ml); liquido(ml); frasco(); agitador(); bloco_bicos();
  if (anim_sensores()) { led(); sensor(); sonda_ph(); if (!sem_ec) celula_ec(); sensor_vazamento(z_vazamento); ds18b20(); }
  if (interfaces && anim_sensores()) interfaces_ph_ec();
  color("#7a4a24") translate([0, -2.5, F_FUNDO + 2]) cylinder(d = od_canal(3), h = TAMPA_TOPO - F_FUNDO - 2);   // descarte até 2 mm do fundo
  if (eletronica) { caixa_eletronica_camara(corte); fios_optica(); }   // item 13: o DS18B20 é sensor da câmara, aparece sempre
  if (BALANCA) { if (anim_sensores()) celula_carga(); berco(); }
}
// rodada 10 — ganchos da animação do ver_3d (geometria.scad). Variáveis especiais ($) atravessam o `use`; sem elas nada muda.
//   $agit = ângulo (°) da barra e da ventoinha-agitador · $gota = [canal, fração 0…1 da queda] · $sensores = false esconde os sensores
function anim_agit() = is_undef($agit) ? 0 : $agit;
function anim_sensores() = is_undef($sensores) || $sensores;
// gota do reagente: sai do bico do canal (embaixo do bloco de bicos, z TAMPA_Z) e cai até a superfície do líquido (altura_ml)
module gota_anim(ml) if (!is_undef($gota) && len([for (q = PORTAS) if (q == $gota[0]) q]) > 0) {
  j = [for (i = [0:len(PORTAS)-1]) if (PORTAS[i] == $gota[0]) i][0];
  z0 = TAMPA_Z - 1.6; z1 = F_FUNDO + altura_ml(ml) + 1.6; f = $gota[1];
  color(cor_canal($gota[0])) translate([each bico_xy(j), z0 + (z1 - z0) * f * f]) scale([1, 1, 1.35]) sphere(d = 3, $fn = 16);
}

// medidas para o modulo_camara.scad / ver_3d (funções atravessam o `use`)
function cam_opt_z() = OPT_Z;
function cam_base() = -VENT_H - 4 - BAL_H;          // fundo do suporte (−26)
function cam_topo_bloco() = TAMPA_Z + BB_H;         // topo do bloco de bicos (119)
function cam_ph_xy() = PH_XY;
function cam_ph_ponta() = PH_PONTA;
function cam_ec_pos() = [S_OD/2 + 22, -6, 20];      // canto do bloco da célula de condutividade
function cam_ec_bloco() = EC_BLOCO;
function cam_porta_xy(k) = let(j = [for (i = [0:len(PORTAS)-1]) if (PORTAS[i] == k) i][0]) porta_xy(j);   // canal k → encaixe no bloco
function cam_ds_y() = DS_Y;
function cam_led_x() = LED_X;
function cam_as_x() = AS_X;
function cam_cel_z() = CEL_Z;
function cam_s_od() = S_OD;

ELETR = true;
camara(corte = CORTE, eletronica = ELETR);
