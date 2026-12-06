// regua.scad — AutoReefLab · C8 · Régua do aquário (T196, 06/12/2026). Só peças compradas e certificadas (nada impresso do
// lado de 127/220 V). Medidas: LEIAME.md (T195). x ao longo da parede, y para fora da parede (parede em y = 0), z para cima.
// ESTIMADO: disjuntor (= o DR), conjuntos de tomadas (caixa de sobrepor 4 × 2 com 2 tomadas: 75 × 120 × 50), altura do trilho.
$fn = 32;
vista = "montada";            // "montada" | "aberta" (sem a porta)
C_QD = "#ecebe6"; C_PORTA = "#9fb3b8"; C_SHELLY = "#2b2f2e"; C_DR = "#e8e8e8"; C_ALU = "#b9bfc4"; C_TOM = "#f4f3ef"; C_CABO = "#555";
QD = [250, 78.7, 344.8];      // quadro Tigre 12/16 de sobrepor: L × P × A (listagem do produto / AECweb)
T = 2;                         // parede do quadro (ESTIMADO)
Z_TR = 190;                    // eixo do trilho DIN dentro do quadro (ESTIMADO)
SH = [53, 59, 96];             // Shelly Pro 4PM V2: L × P × A
DR = [36, 73.5, 91];           // Acti9 iID 2P (A9R11225: 36 × 91; P do A9R10225)
X0 = 30;                       // primeiro módulo no trilho
X_DISJ = X0; X_DR = X_DISJ + DR[0] + 1; X_SH = [X_DR + DR[0] + 2, X_DR + DR[0] + 2 + SH[0] + 2];
TOM = [75, 50, 120];           // conjunto de sobrepor 4 × 2 com 2 tomadas 2P+T 20 A (ESTIMADO)
X_TOM = QD[0] + 40; Z_TOM = [40, 200];
module quadro() color(C_QD) difference() { cube(QD); translate([T, T, T]) cube([QD[0] - 2 * T, QD[1], QD[2] - 2 * T]);
  translate([60, 15, -1]) cube([18, 30, T + 2]);                                   // entrada da rede
  for (k = [0, 1]) translate([X_SH[k] + 8, 15, -1]) cube([37, 30, T + 2]); }        // saídas dos 2 Shelly (embaixo)
module porta() color(C_PORTA, 0.45) translate([0, QD[1], 0]) cube([QD[0], 2, QD[2]]);
module trilho() color(C_ALU) translate([T + 5, T + 10, Z_TR - 17.5]) cube([QD[0] - 2 * T - 10, 7.5, 35]);
module modulo(x, d, c) color(c) translate([x, T + 10 + 7.5, Z_TR - d[2] / 2]) cube([d[0], d[1] - 7.5, d[2]]);
module disjuntor() modulo(X_DISJ, DR, C_DR);
module dr() { modulo(X_DR, DR, C_DR); color("#2f6fae") translate([X_DR + 10, T + 10 + DR[1] - 0.5, Z_TR + 20]) cube([16, 1, 8]); }   // botão de teste
module shelly(k) { modulo(X_SH[k], SH, C_SHELLY); color("#3f7d5c") translate([X_SH[k] + 8, T + 10 + SH[1] - 0.5, Z_TR + 30]) cube([6, 1, 6]); }
module tomada(k) let(x = X_TOM + (k % 2) * (TOM[0] + 15), z = Z_TOM[floor(k / 2)]) {
  color(C_TOM) translate([x, 0, z]) cube(TOM);
  for (j = [0, 1]) color("#d8d6cf") translate([x + TOM[0] / 2, TOM[1], z + 30 + j * 60]) rotate([-90, 0, 0]) difference() {
    cylinder(d = 38, h = 1.5); for (a = [-90, 30, 150]) rotate([0, 0, a]) translate([0, 7.5, -1]) cylinder(d = 4.8, h = 4); }   // NBR 14136: 2 pinos + terra
}
// cabos (as pontas param na face do borne ou do furo de entrada da caixa): de cada Shelly (bornes embaixo) por eletroduto até a sua caixa de tomadas; entrada da rede pelo furo da esquerda
module cabo(p, d = 7) color(C_CABO) for (i = [0 : len(p) - 2]) hull() { translate(p[i]) sphere(d = d, $fn = 12); translate(p[i + 1]) sphere(d = d, $fn = 12); }
function xcab(k) = X_SH[k % 2] + 15 + 22 * floor(k / 2);   // borne de saída no Shelly (2 canais por caixa de tomadas)
function xbox(k) = X_TOM + (k % 2) * (TOM[0] + 15);
CAB = [[[69, 30, -60], [69, 30, Z_TR - 60], [X_DISJ + 18, 30, Z_TR - 60], [X_DISJ + 18, 30, Z_TR - DR[2] / 2 - 3.6]],
       for (k = [0 : 3]) let(zl = -20 - 9 * k, zt = Z_TOM[floor(k / 2)], cima = k >= 2, xg = xbox(k) - 7.5)
         cima ? [[xcab(k), 30, Z_TR - SH[2] / 2 - 3.6], [xcab(k), 30, zl], [xg, 30, zl], [xg, 25, zl], [xg, 25, zt + 20], [xbox(k) - 3.6, 25, zt + 20]]
              : [[xcab(k), 30, Z_TR - SH[2] / 2 - 3.6], [xcab(k), 30, zl], [xbox(k) + TOM[0] / 2, 30, zl], [xbox(k) + TOM[0] / 2, 30, zt - 3.6]]];
module parede() color("#e9e6dc") translate([-30, -10, -80]) cube([QD[0] + 2 * TOM[0] + 110, 10, QD[2] + 140]);
module cabos() for (c = CAB) cabo(c);
module solidos() { parede(); quadro(); trilho(); disjuntor(); dr(); shelly(0); shelly(1); for (k = [0 : 3]) tomada(k); }
module regua() { solidos(); if (vista != "aberta") porta(); cabos(); }
regua();
echo(str("Régua: trilho ocupado ", X_SH[1] + SH[0] - X0, " mm de ", QD[0] - 2 * T - 10));
