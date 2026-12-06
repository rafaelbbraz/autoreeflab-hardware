// tubos.scad — mangueiras com diâmetro REAL (pedido do usuário 25/11: "os tubos têm uma
// circunferência importante que tem que ser levada em consideração")
//
// Fontes:
//  - Artigo HiPeristaltic (Digital Discovery 2025, resumo): cassete compatível com "3-stop commercial tubing".
//    O texto completo (com o ID usado) deu 403 -> ID abaixo é ESTIMATIVA, conferir no PDF.
//  - CAD (Pump.stp): roletes 638 Ø11 × 5 mm, raio externo do rotor 31,0 mm; pista da cassete r = 31,0
//    entre 34° e 166° (a mola da cassete faz a oclusão, não há folga fixa).
//  - Calibração padrão do software (HiPeristaltic.toml): 60 µL/volta. Volume teórico por volta =
//    área interna × 2π × 31 mm  ->  ID 0,64 mm dá ≈ 63 µL/volta: bate com o padrão (estimativa).
//  - Tubo 3-stop (padrão de mercado tipo Ismatec): parede 0,86 mm em todos os tamanhos (A CONFERIR).
//  - Largura do rolete 5 mm: o tubo achatado (≈ π·(ID+parede)/2) tem que caber -> ID máx ≈ 2,3 mm.
//
// CORREÇÃO 25/11 (artigo baixado pelo usuário, referencia/hiperistaltic/artigo_d5dd00157a.pdf, seções 3.2–3.3 e comparação):
//   a bomba aceita tubo de OD até 3 mm; testados ID 0,13 / 0,38 / 1,02 mm = 3,15 / 18,1 / 87,3 µL por volta (medido).
//   A escolha anterior (ID 2,06 / OD 3,78, estimada) NÃO cabia na cassete. Valores abaixo são os do artigo.
// Escolha (antiga, mantida só como histórico):
//   reagentes e titulantes (canais 5–16): ID 0,64 / OD 2,36  -> ~60 µL/volta (gota ≈ 50 µL ≈ 0,8 volta)
//   amostra, RO, descarte (canais 1–3): ID 2,06 / OD 3,78    -> ~650 µL/volta (17 mL em ~16 s a 100 rpm)

PAREDE = 0.86;
ID_REAG = 0.38;  OD_REAG = ID_REAG + 2*PAREDE;   // 2,10 — ARTIGO: PVC 0,38 mm (PerkinElmer N8145148), 18,1 µL/volta medidos, repetibilidade 0,2%
ID_AGUA = 1.02;  OD_AGUA = ID_AGUA + 2*PAREDE;   // 2,74 — ARTIGO: PVC 1,02 mm (Agilent 5005-0020) = O MAIOR suportado (OD máx. 3 mm), 87,3 µL/volta
R_ROTOR = 31.0;

function od_canal(k) = k <= 3 ? OD_AGUA : OD_REAG;      // k = 1..16
function ul_por_volta(id) = PI * pow(id/2, 2) * 2 * PI * R_ROTOR;   // mm³ = µL

// tubo ao longo de uma poligonal (cantos arredondados), diâmetro real
module tubo(pts, od, cor) {
  color(cor) for (i = [0 : len(pts) - 2]) hull() {
    translate(pts[i]) sphere(d = od, $fn = 12);
    translate(pts[i + 1]) sphere(d = od, $fn = 12);
  }
}

// arco do tubo apertado no rotor (coordenadas do mundo: eixo do rotor ao longo de X)
// centro do rotor: y = 0, z = ZC; ângulo a partir de −y (frente) para cima até +y (trás)
function arco(x, zc, od, a0 = 34, a1 = 166, n = 12) =
  [for (i = [0:n]) let(a = a0 + (a1 - a0) * i / n, r = R_ROTOR + od/2)
     [x, -r * cos(a), zc + r * sin(a)]];

// cor de cada canal (mesma das etiquetas)
COR_CANAL = ["#8ec9ff","#38d6e0","#7a4a24","#c0392b", "#8e44ad","#8e44ad","#e86aa6","#e86aa6",
             "#27ae60","#27ae60","#e67e22","#e67e22", "#f1c40f","#f1c40f","#f1c40f","#95a5a6",
             "#1abc9c","#1abc9c","#1abc9c","#6c5ce7"];   // V2: 4 = HCl limpeza (vermelho) · 17–19 = K (turquesa) · 20 = iodo (violeta)
function cor_canal(k) = COR_CANAL[k - 1];
