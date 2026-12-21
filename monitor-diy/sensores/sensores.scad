// sensores.scad — biblioteca: cada sensor do monitor-diy com as MEDIDAS REAIS do produto (item 13 do LOOP_V2)
// Fontes e o que é medida publicada × estimativa: sensores/LEIAME.md. Unidades em mm. Cores só para a tela.
// Uso: `use <sensores/sensores.scad>` (camara.scad, agua.scad). Vista sozinha: abra este arquivo e escolha PECA.
//
// Convenção de origem de cada módulo (para posicionar sem conta):
//   placas (AS7341, NAU7802, EZO, carrier, LED): ver o comentário de cada uma
//   sondas (pH, condutividade, DS18B20): origem = PONTA de baixo, corpo para +z
//   XKC-Y25: origem = centro da FACE SENSORA (a que cola no recipiente), corpo para +z
//   ventoinha: origem = centro da face de baixo; ímãs em cima do cubo
//   pente de vazamento: origem = centro do anel, face de baixo da placa em z = 0

$fn = 40;
PECA = "todos";   // "todos" | "as7341" | "carrier_ph" | "carrier_ec" | "as7341_adafruit" | "nau7802" | "tal221" | "ph" | "ec" | "ds18b20" | "xkc" | "vazamento" | "agitador" | "led" | "cabos"

// ---------------- cores ----------------
C_PCB_AZUL  = "#1f4fa0";    // Waveshare
C_PCB_PRETA = "#151515";    // Adafruit (preta) / Atlas
C_COBRE     = "#d4a73a";    // ENIG
C_INOX      = "#c9ccd1";
C_ALU       = "#b8bcc2";

// medidas para quem faz `use` (variáveis não atravessam o `use`, funções sim)
function ph_haste()  = 183;     // Z266280: haste Ø6 × 183
function ph_cabeca() = 45;      // cabeça + capa do cabo (estimado)
function ec_d()      = 12;      // Atlas K 1.0: corpo Ø12
function ec_total()  = 150.3;   // Atlas K 1.0: comprimento total (corpo 112,7 + capa 37,6)
function led_alt()   = 8.6;     // LED 5 mm: altura com a aba
function ds_d()      = 6;       // DS18B20 inox Ø6 × 50
function carrier_bnc() = [43.5, 7.2];   // carrier isolado: ponta do BNC a 43,5 do centro da placa; eixo a 7,2 da face de baixo

// ======================= utilitários =======================
// placa retangular com cantos arredondados e furos; origem = canto inferior esquerdo, face de baixo em z = 0
module placa(l, w, h = 1.6, r = 0.8, furos = [], d_furo = 2.5, cor = C_PCB_PRETA) {
  color(cor) difference() {
    hull() for (x = [r, l - r], y = [r, w - r]) translate([x, y, 0]) cylinder(r = r, h = h, $fn = 16);
    for (f = furos) translate([f[0], f[1], -1]) cylinder(d = d_furo, h = h + 2, $fn = 20);
  }
  color(C_COBRE) for (f = furos) translate([f[0], f[1], h]) difference() { cylinder(d = d_furo + 1.6, h = 0.05, $fn = 20); translate([0, 0, -1]) cylinder(d = d_furo, h = 2, $fn = 20); }
}
module smd(x, y, l, w, h = 0.5, cor = "#2b2b2b") translate([x - l/2, y - w/2, 0]) color(cor) cube([l, w, h]);
// fio ao longo de uma poligonal
module fio(pts, d = 1.2, cor = "#333") color(cor) for (i = [0:len(pts) - 2]) hull() { translate(pts[i]) sphere(d = d, $fn = 8); translate(pts[i + 1]) sphere(d = d, $fn = 8); }
// feixe de n fios coloridos lado a lado (espaçamento p) ao longo de uma poligonal plana em xz/xy
module feixe(pts, cores, d = 0.9, p = 1.0) for (i = [0:len(cores) - 1]) fio([for (q = pts) q + [0, (i - (len(cores) - 1) / 2) * p, 0]], d, cores[i]);
module pinos_254(n, h = 6, passo = 2.54) for (i = [0:n - 1]) translate([i * passo, 0, 0]) {
  color("#111") translate([-1.27, -1.27, 0]) cube([2.54, 2.54, 2.5]);
  color("#d4b000") translate([-0.32, -0.32, -3]) cube([0.64, 0.64, h + 3]);
}

// ======================= conectores e cabos =======================
// JST-SH 1,0 mm (Qwiic / STEMMA QT). Cabeçalho SM0nB-SRSS-TB de saída lateral: 4 vias ≈ 8,0 × 4,25 × 2,95 (estimado,
// catálogo JST SH não acessível). Origem = centro da boca, a boca olha para −y, base em z = 0.
module jst_sh_cabecalho(n = 4) {
  w = n + 4; color("#e8e3d4") difference() { translate([-w/2, 0, 0]) cube([w, 4.25, 2.95]); translate([-(n + 1)/2, -0.1, 0.5]) cube([n + 1, 3.2, 1.9]); }
  color("#bbb") for (s = [-1, 1]) translate([s * (w/2 - 0.6) - 0.6, 2.2, 0]) cube([1.2, 1.8, 0.2]);   // abas de solda
}
// plugue JST-SH (housing SHR-0nV-S, ≈ (n+2) × 2,9 × 4,25, estimado) + cabo Qwiic de 4 fios 28 AWG
// cores do cabo Qwiic (SparkFun): preto GND, vermelho 3V3, azul SDA, amarelo SCL. Origem = frente do plugue, entra em −y.
QWIIC = ["#111", "#c0392b", "#2b6cb0", "#f1c40f"];
module jst_sh_plugue(n = 4, cabo = 30) {
  color("#f2efe6") translate([-(n + 2)/2, 0, 0.55]) cube([n + 2, 4.25, 2.9 - 1.1]);
  feixe([[0, 4.25, 1.5], [0, 4.25 + cabo, 1.5]], [for (i = [0:n - 1]) QWIIC[i % 4]], 0.8, 1.0);
}
// JST-PH 2,0 mm (Waveshare AS7341: PH2.0 6 vias). Housing PHR-n ≈ (2n + 1,9) × 4,5 × 6,0 (estimado). Origem = frente.
module jst_ph_plugue(n = 6, cabo = 30, cores = ["#c0392b", "#111", "#2b6cb0", "#f1c40f", "#27ae60", "#e67e22"]) {
  color("#f2efe6") translate([-(2 * n + 1.9)/2, 0, 0]) cube([2 * n + 1.9, 6.0, 4.5]);
  feixe([[0, 6, 2.2], [0, 6 + cabo, 2.2]], [for (i = [0:n - 1]) cores[i % len(cores)]], 1.0, 2.0);
}
// JST-XH 2,5 mm — catálogo JST eXH: plugue XHP-n largura C = 2,5 n + 2,3 (XHP-2 7,3 · XHP-3 9,8 · XHP-4 12,3), prof. 5,7,
// altura 7,75 (desenho). Cabeçalho B nB-XH-A: largura 2,5 n + 2,4 (B2B 7,4), prof. 5,75, altura 7,0 (desenho, sem cota no texto).
// Origem = centro da base; o plugue entra por cima (+z).
module jst_xh_cabecalho(n = 2) {
  w = 2.5 * n + 2.4;
  color("#f4f1e8") difference() { translate([-w/2, -5.75/2, 0]) cube([w, 5.75, 7.0]); translate([-w/2 + 0.8, -5.75/2 + 0.8, 1.2]) cube([w - 1.6, 5.75 - 1.6, 7]); }
  color("#d4b000") for (i = [0:n - 1]) translate([(i - (n - 1)/2) * 2.5 - 0.32, -0.32, -3.4]) cube([0.64, 0.64, 9.8]);
}
module jst_xh_plugue(n = 2, cabo = 30, cores = ["#c0392b", "#111", "#f1c40f", "#2b6cb0"]) {
  w = 2.5 * n + 2.3;
  color("#f4f1e8") translate([-w/2, -5.7/2, 0]) cube([w, 5.7, 7.75]);
  for (i = [0:n - 1]) fio([[(i - (n - 1)/2) * 2.5, 0, 7.75], [(i - (n - 1)/2) * 2.5, 0, 7.75 + cabo]], 1.1, cores[i % len(cores)]);
}
// BNC macho de cabo (crimpar, tipo Amphenol 31-320): Ø 14,5 × 28 (ESTIMADO). Origem = boca, corpo para +z.
module bnc_macho() {
  color("#d9d9d9") { cylinder(d = 14.5, h = 9); translate([0, 0, 9]) cylinder(d = 10, h = 7); translate([0, 0, 16]) cylinder(d1 = 9, d2 = 6, h = 12); }
  color("#222") translate([0, 0, 22]) cylinder(d = 6.2, h = 10);   // capa do cabo
}

// ======================= 1. AS7341 =======================
// Waveshare AS7341 Spectral Color Sensor — desenho oficial (as7341_spectral_color_sensor.pdf, do .rar do wiki):
// placa 23,0 × 30,5 × 1,6, cantos R2, 2 furos Ø2,0 a 2,1 da lateral e 2,2 do topo; chip AS7341 no meio (x 11,5) a 3,3 do topo,
// abertura Ø0,9; 2 LEDs brancos ao lado do chip (posição estimada no desenho, ±4,2); conector PH2.0 6 vias (passo 2,0)
// na borda de baixo, saliente 5,6 sobre a placa (7,2 com a placa), do lado dos componentes.
// ORIGEM = centro óptico do chip na face dos componentes; placa no plano xy; componentes para +z; topo da placa em +y.
module as7341_waveshare(leds = true, plugue = true, cabo = 25) {
  translate([-11.5, -27.2, -1.6]) {
    placa(23, 30.5, 1.6, 2.0, [[2.1, 30.5 - 2.2], [20.9, 30.5 - 2.2]], 2.0, C_PCB_AZUL);
    translate([0, 0, 1.6]) {
      smd(11.5, 27.2, 3.1, 2.0, 1.0, "#3a3a3a");                                    // AS7341 (OLGA 3,1 × 2,0 × 1,0)
      color("#80d0ff") translate([11.5, 27.2, 1.0]) cylinder(d = 0.9, h = 0.05, $fn = 16);   // abertura óptica Ø0,9
      if (leds) for (s = [-1, 1]) { smd(11.5 + s * 4.2, 27.2, 1.6, 1.6, 0.7, "#fffbe0"); color("#ffe680") translate([11.5 + s * 4.2, 27.2, 0.7]) cylinder(d = 1.2, h = 0.05, $fn = 12); }
      for (s = [-1, 1]) smd(11.5 + s * 7.5, 27.0, 1.6, 0.8, 0.5, "#8a6d3b");         // resistores 0603
      smd(11.5, 19.5, 2.9, 1.6, 1.1);                                                // regulador SOT-23
      smd(11.5, 13.3, 4.4, 4.4, 0.9);                                                // tradutor de nível (QFN/TSSOP)
      for (s = [-1, 1]) for (y = [12, 15.5]) smd(11.5 + s * 6.8, y, 1.0, 1.6, 0.6, "#8a6d3b");
      // PH2.0 6 vias de saída lateral (S6B-PH-K): 15,9 × 8,0 × 5,6, boca para −y
      color("#f2efe6") difference() { translate([11.5 - 7.95, 0.2, 0]) cube([15.9, 8.0, 5.6]); translate([11.5 - 6.3, -0.1, 0.8]) cube([12.6, 6.5, 4.0]); }
      color("#d4b000") for (i = [0:5]) translate([11.5 - 5 + i * 2 - 0.25, 1, 1.5]) cube([0.5, 6, 0.5]);
    }
    if (plugue) translate([11.5, 1.0, 1.6 + 0.8]) mirror([0, 1, 0]) jst_ph_plugue(6, cabo);   // plugue PH2.0 entra por baixo
  }
  color("#fff") translate([-9, -24, 0.05]) linear_extrude(0.05) text("AS7341", size = 2.2);
}
// Adafruit 4698 (STEMMA QT) — desenho de fabricação (fab print, polegadas): placa 1,00 × 0,70" (25,4 × 17,8), furos a 0,10"
// das bordas, entre centros 0,80 × 0,50" (20,3 × 12,7), Ø2,5 (padrão Adafruit, estimado); 2 STEMMA QT nas bordas curtas;
// 6 furos de pino 2,54 na borda de baixo; chip ≈ no meio, 1,4 mm acima do centro (medido na imagem, ESTIMADO).
// Sem LED de iluminação (só o LED verde "on", que pode ser cortado). ORIGEM = centro óptico do chip, como a Waveshare.
module as7341_adafruit(qwiic = true) {
  translate([-12.7, -8.9 - 1.4, -1.6]) {
    placa(25.4, 17.8, 1.6, 1.0, [for (x = [2.54, 22.86], y = [2.54, 15.24]) [x, y]], 2.5, C_PCB_PRETA);
    translate([0, 0, 1.6]) {
      smd(12.7, 10.3, 3.1, 2.0, 1.0, "#3a3a3a");
      color("#80d0ff") translate([12.7, 10.3, 1.0]) cylinder(d = 0.9, h = 0.05, $fn = 16);
      smd(4.5, 12.5, 1.0, 0.6, 0.4, "#2ecc71");                                         // LED "on"
      smd(8, 7.5, 2.9, 1.6, 1.1); smd(17.5, 7.5, 2.0, 2.0, 0.8);
      for (s = [0, 1]) translate([s ? 25.4 : 0, 8.9, 0]) rotate(s ? 90 : -90) jst_sh_cabecalho(4);   // STEMMA QT (boca para fora)
      for (i = [0:5]) translate([12.7 + (i - 2.5) * 2.54, 2.54, -0.01]) color(C_COBRE) difference() { cylinder(d = 1.7, h = 0.06, $fn = 12); cylinder(d = 1.0, h = 1, center = true, $fn = 12); }
    }
    if (qwiic) translate([-1, 8.9, 1.6]) rotate(90) jst_sh_plugue(4, 20);
  }
}

// ======================= 2. NAU7802 (Adafruit 4538) =======================
// Página: 25,3 × 23,0 × 4,5 mm, 2,3 g. Fab print rev C: 1,00 × 0,90" (25,4 × 22,9), furos a 0,10" das bordas,
// entre centros 0,80 × 0,70"; borne verde 6 vias (B+ B− A+ A− E− E+) no topo, passo 0,1" (medido na imagem);
// 6 pinos embaixo (VIN AV GND SCL SDA DRDY); STEMMA QT dos 2 lados. Altura do borne: estimada (8,5).
// ORIGEM = centro da placa, face de baixo em z = 0; borne para +y.
module nau7802_adafruit(qwiic = true) {
  translate([-12.7, -11.43, 0]) {
    placa(25.4, 22.86, 1.6, 1.0, [for (x = [2.54, 22.86], y = [2.54, 20.32]) [x, y]], 2.5, C_PCB_PRETA);
    translate([0, 0, 1.6]) {
      smd(12.7, 10.2, 5.0, 5.0, 1.0);                                                    // NAU7802 (QFN/SOP)
      for (x = [7, 18.4]) smd(x, 6, 2.0, 1.25, 0.6, "#8a6d3b");
      // borne de parafuso 6 vias passo 2,54 (≈ 15,5 × 6,5, medido na imagem)
      color("#2e7d32") difference() { translate([12.7 - 7.75, 22.86 - 7.0, 0]) cube([15.5, 6.5, 8.5]); for (i = [0:5]) translate([12.7 + (i - 2.5) * 2.54, 22.86 - 3.0, 7.8]) cylinder(d = 1.8, h = 1, $fn = 10); }
      color("#999") for (i = [0:5]) translate([12.7 + (i - 2.5) * 2.54, 22.86 - 3.0, 7.7]) difference() { cylinder(d = 1.6, h = 0.6, $fn = 10); translate([-0.8, -0.15, 0.3]) cube([1.6, 0.3, 1]); }
      for (s = [0, 1]) translate([s ? 25.4 : 0, 11.4, 0]) rotate(s ? 90 : -90) jst_sh_cabecalho(4);
      for (i = [0:5]) translate([12.7 + (i - 2.5) * 2.54, 2.54, -0.01]) color(C_COBRE) difference() { cylinder(d = 1.7, h = 0.06, $fn = 12); cylinder(d = 1.0, h = 1, center = true, $fn = 12); }
    }
    color("#fff") translate([5.5, 13.4, 1.61]) linear_extrude(0.05) text("NAU7802", size = 1.6);
    if (qwiic) translate([-1, 11.4, 1.6]) rotate(90) jst_sh_plugue(4, 20);
  }
}

// ======================= 3. Célula de carga TAL221 100 g (SparkFun SEN-14727 / HTC) =======================
// Datasheet HTC TAL221: 47 × 12 × 6; furos: 2 × M3 (rosca) numa ponta e 2 × Ø3,2 na outra, 40 entre pontas, 6 entre si;
// trecho útil 33 (com R2 nas transições); furo de flexão (binóculo) de 20 no meio; 4 fios Ø0,6 × 110 saindo pela ponta M3:
// vermelho E+, preto E−, verde S+, branco S−. Largura da cintura (9) e diâmetro do binóculo (3,4): ESTIMADOS no desenho.
// ORIGEM = centro da barra, face de baixo em z = 0, comprimento em x; ponta M3 (com os fios) em −x.
CEL_TAL = [47, 12, 6];
module tal221(fios = 110) {
  color(C_ALU) difference() {
    union() {
      for (s = [-1, 1]) translate([s * (47/2 - 7/2) - 7/2, -6, 0]) cube([7, 12, 6]);           // blocos das pontas
      translate([-33/2, -4.5, 0]) cube([33, 9, 6]);                                              // cintura
    }
    for (y = [-3, 3]) { translate([-20, y, -1]) cylinder(d = 2.5, h = 8, $fn = 16); translate([20, y, -1]) cylinder(d = 3.2, h = 8, $fn = 16); }
    // binóculo: 2 furos Ø3,4 ligados por um rasgo, atravessa a largura (y)
    rotate([90, 0, 0]) hull() for (x = [-10 + 1.7, 10 - 1.7]) translate([x, 3, -7]) cylinder(d = 3.4, h = 14, $fn = 20);
  }
  color("#999") for (y = [-3, 3]) translate([-20, y, -0.5]) difference() { cylinder(d = 3, h = 7, $fn = 16); translate([0, 0, -1]) cylinder(d = 2.5, h = 9, $fn = 16); }   // rosca M3 (indicação)
  // extensômetros + resina branca em cima e embaixo da cintura
  for (z = [6, -0.4]) color("#f4f4ee", 0.9) translate([-33/2 + 2, -4, z]) cube([33 - 4, 8, 0.4]);
  for (z = [6.4, -0.45], x = [-7, 7]) color("#c9a227") translate([x - 2, -2.5, z]) cube([4, 5, 0.05]);
  // 4 fios Ø0,6 saindo pela ponta M3
  cores = ["#c0392b", "#111", "#27ae60", "#f2f2f2"];
  for (i = [0:3]) fio([[-23.5, -1.5 + i, 4], [-23.5 - 8, -1.5 + i, 4], [-23.5 - fios, -1.5 + i, 4]], 0.6, cores[i]);
}

// ======================= 4. pH: eletrodo Sigma-Aldrich Z266280 + EZO-pH + carrier isolado =======================
// Z266280: eletrodo combinado de corpo polimérico (epóxi), gel (selado, sem reabastecer), BNC; HASTE 183 × Ø6 (publicado).
// Cabeça (Ø12 × 30), capa do cabo e cabo (Ø3,5 × 1 m): NÃO publicados → estimados. ORIGEM = ponta do bulbo, corpo para +z.
PH_HASTE = 183; PH_D_SONDA = 6;
module sonda_ph_z266280(cabo = 60, bnc = false) {
  color("#d8e9f5", 0.85) translate([0, 0, 3]) sphere(d = 5.2, $fn = 24);                        // bulbo de vidro
  color("#262626") { translate([0, 0, 3]) cylinder(d = PH_D_SONDA, h = PH_HASTE - 3); }           // haste de epóxi
  color("#f0f0f0") translate([0, 0, 9]) rotate([0, 90, 0]) cylinder(d = 1.2, h = 6.2, center = true, $fn = 10);   // junção cerâmica (ponto)
  color("#1d1d1d") translate([0, 0, PH_HASTE]) { cylinder(d1 = 8, d2 = 12, h = 4); translate([0, 0, 4]) cylinder(d = 12, h = 26); translate([0, 0, 30]) cylinder(d1 = 8, d2 = 4.5, h = 15); }
  color("#222") translate([0, 0, PH_HASTE + 45]) cylinder(d = 3.5, h = cabo);
  if (bnc) translate([0, 0, PH_HASTE + 45 + cabo + 32]) rotate([180, 0, 0]) bnc_macho();
  color("#fff") translate([3.05, -1, 60]) rotate([90, -90, 90]) linear_extrude(0.05) text("Z266280", size = 2.5);
}
// Atlas EZO™ (pH, EC…): 13,97 × 20,16 (datasheet EZO), altura total 10,8 com os pinos; 2 fileiras de pinos a 17,78 (0,7"),
// passo 2,54: 5 pinos (VCC, GND, TX/SDA, RX/SCL, OFF/PRB — ordem conforme o datasheet) + 2 do eletrodo (PRB, PGND: estimado).
// ORIGEM = centro, face de baixo da placa em z = 0.
module ezo(cor = "#c0392b", nome = "pH") {
  translate([-13.97/2, -20.16/2, 0]) {
    placa(13.97, 20.16, 1.6, 0.6, [], 1, cor);
    translate([0, 0, 1.6]) { smd(7, 10, 5, 5, 0.9, "#111"); smd(3, 15, 1.6, 0.8, 0.5, "#8a6d3b"); smd(11, 15, 1.6, 0.8, 0.5, "#8a6d3b"); smd(3, 5, 1, 1, 0.4, "#2ecc71"); }
    color("#d4b000") for (i = [0:4]) translate([1.9 + i * 2.54 - 0.32, 1.19 - 0.32, -4.9]) cube([0.64, 0.64, 5]);
    color("#d4b000") for (i = [0:1]) translate([5.7 + i * 2.54 - 0.32, 1.19 + 17.78 - 0.32, -4.9]) cube([0.64, 0.64, 5]);
    color("#fff") translate([2, 16.5, 1.61]) linear_extrude(0.05) text(str("EZO ", nome), size = 1.6);
  }
}
// Atlas Electrically Isolated EZO™ Carrier Board (datasheet Isccb V2.1): placa 18,4 × 39,2, total com o BNC 63,1;
// BNC fêmea de placa: corpo 13 de comprimento, tambor Ø9,55 × 12, conector 21,06 no total; EZO em soquete, topo a 9,3 da placa.
// 5 pinos na borda oposta (VCC OFF GND TX/SDA RX/SCL). ORIGEM = centro da placa, face de baixo em z = 0; BNC para −y.
module carrier_isolado(cor_ezo = "#c0392b", nome = "pH") {
  translate([-9.2, -19.6, 0]) {
    placa(18.4, 39.2, 1.6, 0.8, [], 1, C_PCB_PRETA);
    translate([0, 0, 1.6]) { smd(9.2, 9.0, 7.5, 7.5, 2.2, "#202020"); smd(9.2, 15.5, 6, 4, 1.4, "#303030"); smd(4, 21, 3, 2, 1, "#555"); }   // conversor isolado + isoladores
    // soquetes + EZO no alto (topo a 9,3)
    color("#111") for (x = [9.2 - 13.97/2 + 1.9, 9.2 - 13.97/2 + 5.7]) translate([x - 1.27, 0, 1.6]) cube([x > 9 ? 2.54 * 2 : 2.54 * 5, 2.54, 2.2]);
    translate([9.2, 29.0, 9.3 - 1.6 - 1.6 + 1.6]) ezo(cor_ezo, nome);
    // 5 pinos de saída na borda de cima
    translate([9.2 - 2 * 2.54, 39.2 - 1.6, 1.6]) pinos_254(5, 6);
    // BNC fêmea de placa
    translate([9.2, 0, 1.6 + 5.6]) rotate([90, 0, 0]) {
      color("#cfcfcf") translate([-6.5, -5.6, -9.06 + 1.3]) cube([13, 11.2, 9.06]);
      color("#d9d9d9") translate([0, 0, 1.3]) cylinder(d = 9.55, h = 12, $fn = 28);
      color("#d9d9d9") for (a = [0, 180]) rotate(a) translate([4.775, -0.6, 9]) cube([1.2, 1.2, 1.2]);   // pinos da baioneta
      color("#eee") translate([0, 0, 1.3]) cylinder(d = 6.5, h = 12.05, $fn = 20);
    }
    color("#fff") translate([1.5, 3, 1.61]) linear_extrude(0.05) text("ISOLATED", size = 1.6);
  }
}

// ======================= 5. Condutividade: Atlas Scientific K 1.0 (ENV-40-EC-K1.0) + EZO-EC =======================
// Datasheet K 1.0 (Gen 3): total 150,3; corpo 112,7 × Ø12; capa 37,6 (Ø16: lido no desenho, estimado); área sensora 15,5
// (grafite) na ponta; cabo 1 m Ø2,6; SMA macho (BNC macho opcional — escolhido BNC, igual ao carrier). Sem rosca.
// Faixa 5–200 000 µS/cm; salinidade 0–42 no EZO-EC (água do mar ≈ 53 mS/cm e 35 ppt: dentro). ORIGEM = ponta, corpo para +z.
EC_CORPO = 112.7; EC_D = 12; EC_SENS = 15.5;
module sonda_ec_k1(cabo = 40, bnc = false) {
  color("#202020") difference() {
    cylinder(d = EC_D, h = EC_CORPO);
    translate([-EC_D, -2, -1]) cube([2 * EC_D, 4, EC_SENS + 1]);                                  // janela da célula (atravessa)
  }
  color("#4a4a4a") for (s = [-1, 1]) translate([-4, s * 2 - (s > 0 ? 0 : 0.8), 1]) cube([8, 0.8, EC_SENS - 2]);   // placas de grafite
  color("#1e6f3a") translate([0, 0, EC_CORPO]) { cylinder(d = 16, h = 37.6 - 6); translate([0, 0, 37.6 - 6]) cylinder(d1 = 16, d2 = 6, h = 6); }
  color("#222") translate([0, 0, EC_CORPO + 37.6]) cylinder(d = 2.6, h = cabo);
  if (bnc) translate([0, 0, EC_CORPO + 37.6 + cabo + 32]) rotate([180, 0, 0]) bnc_macho();
  color("#fff") translate([EC_D/2 + 0.02, -1, 40]) rotate([90, -90, 90]) linear_extrude(0.05) text("K 1.0", size = 3);
}

// ======================= 6. DS18B20 à prova d'água, tubo inox =======================
// Tubo inox Ø6 × 50 (UbiBot / 7Semi / Botland, publicado); cabo Ø4 (publicado para o DFRobot DFR0198; neste modelo ESTIMADO),
// 1 m; fios: vermelho VDD, amarelo DQ, preto GND (padrão do mercado). Termo-retrátil na emenda: estimado.
// ORIGEM = ponta do tubo, corpo para +z.
module ds18b20_inox(cabo = 40, plugue = false) {
  color(C_INOX) { translate([0, 0, 1]) cylinder(d = 6, h = 49); cylinder(d1 = 5, d2 = 6, h = 1); }
  color("#151515") translate([0, 0, 47]) cylinder(d1 = 6.4, d2 = 4.6, h = 12);
  color("#202020") translate([0, 0, 59]) cylinder(d = 4, h = cabo);
  if (plugue) translate([0, 0, 59 + cabo]) rotate([180, 0, 0]) translate([0, 0, -7.75 - 4]) jst_xh_plugue(3, 4, ["#c0392b", "#f1c40f", "#111"]);
}

// ======================= 7. XKC-Y25 (sensor de nível sem contato) =======================
// Medidas publicadas: corpo redondo 28 × 28 (DFRobot SEN0204 / XKC-Y25-T12V: 28,3 × 28,3 × 17,0); ABS, IP67, parede até 13–20 mm;
// fios (datasheet XKC-Y25-T12V): marrom VCC 5–24 V, amarelo OUT, azul GND, preto MODE; cabo ≈ 500 mm.
// O degrau (face sensora Ø22 × 5) e a saída radial do cabo seguem os desenhos do datasheet; medidas do degrau ESTIMADAS.
// Fixação: fita adesiva na face (o datasheet mostra "glue stick") ou anel roscado. ORIGEM = centro da face sensora, corpo +z.
module xkc_y25(cabo = 40) {
  color("#1a1a1a") { cylinder(d = 22, h = 5, $fn = 48); translate([0, 0, 5]) cylinder(d = 28.3, h = 12, $fn = 56); }
  color("#2a2a2a") translate([0, 0, 17]) cylinder(d = 24, h = 0.4, $fn = 48);                  // tampa traseira (ajuste de sensibilidade)
  color("#e8e8e8", 0.9) translate([0, 0, -0.8]) cylinder(d = 22, h = 0.8, $fn = 48);            // fita dupla-face
  color("#c0392b") translate([8, 0, 17.3]) cylinder(d = 2, h = 0.3, $fn = 12);                   // LED de estado
  // cabo radial com 4 vias saindo da lateral (+x)
  color("#111") translate([14, 0, 11]) rotate([0, 90, 0]) cylinder(d = 3.5, h = cabo, $fn = 16);
  cores = ["#8b5a2b", "#f1c40f", "#2b6cb0", "#111"];
  for (i = [0:3]) fio([[14 + cabo, -1.5 + i, 11], [14 + cabo + 12, -1.5 + i, 11]], 0.9, cores[i]);
}

// ======================= 8. Pente de vazamento (projeto próprio) =======================
// Anel Ø70 / Ø41 × 1,6 (FR4, ENIG) em volta do pé da câmara + aba de 12 × 10 com JST-XH 2 (B2B-XH-A) para J8 da placa principal.
// 2 pentes intercalados: barramento A na borda de fora, B na de dentro, dedos de 0,8 mm alternados (A para dentro, B para fora),
// folga ≈ 1,6–3 mm. B sai por uma abertura no barramento A até a aba. ORIGEM = centro, face de baixo em z = 0.
VZ_RE = 35; VZ_RI = 20.5; VZ_N = 56;
module pente_vazamento(conector = true) {
  color("#1e6b3a") difference() {
    union() { cylinder(r = VZ_RE, h = 1.6, $fn = 96); translate([-6, -VZ_RE - 8, 0]) cube([12, 10, 1.6]); }
    translate([0, 0, -1]) cylinder(r = VZ_RI, h = 4, $fn = 96);
  }
  color(C_COBRE) translate([0, 0, 1.6]) linear_extrude(0.06) {
    difference() { circle(r = 34.3, $fn = 96); circle(r = 33.3, $fn = 96); polygon([[0, 0], [-5, -40], [5, -40]]); }   // barramento A (aberto embaixo)
    difference() { circle(r = 22.2, $fn = 96); circle(r = 21.2, $fn = 96); }                                          // barramento B
    for (k = [0:VZ_N - 1]) let(a = k * 360 / VZ_N) if (abs(a - 270) > 9) rotate(a)
      if (k % 2 == 0) translate([23.2, -0.4]) square([33.3 - 23.2 + 0.1, 0.8]);   // dedo A (de fora para dentro)
      else translate([22.1, -0.4]) square([32.3 - 22.1, 0.8]);                   // dedo B (de dentro para fora)
    translate([-0.5, -VZ_RE - 4]) square([1, VZ_RE + 4 - 21.5]);                 // saída do B pela abertura do A
    translate([-2.5, -VZ_RE - 4.5]) square([3, 1.2]);                            // até a ilha do pino 2
    for (s = [-1, 1]) hull() { rotate(270 + s * 7.5) translate([33.8, 0]) circle(d = 1); translate([s * 4.2, -34]) circle(d = 1); }   // ponta do A
    hull() { translate([4.2, -34]) circle(d = 1); translate([1.25, -VZ_RE - 4]) circle(d = 1); }
    for (x = [-1.25, 1.25]) translate([x, -VZ_RE - 4]) circle(d = 1.9);          // ilhas do conector (passo 2,5)
  }
  color("#fff") translate([-5.5, -VZ_RE - 7.6, 1.6]) linear_extrude(0.06) text("A  B", size = 1.8);
  if (conector) translate([0, -VZ_RE - 4, 1.6]) jst_xh_cabecalho(2);
}

// ======================= 9. Agitador: ventoinha 25 × 25 × 10 12 V + 2 ímãs + barras PTFE =======================
// Ventoinha Sunon MF25101V1-1000U-A99 (25 × 25 × 10, 12 V, 58 mA, conector 2 vias — RS / DigiKey).
// Furos de fixação: 20 × 20, Ø2,5 (padrão das 2510, ESTIMADO; a Sunon não mostra a cota na página);
// cubo Ø11 e 7 pás: ESTIMADOS. 2 ímãs N52 Ø5 × 2 colados no cubo a r = 3 (polos opostos para cima).
// ORIGEM = centro da face de baixo; ímãs em z = 10..12.
VENT_LADO = 25; VENT_ALT = 10;
module ima(d = 5, h = 2) color("#b0b0b0") cylinder(d = d, h = h, $fn = 24);
module ventoinha_2510(imas = true, fios = 25) {
  color("#2a2a2a") difference() {
    translate([-12.5, -12.5, 0]) cube([25, 25, 10]);
    translate([0, 0, -1]) cylinder(d = 23.6, h = 12, $fn = 64);
    for (x = [-10, 10], y = [-10, 10]) translate([x, y, -1]) cylinder(d = 2.5, h = 12, $fn = 16);
    translate([-12.6, 9, 1.5]) cube([3, 1.6, 2]);                                         // canal do fio
  }
  color("#2a2a2a") for (a = [45, 165, 285]) rotate(a) translate([5, -0.6, 0]) cube([7, 1.2, 1.5]);   // raios do mancal (embaixo)
  rotate(is_undef($agit) ? 0 : $agit) {   // rodada 10: cubo + pás + ímãs giram com $agit (animação do ver_3d)
  color("#353535") { cylinder(d = 11, h = 10, $fn = 40); for (i = [0:6]) rotate(i * 360 / 7) translate([5, 0, 5]) rotate([28, 0, 0]) translate([0, -1.5, -0.4]) cube([6.4, 3, 0.8]); }
  color("#d4b000") translate([0, 0, -0.01]) cylinder(d = 8, h = 0.05, $fn = 30);            // etiqueta
  if (imas) for (a = [0, 180]) rotate(a) translate([3, 0, 10]) ima(5, 2);
  }
  fio([[-12.5, 9.8, 2.5], [-12.5 - fios, 9.8, 2.5]], 1.0, "#c0392b");
  fio([[-12.5, 10.8, 2.5], [-12.5 - fios, 10.8, 2.5]], 1.0, "#111");
}
// barra agitadora de PTFE (cilíndrica, com anel do centro de pivô nas maiores). ORIGEM = centro, deitada em x, apoiada em z = 0.
module barra_ptfe(L = 10, D = 3) {
  color("white") translate([0, 0, D/2]) {
    rotate([0, 90, 0]) hull() for (s = [-1, 1]) translate([0, 0, s * (L/2 - D/2)]) sphere(d = D, $fn = 20);
    if (L >= 15) rotate([0, 90, 0]) cylinder(d = D + 1, h = 1.2, center = true, $fn = 24);
  }
}

// ======================= 10. LED do caminho óptico =======================
// LED branco 5 mm (T-1¾, ex. Kingbright WP7113: Ø5, aba Ø5,8 × 1, altura 8,6, terminais 0,5 passo 2,54) numa plaquinha
// perfurada 14 × 14 × 1,6 com resistor 1/4 W e JST-XH 2 atrás. ORIGEM = centro da face da frente da placa, LED para +z.
LED_ALT = 8.6;
module led_5mm() color("#fffbe8", 0.9) { cylinder(d = 5.8, h = 1); cylinder(d = 5, h = LED_ALT - 2.5); translate([0, 0, LED_ALT - 2.5]) sphere(d = 5, $fn = 24); }
module led_placa(conector = true) {
  translate([-7, -7, -1.6]) placa(14, 14, 1.6, 0.6, [], 1, "#8a6d3b");
  led_5mm();
  color("#c8a26a") translate([4, -1, -1.6 - 2.4]) rotate([90, 0, 0]) cylinder(d = 2.3, h = 6.3, center = true, $fn = 12);   // resistor atrás
  if (conector) translate([-1.5, 3.5, -1.6]) rotate([180, 0, 0]) jst_xh_cabecalho(2);
}

// ======================= vitrine (vista sozinha) =======================
module vitrine(p) {
  if (p == "as7341") as7341_waveshare();
  else if (p == "as7341_adafruit") as7341_adafruit();
  else if (p == "nau7802") nau7802_adafruit();
  else if (p == "tal221") tal221(40);
  else if (p == "ph") { rotate([0, 90, 0]) sonda_ph_z266280(30, true); translate([40, -45, 0]) carrier_isolado("#c0392b", "pH"); }
  else if (p == "ec") { rotate([0, 90, 0]) sonda_ec_k1(30, true); translate([40, -45, 0]) carrier_isolado("#f1c40f", "EC"); }
  else if (p == "ds18b20") for (i = [0, 1]) translate([0, i * 12, 0]) rotate([0, 90, 0]) ds18b20_inox(40, true);
  else if (p == "xkc") for (i = [0, 1]) translate([i * 45, 0, 0]) xkc_y25(20);
  else if (p == "vazamento") pente_vazamento();
  else if (p == "agitador") { ventoinha_2510(); for (i = [0:2]) translate([-20 + i * 22, 30, 0]) barra_ptfe([10, 15, 20][i], [3, 5, 8][i]); }
  else if (p == "carrier_ph") carrier_isolado("#c0392b", "pH");
  else if (p == "carrier_ec") carrier_isolado("#f1c40f", "EC");
  else if (p == "led") led_placa();
  else if (p == "cabos") { jst_sh_cabecalho(4); translate([0, -12, 0]) rotate(180) jst_sh_plugue(4, 20); translate([15, 0, 0]) jst_xh_cabecalho(2); translate([15, 10, 0]) jst_xh_plugue(3, 15); translate([30, 0, 0]) jst_ph_plugue(6, 15); translate([55, 0, 0]) bnc_macho(); }
}
if (PECA == "todos") {
  pecas = ["as7341", "as7341_adafruit", "nau7802", "tal221", "led", "xkc", "vazamento", "agitador", "ds18b20", "cabos"];
  for (i = [0:len(pecas) - 1]) translate([(i % 4) * 110, -floor(i / 4) * 110, 0]) vitrine(pecas[i]);
  translate([0, -330, 0]) vitrine("ph");
  translate([0, -420, 0]) vitrine("ec");
} else vitrine(PECA);
