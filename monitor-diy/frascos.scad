// frascos.scad — suporte dos frascos de reagente (rodada 3)
// Fontes:
//  - Mastertronic [USR humble.fish]: o usuário "completa os frascos (vials) de reagente" do aparelho
//    a partir dos kits -> o aparelho tem frascos próprios, reabastecidos com o reagente do kit. Copiamos isso.
//  - Kits: API Ca #2 "agitar 10 s antes"; Tropic Marin NO3 B "agitar na horizontal ~30 s" (suspensão)
//    -> essas 2 posições ganham agitador magnético (barra PTFE dentro do frasco).
//  - Volumes dos kits: Red Sea PO4 A 50 mL / B 15 mL; Mg Pro A 25 / B 25 / titulante 75 mL.
// Frascos: vidro âmbar (luz estraga reagente; kits pedem guardar no escuro) com tampa impressa de 2 furos
// (tubo de sucção até o fundo + respiro com filtro). Titulantes em 60 mL (gastam mais), resto 30 mL.

$fn = 48;
use <tubos.scad>

// [canal, nome, volume mL, agitar?, cor]
FRASCOS = [
  [5,  "KH IND", 30, false, "#8e44ad"],
  [6,  "KH TIT", 60, false, "#8e44ad"],
  [7,  "Ca 1",   30, false, "#e86aa6"],
  [8,  "Ca 2",   60, true,  "#e86aa6"],
  [9,  "PO4 A",  60, false, "#27ae60"],
  [10, "PO4 B",  30, false, "#27ae60"],
  [11, "NO3 A",  30, false, "#e67e22"],
  [12, "NO3 B",  30, true,  "#e67e22"],
  [13, "Mg A",   30, false, "#f1c40f"],
  [14, "Mg B",   30, false, "#f1c40f"],
  [15, "Mg TIT", 60, false, "#f1c40f"],
  [16, "NO3 C",  30, false, "#95a5a6"],
  [17, "K-1",    30, false, "#1abc9c"],   // V2: Salifert K-1 (frasco do kit 20 mL)
  [18, "K-2",    30, false, "#1abc9c"],
  [19, "K-3",    30, false, "#1abc9c"],
  [20, "IODO",   30, false, "#6c5ce7"],   // kit a definir (pergunta ao usuário)
  [4,  "HCl",    60, false, "#c0392b"],   // limpeza ácida mensal (HCl 0,1–0,2 M; Mastertronic p24)
];
PASSO = 48;      // distância entre frascos (60 mL Ø42 + 6)
FILA = 80;       // distância entre filas
BASE_H = 16;     // altura da base (cabe a ventoinha 25×10 + ímãs embaixo dos agitados)

function dim(v) = v >= 60 ? [42, 95] : [33, 75];   // [diâmetro, altura] frasco âmbar Boston

module frasco(v, cor) {
  d = dim(v)[0]; h = dim(v)[1];
  color("#7a3e0e", 0.55) difference() {           // vidro âmbar
    union() { cylinder(d = d, h = h - 14); translate([0, 0, h - 14]) cylinder(d1 = d, d2 = 20, h = 8); translate([0, 0, h - 6]) cylinder(d = 20, h = 6); }
    translate([0, 0, 2]) cylinder(d = d - 3, h = h - 18);
  }
  color(cor) translate([0, 0, h]) difference() {   // tampa impressa (cor do canal)
    cylinder(d = 24, h = 12);
    translate([-4.5, 0, -1]) cylinder(d = od_canal(5) + 0.3, h = 14, $fn = 16);   // sucção (tubo real)
    translate([4.5, 0, -1]) cylinder(d = 3.5, h = 14, $fn = 16);                     // respiro
  }
  color(cor) translate([-4.5, 0, 3]) cylinder(d = od_canal(5), h = h + 9, $fn = 16);      // sucção até o fundo (OD real)
  color("#ddd") translate([4.5, 0, h + 12]) cylinder(d = 6, h = 6, $fn = 16);      // respiro com filtro
}

// ventoinha 25 mm + 2 ímãs, dentro da base. Gira com $agit (cena "agitar"/"dose" do ver_3d): rotor + ímãs + barra PTFE no frasco
module agitador_frasco() {
  ang = is_undef($agit) ? 0 : $agit;
  color("#333") difference() { translate([-12.5, -12.5, 2]) cube([25, 25, 10]); translate([0, 0, 1]) cylinder(d = 23, h = 12); }   // moldura
  color("#555") rotate(ang) translate([0, 0, 2]) { cylinder(d = 9, h = 9); for (a = [0:60:300]) rotate(a) translate([0, -0.6, 1]) cube([11, 1.2, 7]); }   // rotor e pás
  for (a = [0, 180]) color("#b0b0b0") rotate(ang + a) translate([4, 0, 11]) cylinder(d = 5, h = 2);                        // ímãs N52 Ø5 × 2
}
module barra_ptfe() {   // barra magnética PTFE 15 × 4,5 no fundo do frasco (gira junto com os ímãs)
  color("#f4f4f4") rotate(is_undef($agit) ? 0 : $agit) translate([0, 0, 2.3]) rotate([0, 90, 0]) cylinder(d = 4.5, h = 15, center = true, $fn = 16);
}

function topo_frasco(v) = BASE_H - 6 + dim(v)[1] + 12;   // z do topo da tampa

module etiqueta_frasco(k, nome) {
  color("#222") translate([0, -30, BASE_H]) linear_extrude(0.8) text(str(k, " ", nome), size = 5, halign = "center");
}

function pos_frasco(i, cols) = [(i % cols) * PASSO, -floor(i / cols) * FILA, 0];

// so_agit = true: só os 2 frascos agitados, base transparente (para ver as ventoinhas-agitador por dentro)
module suporte_frascos(cols = 12, so_agit = false) {
  n = len(FRASCOS); filas = ceil(n / cols);
  // agitadores ANTES da base: o preview só mostra atrás de uma peça transparente o que já foi desenhado
  for (i = [0:n-1]) if (FRASCOS[i][3]) translate(pos_frasco(i, cols)) { agitador_frasco(); translate([0, 0, BASE_H - 6]) barra_ptfe(); }
  color("#2a2a2a", so_agit ? 0.25 : 1) difference() {
    translate([-PASSO/2, -(filas - 1) * FILA - 38, 0]) cube([cols * PASSO, (filas - 1) * FILA + 76, BASE_H]);
    for (i = [0:n-1]) translate(pos_frasco(i, cols) + [0, 0, BASE_H - 6]) cylinder(d = dim(FRASCOS[i][2])[0] + 1, h = 7);
    for (i = [0:n-1]) if (FRASCOS[i][3]) translate(pos_frasco(i, cols) + [-13, -13, -1]) cube([26, 26, BASE_H - 6]);
    // canal do cabo do agitador: da cavidade até a face de trás da base (frascos agitados ficam na fila de trás)
    for (i = [0:n-1]) if (FRASCOS[i][3]) translate(pos_frasco(i, cols) + [-3, 0, -1]) cube([6, 40, 7]);
  }
  for (i = [0:n-1]) if (!so_agit || FRASCOS[i][3]) translate(pos_frasco(i, cols)) {
    translate([0, 0, BASE_H - 6]) frasco(FRASCOS[i][2], FRASCOS[i][4]);
    etiqueta_frasco(FRASCOS[i][0], FRASCOS[i][1]);
  }
}

suporte_frascos();
