// camara_d.scad — torre dupla (D2, 05/12/2026; D3: um bloco por célula): bloco de bicos da câmara (portas e sucções vêm do torre.scad).
// O camara.scad original (19 portas fixas + 1 sucção no centro) NÃO muda: este módulo é uma cópia do bloco_bicos() de lá,
// com as portas vindas do torre.scad (ângulo e diâmetro externo de cada tubo) e os furos de sucção dos 2 descartes (T e C).
// Medidas iguais às do camara.scad: TAMPA_Z = 97 (F_H + 2), bloco Ø46 × 22, encaixes no círculo R19, sonda de pH em (0; 7,2),
// respiro em (−7; 7), pilares a 0/180/240° em R16,5. Os bicos (embaixo) ficam agrupados em volta de (0; −2,5), fora do feixe
// óptico (y = 0, Ø6) e da sonda de pH. Impresso em RESINA, como o original.
TAMPA_Z_D = 97; BB_H_D = 22; BB_D_D = 46; R_PORTA_D = 19; PH_XY_D = [0, 7.2]; PH_D_D = 6; PIL_A_D = [0, 180, 240]; PIL_R_D = 16.5; S_H_D = 46;
// D3 (05/12): DOIS blocos, um por célula (T: 12 portas; C: 15), cada um com 1 sucção no centro do grupo de bicos (0; −2,5), como
// no camara.scad. O anel de Ø4 da D2 (bicos 12–18) saiu: ele ficava a 0,1 mm do furo da sucção. Bicos 0–11 no anel R4,6 (o do
// camara.scad); 12 em diante num arco R7 de −70° a +35° (longe da sonda de pH em (0; 7,2) e do respiro em (−7; 7)).
// D6 (21/12): a C passou a 17 portas (padrão, canal 30): o 17º bico (j = 16) fica no arco R7 em +50°, ponto (4,5; 2,9): ~2,5 mm de
// parede até o furo da sonda de pH (tampado na C) e longe do respiro. Os outros bicos não mudam.
function bico_d(j) = j < 12 ? [4.6 * cos(j * 30), -2.5 + 4.6 * sin(j * 30)]
                   : j == 16 ? [7.0 * cos(50), -2.5 + 7.0 * sin(50)]
                   : [7.0 * cos(-70 + (j - 12) * 15), -2.5 + 7.0 * sin(-70 + (j - 12) * 15)];
module bloco_bicos_d(portas, succao) translate([0, 0, TAMPA_Z_D]) {
  color("#e8e2d0") difference() {
    cylinder(d = BB_D_D, h = BB_H_D);
    for (j = [0:len(portas) - 1]) let(p = R_PORTA_D * [cos(portas[j][0]), sin(portas[j][0])]) {
      hull() { translate([p[0], p[1], BB_H_D - 6]) cylinder(d = 1.2, h = 6.1, $fn = 8); translate([each bico_d(j), -0.1]) cylinder(d = 1.2, h = 0.2, $fn = 8); }
      translate([p[0], p[1], BB_H_D - 6]) cylinder(d = portas[j][1] + 0.3, h = 7, $fn = 16);                                  // encaixe do tubo
    }
    translate([PH_XY_D[0], PH_XY_D[1], -1]) cylinder(d = PH_D_D + 0.4, h = BB_H_D + 2);                                         // sonda de pH
    for (q = succao) translate([q[0], q[1], -1]) cylinder(d = 2.74 + 0.3, h = BB_H_D + 2, $fn = 16);                              // sucção T e C
    translate([-7, 7, -1]) cylinder(d = 2.5, h = BB_H_D + 2, $fn = 12);                                                         // respiro
  }
  for (a = PIL_A_D) color("#e8e2d0") rotate(a) hull() { cylinder(d = 10, h = 4); translate([PIL_R_D, 0, 0]) cylinder(d = 8, h = 4); }
  for (a = PIL_A_D) color("#2a2a2a") rotate(a) translate([PIL_R_D, 0, S_H_D - TAMPA_Z_D]) cylinder(d = 5, h = TAMPA_Z_D - S_H_D);
}
