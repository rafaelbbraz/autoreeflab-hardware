// C5 · Microscopia do AutoReefLab · rodada C5, 05/12/2026
// BASE = OpenFlexure Microscope, versão RMS (CERN-OHL-S-2.0, `../../_referencias/openflexure/`). As peças vêm do próprio
//   projeto, geradas pelo OpenSCAD dos arquivos dele sem mudança (of_stl/): main_body.scad, microscope_stand.scad e
//   rms_optics_module.scad (CAMERA="picamera_2", OPTICS="rms_f50d13", padrão do projeto).
//   Montagem pelos parâmetros do projeto: o corpo afunda microscope_depth() = 3 mm no suporte (altura 78) → base do
//   corpo a 75; o módulo óptico fica no quadro do corpo (topo a 30 + distância parfocal 45 = sample_z 75).
//   A cena "complete_microscope_rms" deles não roda aqui (erro de sintaxe com esta versão do OpenSCAD e STL de
//   parafusos/placas em Git LFS não baixados): por isso a montagem é refeita só com as 3 peças principais.
// O QUE O AUTOREEFLAB ACRESCENTA (doc 06 e 08: contagem com câmara de contagem, Utermöhl quando precisar):
//   1. ADAPTADOR da câmara de contagem Sedgewick-Rafter para o palco do OpenFlexure (o palco foi feito para lâmina de
//      76 × 26; a SR é maior). A SR tem o campo de 50 × 20 × 1 mm = 1 mL (padrão do método); a peça de vidro/acrílico
//      por fora mede ~76 × 40 × 6 (ESTIMADO, conferir a câmara comprada).
//   2. BASE ANTIVIBRAÇÃO: placa de 300 × 250 com 4 pés de elastômero (ESTIMADO), separando o microscópio da bancada.
//   3. CAPA DE LUZ E PÓ: tampa escura de pôr por cima entre as varreduras (2 metades, cabe na A1).
$fn = 48;
MOSTRAR = "tudo";
Z_CORPO = 75;                                   // base do corpo do microscópio (suporte 78 − 3)
Z_PALCO = 151;                                  // topo do palco: Z_CORPO + sample_z (75) ≈ 150; varredura: 150 invade, 151 assenta
SR = [76, 40, 6]; SR_CAMPO = [50, 20, 1];       // câmara Sedgewick-Rafter (ESTIMADO por fora; campo do método)
BASE = [300, 250, 18]; PE = [30, 12];           // base e pés (ESTIMADO)
CAPA = [200, 190, 210];                          // capa (por dentro)

module of_montado() translate([0, 0, BASE[2] + PE[1]]) {
  color([0.6, 0.62, 0.6]) import("of_stl/stand.stl");
  color([0.92, 0.92, 0.9]) translate([0, 0, Z_CORPO]) import("of_stl/main_body.stl");
  color([0.25, 0.27, 0.27]) translate([0, 0, Z_CORPO]) import("of_stl/optics_rms.stl");
}
module base() {
  color([0.2, 0.21, 0.2]) translate([-BASE[0] / 2, -BASE[1] / 2 + 25, PE[1]]) cube(BASE);
  color([0.1, 0.1, 0.1]) for (x = [-1, 1], y = [-1, 1]) translate([x * (BASE[0] / 2 - 25), 25 + y * (BASE[1] / 2 - 25), 0]) cylinder(d = PE[0], h = PE[1]);
}
Z_SR = BASE[2] + PE[1] + Z_PALCO;
// 1. adaptador: moldura de 3 mm que assenta no palco, com janela do campo e 2 batentes
module adaptador() color([0.05, 0.36, 0.39]) translate([0, 0, Z_SR]) difference() {
  translate([-SR[0] / 2 - 6, -SR[1] / 2 - 6, 0]) cube([SR[0] + 12, SR[1] + 12, 5]);
  translate([-SR[0] / 2 - 0.3, -SR[1] / 2 - 0.3, 2]) cube([SR[0] + 0.6, SR[1] + 0.6, 5]);              // bolso da câmara
  translate([-SR_CAMPO[0] / 2 - 2, -SR_CAMPO[1] / 2 - 2, -1]) cube([SR_CAMPO[0] + 4, SR_CAMPO[1] + 4, 5]);   // janela da luz
}
module camara_sr() color([0.85, 0.92, 0.97], 0.5) translate([-SR[0] / 2, -SR[1] / 2, Z_SR + 2]) difference() {
  cube(SR); translate([-SR_CAMPO[0] / 2 + SR[0] / 2, -SR_CAMPO[1] / 2 + SR[1] / 2, SR[2] - 1 - SR_CAMPO[2]]) cube([SR_CAMPO[0], SR_CAMPO[1], SR_CAMPO[2] + 2]);
}
// 3. capa: 2 metades (esquerda/direita), parede de 2,4 mm
module meia_capa(k) color([0.12, 0.13, 0.13], 0.35) translate([0, 25, BASE[2] + PE[1]]) difference() {
  translate([k == 0 ? -CAPA[0] / 2 - 2.4 : 0, -CAPA[1] / 2 - 2.4, 0]) cube([CAPA[0] / 2 + 2.4, CAPA[1] + 4.8, CAPA[2] + 2.4]);
  translate([k == 0 ? -CAPA[0] / 2 : -1, -CAPA[1] / 2, -1]) cube([CAPA[0] / 2 + 1, CAPA[1], CAPA[2] + 1]);
}
module capa() { meia_capa(0); meia_capa(1); }
module conjunto(com_capa = false) { base(); of_montado(); adaptador(); camara_sr(); if (com_capa) capa(); }
if (MOSTRAR == "tudo") conjunto();
else if (MOSTRAR == "com_capa") conjunto(true);

// Rodada C5b (05/12/2026): a cena usa o MODELO DETALHADO de modelo/c5.scad (microscopia de FLUXO, V6); este arquivo
// fica como rascunho histórico. Os dois têm a bancada em z = 0 e o eixo óptico em x = y = 0.
use <modelo/c5.scad>
module mod_c5_rascunho() { conjunto(); }
// ponto de entrada com nome único para a cena do laboratório montado (C9)
module mod_c5() c5_modelo();
