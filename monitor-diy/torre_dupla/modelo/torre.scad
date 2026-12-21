// torre.scad — monitor-diy, rodada 18b (04/12/2026): "A · Torre radial", evoluída para cumprir REQUISITOS.md.
// Referências: tintométrica (anel de latas, saída única), Piccolo (tudo em volta de um centro), Bambu AMS (módulos de 4),
// espresso (bandeja de gota, acesso pela frente), robôs de coquetel (líquido só em mangueira e vidro).
//
// DECISÕES DO USUÁRIO (REQUISITOS.md): ao lado do aquário, vista de todos os lados · frascos padrão (âmbar 30/60 mL) ·
// repor = TROCAR o frasco · tudo vai para o descarte · janelas em ACRÍLICO · 20 MINIS (as P40 saíram; teste mais lento ok).
//
// ARRANJO (z = 0 no chão, frente = −y, traseira = +y):
//   BASE (0–22)        pés; atrás: entrada de 12 V e 3 bocais (amostra, RO, descarte); agitadores de Ca 2 e NO3 B embutidos
//   GAVETAS (22–160)   17 GAVETAS RADIAIS entre 17 colunas: cada frasco num berço que desliza para fora (70 mm) num trilho
//                      do piso; a TAMPA fica num braço do berço, com a mangueira (folga em laço): puxa, desrosqueia o frasco,
//                      põe o cheio, empurra. Frente da gaveta com janela (nível), número e cor do canal, puxador.
//   OMBRO (160)        anel com número e cor de cada canal
//   BOMBAS (160–316)   tambor com faixa de ACRÍLICO fumê e PORTA de acrílico (câmara + bandeja de gota). Dentro: 5 CASSETES de
//                      4 minis em trilhos verticais em volta da CÂMARA; cada um sai POR CIMA, com 1 conector e engates rápidos
//                      nas mangueiras. Cassete de trás = canais 1–4 (amostra, RO, descarte, HCl).
//   COROA (316–366)    MÓDULO REMOVÍVEL: piso (barreira de gota) + placa da eletrônica em anel + casca; sai inteira levantando
//                      (5 conectores dos cassetes + 1 da câmara). Tela na frente, USB-C atrás, anel de status em volta da
//                      TAMPA DAS SONDAS (no centro: tira a tampinha e as sondas de pH e EC sobem para calibrar).
//
// IMPRESSÃO (A1, 256³): ver `peca` no fim e ./exportar.sh; as juntas de um nível ficam desencontradas das do nível de baixo.
// FIXAÇÃO (r18f): toda peça se prende com parafuso M3 + inserto de latão (listas F_* abaixo, os furos saem delas), por dentro;
// ./validar_juntas.py recoloca cada peça no lugar e confere por geometria que nada fica solto.

use <frasco_reagente.scad>
use <../../modulo_bombas.scad>
use <../../camara.scad>
use <camara_d.scad>   // D2: bloco de bicos com 27 portas + 2 sucções (o camara.scad original não muda)

// As chaves (vista, o que mostrar, PECA) ficam no ../ver_3d.scad, que inclui este arquivo: aqui só a geometria.
// (No `include` vale a última atribuição de cada nome; um padrão aqui passaria por cima do painel.)
assert(!is_undef(vista), "Abra o monitor-diy/ver_3d.scad (painel de variáveis); este arquivo só tem a geometria.");

// ======================= MEDIDAS =======================
TIPO_ = is_undef(TIPO) ? "r18g" : TIPO;          // "r18g" (a original) · "T" (titulação) · "C" (colorimetria): a mesma armação · "T8" (arquivada) — regra 15 do AutoReefLab
                                                   // · "D" (torre dupla, V3): D1 = anel de 21 gavetas em R1 = 210 (o resto ainda é o da r18g)
D_ = TIPO_ == "D";                                 // (TIPO_ vem ANTES de R1: no OpenSCAD um nome usado antes de ser atribuído é undef)
D6 = true;                                         // D6 (21/12/2026): padrão ARL-P1 no canal 30 (false = a D5, para comparar: openscad -D D6=false)
PAD_ = D_ && D6;                                   // D6: 3º frasco externo (padrão), mini 30 no K8, tubo PTFE 1/16" no feixe, 17ª saída da célula C
N_F = TIPO_ == "T8" ? 8 : D_ ? 20 : 17;  R_F = D_ ? 175 : 150;   // frascos (centro). D2: 22 · 55 mm / 2π = 192,6 → 193 (o passo de 55 mm da r18g)
                                                   // D4: 20 gavetas (HCl e Tris foram para frascos externos de 1 L): 20 · 55 / 2π = 175,1 → 175
R1 = D_ ? R_F + 26 : 176;  H_BASE = 22;  Z_OMBRO = 160; // nível das gavetas (Ø352; torre dupla D2: Ø438; D4: Ø402)
R2 = D_ ? 194 : 140;  Z_COROA = 330; H_COROA = 50;   // nível das bombas e coroa (D2: Ø388; ver R_CAS)
DC = R2 - 140;                                     // D2: quanto o que encosta na parede do tambor anda para fora (0 fora da D; 54 na D)
PAR = 3.2;
DR = R1 - 176;                                     // D1: quanto a gaveta e o trilho andam para fora (0 na r18g/T/C; 34 na D)
Z_PISO = H_BASE + 6;                               // topo do piso (onde a gaveta corre)
AB = D_ ? 7.25 : 8.6;                                 // meia-abertura de cada gaveta (graus): 53 mm na frente (D: 51 mm; coluna de 11,5 mm)
W_GAV = 45; X_GAV0 = 127 + DR; TRAVA = 70;         // largura do berço, começo, curso
CUNHA_G = D_ ? 8.4 : 10;                           // D4: meio passo de 9° (D2: 7,6 com 8,2°)
X_CAUDA = D_ ? 44 : 34;                            // ponta de dentro da cauda; ela bate na borda R(X_CAUDA − 4 … X_CAUDA) do piso (a gaveta não entra).
                                                   // D: não anda junto (+34): em R68 o furo das águas (R60, Ø26) cortaria a borda; em R44 as caudas vizinhas têm 3 mm                             // cunha do fundo do berço (graus): menor que meio passo (D: 8,57°; r18g: 10,59°)
R_CAS = D_ ? 162 : 112;                            // face de dentro da placa dos cassetes. D2: 8 cassetes da r18g a 39° (passo mínimo 38,8°
DK = R_CAS - 112;                                  // em R162); com R140 só cabiam 7. DK = quanto o que segue os cassetes anda para fora
function ca(a) = D_ ? a * 112 / R_CAS : a;         // D2: ângulo da r18g (em R112) → o mesmo comprimento em R_CAS (o cassete não muda)
// D2: K1–K8 (K1 água T + HCl→T, K2 KH/Ca, K3 Mg + HCl→C, K4 água C + PO4 A, K5 PO4 B/NO3, K6 K/iodo, K7 Si, K8 Tris + 3 de reserva).
// Lado da T (x > 0, onde estão os frascos da titulação) e lado da C; K1 e K4 ficam dos 2 lados do feixe (90°): a água sai do feixe
// para os dois lados. A frente (−90 ± 34) é a porta.
ANG_CAS = TIPO_ == "T8" ? [-27, 90, 149] : D_ ? [70.5, -46.5, -7.5, 109.5, 148.5, 187.5, 226.5, 31.5] : [-27, 31, 90, 149, 207];   // cassetes (a Torre T mantém 3 dos ângulos da r18g); frente (−90 ± 34) é a porta; o de 90 é o da água
NC = len(ANG_CAS);                                  // número de cassetes
C_AGUA = TIPO_ == "T8" ? 1 : 2;                      // índice do cassete da água (canais 1–4)
T_MINI = [[-16, 29], [-8, 37]];   // r18e: [linha][coluna] posição tangencial (mm) de cada mini; o motor vai para −t (25,8).
                                   // A linha de cima fica 8 mm ao lado: a ENTRADA dela não cai em cima da SAÍDA da de baixo.
function t_mini(j) = T_MINI[floor(j / 2)][j % 2];
Z_MINI = [220, 262];                             // altura das 2 linhas de minis (r18c: o cassete termina 4 mm abaixo do piso da coroa)
T_FIO = -23.8;                                   // os 2 fios da mini saem na ponta do motor: a −23,8 mm (tangencial) do centro dela
function ang_fio(j) = (t_mini(j) + T_FIO) / R_CAS * 180 / PI;
A_CON = ca(12);                                       // conector do cassete (JST XH 8 vias) a +12° do centro, embaixo do furo do piso da coroa
Z_CAM = 192;
// BASE GIRATÓRIA (rodada 18c): prato fixo com pés + rolamento lazy susan Ø300 + a torre gira em cima (±172°, batente)
H_GIRO = 14;                                       // a torre (base giratória) começa a 14 mm do chão
R_ROL = [105, 150];                                // rolamento lazy susan Ø300 (anel de alumínio, centro aberto)
A_CHAMINE = D_ ? 100 : 119.5;                      // canaleta vertical dos fios (entre o cassete de trás e o seguinte; D2: logo depois do feixe)
R_CHAMINE = 128 + DC;
// ---- VIAS DAS MANGUEIRAS (r18e): cada mangueira tem o seu lugar, nenhuma encosta (nem aperta) a outra. Folga mínima 0,5 mm
// (verificada por solidcraft/folga_tubos.py). Mangueira 1,6 × 3,2: passo de 3,8 entre vias.
R_IN = 96 + DK;  R_ARCO = 101 + DK;  R_SOBE = 106 + DK;          // subida até a mini (por dentro das cabeças) / arco no deck / subida do frasco
Z_VIA = [for (n = [0:D_ ? 4 : 3]) Z_OMBRO + 8 + 4.6 * n];   // T162: passo 3,8 → 4,6 (furo Ø3,8: parede de 0,8 entre as vias empilhadas; com 3,8 os furos se tocavam)   // 4 alturas de arco no deck (entradas). D4: 5 (com 20 gavetas os frascos do NO3
                                                            // ficam antes do feixe e 5 arcos passam no mesmo ângulo, em 98°)
VIA_K = D_ ? [0, 1, 2, 0, 0, 0, 0, 0, 0, 1, 2, 0, 0, 1, 2, 2, 1, 3, 4, 0, 2, 1, 0, 0, 0, 1, 0, 1, 1, 1]   // D6: o 30 (padrão) na via 1: o arco de 20° a 25,8° não cruza nenhum da via 1 (o Tris vai de 36° a 28,7°)
              // D4: 29 canais (coloração de intervalos; os pares 1/13, 2/14, 3/15 e o HCl 4/12 dividem a via no Y)
            : [1, 3, 2, 0, 1, 0, 2, 1, 2, 1, 0, 2, 1, 0, 2, 1, 1, 1, 0, 2];   // via de cada canal 1–20 (arcos da mesma via não se cruzam)
SOBE_FR = TIPO_ == "T8" ? [[0, -42, 146], [7, -138, 146]] : D_ ? [[0, -40, 146], [1, -55, 150], [7, 120, 146], [8, 124, 142.2], [17, -131, 150], [18, -125, 150], [19, -138.5, 146]]   // D4: 17 e 19 (Si 1b, Si RED) não sobem juntas
        : [[0, -42, 146], [1, -50, 150], [15, -130, 150], [16, -138, 146]];   // frascos da frente: sobem fora da bandeja de gota
                                                    // (ângulo novo; vão por baixo do deck num arco R100 na altura dada)
                                                    // D2: também PO4 A e PO4 B, que passam por baixo da canaleta (fundo em 150) para subir depois
                                                    // do feixe: assim os 29 arcos cabem nas 4 vias
R_BAIXO = 100 + DK;                                 // raio do arco por baixo do deck
SOBE_HCL = [[4, 52], [12, 45]];                     // (D2; na D4 o HCl vem pelo feixe: ver EXT_SOBE)
// D4: HCl e Tris descem por 2 furos no fundo da canaleta (perto do fim dela), fazem um arco POR BAIXO do deck (Tris em R134, HCl
// em R141, z 145) e sobem fora da área das águas: assim os seus arcos no deck não passam pelo feixe (lá já passam os 3 pares de
// água). [canal, ângulo da subida, raio do arco por baixo]. O HCl sobe em 54° e se divide num Y (canal 4 → K1, 12 → K3).
R_PAD = 120;
EXT_SOBE = concat([[4, 54, 141], [12, 54, 141], [29, 36, 134]], PAD_ ? [[30, 20, R_PAD]] : []);   // D6: o padrão (30) sobe em 20°, vindo de um arco R120 (ver R_PAD)
// D6: o tubo PTFE do padrão (30) sai da coluna do meio por um furo da parede (180°, z Z_EXT), antes da canaleta (lá dentro não cabe:
// os fios vão até 15,35 e a parede da canaleta começa em 15,6), faz um arco R_PAD por baixo do deck (a canaleta acaba em 150) e sobe em 20°.
Z_EXT = 145;                                         // D4: altura dos arcos do HCl e do Tris por baixo do deck (a canaleta termina em 150; PO4 em 146 e 142 no R150)
function ext_sobe(k) = [for (x = EXT_SOBE) if (x[0] == k) x][0];                     // D2: o HCl tem 2 minis (T e C): a mangueira se divide num Y embaixo do deck e sobe em 2 furos
Z_BLOCO = Z_CAM + 95 + 2 + 22;                      // topo do bloco de bicos (camara.scad: TAMPA_Z + BB_H)
Z_SAI = [Z_BLOCO + 4, Z_BLOCO + 7.8];               // 2 vias de saída (portas pares / ímpares do bloco), acima do bloco
Z_DESC = Z_BLOCO + 11.6;                            // tubo de sucção do descarte: por cima de todas
R_CIL = D_ ? 100 : 80;                              // D3: cilindro da câmara R97–100 (r18g/D2: R77–80): cabem as 2 células lado a lado
R_GUIA = R_CIL - 10;                                // as saídas passam radiais pelo anel-guia (R72–85; D3: R92–105) e depois vão à porta
PORTA_K = D_ ? [10, 11, -1, 9, 2, 0, 1, 3, 4, 5, 6, 7, 12, 13, -1, 14, 15, 17, 16, 18, 19, 21, 20, 22, 23, 26, 25, 24, 8]   // D2: na ordem do ângulo da mini
          : [5, 6, -1, 7, 16, 18, 17, 0, 1, 3, 2, 4, 8, 10, 9, 11, 12, 14, 13, 15];   // porta do bloco (0–18, a 18°) de cada canal:
                                                    // a mais perto do ângulo da mini (o canal 3 é o descarte, no centro do bloco)
// D2: 27 saídas num bloco só (PORTA_K; não é mais usado na D). D3: 2 blocos, 12 saídas na T e 15 na C (SAI_CEL, G_CEL, PA_CEL abaixo).
function pa_k(k) = D_ ? lerp_k(PA_CEL, k) : PORTA_K[k - 1] * 18;   // D3: em volta do bloco da célula do canal
function g_k(k) = lerp_k(G_CEL, k);                                  // D3: sulco do anel-guia
function agua(k) = k <= 3 || (D_ && k >= 13 && k <= 15);   // D2: 13–15 = amostra, RO e descarte da célula C (Y das 1–3)
// D4 (05/12): o HCl (canais 4 e 12, limpeza das 2 células) e o Tris (canal 29, calibração do pH da T) saem das gavetas e vêm de
// FRASCOS EXTERNOS de 1 L no prato fixo: sobem pelo feixe do centro como a água (prato → poste → coluna do meio → canaleta → deck).
function ext(k) = D_ && (k == 4 || k == 12 || k == 29) || (PAD_ && k == 30);   // D6: + padrão ARL-P1 (30), frasco externo de 500 mL
function feixe_k(k) = agua(k) || ext(k);                    // canais que chegam pelo feixe do centro
function kf(k) = ext(k) ? (k == 29 ? 5 : k == 30 ? 6 : 4) : k <= 3 ? k : k - 12;   // posição no feixe (O_FEIXE) da água k (D4: 4 = HCl, 5 = Tris)
function descarte(k) = k == 3 || (D_ && k == 15);
SUCCAO = [[3, [0, -2.5]], [15, [-6.5, -6]]];                // D2: furo de sucção de cada descarte no bloco (camara_d.scad) (D3: ver SUCCAO_D)
// D3 (05/12): DUAS CÉLULAS no centro, lado a lado (layout A). Célula T (titulação, índice 0) do lado +x, onde estão os frascos
// e os cassetes da T (K1, K2, K3, K8); célula C (cor, índice 1) do lado −x (K4–K7). Cada célula é a câmara da r18g inteira
// (camara.scad: suporte, frasco quadrado de 25, berço na TAL221, LED + AS7341, DS18B20, agitador 25 × 10) com o SEU bloco de
// bicos (camara_d.scad) e a SUA sucção. Girada 180°: a portinha do suporte (por onde o frasco sai de lado) fica virada para a
// porta da frente da torre. Na C o furo da sonda de pH fica tampado (tampao_ph, como na Torre C).
CEL_XY = [[48, 0], [-48, 0]];  CEL_ROT = 180;       // centro de cada célula (o frasco) e o giro dela
CIL_ABRE = 60;                                      // D3: meia-abertura da frente do cilindro (as células saem por ela; −150 … −30°)
function cel_k(k) = (k <= 11 || k == 29) ? 0 : 1;   // a célula de cada canal: T = 1–11 e 29 (Tris); C = 12–28 e 30 (D4c: o 12 é o HCl → C; D6: 30 = padrão → C)
function cel_pt(c, r, a, z) = [CEL_XY[c][0] + r * cos(a), CEL_XY[c][1] + r * sin(a), z];   // ponto em volta do centro da célula c (ângulo do MUNDO)
// saídas de cada célula na ordem do ângulo da mini (assim mini, sulco e porta ficam na mesma ordem: nada cruza)
SAI_CEL = [[6, 7, 5, 8, 9, 10, 11, 29, 4, 1, 2], concat([12], PAD_ ? [30] : [], [13, 14, 16, 17, 19, 18, 20, 21, 23, 22, 24, 25, 28, 27, 26])];   // D6: o 30 logo depois do 12 (vem do mesmo lado, a T)
             // D4c: o 12 (HCl → C) passou para a C, no
                                                    // primeiro sulco dela (100°). A mini dele fica no K3 (lado da T): ver via_saida
G_CEL = [[-28, 80], [100, 208]];                    // D3: sulcos do anel-guia de cada célula (entre 80 e 100 sobem os cabos das células)
PA_CEL = [[-65, 115], [60, 245]];                   // D3: portas no bloco de cada célula (ângulo do MUNDO em volta do centro do bloco)
SUCCAO_D = [0, -2.5];                               // D3: sucção de cada célula no centro do grupo de bicos (coordenadas da câmara, como no camara.scad)
function p_k(k) = search(k, SAI_CEL[cel_k(k)])[0];  // posição do canal k nas saídas da sua célula
function lerp_k(L, k) = let(c = cel_k(k)) L[c][0] + (L[c][1] - L[c][0]) * p_k(k) / (len(SAI_CEL[c]) - 1);
function zp_k(k) = D_ ? p_k(k) % 2 : PORTA_K[k - 1] % 2;   // via da saída (par/ímpar)
function succao_xy(k) = let(c = cel_k(k)) [CEL_XY[c][0] + SUCCAO_D[0] * cos(CEL_ROT) - SUCCAO_D[1] * sin(CEL_ROT), CEL_XY[c][1] + SUCCAO_D[0] * sin(CEL_ROT) + SUCCAO_D[1] * cos(CEL_ROT)];
module cel_tr(c) translate([CEL_XY[c][0], CEL_XY[c][1], 0]) rotate(CEL_ROT) children();   // coordenadas da câmara → célula c
// FEIXE do centro: posição lateral (mm, perpendicular à canaleta) de cada ligação, a mesma no prato fixo, no poste, na
// coluna e na canaleta: nada cruza. Lado + = sentido horário a partir da canaleta (descarte), lado − = para a chaminé.
O_FEIXE = concat([["12 V", -5, 5, "#1b1b1b"], ["amostra", 0, 3.2, "#2e86de"], ["RO", 4, 3.2, "#dfe6e9"], ["descarte", 8, 3.2, "#7f8c8d"]],
                 D_ ? [["HCl", 11.8, 3.2, "#c0392b"], ["Tris", 15.6, 3.2, "#16a085"]] : [],   // D4: HCl e Tris dos frascos externos (passo 3,8)
                 PAD_ ? [["padrão", -16.7, 1.6, "#e17055"]] : []);   // D6: PTFE 1/16" (Ø1,6) do padrão, do lado dos fios: borda em −17,5 (furo R18 do poste: 0,5)   // D4: HCl e Tris dos frascos externos (passo 3,8)
R_FX = D_ ? 19 : 15.5;                                   // D4: raio do furo do feixe (base, coluna do meio): o Tris em 15,6 + 1,6 precisa de R ≥ 17,7
O_FIOS = [-8.8, -10.75, -12.7, -14.65];   // r18f: passo 1,95 (antes 1,5: só 0,1 mm entre fios Ø1,4)   // r18f: passo 1,9 (antes 1,5: só 0,1 mm entre fios Ø1,4)               // vazamento, reed, agitador do Ca 2, agitador do NO3 B (cabos Ø1,4, lado a lado)
R_CABO = [for (r = [130.8, 127.0, 124.9, 122.8, 120.7]) r + DC];       // raio do 12 V e de cada cabo na volta até a chaminé (quem vai na frente
                                                    // da curva fica por dentro: ninguém cruza ninguém)
function tg_feixe() = [sin(A_FEIXE), -cos(A_FEIXE), 0];
function p_feixe(o, r = 0, z = 0) = r * [cos(A_FEIXE), sin(A_FEIXE), 0] + o * tg_feixe() + [0, 0, z];
Z_CANAL = Z_OMBRO - 5.4;                            // altura do feixe dentro da canaleta
function n180(x) = x - 360 * floor((x + 180) / 360);
function via_fim(h, a) = let(h2 = n180(h), a2 = n180(a))   // o arco não passa pela frente (bandeja de gota, porta)
  (min(h2, a2) < -118 && max(h2, a2) > -62) ? [h2, a2 > h2 ? a2 - 360 : a2 + 360] : [h2, a2];
function arco_pts(r, a0, a1, z) = let(n = max(1, ceil(abs(a1 - a0) / 5))) [for (t = [0:n]) pol(r, a0 + (a1 - a0) * t / n, z)];
function sobe_fr(i) = let(v = [for (x = SOBE_FR) if (x[0] == i) x]) len(v) ? v[0] : undef;
function sobe_ang(i) = let(v = sobe_fr(i)) is_undef(v) ? ang_fr(i) : v[1];          // ângulo onde o tubo do frasco i sobe pelo deck
function ang_xy(p) = atan2(p[1], p[0]);
module fenda_abr(l = 3.2, e = 1.6, h = 20) cube([e, l, h], center = true);                 // fenda para abraçadeira de nylon 2,5 mm
module par_abr(d = 10, h = 20) for (s = [-1, 1]) translate([0, s * d / 2, 0]) fenda_abr(h = h);   // par de fendas: a abraçadeira desce numa e sobe na outra
PORTA = [-90, 34];   // [centro, meia abertura]
C_CASCA = "#eef1ef"; C_ESC = "#2b3335"; C_FUME = [0.07, 0.12, 0.12, 0.62]; C_LUZ = "#19b39f"; C_PLACA = "#3b4245";
$fn = 120;

// frascos no anel (a partir da frente, anti-horário): canal, nome, volume, cor. O HCl (canal 4) fica atrás, perto do cassete da água.
FR_T = [[5,"KH IND",30,"#8e44ad"],[6,"KH TIT",60,"#8e44ad"],[7,"Ca 1",30,"#e86aa6"],[8,"Ca 2",60,"#e86aa6"],
      [4,"HCl",60,"#c0392b"],[13,"Mg A",30,"#f1c40f"],[14,"Mg B",30,"#f1c40f"],[15,"Mg TIT",60,"#f1c40f"]];   // Torre T: só titulação
FR_R18G = [[5,"KH IND",30,"#8e44ad"],[6,"KH TIT",60,"#8e44ad"],[7,"Ca 1",30,"#e86aa6"],[8,"Ca 2",60,"#e86aa6"],
      [9,"PO4 A",60,"#27ae60"],[10,"PO4 B",30,"#27ae60"],[11,"NO3 A",30,"#e67e22"],[12,"NO3 B",30,"#e67e22"],
      [4,"HCl",60,"#c0392b"],
      [13,"Mg A",30,"#f1c40f"],[14,"Mg B",30,"#f1c40f"],[15,"Mg TIT",60,"#f1c40f"],[16,"NO3 C",30,"#95a5a6"],
      [17,"K-1",30,"#1abc9c"],[18,"K-2",30,"#1abc9c"],[19,"K-3",30,"#1abc9c"],[20,"IODO",30,"#6c5ce7"]];
// Torre C (colorimetria, T4): a MESMA armação da r18g (17 gavetas, 5 cassetes, mesmas mangueiras); só muda o conteúdo.
// Canais 5–8 (eram KH/Ca) = silicato: Seachem MultiTest Silicate 1a, 1b, 2 (gotas) + redutor LÍQUIDO (o Reagent 3 do kit é pó).
// Canais 13–15 (eram Mg) = reserva, já com mangueira e mini (frasco vazio).
FR_C = [for (f = FR_R18G) f[0] == 5 ? [5,"Si 1a",30,"#2e86de"] : f[0] == 6 ? [6,"Si 1b",60,"#2e86de"] : f[0] == 7 ? [7,"Si 2",30,"#2e86de"]
      : f[0] == 8 ? [8,"Si RED",60,"#2e86de"] : f[0] >= 13 && f[0] <= 15 ? [f[0],"reserva",f[2],"#bdc3c7"] : f];
// V2 (usuário, 05/12): Torre T e Torre C são O MESMO projeto (armação da r18g); só muda a carga. A Torre T usa os canais da
// titulação, que já são os da r18g (4 HCl, 5–8 KH/Ca, 13–15 Mg); as gavetas da cor ficam no lugar, VAZIAS (sem mini).
// A Torre T compacta de 8 gavetas (T3) ficou arquivada como TIPO = "T8".
FR_T17 = [for (f = FR_R18G) (f[0] == 4 || (f[0] >= 5 && f[0] <= 8) || (f[0] >= 13 && f[0] <= 15)) ? f : [f[0], "vazio", f[2], "#d9dcd5"]];
// TORRE DUPLA (D1): 21 frascos na ordem pedida. Só existem ainda os 5 cassetes da r18g (canais 1–20): cada canal foi dado ao
// frasco mais perto da sua mini (os arcos no deck ficam curtos e cabem nas 4 vias). O HCl continua no canal 4 (cassete da água).
// Ficam SEM mangueira (canais 21–24, cassetes da D2): PO4 B, NO3 A, NO3 B (na frente da canaleta e do cassete da água) e Si RED.
// D2 (05/12): 22 frascos (entrou o Tris, tampão de calibração do pH da célula T, ao lado do Mg TIT) e a numeração do layout A:
// K1 1–4 (amostra T, RO T, descarte T, HCl→T) · K2 5–8 · K3 9–12 (12 = HCl→C) · K4 13–16 (amostra C, RO C, descarte C, PO4 A) ·
// K5 17–20 · K6 21–24 · K7 25–28 · K8 29 (Tris) + 30–32 de reserva. O HCl é 1 frasco com 2 canais (4 e 12): 5º campo.
FR_D = [[5,"KH IND",30,"#8e44ad"],[6,"KH TIT",60,"#8e44ad"],[7,"Ca 1",30,"#e86aa6"],[8,"Ca 2",60,"#e86aa6"],
        [9,"Mg A",30,"#f1c40f"],[10,"Mg B",30,"#f1c40f"],[11,"Mg TIT",60,"#f1c40f"],
        [16,"PO4 A",60,"#27ae60"],[17,"PO4 B",30,"#27ae60"],[18,"NO3 A",30,"#e67e22"],[19,"NO3 B",30,"#e67e22"],
        [20,"NO3 C",30,"#95a5a6"],[21,"K-1",30,"#1abc9c"],[22,"K-2",30,"#1abc9c"],[23,"K-3",30,"#1abc9c"],
        [24,"IODO",30,"#6c5ce7"],[25,"Si 1a",30,"#2e86de"],[26,"Si 1b",60,"#2e86de"],[27,"Si 2",30,"#2e86de"],[28,"Si RED",60,"#2e86de"]];
// D4: o Tris (29) e o HCl (4 + 12) saíram das gavetas para os frascos externos (FR_EXT): ficam 20 gavetas.
FR_EXT = concat([[4, "HCl", "#c0392b", 12], [29, "Tris", "#16a085"]], PAD_ ? [[30, "padrão ARL-P1", "#e17055"]] : []);   // D6: + padrão (500 mL)
FR = TIPO_ == "T8" ? FR_T : TIPO_ == "T" ? FR_T17 : TIPO_ == "C" ? FR_C : D_ ? FR_D : FR_R18G;
function _tem_frasco(k) = len([for (f = FR) if (f[0] == k || (len(f) > 4 && f[4] == k)) 1]) > 0;
function lab(i) = len(FR[i]) > 4 ? str(FR[i][0], "+", FR[i][4]) : str(FR[i][0]);   // número da gaveta (D2: o HCl tem 2 canais)
A_FEIXE = TIPO_ == "T8" ? col_ang(3) : D_ ? col_ang(fr_do_canal(18)) : ang_fr(fr_do_canal(4)) + 180 / N_F;   // D2: coluna entre o PO4 B e o NO3 A (90°: |sen| = 1, o feixe fixo fica com o passo todo)   // D1: o mesmo ângulo da r18g (100,6°: canaleta, chaminé e cassete da água não mudam)   // Torre T: coluna 3 (90°), abaixo da chaminé como na r18g (os cabos entram nela pelo lado de baixo)       // (r18g: gaveta 8 = HCl; vale para qualquer tipo)                   // ângulo do feixe de serviço (entre as gavetas do HCl e do Mg A, atrás)
AGITA = TIPO_ == "T8" ? [8] : D_ ? [8, 19] : [8, 12];                                   // canais com agitador magnético embaixo (Ca 2, NO3 B)
function ang_fr(i) = -90 + (i + 0.5) * 360 / N_F;
function h_fr(v) = v >= 60 ? 95 : 75;
function d_fr(v) = v >= 60 ? 42 : 33;
function pol(r, a, z) = [r * cos(a), r * sin(a), z];
function fr_do_canal(k) = [for (i = [0:N_F - 1]) if (FR[i][0] == k || (len(FR[i]) > 4 && FR[i][4] == k)) i][0];
// cassetes: c = 0..4; o de trás (c = 2) leva os canais 1–4; os outros, 5–20 em ordem
CAS_K = TIPO_ == "T8" ? [[5, 6, 7, 8], [1, 2, 3, 4], [13, 14, 15, 16]]
      : D_ ? [[4, 3, 1, 2], [6, 5, 7, 8], [9, 11, 10, 12], [13, 14, 15, 16], [17, 18, 19, 20], [21, 22, 23, 24], [25, 27, 28, 26], [30, 31, 29, 32]]   // D2: K1–K8; a ordem
      : [[5, 6, 7, 8], [9, 10, 11, 12], [1, 2, 3, 4], [13, 14, 15, 16], [17, 18, 19, 20]];   // dentro do cassete (posição j da mini) encurta os arcos
CANAIS = [for (c = CAS_K) for (k = c) k];             // canais que existem neste tipo (o 16 da Torre T fica de reserva, sem frasco)
CANAIS_USO = [for (k = CANAIS) if (feixe_k(k) || _tem_frasco(k)) k];   // D4: + HCl e Tris (frascos externos)   // canais com mangueira (a mini de reserva da Torre T fica sem)
function mini_ang(c, j) = ANG_CAS[c] + t_mini(j) / R_CAS * 180 / PI;
function mini_z(j) = Z_MINI[floor(j / 2)];
function abre_gav(i) = i == gaveta_aberta || (vista == "manutencao" && i == 2) ? TRAVA : 0;
EXP = vista == "explodida" ? 1 : 0;
MAN = vista == "manutencao" ? 1 : 0;

// ======================= utilidades =======================
module arco2d(a0, a1, r_ext, r_int) intersection() { difference() { circle(r = r_ext, $fn = 720); circle(r = r_int, $fn = 720); }
  polygon([[0, 0], for (k = [0:16]) let(a = a0 + (a1 - a0) * k / 16) 2 * r_ext * [cos(a), sin(a)]]); }   // acabamento: arco em planta (2D)
module janela_nivel(x, d, e) translate([x, 0, 0]) rotate([0, 90, 0]) hull() for (z = [-31, 31]) translate([z, 0, 0]) cylinder(d = d, h = e, center = true, $fn = 48);   // estádio de pé (74 de altura com d = 12)
module anel(r_ext, r_int, h) difference() { cylinder(r = r_ext, h = h); translate([0, 0, -1]) cylinder(r = r_int, h = h + 2); }
module cunha(a0, a1, r = 450, h = 900, z = -100) translate([0, 0, z]) linear_extrude(h)
  polygon(concat([[0, 0]], [for (k = [0:24]) let(a = a0 + (a1 - a0) * k / 24) [r * cos(a), r * sin(a)]]));
module arco(a0, a1, r_ext, r_int, h) intersection() { anel(r_ext, r_int, h); cunha(a0, a1, r_ext + 5, h + 2, -1); }
module estadio(l, h, e) rotate([90, 0, 0]) hull() for (z = [-h / 2 + l / 2, h / 2 - l / 2]) translate([0, z, 0]) cylinder(d = l, h = e, center = true, $fn = 40);
module mangueira(pts, d = 3.2, cor = "#f2f2f2") color(cor, 0.9) for (i = [0:len(pts) - 2]) hull() { translate(pts[i]) sphere(d = d, $fn = 10); translate(pts[i + 1]) sphere(d = d, $fn = 10); }
module abre() if (vista == "corte") difference() { children(); cunha(-90, 0); } else children();
module rotulo(t, s = 5, e = 0.6) linear_extrude(e) text(t, size = s, halign = "center", valign = "center", font = "Liberation Sans:style=Bold");
module m3_inserto(h = 6) cylinder(d = 4.0, h = h, $fn = 20);   // furo para inserto M3 de latão (Ø4,0 × 5,7)
module m3_passa(h = 10) { cylinder(d = 3.4, h = h, $fn = 16); translate([0, 0, h - 1.8]) cylinder(d1 = 3.4, d2 = 6.6, h = 1.8, $fn = 20); }

// ======================= FIXAÇÃO (r18f): parafuso M3 + inserto de latão (Ø4,0 × 5,7, com ferro de solda) =======================
// Cada fixador = [grupo, p, d, Lp, cabeça, fim]: p = centro da cabeça na face da peça de fora, d = direção (para dentro),
// Lp = espessura que o parafuso atravessa até a peça do inserto, cabeça "esc" (escareada, rente) ou "pan" (panela),
// fim "ins" (inserto). Coordenadas da TORRE (z = 0 no fundo da base que gira); as do prato fixo e do rolamento, do MUNDO.
// Os furos de cada peça saem destas listas (furos_passa / furos_ins): o parafuso e os furos não se desencontram.
module eixo(d) rotate([0, acos(d[2] / norm(d)), atan2(d[1], d[0])]) children();
module furos_passa(L) for (f = L) translate(f[1]) eixo(f[2]) {
  translate([0, 0, -0.01]) cylinder(d = 3.4, h = f[3] + 0.02, $fn = 16);
  if (f[4] == "esc") translate([0, 0, -0.01]) cylinder(d1 = 6.9, d2 = 3.4, h = 1.75, $fn = 24);
}
module furos_ins(L, prof = 7) for (f = L) translate(f[1]) eixo(f[2]) translate([0, 0, f[3] - 0.3]) cylinder(d = 4.0, h = prof + 0.3, $fn = 20);   // começa 0,3 antes: abre de fato na face curva
function tw(L) = [for (f = L) [f[0], f[1] - [0, 0, H_GIRO], f[2], f[3], f[4], f[5]]];     // mundo → torre
function rz(a, v) = [v[0] * cos(a) - v[1] * sin(a), v[0] * sin(a) + v[1] * cos(a), v[2]];
function mm_a(mm, r = 132.8 + DC) = mm / r * 180 / PI;                                          // mm na tangente → graus
function col_ang(j) = ang_fr(j) + 180 / N_F;                                               // centro da coluna j (entre as gavetas j e j + 1)
function proximo(L, s) = s < len(L) - 1 ? L[s + 1] : L[0] + 360;
function meio(L, s) = (L[s] + proximo(L, s)) / 2;
// JUNTAS (r18f): setores de tamanhos diferentes, cada corte num lugar onde não passa coluna, furo, trilho nem parafuso
PISO_CORTE = [for (i = TIPO_ == "T8" ? [0, 1, 2, 3, 4, 5, 6, 7] : D_ ? [1, 4, 7, 11, 14, 17] : [0, 2, 5, 8, 11, 14]) ang_fr(i)];   // D4: 6 setores de 3–4 gavetas (54–72°), fora das gavetas com agitador (3 e 10)   // D2: 6 setores de 3–4 gavetas (fora das gavetas com agitador, 3 e 12)        // no MEIO de uma gaveta: a cauda corre ao longo da junta, não a cruza
OMBRO_CORTE = [for (i = TIPO_ == "T8" ? [0, 2, 4, 6] : D_ ? [0, 3, 7, 10, 14, 17] : [0, 3, 6, 9, 12, 15]) ang_fr(i) + (D_ ? 4 : 5.3)];   // D4: 6 setores (54–72°), longe dos apoios do deck e dos pés do tambor   // D2: longe dos apoios do deck e dos pés do tambor  // entre o número da gaveta e a coluna
DECK_CORTE = D_ ? [-100, -20, 42, 110, 176] : [-90, 30, 145.5];   // 3 terços (a metade tinha 273 mm: não cabia na mesa). D2: 5 setores
                                                                  // (R190: até 84° cabe na A1), cada corte numa reta livre de furo e pente
TAMBOR_CORTE = D_ ? [-128, -52, 19.3, 74, 153]   // D4: o tambor não muda, mas os pés das juntas caíam em cima das mangueiras das gavetas (o passo agora é 18°):
                                               // cada pé (parafuso a t + 3,7°, apoio de ±2,4°) fica ≥ 0,8° longe do eixo de uma gaveta; setores de 54–79° (cabe na A1 até 82°)
             : [for (j = TIPO_ == "T8" ? [0, 2, 4, 6] : [2, 7, 13]) col_ang(j) - 5.2];   // D2: 5 setores (R194: até 82° cabe na A1); nenhum entre o feixe e a chaminé   // D: −43,8 / 76,2 / 196,2 (3 × 120°)   // o pé de cada junta cai numa coluna (entre 2 gavetas: lá não passa mangueira)
COROA_CORTE = D_ ? [90, 160, 232, 308, 378] : [-30, 90, 210];        // D2: 5 setores; o 2 (232–308) tem a tela, como na r18g
PISO_COROA_CORTE = D_ ? [54, 125, 188, 270, 343] : [30, 150, 270];   // D2: no meio dos setores da casca
T_ABA = 5;                                                        // orelha do ombro por dentro de cada coluna
GUIA_A = PAD_ ? [-11.8, 31.4, 130.375, 191.125] : D_ ? [-11.8, 31.4, 132.4, 190] :   /* D6: com 17 sulcos na C (passo 6,75), no meio entre 2 */   /* D4c: no meio entre 2 sulcos (11 na T, 16 na C) */ [7, 66, 125, 183];                                    // parafusos do anel-guia (longe dos 19 sulcos e da abertura da frente; D3: no meio entre 2 sulcos)
CIL_PE = [-15, 15, 60, 120, 165, 195];                             // pés do cilindro da câmara (fora da bandeja de gota)
CAN_X = [40, 95 + DK];
CAN_W = D_ ? 8 : 0;                                                    // D4: a canaleta alarga 8 mm do lado do descarte (HCl e Tris)                                                 // orelhas da canaleta (x ao longo dela)
CHA_X = [-2.5, 4];                                                // insertos do pé da chaminé
// --- prato fixo e rolamento (MUNDO)
F_PRATO_ROL = [for (k = [0:5], a = [15, 45]) ["prato-rolamento", pol(110, k * 60 + a, 9.6), [0, 0, -1], 3.6, "pan", "ins"]];   // por cima, pelo furo do anel de cima
F_ROL_BASE = [for (k = [0:5]) ["rolamento-base", pol(145, k * 60 + 30, 10.4), [0, 0, 1], 3.6, "pan", "ins"]];                // por baixo, pelo furo do prato
F_POSTE = [for (a = D_ ? [-30, 150, 270] : [30, 150, 270]) ["poste-prato", pol(D_ ? 25 : 24, a, 9), [0, 0, -1], 3, "esc", "ins"]];
// --- torre que gira (TORRE)
F_TRAVA = [for (a = D_ ? [-90.5, -87.5] : [-87, -83]) ["trava-base", pol(R1 - 18, a, -3), [0, 0, 1], 3, "esc", "ins"]];   // D: 2° antes (o bloco do pino fica a −81,4°)
F_PISO = [for (t = PISO_CORTE, k = [-1, 1]) ["piso-base", pol(124 + DR, t + (D_ ? 7 : 6) * k, Z_PISO), [0, 0, -1], Z_PISO - H_BASE, "esc", "ins"]];   // D: ±7° (a ±6 a torre do inserto encostava na junta de 60° da base)
F_COLUNA_C = [for (a = [35, 165, 220]) ["coluna do meio-base", pol(D_ ? 26 : 24, a, H_BASE + 3), [0, 0, -1], 3, "esc", "ins"]];
F_COL_PISO = [for (j = [0:N_F - 1]) ["coluna-piso", pol(R1 - 4, col_ang(j), H_BASE), [0, 0, 1], Z_PISO - H_BASE, "esc", "ins"]];
F_COL_OMBRO = [for (j = [0:N_F - 1]) ["ombro-coluna", pol(R1 - 8 - T_ABA, col_ang(j), Z_OMBRO - 13), [cos(col_ang(j)), sin(col_ang(j)), 0], T_ABA, "pan", "ins"]];
F_BRACO = [for (i = [0:N_F - 1], x = [X_GAV0 - 7, X_GAV0 - 1]) ["berço-braço", rz(ang_fr(i), [x, 0, Z_PISO + 0.25]), [0, 0, 1], 3.25, "esc", "ins"]];
F_DECK = [for (j = TIPO_ == "T8" ? [1, 5] : D_ ? [2, 4, 6, 7, 11, 12, 15, 16] : [1, 3, 5, 6, 10, 11, 12, 14]) ["deck-ombro", pol(132 + DC, col_ang(j), Z_OMBRO + 4), [0, 0, -1], 4, "esc", "ins"]];   // entre gavetas (as mangueiras dos frascos passam no meio delas)
function js(t) = (TIPO_ == "T8" && abs(t - TAMBOR_CORTE[0]) < 0.01) || (D_ && abs(t + 52) < 0.01) ? -1 : 1;   // D4: a junta de −52 também (a chave batia no batente da porta)   // Torre T: a junta de -50,2 é espelhada (cabeça do lado de -40°):
                                                                            // do lado da porta a chave reta batia no batente; assim ela entra pelo vão da faixa, como nas outras
F_TAMBOR = [for (t = TAMBOR_CORTE, z = [172, 240, 295]) ["tambor-junta", rz(t, [132.8 + DC, -4 * js(t), z]), [-sin(t) * js(t), cos(t) * js(t), 0], 4, "pan", "ins"]];
F_TAMBOR_PE = [for (t = TAMBOR_CORTE) ["tambor-deck-ombro", rz(t, [132.8 + DC, 12, Z_OMBRO + 8]), [0, 0, -1], 8, "esc", "ins"]];
F_TRILHO = [for (c = [0:NC - 1], q = [-1, 1]) ["trilho-deck", pol(R_CAS + 3, ANG_CAS[c] + q * ca(25.5), Z_OMBRO), [0, 0, 1], 3, "esc", "ins"]];   // o trilho desce 1 mm num rebaixo do deck
F_CHAMINE = [for (x = CHA_X) ["chaminé-deck", rz(A_CHAMINE, [R_CHAMINE + x, 12.5, Z_OMBRO]), [0, 0, 1], 4, "esc", "ins"]];
F_CANALETA = [for (x = CAN_X) ["canaleta-deck", rz(A_FEIXE, [x, 22, Z_OMBRO + 4]), [0, 0, -1], 4, "esc", "ins"]];
F_CILINDRO = [for (a = CIL_PE) ["cilindro-deck", pol(R_CIL - 7, a, Z_OMBRO), [0, 0, 1], 4, "esc", "ins"]];
F_SUPORTE = D_ ? [for (c = [0:1], a = [0, 135, 225]) ["câmara-bandeja-deck", cel_pt(c, 22.5, a + CEL_ROT, Z_OMBRO), [0, 0, 1], 6, "esc", "ins"]]   // D3: 3 por célula
               : [for (a = [0, 135, 225]) ["câmara-bandeja-deck", pol(22.5, a, Z_OMBRO), [0, 0, 1], 6, "esc", "ins"]];
F_GUIA = [for (a = GUIA_A) ["anel-guia-cilindro", pol(R_CIL - 5, a, Z_SAI[1] + 0.5), [0, 0, -1], Z_SAI[1] - Z_SAI[0] + 4, "esc", "ins"]];
F_COROA = [for (a = D_ ? [0, 35, 70, 110, 140, 175, 210, 255, 290, 325] : [70, 110, 190, 230, 310, 350]) ["coroa: piso-casca", pol(132 + DC, a, Z_COROA - 4), [0, 0, 1], 4, "esc", "ins"]];

// ======================= BASE =======================
BASE_A0 = D_ ? 15 : 0;   // D2: os 6 setores da base giram 15° (ainda entre nervuras): o corte de 120° passava a 0,8° da caixa do agitador do NO3 B
NERV_A = TIPO_ == "T8" ? 0 : 7.5;   // Torre T: as gavetas caem em 22,5 + 45n = 7,5 + 15n (em cima da nervura): gira 7,5°
module base_sem_cor() difference() {   // casca oca: tampo de 3 + parede de 3 + nervuras radiais (era maciça: 1,4 kg)
  union() {
    translate([0, 0, H_BASE - 3]) cylinder(r = R1 - 4, h = 3);                                          // tampo
    difference() { union() { translate([0, 0, 6]) cylinder(r = R1 - 4, h = H_BASE - 6); cylinder(r1 = R1 - 10, r2 = R1 - 4, h = 6); }
                   translate([0, 0, 5.99]) cylinder(r = R1 - 7.5, h = H_BASE); translate([0, 0, -0.01]) cylinder(r1 = R1 - 13.5, r2 = R1 - 7.5, h = 6.01); }   // r18g: o chanfro tem parede (antes a parede só começava 2,5 acima da mesa)                     // parede com chanfro embaixo
    for (a = [0:15:345]) rotate(a + NERV_A) translate([32, -1.2, 0]) cube([R1 - 45, 2.4, H_BASE]);          // 24 nervuras (param antes do chanfro de baixo)
    translate([0, 0, 0]) anel(34, 30, H_BASE);
                                              // gola do furo do feixe (gota não desce)
    for (f = concat(F_PISO, F_TRAVA, tw(F_ROL_BASE), F_COLUNA_C)) translate([f[1][0], f[1][1], 0]) cylinder(d = 9, h = H_BASE, $fn = 24);   // r18f: torres dos insertos
    for (k = AGITA) let(i = fr_do_canal(k)) translate(pol(R_F, ang_fr(i), 0)) translate([-15.5, -15.5, 0]) cube([31, 31, H_BASE]);   // caixa do agitador
  }
  for (k = AGITA) let(i = fr_do_canal(k)) translate(pol(R_F, ang_fr(i), H_BASE - 13)) translate([-13.5, -13.5, 0]) cube([27, 27, 14]);   // bolso do agitador
  furos_ins(F_PISO); furos_ins(F_TRAVA); furos_ins(tw(F_ROL_BASE)); furos_ins(F_COLUNA_C);          // r18f: piso, trava, rolamento (por baixo), coluna do meio
  for (a = [0:15:345], r = [70, 110]) rotate(a + NERV_A) translate([r, 0, 6]) rotate([0, 0, 0]) cube([4, 3.2, 1.8], center = true);   // fendas de abraçadeira nas nervuras (fios dos agitadores até o centro)
  translate([0, 0, -1]) cylinder(r = R_FX, h = H_BASE + 8);                                             // r18e: furo do feixe (água, 12 V, cabos) no centro
  for (n = [0:len(A_AG) - 1]) let(i = A_AG[n][0], m = A_AG[n][1]) {                                                 // passagem do cabo de cada agitador
    translate(pol(R_F - 15, ang_fr(i), 11)) rotate(ang_fr(i)) rotate([45, 0, 0]) cube([6, 4.2, 4.2], center = true);   // parede do bolso (r18g: losango, imprime sem suporte)
    translate(pol(32, m, 11)) rotate(m) rotate([45, 0, 0]) cube([8, 3.6, 3.6], center = true);       // anel do centro (r18g: losango)
  }
}
// embaixo da base que gira: suporte do PINO DE ESFERA M4 (retém a torre em 17 posições, uma gaveta na frente) com o reed,
// e o BATENTE (bate no pino do prato fixo a ±176°: as mangueiras torcem no máximo meia volta)
module trava_giro() difference() {   // r18f: UMA peça (placa + bloco do pino de esfera + batente), presa na base com 2 M3
  union() {
    rotate(-90 + 180 / N_F) translate([R1 - 20, -5, Z_TRAVA - H_GIRO - 2.2]) cube([12, 10, H_GIRO - Z_TRAVA + 2.2 + 0.01]);   // bloco do pino de esfera M4
    rotate(-90) translate([R1 - 13, -4, -6.5]) cube([7, 8, 6.51]);                                                           // batente
    translate([0, 0, -3]) arco(D_ ? -93.5 : -92, max(-76, -90 + 180 / N_F + 6), R1 - 6, R1 - 24, 3);   // Torre T: vai até o bloco do pino (meia gaveta = 22,5°)                                                                // placa
  }
  rotate(-90 + 180 / N_F) translate([R1 - 14, 0, Z_TRAVA - H_GIRO]) rotate([0, 90, 0]) cylinder(d = 5.6, h = 10, $fn = 20);   // inserto M4 do pino de esfera
  furos_passa(F_TRAVA);
}
module pino_esfera() rotate(-90 + 180 / N_F) translate([R1 - 14, 0, Z_TRAVA - H_GIRO]) rotate([0, 90, 0]) cylinder(d = 4, h = 8.8, $fn = 20);
module base() abre() {
  color(C_ESC) base_sem_cor();
  color(C_LUZ) translate([0, 0, H_BASE - 1]) anel(R1 - 4, R1 - 6, 1);
  color("#5d666b") { trava_giro(); pino_esfera(); }
  for (k = AGITA) let(i = fr_do_canal(k)) translate(pol(R_F, ang_fr(i), H_BASE - 12)) agitador_reagente();
}

// ======================= PRATO FIXO (não gira) =======================
// pés de borracha, rolamento, SAIA que esconde o rolamento (com 17 encaixes do pino de esfera + ímãs do reed), pino do
// batente, bocais de 12 V / amostra / RO / descarte atrás, CALHA com fendas de abraçadeira das ligações até o centro, e o
// POSTE do meio (o feixe sobe por ele e torce ao longo da coluna do meio quando a torre gira).
PORTAS_TRAS = concat([[76, 9, "#7f8c8d"], [82, 9, "#dfe6e9"], [98, 9, "#2e86de"], [104, 11, "#222"]],
                     D_ ? [[70, 9, "#c0392b"], [63, 9, "#16a085"]] : [], PAD_ ? [[114, 9, "#e17055"]] : []);   // D6: padrão em 114° (x = −16,7, o menor:
                                                    // o maior ângulo; entre o encaixe de 108° com o ímã em 110,6° e o de 126°)   // D4: + HCl (70°) e Tris (63°), na ordem do feixe (x maior = ângulo menor)
function porta_fx(n) = n < 4 ? PORTAS_TRAS[3 - n][0] : PORTAS_TRAS[n][0];   // bocal de trás da ligação n do feixe (O_FEIXE)   // descarte, RO, amostra, 12 V (r18e: na ordem do feixe, nada cruza)
Z_TRAVA = 12;                                                                                     // altura (do chão) do pino de esfera e dos encaixes
// D4b: dentro da saia, os tubos dos bocais corriam a z 9 (R191–198), onde o batente (R188–195, z 7,5–14) e o bloco do pino de
// esfera (R181–193, z 9,8–14) passam quando a torre gira: em todo ângulo menos 82–98°. Agora eles correm num SULCO do prato, com
// o topo em z 6,6 (0,9 abaixo do batente; centro em 5, o 12 V em 4,1), do bocal (rebaixado para z 7) até a sua faixa no canal.
D4B = true;                                         // false = sem a correção (controle negativo do teste GIRO: openscad -D D4B=false)
SULCO_D = D_ && D4B;
function z_tubo_prato(n) = SULCO_D ? 6.6 - O_FEIXE[n][2] / 2 : 9;   // centro de cada tubo dentro da saia (topo em 6,6; o 12 V, Ø5, em 4,1)
Z_BOCAL = SULCO_D ? 7 : 9;                          // centro dos bocais de trás (Ø9: de 2,5 a 11,5; o do 12 V, Ø11, de 1,5 a 12,5)
function caminho_prato(n) = let(a = porta_fx(n), P = p_feixe(O_FEIXE[n][1]), yt = abs(a - 90) > 10 ? 156 : 162)   // bocal → faixa (xy)
  [pol(R1 + 1, a, 0), pol(R1 - 10, a, 0), [P[0], D_ ? YT_D[n] : yt], [P[0], yt], [P[0], 158]];   // até dentro do canal (y < 160)
module prato_sem_cor() difference() {
  union() {
    cylinder(r = R1 - 2, h = 6);
    anel(R1 - 2, R1 - 5, 16.5);                                                                     // saia (r18g: 16,5; a 15 sobravam 0,5 mm em cima do bocal de 12 V)
    translate([0, 0, 6]) anel(R_ROL[0] - 0.3, R_ROL[0] - 3.3, 2);                                   // centraliza o rolamento (r18f: por DENTRO do anel; antes ficava embaixo dele)
    for (y = D_ ? [-21, 12] : [-12, 12]) let(x0 = y < -15 ? 40 : 23.5) rotate(90) translate([x0, y - 1.2, 6]) cube([90 - x0, 2.4, 7.5]);   // D4: a parede do lado +x vai a x = 21
                                                                                                       // (HCl e Tris) e começa em y 40 (antes disso ela cruzaria a emenda de 60°)   // r18g: de R23,5 (antes cruzava a emenda dos setores a 60°/120° e deixava uma lasca)             // calha (2 paredes; 0,5 abaixo da base que gira), dentro do rolamento
    difference() { translate([0, 0, -2]) arco(60, 120, R1 - 2, 0.01, 2.01);                           // r18g: o setor de trás inteiro desce 2 mm (era só um reforço embaixo
                   for (a = [60, 120]) translate(pol(R1 - 26, a, -3)) cylinder(d = 26, h = 3.02, $fn = 40); }   //  do canal: o resto do setor ficava 2 mm no ar na mesa); livra os pés
    translate(pol(R1 - 7, 90, 6)) cylinder(d = 5, h = 3.5, $fn = 16);                                // pino do batente (baixo: o suporte do pino de esfera passa por cima)
    if (D_) for (a = concat(SUPFR_A, PAD_ ? SUPP_A : [])) rotate(a) translate([R1 - 2.5, -8, 0]) cube([SUPFR_R0 - 0.5 - R1 + 2.5, 16, 20]);   // D4: 2 orelhas para o suporte dos frascos externos
  }
  if (D_) furos_ins(concat(F_SUPFR, PAD_ ? F_SUPP : []), 7);                                                                    // D4: insertos (deitados) do suporte dos frascos
  for (p = PORTAS_TRAS) translate(pol(R1 - 3.5, p[0], Z_BOCAL)) rotate([0, 90, p[0]]) cylinder(d = p[1], h = 8, center = true, $fn = 32);
  if (SULCO_D) translate([0, 0, 2.8]) linear_extrude(4) difference() { hull() for (n = [0:len(O_FEIXE) - 1]) let(L = caminho_prato(n)) for (q = concat([pol(R1 - 5.5, porta_fx(n), 0)], [for (j = [2:len(L) - 1]) L[j]])) translate([q[0], q[1]]) circle(d = 4.5, $fn = 16); translate(pol(R1 - 7, 90, 0)) circle(d = 5, $fn = 16); }   // o pino do batente fica inteiro
                                                                                                   // D4b: um rebaixo só entre as pernas e as faixas (sulcos separados deixavam paredes de 0,1 mm)
  if (SULCO_D) for (n = [0:len(O_FEIXE) - 1]) let(L = caminho_prato(n)) for (j = [0:len(L) - 2])   // D4b: sulco de cada tubo no prato (fundo em z 3,1)
    hull() for (q = [L[j], L[j + 1]]) translate([q[0], q[1], z_tubo_prato(n) - O_FEIXE[n][2] / 2 - 0.6]) cylinder(d = O_FEIXE[n][2] + 0.8, h = 8, $fn = 16);
  translate([PAD_ ? -18.8 : -8.5, 92, 0]) cube([19 + (D_ ? 9.5 : 0) + (PAD_ ? 10.3 : 0), 68, 9]);   // D6: até x = −18,8 (o PTFE do padrão corre em −16,7)
                                      // (D4: até x = 20)                                                       // r18e: canal das ligações POR BAIXO do rolamento (fundo no reforço)
  for (i = [0:N_F - 1]) translate(pol(R1 - 5, ang_fr(i) + 180 / N_F, Z_TRAVA)) rotate(ang_fr(i) + 180 / N_F) {
    translate([-0.5, 0, 0]) rotate([0, 90, 0]) cylinder(d1 = 4.7, d2 = 2, h = 1.8, $fn = 20);        // encaixe do pino de esfera (r18g: 1,3 de fundo; antes deixava 0,1 mm de saia)
    translate([-0.4, 9, 0]) rotate([0, 90, 0]) cylinder(d = 4.2, h = 4, center = true, $fn = 16);     // ímã Ø4 × 2 (o reed vê a torre encaixada; r18g: 1,4 de saia por fora)
  }
  for (r = [40:30:150]) translate(pol(r, 90, 3) + [D_ ? 4.5 : 0, 0, 0]) rotate(90) par_abr(D_ ? 27 : 18, 8);                          // abraçadeiras na calha
  furos_ins(F_PRATO_ROL, 6); furos_ins(F_POSTE, 6);                                                 // r18f: 12 M3 do anel de baixo + 3 do poste
  for (f = F_ROL_BASE) translate([f[1][0], f[1][1], -3]) cylinder(d = 9, h = 12, $fn = 24);         // acesso por baixo aos 6 M3 da base (com o giro em 0)
}
module prato_fixo() {
  color(C_ESC) prato_sem_cor();
  color("#b9bec2") translate([0, 0, 6]) { anel(R_ROL[1], R_ROL[0], 3.6); translate([0, 0, 4.4]) anel(R_ROL[1], R_ROL[0], 3.6); }   // rolamento lazy susan
  for (a = [0:60:300]) color("#111") translate(pol(R1 - 26, a, -3)) cylinder(d = 24, h = 3, $fn = 40);   // pés de borracha (r18e: nenhum a 90°, onde passa o canal)
  for (p = PORTAS_TRAS) color(p[2]) translate(pol(R1 - 1, p[0], Z_BOCAL)) rotate([0, 90, p[0]]) cylinder(d = p[1] - 1, h = 4, center = true, $fn = 32);
  color(C_CASCA) poste_meio();
}
POSTE_R = D_ ? [18, 21] : [11, 15];   // poste fixo: furo e parede (D4: o Tris passa em x = 15,6)
module poste_meio() difference() {   // r18f: de cima do prato (antes entrava nele) até 0,5 abaixo da base que gira, 3 M3
  union() { translate([0, 0, 6]) cylinder(r = POSTE_R[1], h = H_GIRO - 6.5);   // termina 0,5 abaixo da base que gira (os fios dela começam ali)
            for (f = F_POSTE) let(a = atan2(f[1][1], f[1][0])) hull() for (r = [13, norm([f[1][0], f[1][1]])]) translate(pol(r, a, 6)) cylinder(d = 9, h = 3, $fn = 24); }
  translate([0, 0, -1]) cylinder(r = POSTE_R[0], h = 30);
  for (s = [-1, 1]) rotate(-90 + s * 30) translate([(POSTE_R[0] + POSTE_R[1]) / 2, 0, 10.5]) cube([6, 3.2, 1.6], center = true);   // fendas da abraçadeira (atravessam a parede)
  translate([-9.5, 4, 5.5]) cube([D_ ? 30 : 21, D_ ? 20 : 16, D_ ? 30 : 7]);
  if (PAD_) translate([-22, 4, 9]) cube([12.6, 20, 30]);   // D6: o PTFE do padrão entra em x = −16,7, z 10,8: só acima da orelha do M3 de 150° (z 6–9)
                 // r18e: entrada do feixe que vem da calha (D4: + HCl e Tris; aberta em cima: um teto de 30 mm não sai sem suporte)
  furos_passa(F_POSTE);
}

// ======================= PISO (com os trilhos das gavetas) =======================
module piso_sem_cor() difference() {
  union() {
    translate([0, 0, H_BASE]) anel(R1 - 4, 30, Z_PISO - H_BASE);
    for (j = [0:N_F - 1]) translate([0, 0, H_BASE]) arco(ang_fr(j) + AB, ang_fr(j + 1) - AB, R1, R1 - 8, Z_PISO - H_BASE);   // r18f: pé de cada coluna (antes ela apoiava só metade)
    translate([0, 0, H_BASE]) anel(34, 30, 12);                                                     // borda: gota fica no piso (R9)
    if (D_) translate([0, 0, H_BASE]) anel(X_CAUDA, X_CAUDA - 4, 12);                               // D1: batente da ponta das caudas (na r18g é a borda acima)
    for (i = [0:N_F - 1]) rotate(ang_fr(i)) {                                                       // TRILHO de cada gaveta: 2 nervuras + travessa
      for (y = [5.2, -7.6]) translate([44 + DR, y, Z_PISO - 0.01]) cube([70, 2.4, 4]);
      for (s = [-1, 1]) mirror([0, s < 0 ? 1 : 0, 0]) translate([108 + DR, 0, 0]) rotate([90, 0, 90]) linear_extrude(4) polygon(TRAV_YZ);   // a aba da cauda bate aqui: curso de 70 (r18g: por baixo a 45°)
      for (s = [-1, 1]) mirror([0, s < 0 ? 1 : 0, 0]) translate([44 + DR, 0, 0]) rotate([90, 0, 90]) linear_extrude(62) polygon(ABA_YZ);   // r18g: abas a 45° por cima da cauda (a gaveta fechada não levanta nem tomba), de x 44 (onde a nervura começa)
    }
  }
  for (k = AGITA) let(i = fr_do_canal(k)) translate(pol(R_F, ang_fr(i), H_BASE - 1)) cylinder(d = 26, h = Z_PISO - H_BASE - 1.2);   // piso fino em cima do agitador
  furos_passa(F_PISO); furos_passa(F_COL_PISO);                                                    // r18f: piso → base; coluna ← piso (por baixo)
  translate(pol(60, 90, H_BASE - 1)) cylinder(d = 26, h = 14);                                       // passagem das mangueiras de água
}
module piso() abre() color(C_CASCA) piso_sem_cor();
module vazamento_piso() color("#c9a227") translate([0, 0, H_BASE + 0.31]) for (s = [-1, 1], x = [-12:6:12]) translate([x, s * 27, 0]) cube([1.2, 11, 0.6], center = true);   // S3: pente no ponto mais baixo (fora da gola do feixe)

// ======================= COLUNAS e GAVETAS =======================
module coluna(j) let(a0 = ang_fr(j) + AB, a1 = ang_fr(j + 1) - AB) difference() {   // r18f: inserto embaixo (piso) e por dentro (orelha do ombro)
  translate([0, 0, Z_PISO]) arco(a0, a1, R1, R1 - 8, Z_OMBRO - Z_PISO);
  furos_ins([F_COL_PISO[j]]); furos_ins([F_COL_OMBRO[j]], 6.5);
}
module colunas_sem_cor() for (j = [0:N_F - 1]) coluna(j);
module colunas() abre() color(C_CASCA) colunas_sem_cor();
// gaveta i = BERÇO (frente em arco com janela, número, cor e puxador + fundo com borda que segura gota + anel do frasco +
// CAUDA entre as nervuras do piso, com aba que bate na travessa: curso de 70, não cai) + BRAÇO da tampa (peça à parte,
// 2 × M3 por baixo do berço): a tampa fica no braço, com a mangueira; o frasco desrosqueia dela.
X_BRACO = X_GAV0 - 10;
// r18g: cauda da gaveta em rabo de andorinha (chanfro de 1,8 a 45° em cima) e abas do trilho com a face de baixo a 45°:
// as abas antes eram um balanço de 2,2 mm no ar (caía na impressão e comia a folga de 0,25); agora imprimem sem suporte
CAUDA_YZ = [[-5, Z_PISO + 0.25], [5, Z_PISO + 0.25], [5, Z_PISO + 1.7], [3.2, Z_PISO + 3.5], [-3.2, Z_PISO + 3.5], [-5, Z_PISO + 1.7]];
TRAV_YZ = [[7.6, Z_PISO + 3.99], [7.6, Z_PISO + 8], [-0.01, Z_PISO + 8], [-0.01, Z_PISO + 7.06], [3.3, Z_PISO + 3.75], [5.21, Z_PISO + 1.84], [5.21, Z_PISO + 3.99]];
ABA_YZ = [[3.0, Z_PISO + 3.75], [3.3, Z_PISO + 3.75], [5.21, Z_PISO + 1.84], [5.21, Z_PISO + 5.2], [3.0, Z_PISO + 5.2]];   // 0,25 de folga na normal
module gaveta_berco(i) let(v = FR[i][2], d = d_fr(v), k = FR[i][0]) difference() {
  union() {
    intersection() { translate([0, 0, Z_PISO + 0.25]) linear_extrude(Z_OMBRO - Z_PISO - 2.25) offset(r = 1.2) offset(delta = -1.2) arco2d(-AB + 0.5, AB - 0.5, R1 - 0.5, R1 - 6);   // frente (acabamento: cantos R1,2 em planta)
                     rotate_extrude($fn = 360) polygon([[0, Z_PISO + 0.25], [R1 - 1.5, Z_PISO + 0.25], [R1 - 0.5, Z_PISO + 1.25], [R1 - 0.5, Z_OMBRO - 3], [R1 - 1.5, Z_OMBRO - 2], [0, Z_OMBRO - 2]]); }   // chanfro de 1 a 45° em cima e embaixo
    intersection() {   // fundo com borda (gota), em cunha de ±10°: perto do centro as gavetas se aproximam; aberta, a cunha só se afasta
      difference() { translate([X_BRACO, -W_GAV / 2, Z_PISO + 0.25]) cube([R1 - 6 - X_BRACO, W_GAV, 8.25]);
                     intersection() { translate([X_BRACO + 2, -W_GAV / 2 + 2, Z_PISO + 3.5]) cube([R1 - 10 - X_BRACO, W_GAV - 4, 9]); translate([2 / sin(CUNHA_G), 0, 0]) cunha(-CUNHA_G, CUNHA_G); } }   // r18g: borda de 2 também na cunha
      cunha(-CUNHA_G, CUNHA_G);
    }
    translate([R_F, 0, Z_PISO + 3.5]) anel(d / 2 + 3.5, d / 2 + 0.8, 14);                                                    // anel do frasco
    translate([X_CAUDA, 0, 0]) rotate([90, 0, 90]) linear_extrude(X_BRACO - X_CAUDA + 1) polygon(CAUDA_YZ);   // cauda (r18g: rabo de andorinha 10 × 3,25; folga de 0,2 dos lados e 0,25 em cima e embaixo)
    translate([34 + DR, -2, Z_PISO + 0.25]) cube([4, 4, 6.25]);                                                                  // aba (batente; r18f: estreita, passa entre as abas do trilho)
  }
  translate([0, 0, (Z_PISO + Z_OMBRO) / 2 + 4]) hull() { janela_nivel(R1 - 8, 12, 0.01); janela_nivel(R1 - 2, 12, 0.01); janela_nivel(R1 + 0.5, 15, 0.01); }   // janela do nível (acabamento: estádio 12 × 74 + chanfro de 1,5)
  hull() { translate([R1 + 3, 0, Z_OMBRO - 12]) scale([1, 2.1, 1]) sphere(r = 6, $fn = 48); translate([R1 + 3, 0, Z_OMBRO - 4]) scale([1, 2.1, 1]) sphere(r = 0.5, $fn = 16); }   // puxador (acabamento: concha para o dedo, não vaza)
  translate([R1 - 1.1, 0, Z_PISO + 22]) rotate([90, 0, 90]) rotulo(lab(i), 6, 1);                                         // número EMBUTIDO (0,6; a cor enche, rente)
  translate([R1 - 1.1, 0, Z_PISO + 12]) rotate([0, 90, 0]) cylinder(d = 6, h = 1, $fn = 24);                             // ponto da cor embutido
  translate([R1 - 1.1, 0, Z_PISO + 31]) rotate([90, 0, 90]) rotulo(FR[i][1], 3.5, 1);                                     // nome do reagente embutido (acabamento)
  furos_passa([for (x = [X_BRACO + 3, X_BRACO + 9]) ["", [x, 0, Z_PISO + 0.25], [0, 0, 1], 3.25, "esc"]]);                  // 2 × M3 do braço (r18f: escareado POR BAIXO)
  translate([X_BRACO - 0.25, -6.25, Z_PISO + 3.49]) cube([12.5, 12.5, 40]);                                               // r18f: lugar do braço (antes ele entrava na borda e no anel)
  if (search(k, AGITA) != []) translate([R_F, 0, Z_PISO]) cylinder(d = 26, h = 2.5);                                    // fundo fino sobre o agitador
}
module gaveta_braco(i) let(v = FR[i][2], h = h_fr(v)) difference() {
  union() {
    translate([X_BRACO, -6, Z_PISO + 3.5]) cube([12, 12, h + 3]);                                                       // braço
    translate([X_BRACO, -6, Z_PISO + 0.5 + h]) hull() { cube([12, 12, 8]); translate([R_F - X_BRACO - 14, 0, 0]) cube([6, 12, 8]); }
    translate([R_F, 0, Z_PISO + 0.5 + h]) cylinder(d = 32, h = 8);                                                       // garra da tampa (topo rente ao braço: imprime de cabeça para baixo)
    hull() { translate([X_BRACO + 6, 6, Z_PISO + 0.5 + h - 10]) cylinder(d = 8, h = 8, $fn = 24);                         // presilha da mangueira (lado do braço)
             translate([X_BRACO + 2, 1.5, Z_PISO + 0.5 + h + 2]) cube([8, 4.5, 0.01]); }                                     // r18g: mísula 45° (imprime de cabeça para baixo)
  }
  translate([X_BRACO + 6, 6, Z_PISO + h - 11]) cylinder(d = 3.6, h = 12, $fn = 16);
  translate([X_BRACO + 6, 7.4, Z_PISO + h - 11]) translate([-1.1, 0, 0]) cube([2.2, 4, 12]);                                   // fenda: a mangueira entra de pressão
  translate([R_F, 0, Z_PISO + h - 0.5]) cylinder(d = 24.6, h = 10);                                                      // a tampa (Ø24) encaixa na garra
  translate([R_F, 0, Z_PISO + h - 0.5]) translate([0, -2, 0]) cube([30, 4, 10]);                                         // fenda: a garra abre para tirar a tampa
  for (x = [X_BRACO + 3, X_BRACO + 9]) translate([x, 0, Z_PISO + 3.5 - 0.01]) m3_inserto(6);
}
module gaveta_casca(i) { gaveta_berco(i); gaveta_braco(i); }
module gaveta(i) let(v = FR[i][2], k = FR[i][0], col = FR[i][3]) rotate(ang_fr(i)) translate([abre_gav(i), 0, 0]) {   // mostrar_frascos
  color(C_CASCA) gaveta_casca(i);
  color(col) translate([R1 - 1.1, 0, Z_PISO + 22]) rotate([90, 0, 90]) rotulo(lab(i), 6, 0.6);                             // número embutido, rente à frente (troca de cor no AMS)
  color(col) translate([R1 - 1.1, 0, Z_PISO + 12]) rotate([0, 90, 0]) cylinder(d = 6, h = 0.6, $fn = 24);                // ponto da cor embutido
  color(C_ESC) translate([R1 - 1.1, 0, Z_PISO + 31]) rotate([90, 0, 90]) rotulo(FR[i][1], 3.5, 0.6);                       // nome do reagente, rente, em grafite (legível em toda cor de canal)
  if (mostrar_frascos) translate([R_F, 0, Z_PISO + 3.5]) rotate(180) frasco_reagente(v, col);
}

// ======================= CAMINHO DOS FIOS E TUBOS (rodada 18c) =======================
// FEIXE DE SERVIÇO (amostra, RO, descarte, 12 V, agitadores, vazamento): prato fixo → poste → COLUNA DO MEIO (torce aqui
// quando a torre gira) → CANALETA sob o deck → furo no deck → mangueiras de água ao cassete de trás; fios pela CHAMINÉ até a coroa.
// Tudo com pares de fendas para abraçadeira de nylon de 2,5 mm (a abraçadeira desce numa fenda e sobe na outra).
module coluna_meio() difference() {   // r18f: luva por fora da gola da base + 3 orelhas M3 na base (antes só apoiava na borda do piso)
  union() { translate([0, 0, H_BASE + 6]) cylinder(r = R_FX + 2.5, h = Z_OMBRO - 16 - H_BASE);           // tubo, de cima da gola até a canaleta (D4: R21,5)
            translate([0, 0, H_BASE]) anel(R_FX + (D_ ? 3.5 : 4.5), R_FX, 6.01);   // r18g: luva até o tampo = gola do furo do feixe (vedar com silicone)                                        // luva em volta da gola (acima do pente de vazamento)
            for (f = F_COLUNA_C) let(a = atan2(f[1][1], f[1][0])) hull() for (r = D_ ? [23, 26] : [21, 26]) translate(pol(r, a, H_BASE)) cylinder(d = D_ ? 7.5 : 8, h = 3, $fn = 24); }   // D4: até R29,75 (a borda do piso começa em R30)   // r18g: orelha Ø8 (a cabeça escareada Ø6,6 não corta mais a luva)
  translate([0, 0, H_BASE + 6 - 0.01]) cylinder(r = R_FX, h = Z_OMBRO);                           // r18e: Ø31 por dentro (3 águas + 12 V + 4 cabos)
  for (z = [H_BASE + 25 : 30 : Z_OMBRO - 20]) translate([0, 0, z]) for (a = [0, 120, 240]) rotate(a) for (s = [-1, 1]) translate([R_FX + 1.25, s * 4, 0]) cube([4, 3.2, 6], center = true);   // r18g: fendas atravessam a parede (antes ficavam fechadas dentro dela)
  furos_passa(F_COLUNA_C);
  if (PAD_) translate([-R_FX - 1.25, 0, Z_EXT]) rotate([45, 0, 0]) cube([6, 2.6, 2.6], center = true);   // D6: saída do PTFE do padrão (losango: imprime sem suporte)
}
module canaleta() rotate(A_FEIXE) difference() {   // r18e: 27 por dentro (cada ligação na sua posição, O_FEIXE/O_FIOS) e até R_SOBE
  union() { translate([0, 0, Z_OMBRO - 10]) cylinder(r = R_FX + 5.5, h = 4);                     // r18g: gola em volta do encaixe (o corte deixava lâminas finas)
            translate([-16, -13 - CAN_W, Z_OMBRO - 10]) cube([128 + DK, 30.6 + CAN_W, 10]);
            for (x = CAN_X) translate([x - 5, 17.5, Z_OMBRO - 10]) cube([10, 9, 10]); }                // r18f: 2 orelhas com inserto (M3 de cima, pelo deck)
  translate([-12, -11 - CAN_W, Z_OMBRO - 8]) cube([122 + DK, 26.6 + CAN_W, 20]);
  translate([105 + DK, 2, Z_OMBRO - 8]) cube([10, 13.6, 20]);                                       // ponta aberta: saem o 12 V e os fios
  if (D_) for (e = EXT_SOBE) if (e[0] != 30) let(o = O_FEIXE[kf(e[0])][1]) translate([sqrt(e[2] * e[2] - o * o), -o, Z_OMBRO - 11]) cylinder(d = 5, h = 4, $fn = 20);   // D4: HCl e Tris descem pelo fundo (vão por baixo do deck)
  for (x = [10 : 25 : D_ ? 110 : 85 + DK]) translate([x, 1.75 - CAN_W / 2, Z_OMBRO - 10]) par_abr(24 + CAN_W, 8);
  translate([0, 0, Z_OMBRO - 12]) cylinder(r = R_FX + 3, h = 6);                                 // encaixa na coluna
  for (x = CAN_X) translate([x, 22, Z_OMBRO - 7]) cylinder(d = 4, h = 7.1, $fn = 20);
}
module chamine() rotate(A_CHAMINE) translate([R_CHAMINE, 0, 0]) difference() {                  // r18e: 12 mm de fundo (12 V + 3 fios, cada um no seu raio)
  union() { translate([-6, -8, Z_OMBRO + 4]) cube([13.4, 16, Z_COROA - 4 - Z_OMBRO - 4]);           // até R135,4 (o ombro começa em 135,8)
            translate([-6, 7.9, Z_OMBRO + 4]) cube([13.4, 9.6, 8]); }                                  // r18f: pé com 2 insertos (M3 por baixo do deck)
  translate([-8, -6, Z_OMBRO + 2]) cube([13.6, 12, Z_COROA]);                                    // U aberto para dentro
  for (z = [Z_OMBRO + 20 : 30 : Z_COROA - 20]) translate([6.5, 0, z]) rotate([0, 90, 0]) par_abr(10, 6);   // r18f: as fendas atravessam a parede de trás (antes ficavam presas dentro dela)
  translate([-8, -9, Z_OMBRO + 3]) cube([14, 4, 9]);                                                // entrada do 12 V e dos fios (vêm pelo deck)
  for (x = CHA_X) translate([x, 12.5, Z_OMBRO + 4 - 0.01]) cylinder(d = 4, h = 7, $fn = 20);
}
module guia_saidas() difference() {                                                             // anel em cima do cilindro da câmara
  translate([0, 0, Z_SAI[0] - 3.5]) anel(R_CIL + 5, R_CIL - 9, Z_SAI[1] - Z_SAI[0] + 4);   // T161: era R_CIL − 8; a boca do escareado M3 (Ø6,9 em r 95) passava 0,45 da borda
  for (k = CANAIS_USO) if (!descarte(k)) let(cj = cj_do_canal(k)) rotate(D_ ? g_k(k) : mini_ang(cj[0], cj[1]))         // 19 sulcos (D3: 12 da T + 15 da C), cada um na altura da sua via
    translate([R_GUIA - 2, -1.9, Z_SAI[zp_k(k)] - 1.7]) cube([20, 3.8, 10]);               // (a mangueira de 3,2 entra de pressão)
  furos_passa(F_GUIA);                                                                          // r18f: 4 M3 no topo do cilindro da câmara
}
module caminhos() {
  color(C_CASCA) coluna_meio();
  color(C_CASCA) canaleta();
  color(C_PLACA) chamine();
  color(C_CASCA) guia_saidas();
}

// ======================= OMBRO, DECK =======================
module ombro_sem_cor() difference() {
  union() {
    translate([0, 0, Z_OMBRO]) difference() { cylinder(r1 = R1, r2 = R1 - 5, h = 6); translate([0, 0, -1]) cylinder(r = R2 - PAR, h = 8); }
    for (f = concat(F_DECK, F_TAMBOR_PE)) let(a = atan2(f[1][1], f[1][0])) translate([0, 0, Z_OMBRO - 8]) arco(a - mm_a(8, 135 + DC), a + mm_a(8, 135 + DC), D_ ? R1 - 8 : R2 + 2, 128 + DC, 8);   // D4: até a face de dentro das colunas (R193): a frente da gaveta começa em R195   // r18f: APOIOS do deck (só nos parafusos: as mangueiras passam entre eles)
    for (j = [0:N_F - 1]) translate([0, 0, Z_OMBRO - 20]) arco(ang_fr(j) + AB, ang_fr(j + 1) - AB, R1 - 8, R1 - 8 - T_ABA, 20.01);   // r18f: ORELHA por dentro de cada coluna
  }
  if (D_) translate([0, 0, Z_OMBRO - 0.05]) cylinder(r = R2 - PAR, h = 0.06);                        // D4: o deck (R190,4) agora passa em cima das orelhas (R188–193): 0,05 de folga
  translate([0, 0, Z_OMBRO + 3]) cylinder(r = R2 + 0.3, h = 4);                                       // degrau onde o tambor apoia (por fora; por dentro, a borda do deck)
  if (D_) for (i = [0:N_F - 1]) rotulo_cone(i) translate([0, 0, -0.45]) rotulo(lab(i), 5, 0.9);   // (0,45 de fundo: mais fundo, a borda inclinada vira lâmina na impressão)   // D4: o anel do ombro ficou com 10 mm (R191–201): o número vai na face em cone
  else for (i = [0:N_F - 1]) translate(pol((R1 + R2) / 2 + 4, ang_fr(i), Z_OMBRO + 5.4)) rotate(ang_fr(i) + 90) rotulo(lab(i), 6, 1);
  furos_ins(F_DECK); furos_ins(F_TAMBOR_PE); furos_passa(F_COL_OMBRO);
  for (f = F_COL_OMBRO) translate(f[1]) eixo(f[2]) translate([0, 0, -1]) cylinder(d = 3.4, h = f[3] + 2, $fn = 16);   // r18g: o furo sai de fato na face (deixava uma lâmina)
}
module ombro() abre() {
  color(C_CASCA) ombro_sem_cor();
  if (D_) for (i = [0:N_F - 1]) color(FR[i][3]) rotulo_cone(i, 6) cylinder(d = 3.4, h = 0.4, $fn = 24);   // D4: ponto da cor ao lado do número
  else for (i = [0:N_F - 1]) color(FR[i][3]) translate(pol((R1 + R2) / 2 - 7, ang_fr(i), Z_OMBRO + 5.5)) cylinder(d = 5, h = 0.6, $fn = 24);
}
// D4: ponto na face em cone do ombro (de R1 em Z_OMBRO a R1 − 5 em Z_OMBRO + 6), no meio dela, com o plano do texto deitado na face
// (o texto corre na tangente e o "para cima" dele sobe a rampa); t = deslocamento na tangente (mm)
module rotulo_cone(i, t = 0) rotate(ang_fr(i)) translate([R1 - 2.5, t, Z_OMBRO + 3]) rotate([0, 90 - atan(5 / 6), 0]) rotate(90) children();
PENTES = D_ ? [-167.5, -149.5, -5.5, 12.5, 71.5, 93.5, 138.5] :   // D4: escolhidos por script (longe das subidas, das minis e dos cortes do deck)
         [-147, -27, 14, 37, 59, 126, 149];   // D2: longe das subidas, das minis, dos cortes e dos insertos do deck          // r18e: pentes no deck (ângulos longe de toda subida): seguram cada arco na sua via
module pente_deck(t) rotate(t) difference() {
  translate([R_ARCO - 3.4, -3, Z_OMBRO + 3]) cube([6.8, 6, Z_VIA[len(Z_VIA) - 1] + 3.4 - Z_OMBRO - 3]);
  for (k = CANAIS_USO) if (arco_cobre(k, t)) translate([R_ARCO, 0, Z_VIA[VIA_K[k - 1]]]) rotate([90, 0, 0]) cylinder(d = 3.8, h = 10, center = true, $fn = 20);
}
module deck_sem_cor() difference() {
  union() { translate([0, 0, Z_OMBRO]) cylinder(r = R2 - PAR - 0.4, h = 4); for (t = PENTES) pente_deck(t); }
  if (D_) { for (k = CANAIS_USO) if (!agua(k)) translate(pol(R_SOBE, sobe_k(k), Z_OMBRO - 1)) cylinder(d = 6, h = 6, $fn = 20); }   // D2: um furo por canal (o HCl tem 2)
  else for (i = [0:N_F - 1]) translate(pol(R_SOBE, sobe_ang(i), Z_OMBRO - 1)) cylinder(d = 6, h = 6, $fn = 20);   // mangueiras dos frascos
  hull() for (o = [-1, 9]) translate(p_feixe(o, R_SOBE, Z_OMBRO - 1)) cylinder(d = 6, h = 6, $fn = 20);   // 3 mangueiras de água (da canaleta; D4: + Tris e HCl)
  hull() for (q = [0, 4]) let(o = q == 0 ? O_FEIXE[0][1] : O_FIOS[3]) translate(pol(R_CABO[q], ang_xy(p_feixe(o, R_CABO[q])), Z_OMBRO - 1)) cylinder(d = q == 0 ? 7 : 4, h = 6, $fn = 20);   // 12 V e fios
  translate([0, 0, Z_OMBRO - 1]) cylinder(r = 16, h = 6);                                               // r18f: era R22 (os 3 M3 da câmara passam em R22,5)
  for (t = TAMBOR_CORTE) translate([0, 0, Z_OMBRO + 3]) arco(t - mm_a(js(t) > 0 ? 4.4 : 7.4), t + mm_a(17.4), R2, 128.4 + DC, 2);   // r18f: rebaixo onde as aletas do tambor descem
  furos_passa(F_DECK); furos_passa(F_CANALETA); furos_passa(F_TRILHO); furos_passa(F_CHAMINE); furos_passa(F_CILINDRO); furos_passa(F_SUPORTE);
  for (f = F_TAMBOR_PE) translate([f[1][0], f[1][1], Z_OMBRO - 1]) cylinder(d = 3.4, h = 6, $fn = 16);
  for (c = [0:NC - 1], q = [-1, 1]) trilho_pos(c, q) translate([-0.2, -0.2, -0.01]) cube([10.4, 8.4, 1.02]);   // r18f: rebaixo do pé de cada trilho (não gira no parafuso)
}
module deck() abre() color(C_CASCA) deck_sem_cor();
module bandeja_sem_cor() if (D_) difference() {   // D3: uma bandeja só para as 2 células (lóbulo em volta de cada uma + frente até a porta)
  translate([0, 0, Z_OMBRO + 4]) difference() {
    hull() { for (c = CEL_XY) translate(c) cylinder(r = BANDEJA_R, h = 12); translate([-56, -120, 0]) cube([112, 2, 12]); }
    translate([0, 0, 2]) hull() { for (c = CEL_XY) translate(c) cylinder(r = BANDEJA_R - 3, h = 12); translate([-53, -117, 0]) cube([106, 2, 12]); }
  }
  for (f = F_SUPORTE) translate([f[1][0], f[1][1], Z_OMBRO + 3]) cylinder(d = 3.4, h = 4, $fn = 16);
} else difference() {   // r18f: FIXA no deck (a câmara aparafusa através dela); limpa-se pela porta
  translate([0, -40, Z_OMBRO + 4]) difference() {
    hull() { translate([0, 10, 0]) cylinder(r = 62, h = 12); translate([-50, -80, 0]) cube([100, 2, 12]); }
    translate([0, 0, 2]) hull() { translate([0, 10, 0]) cylinder(r = 59, h = 12); translate([-47, -77, 0]) cube([94, 2, 12]); }
  }
  for (f = F_SUPORTE) translate([f[1][0], f[1][1], Z_OMBRO + 3]) cylinder(d = 3.4, h = 4, $fn = 16);
}
BANDEJA_R = 34;   // D3: raio do lóbulo da bandeja em volta de cada célula (suporte Ø52 + 8)
module bandeja_gota() { color(C_ESC) bandeja_sem_cor(); if (!D_) color("#c9a227") translate([0, -30, Z_OMBRO + 6.2]) for (x = [-20:8:20]) translate([x, 0, 0]) cube([1.2, 40, 0.6], center = true); }

// ======================= TAMBOR DAS BOMBAS (casca + acrílico + porta) =======================
FAIXA = [Z_OMBRO + 22, Z_COROA - 18];
MONTANTES = TIPO_ == "T8" ? [-22, 20, 56, 108, 140, 164] : D_ ? [-27, 0, 51, 85, 129, 168, 207] : [-22, 20, 56, 108, 128, 164];   // D2: entre os cassetes, longe dos conectores e da chaminé   // Torre T: 128 → 140 (a junta do tambor fica em 129,8)
   // r18g: -16 → -22 e 101 → 108 (a mísula do topo batia nos cabos dos cassetes 1 e 3, que sobem a ANG_CAS + 12°)   // r18f: montantes POR DENTRO do acrílico (antes ficavam fora da peça impressa e o tambor saía em 2)
FAIXA_A = [PORTA[0] + PORTA[1] + 4, PORTA[0] + 360 - PORTA[1] - 4];   // o vão da faixa
P_A0 = PORTA[0] - PORTA[1] + 1; P_A1 = PORTA[0] + PORTA[1] - 1; P_Z0 = Z_OMBRO + 15; P_H = Z_COROA - Z_OMBRO - 28;
P_EIXO = pol(R2 - 0.5, P_A0 + 1, 0);                   // eixo vertical das dobradiças
IMA_PORTA = [[P_A1 - 1.3, Z_OMBRO + 50], [P_A1 - 1.3, Z_OMBRO + 120]];   // r18f: fecho: 2 pares de ímãs Ø4 × 2 (batente e porta), colados
// r18g: TAMBOR EM 2 ANÉIS. Parte de baixo (3 setores, com os montantes e as aletas subindo até Z_ANEL, a borda de cima da
// faixa) + ANEL DE CIMA (3 setores desencontrados dos de baixo, impressos de cabeça para baixo), preso por 11 M3 de cima nos
// topos dos montantes, das aletas e dos 2 pilares da porta. Antes, o tambor inteiro atravessava 90–110 mm no ar em cima da
// faixa e os rasgos do acrílico tinham paredes de 0,4–0,6 mm (imprimibilidade.py). O vão da faixa e o da porta agora
// terminam ABERTOS no topo da parte de baixo e na base do anel: nenhum dos dois atravessa no ar.
Z_ANEL = FAIXA[1];                                   // emenda das 2 partes
R_RASGO = [R2 - 1.0, R2 - 3.2];                      // rasgo do acrílico (2,2 para o acrílico de 2): pele de fora de 1,0
R_FRISO = R2 - PAR - 1.0;                            // friso por dentro, na altura dos rasgos: pele de dentro de 1,0
TOPO_CORTE = D_ ? [-132, -50, 25, 100, 180] : [-135, -5, 115];   // D2: 5 setores (R194)
PINO_COROA = D_ ? [40, 145] : [30, 150]; R_PINO = 136.2 + DC;   // D2: 150 → 145 (o ressalto cobria o M3 do poste da junta de 150,3) e 30 → 40              // pinos da coroa (Ø2) nos furos do anel: a coroa não gira                        // emendas do anel de cima (longe das de baixo, dos postes e da porta)
R_POSTE = 130.5 + DC;
POSTES = concat([for (a = MONTANTES) [a, R_POSTE]], D_ ? [[-54, R_POSTE]] : [[-126, R_POSTE], [-54, R_POSTE]], [for (t = TAMBOR_CORTE) [t + (D_ ? 0.45 : 0.65), 132.8 + DC]]);   // D2: 0,45 (com 0,65 o poste passava 0,06° da aleta: lâmina)   // D2: o poste da junta de −127,9 faz o papel do pilar de −126
F_ANEL = [for (p = POSTES) ["anel-tambor", pol(p[1], p[0], Z_ANEL + 4), [0, 0, -1], 4, "pan", "ins"]];
module friso(z0, z1, desce) intersection() {          // friso de dentro com o chanfro de 45° do lado que fica no ar
  rotate_extrude($fn = 240) polygon(desce ? [[R2 - PAR + 0.01, z0 - 1], [R_FRISO, z0], [R_FRISO, z1], [R2 - PAR + 0.01, z1]]
                                          : [[R2 - PAR + 0.01, z0], [R_FRISO, z0], [R_FRISO, z1], [R2 - PAR + 0.01, z1 + 1]]);
  cunha(FAIXA_A[0] - 2.5, FAIXA_A[1] + 2.5);
}
module poste_tampo(a, r_in, baixo) intersection() {    // mísula 45° no topo do poste (embaixo) ou no anel (em cima), para o M3 vertical
  rotate_extrude($fn = 240) polygon(baixo ? [[R2 - PAR + 0.1, Z_ANEL - 16], [R2 - PAR + 0.1, Z_ANEL], [126 + DC, Z_ANEL], [126 + DC, Z_ANEL - 16 + R2 - PAR + 0.1 - 126 - DC]]
                                          : [[126 + DC, Z_ANEL], [R2 - PAR + 0.1, Z_ANEL], [R2 - PAR + 0.1, Z_ANEL + 14], [126 + DC, Z_ANEL + 14 - (R2 - PAR + 0.1 - 126 - DC)]]);
  cunha(a - mm_a(5, 130 + DC), a + mm_a(5, 130 + DC));
}
module tambor_sem_cor() difference() {   // PARTE DE BAIXO (Z_OMBRO + 3 … Z_ANEL)
  union() {
    difference() {
      translate([0, 0, Z_OMBRO + 3]) anel(R2, R2 - PAR, Z_ANEL - Z_OMBRO - 3);
      translate([0, 0, FAIXA[0]]) arco(FAIXA_A[0], FAIXA_A[1], R2 + 1, R2 - PAR - 1, Z_ANEL - FAIXA[0] + 1);   // vão da faixa (aberto em cima)
      translate([0, 0, Z_OMBRO + 14]) arco(PORTA[0] - PORTA[1], PORTA[0] + PORTA[1], R2 + 1, R2 - PAR - 1, Z_ANEL);       // vão da porta (aberto em cima)
    }
    friso(FAIXA[0] - 4.2, FAIXA[0], true);
    for (a = [FAIXA_A[0] - 1, FAIXA_A[1]]) translate([0, 0, FAIXA[0] - 4.2]) arco(a - 0.6, a + 1.6, R2 - PAR + 0.01, R_FRISO, Z_ANEL - FAIXA[0] + 4.2);   // friso das ranhuras
    for (a = MONTANTES) intersection() {                                                                              // montantes por dentro do acrílico (pé a 45°)
      rotate_extrude($fn = 240) polygon([[R2 - PAR + 0.01, FAIXA[0] - 8.8], [R2 - PAR - 3.6, FAIXA[0] - 5.2], [R2 - PAR - 3.6, Z_ANEL], [R2 - PAR + 0.01, Z_ANEL]]);
      cunha(a - 1.8, a + 1.8);
    }
    for (p = POSTES) poste_tampo(p[0], p[1], true);
    for (t = TAMBOR_CORTE) {
      translate([0, 0, Z_OMBRO + 3]) arco(t - mm_a(js(t) > 0 ? 4 : 7), t + mm_a(js(t) > 0 ? 7 : 4), R2 - PAR + 0.1, 128.8 + DC, Z_ANEL - Z_OMBRO - 3);   // aletas da junta (4 + 7 mm)
      translate([0, 0, Z_OMBRO + 3]) arco(t, t + mm_a(17), R2 - PAR + 0.1, 128.8 + DC, 5);                                 // pé: M3 até a aba do ombro
    }
    hull() { translate(P_EIXO + [0, 0, Z_OMBRO + 9.5]) cylinder(d = 8, h = 4.5, $fn = 24);                             // dobradiça de baixo (r18g: com mísula a 45°:
             translate(pol(R2 - 1.6, P_A0 + 1, Z_OMBRO + 6)) cylinder(d = 2.8, h = 0.01, $fn = 24); }                    //  antes começava 3,5 mm no ar por fora)
    translate([0, 0, FAIXA[0]]) arco(P_A1 - 3, P_A1 + 1.1, R2 - 2.7, R2 - PAR - 3.2, Z_ANEL - FAIXA[0]);                // batente da porta
    hull() { translate([0, 0, FAIXA[0]]) arco(P_A1 - 3, P_A1 + 1.1, R2 - 2.7, R2 - PAR - 3.2, 1);                         // r18g: pé do batente a 45°
             translate([0, 0, FAIXA[0] - 10.5]) arco(P_A1 - 3, P_A1 + 1.1, R2 - 2.7, R2 - PAR + 0.1, 0.01); }   // (embaixo do vão da porta a parede é inteira)
  }
  translate([0, 0, FAIXA[0] - 3]) arco(FAIXA_A[0] - 1, FAIXA_A[1] + 1, R_RASGO[0], R_RASGO[1], 3.01);                    // rasgo de baixo do acrílico
  for (a = [FAIXA_A[0] - 1, FAIXA_A[1]]) translate([0, 0, FAIXA[0] - 3]) arco(a, a + 1, R_RASGO[0], R_RASGO[1], Z_ANEL);  // ranhuras das pontas
  furos_passa(F_TAMBOR); furos_ins(F_TAMBOR, 7.2); furos_passa(F_TAMBOR_PE); furos_ins(F_ANEL);
  for (m = IMA_PORTA) translate(pol(R2 - 2.7 + 0.01, m[0], m[1])) rotate(m[0]) rotate([0, -90, 0]) cylinder(d = 4.2, h = 2.1, $fn = 20);   // ímãs do batente
  translate(P_EIXO + [0, 0, Z_OMBRO + 7]) cylinder(d = 3.2, h = 7.1, $fn = 16);                      // pino de baixo
}
module tambor_anel_sem_cor() difference() {   // ANEL DE CIMA (Z_ANEL … Z_COROA): imprime de cabeça para baixo
  union() {
    translate([0, 0, Z_ANEL]) anel(R2, R2 - PAR, Z_COROA - Z_ANEL);
    friso(Z_ANEL, Z_ANEL + 4.2, false);
    for (a = [FAIXA_A[0] - 1, FAIXA_A[1]]) translate([0, 0, Z_ANEL]) arco(a - 0.6, a + 1.6, R2 - PAR + 0.01, R_FRISO, 4.2);
    for (p = POSTES) poste_tampo(p[0], p[1], false);
    translate(P_EIXO + [0, 0, Z_COROA - 12]) cylinder(d = 8, h = 12, $fn = 24);                                        // dobradiça de cima (até o topo)
    for (a = PINO_COROA) translate([0, 0, Z_ANEL]) arco(a - mm_a(3.5, 136 + DC), a + mm_a(3.5, 136 + DC), R2 - PAR + 0.01, 133.4 + DC, Z_COROA - Z_ANEL);   // ressalto do furo do pino
  }
  translate([0, 0, Z_ANEL - 1]) arco(FAIXA_A[0] - 1, FAIXA_A[1] + 1, R_RASGO[0], R_RASGO[1], 4.01);                      // rasgo de cima do acrílico
  for (a = [FAIXA_A[0] - 1, FAIXA_A[1]]) translate([0, 0, Z_ANEL - 1]) arco(a, a + 1, R_RASGO[0], R_RASGO[1], 4.01);
  translate([0, 0, Z_ANEL - 1]) arco(PORTA[0] - PORTA[1], PORTA[0] + PORTA[1], R2 + 1, R2 - PAR - 1, Z_OMBRO + 14 + Z_COROA - Z_OMBRO - 26 - Z_ANEL + 1);   // topo do vão da porta
  furos_passa(F_ANEL);
  for (f = F_ANEL) translate(f[1]) cylinder(d = 6.5, h = 12, $fn = 24);                                                  // rebaixo da cabeça (panela)
  translate(P_EIXO + [0, 0, Z_COROA - 12.01]) cylinder(d = 3.2, h = 12.1, $fn = 16);                // pino de cima (entra por cima; a coroa segura)
  for (a = PINO_COROA) translate(pol(R_PINO, a, Z_COROA - 4)) cylinder(d = 2.4, h = 4.1, $fn = 16);   // r18g: furos dos pinos da coroa (os pinos agora são da coroa)
}
module tambor_bombas() abre() {
  color(C_CASCA) { tambor_sem_cor(); tambor_anel_sem_cor(); }
  if (mostrar_acrilico) color(C_FUME) acrilico_faixa();
}
module acrilico_faixa() translate([0, 0, FAIXA[0] - 2.7]) arco(FAIXA_A[0] - 0.85, FAIXA_A[1] + 0.85, R2 - 1.2, R2 - 3.0, FAIXA[1] - FAIXA[0] + 5.4);   // ACRÍLICO fumê 2 mm curvado (pontas nas ranhuras; r18g: Ø277,6 por fora)
module porta_acrilico() translate([0, 0, P_Z0 + 4]) arco(P_A0 + 3.5, P_A1 - 3.2, R2 + 0.2, R2 - 1.8, P_H - 8);    // ACRÍLICO fumê 2 mm (colado com silicone neutro no rebaixo)
module porta_moldura() difference() {   // r18f: rebaixo por dentro (o acrílico encosta na borda de fora) + 2 dobradiças com pino Ø3
  union() {
    translate([0, 0, P_Z0]) arco(P_A0, P_A1, R2 + 1.4, R2 - 2.4, P_H);
    hull() { for (dz = [-20, 20]) translate(pol(R2 + 1.6, P_A1 - 4, P_Z0 + P_H / 2 + dz)) sphere(d = 6, $fn = 32);   // puxador (acabamento: barra redonda Ø6 × 46)
             translate(pol(R2 - 0.5, P_A1 - 4, P_Z0 + P_H / 2 - 27)) rotate(P_A1) cube([2, 6, 0.01], center = true); }   // r18g: embaixo a 45°
    for (z = [P_Z0, P_Z0 + P_H - 8]) translate(P_EIXO + [0, 0, z]) cylinder(d = 8, h = 8, $fn = 24);
  }
  translate([0, 0, P_Z0 + 6]) arco(P_A0 + 5, P_A1 - 4, R2 + 2, R2 - 3, P_H - 12);                                  // janela
  translate([0, 0, P_Z0 + 3.8]) arco(P_A0 + 3.3, P_A1 - 3.0, R2 + 0.4, R2 - 3, P_H - 7.6);                         // rebaixo do acrílico (r18g: 0,7° mais estreito do lado do ímã)
  translate(P_EIXO + [0, 0, P_Z0 - 0.01]) cylinder(d = 3.2, h = 6, $fn = 16);                                     // furo do pino (cego em cima)
  for (m = IMA_PORTA) translate(pol(R2 - 2.4 - 0.4, m[0], m[1])) rotate(m[0]) rotate([0, 90, 0]) cylinder(d = 4.2, h = 2.5, $fn = 20);   // ímãs da porta
  translate(P_EIXO + [0, 0, P_Z0 + P_H - 6]) cylinder(d = 3.2, h = 6.1, $fn = 16);                                // furo do pino de cima
}
module pinos_porta(k) translate(P_EIXO + [0, 0, k == 0 ? Z_OMBRO + 7.2 : P_Z0 + P_H - 5.8]) cylinder(d = 3, h = k == 0 ? 13.6 : 18.6, $fn = 16);   // Ø3 inox
module porta() abre() {
  if (mostrar_acrilico) color([0.06, 0.10, 0.10, 0.6]) porta_acrilico();
  color(C_CASCA) porta_moldura();
  color("#9aa3a8") for (k = [0, 1]) pinos_porta(k);   // pinos das dobradiças
}

// ======================= CASSETES, MINIS, CÂMARA =======================
SOBE_CAS = MAN * 150;   // vista de manutenção: o cassete 1 levantado para fora
TR_BL = Z_MINI[0] - 34 - (Z_OMBRO + 3);   // r18f: o pé do trilho é maciço até o fundo do cassete (o cassete apoia nele) e tem o inserto
module trilho_c() difference() { cube([10, 8, Z_COROA - Z_OMBRO - 9]); translate([1.75, -1, TR_BL]) cube([4.5, 4.3, Z_COROA]); translate([5, 4, -0.31]) cylinder(d = 4, h = 7.3, $fn = 20); }   // r18f: 0,25 de folga na placa
// r18f: o espelho vinha DEPOIS do deslocamento: o trilho espelhado ficava 8 mm ao lado, sem segurar a placa e batendo no vizinho
module trilho_pos(c, s) rotate(ANG_CAS[c]) rotate(s * ca(25.5)) translate([R_CAS - 2, 0, Z_OMBRO + 3]) mirror([0, s > 0 ? 0 : 1, 0]) translate([0, -4, 0]) children();
module trilhos_cassete(c) abre() color(C_PLACA) for (s = [-1, 1]) trilho_pos(c, s) trilho_c();
module cassete_placa(c) difference() {
  union() {
    translate([0, 0, Z_MINI[0] - 34]) arco(-ca(25), ca(25), R_CAS + 4, R_CAS, Z_MINI[1] - Z_MINI[0] + 68);
    translate([0, 0, Z_MINI[1] + 34 - 0.01]) intersection() { arco(-ca(6), ca(6), R_CAS + 4, R_CAS - 6, 12); translate([R_CAS - 10, -10, 0]) cube([20, 20, 12]); }   // alça (até 4 mm abaixo do piso da coroa)
    translate([0, 0, Z_MINI[1] + 34 - 6.5]) intersection() { hull() { translate([0, 0, 6.5]) arco(-ca(6), ca(6), R_CAS + 1, R_CAS - 6, 0.01); arco(-ca(6), ca(6), R_CAS + 1, R_CAS - 0.5, 0.01); }
                                                            translate([R_CAS - 10, -10, 0]) cube([20, 20, 7]); }                                        // r18g: mísula 45° da alça
    rotate(A_CON) hull() { translate([R_CAS + 3.9, -6, Z_MINI[1] + 22]) cube([3, 12, 10]); translate([R_CAS + 3.4, -6, Z_MINI[1] + 18.5]) cube([0.1, 12, 0.01]); }   // r18g: com mísula                                         // apoio do conector
  }
  translate([0, 0, Z_MINI[1] + 37]) intersection() { arco(-ca(3.5), ca(3.5), R_CAS + 5, R_CAS - 7, 6); translate([R_CAS - 10, -8, 0]) cube([20, 16, 6]); }   // vão do dedo
  for (j = [0:3]) rotate(ang_fio(j)) translate([R_CAS - 1, -4, mini_z(j) - 4]) cube([6, 8, 8]);                          // passagem dos 2 fios (ponta do motor)
  for (j = [0:3]) rotate(ang_fio(j)) translate([R_CAS + 2, 0, mini_z(j) + 12]) rotate([0, 90, 0]) rotate([0, 0, 90]) par_abr(8, 8);   // chicote: abraçadeira acima de cada passagem
}
module cassete(c) abre() rotate(ANG_CAS[c]) translate([0, 0, ANG_CAS[c] == 31 ? SOBE_CAS : 0]) {
  color(C_PLACA) cassete_placa(c);
  color(C_LUZ) translate([0, 0, Z_MINI[1] + 18]) arco(-ca(24), ca(24), R_CAS + 4.2, R_CAS + 3.4, 2);
  color("#f2f2f2") rotate(A_CON) translate([R_CAS + 6.9, -10, Z_MINI[1] + 24]) cube([6, 20, 7]);                         // CONECTOR do cassete: JST XH 8 vias (4 minis × 2 fios)
  if (mostrar_mangueiras) chicote_cassete();
  for (j = [0:3]) color("#f5f5f0") {                                                                                     // engates rápidos (Luer)
    translate(pol(R_CAS - 5.85, t_mini(j) / R_CAS * 180 / PI, mini_z(j) - 20)) cylinder(d = 5, h = 6, center = true, $fn = 16);
    translate(pol(R_CAS - 5.85, t_mini(j) / R_CAS * 180 / PI, mini_z(j) + 20)) cylinder(d = 5, h = 6, center = true, $fn = 16);
  }
  if (mostrar_minis) for (j = [0:3]) rotate(t_mini(j) / R_CAS * 180 / PI) translate([R_CAS, 0, mini_z(j)]) rotate([0, 0, -90]) mini8();
}
// CHICOTE do cassete: cada mini tem 2 fios (vermelho +, preto −) que saem na ponta do motor, atravessam a placa e sobem pela
// face de fora, presos por abraçadeira, até o conector de 8 vias. Corrente da mini: ~40 mA → fio 26 AWG.
// r18e: cada fio tem a sua via (sobe no ângulo da sua mini, anda num arco na sua altura, sobe ao seu pino) e nenhum cruza:
// a ordem dos pinos segue a ordem das minis na placa → pinos 1–2 mini 1, 3–4 mini 3, 5–6 mini 2, 7–8 mini 4 (ímpar = +).
function m_pino(j) = [0, 2, 1, 3][j];                                    // posição da mini j no conector
function pino_xy(p, z) = let(y = (p - 3.5) * 2.5, r = R_CAS + 9.9) [r * cos(A_CON) - y * sin(A_CON), r * sin(A_CON) + y * cos(A_CON), z];
module chicote_cassete() for (j = [0:3]) let(fa = ang_fio(j), z = mini_z(j), m = m_pino(j), zm = Z_MINI[1] + 15 + 1.9 * (3 - m)) for (q = [0, 1])   // r18f: passo 1,9
  let(rw = R_CAS + 6 + 1.9 * (1 - q), pin = pino_xy(2 * m + q, Z_MINI[1] + 24), z0 = z - 1 + 2 * q)
  color(["#c0392b", "#111"][q]) mangueira(concat([pol(R_CAS + 4.5, fa, z0), pol(rw, fa, z0)], arco_pts(rw, fa, ang_xy(pin), zm), [pin]), 1.0);
function saida(c, j) = pol(R_CAS - 5.85, mini_ang(c, j), mini_z(j) + 23);
function entrada(c, j) = pol(R_CAS - 5.85, mini_ang(c, j), mini_z(j) - 23);
function cj_do_canal(k) = [for (c = [0:NC - 1], j = [0:3]) if (CAS_K[c][j] == k) [c, j]][0];
// onde a mangueira de ENTRADA do canal k sobe pelo deck (ponto xy e ângulo)
function sobe_k(k) = ext(k) ? ext_sobe(k)[1] : let(v = D_ ? [for (x = SOBE_HCL) if (x[0] == k) x[1]] : []) len(v) ? v[0] : sobe_ang(fr_do_canal(k));   // ângulo de subida do canal k
function sobe_xy(k) = agua(k) ? p_feixe(O_FEIXE[kf(k)][1], R_SOBE) : pol(R_SOBE, sobe_k(k), 0);
function arco_k(k) = let(cj = cj_do_canal(k)) via_fim(ang_xy(sobe_xy(k)), mini_ang(cj[0], cj[1]));
function arco_cobre(k, t) = let(A = arco_k(k), lo = min(A), hi = max(A)) len([for (d = [-360, 0, 360]) if (t + d >= lo && t + d <= hi) 1]) > 0;
// ENTRADA: sobe no ponto S até a sua via → arco R_ARCO → para dentro (R_IN) no ângulo da mini → sobe por dentro das cabeças → engate
function via_entrada(k) = let(cj = cj_do_canal(k), a = mini_ang(cj[0], cj[1]), e = entrada(cj[0], cj[1]), S = sobe_xy(k), zl = Z_VIA[VIA_K[k - 1]], A = arco_k(k))
  concat([[S[0], S[1], zl]], arco_pts(R_ARCO, A[0], A[1], zl), [pol(R_IN, a, zl), pol(R_IN, a, e[2] - 10), pol(R_CAS - 5.85, a, e[2] - 4), e]);
// SAÍDA: sobe por dentro → via da porta (par/ímpar) → radial pelo anel-guia → porta do bloco de bicos (de cima)
// D4c: a saída do 12 (mini no K3, a 5,6°, lado da T) vai à célula C por BAIXO das saídas da T: sobe por dentro até z 309,5 (abaixo
// das vias de saída, acima do topo das minis e fora do cilindro da câmara, que acaba em 311,5), anda num arco em R128 até 95°, sobe à
// sua via e entra no 1º sulco da C (100°). Assim ela não cruza nenhuma saída da T na mesma altura.
Z_12 = Z_SAI[0] - 5.5;  R_12 = 128;  A_12 = 95;
// D6: a saída 30 (padrão; mini no K8 a 25,8°, lado da T) vai à C pelo mesmo caminho, num arco POR FORA do do 12 (R132, a mesma
// altura): entra de R_IN a R132 sem cruzar o arco do 12 (R128), passa por fora da subida dele em 95° e sobe em 99° à sua via (a de cima).
R_30 = 132;  A_30 = 99;
function via_saida(k) = D_ && (k == 12 || (PAD_ && k == 30)) ? let(cj = cj_do_canal(k), a = mini_ang(cj[0], cj[1]), s = saida(cj[0], cj[1]), zl = Z_SAI[zp_k(k)], pa = pa_k(k), c = cel_k(k),
                                                         rr = k == 30 ? R_30 : R_12, aa = k == 30 ? A_30 : A_12)
    concat([s, s + [0, 0, 4], pol(R_IN, a, s[2] + 12), pol(R_IN, a, Z_12), pol(rr, a, Z_12)], arco_pts(rr, a, aa, Z_12),
           [pol(rr, aa, zl), pol(R_GUIA + 20, g_k(k), zl), pol(R_GUIA, g_k(k), zl), cel_pt(c, 24, pa, zl), cel_pt(c, 19, pa, zl - 2.5), cel_pt(c, 19, pa, Z_BLOCO)])
  : let(cj = cj_do_canal(k), a = mini_ang(cj[0], cj[1]), s = saida(cj[0], cj[1]), zl = Z_SAI[zp_k(k)], pa = pa_k(k), c = D_ ? cel_k(k) : 0)
  D_ ? [s, s + [0, 0, 4], pol(R_IN, a, s[2] + 12), pol(R_IN, a, zl), pol(R_GUIA + 20, g_k(k), zl), pol(R_GUIA, g_k(k), zl),          // D3: do sulco vai ao bloco
        cel_pt(c, 24, pa, zl), cel_pt(c, 19, pa, zl - 2.5), cel_pt(c, 19, pa, Z_BLOCO)]                                              // da SUA célula
     : [s, s + [0, 0, 4], pol(R_IN, a, s[2] + 12), pol(R_IN, a, zl), pol(R_GUIA, a, zl), pol(24, pa, zl), pol(19, pa, zl - 2.5), pol(19, pa, Z_BLOCO)];   // D2: o sulco do anel-guia fica em g_k (não no ângulo da mini)
// DESCARTE (canal 3): o tubo de sucção desce pelo furo do centro do bloco até o fundo do frasco e vai à SAÍDA (de cima) da mini 3;
// a ENTRADA (de baixo) dela vai ao descarte. A mini 3 gira ao contrário (fios trocados no conector: pino 3 = −, 4 = +).
function via_succao(k = 3) = let(cj = cj_do_canal(k), a = mini_ang(cj[0], cj[1]), s = saida(cj[0], cj[1]), f = [for (x = SUCCAO) if (x[0] == k) x[1]][0],
                                 w = !D_ ? [-12, 4] : k == 3 ? [6, 4] : [-9, 4])   // D2: cada sucção passa do seu lado da sonda de pH (0; 7,2)
  D_ ? let(q = succao_xy(k)) [[q[0], q[1], Z_CAM + 7], [q[0], q[1], Z_DESC], pol(R_GUIA, a, Z_DESC), pol(R_IN, a, Z_DESC), pol(R_IN, a, s[2] + 12), s + [0, 0, 4], s]   // D3: 1 sucção por célula
     : [[f[0], f[1], Z_CAM + 7], [f[0], f[1], Z_DESC], [w[0], w[1], Z_DESC], pol(R_GUIA, a, Z_DESC), pol(R_IN, a, Z_DESC), pol(R_IN, a, s[2] + 12), s + [0, 0, 4], s];
module mangueiras() if (D_) mangueiras_d(); else
  for (c = [0:NC - 1], j = [0:3]) if (!(MAN == 1 && c == 1) && (CAS_K[c][j] <= 3 || !is_undef(fr_do_canal(CAS_K[c][j])))) {   // mini de reserva (sem frasco) não tem mangueira
    k = CAS_K[c][j]; i = k <= 3 ? -1 : fr_do_canal(k);
    col = i < 0 ? O_FEIXE[k][3] : FR[i][3];
    mangueira(k == 3 ? via_succao() : via_saida(k), k == 3 ? 2.74 : 3.2, col);   // sucção: PVC 1,02 × 2,74 (o furo do bloco)
    if (i >= 0) {
      af = ang_fr(i); zt = Z_PISO + 3.5 + h_fr(FR[i][2]) + 12; o = abre_gav(i); sf = sobe_fr(i);
      laco = [pol(R_F + o, af, zt), pol(R_F + o, af, zt + 8), pol(132, af, Z_OMBRO - 8), pol(118, af + 4, Z_OMBRO - 14)];   // folga em laço (a gaveta anda 70)
      baixo = is_undef(sf) ? [] : arco_pts(100, af, af + n180(sf[1] - af), sf[2]);                     // frascos da frente: por baixo do deck até fora da bandeja
      mangueira(concat(laco, baixo, [pol(R_SOBE, sobe_ang(i), Z_OMBRO - 6)], via_entrada(k)), 3.2, col);
    } else {                                                                            // água: coluna do meio → canaleta → deck → mini
      o = O_FEIXE[k][1];
      mangueira(concat([p_feixe(o), p_feixe(o, 0, Z_CANAL), p_feixe(o, R_SOBE, Z_CANAL)], via_entrada(k)), 3.2, col);
    }
  }
// D2: 29 canais. Água: o tronco sobe pelo feixe e se divide num Y no começo do arco: um ramo para a célula T (K1, 1–3) e um
// para a C (K4, 13–15), na mesma via e em sentidos opostos. HCl: 1 frasco, laço até embaixo do deck, Y, e 2 subidas (canais 4 e 12).
module y_conector(p) color("#f5f5f0") translate(p) cylinder(d = 5, h = 7, center = true, $fn = 16);   // Y de engate rápido (só visual)
module mangueiras_d() {
  for (c = [0:NC - 1], j = [0:3]) let(k = CAS_K[c][j]) if (!(MAN == 1 && c == 1) && (feixe_k(k) || _tem_frasco(k))) {   // reserva: sem mangueira
    i = feixe_k(k) ? -1 : fr_do_canal(k);
    col = i < 0 ? O_FEIXE[kf(k)][3] : FR[i][3];
    mangueira(descarte(k) ? via_succao(k) : via_saida(k), descarte(k) ? 2.74 : 3.2, col);
    ve = via_entrada(k);
    if (i >= 0) {
      af = ang_fr(i); zt = Z_PISO + 3.5 + h_fr(FR[i][2]) + 12; o = abre_gav(i); sf = sobe_fr(i);
      laco = [pol(R_F + o, af, zt), pol(R_F + o, af, zt + 8), pol(R_SOBE + 26, af, Z_OMBRO - 8), pol(R_SOBE + 12, af, Z_OMBRO - 14)];
      baixo = is_undef(sf) ? [] : arco_pts(R_BAIXO, af, af + n180(sf[1] - af), sf[2]);
      sobe = concat([pol(R_SOBE, sobe_k(k), Z_OMBRO - 6)], ve);
      if (len(FR[i]) > 4) {                                                               // HCl: tronco (só uma vez) + ramo
        if (k == FR[i][0]) { mangueira(laco, 3.2, col); y_conector(laco[3]); }
        mangueira(concat([laco[3]], sobe), 3.2, col);
      } else mangueira(concat(laco, baixo, sobe), 3.2, col);
    } else if (ext(k)) {                                                                 // D4: HCl e Tris dos frascos externos (pelo feixe)
      o = O_FEIXE[kf(k)][1]; e = ext_sobe(k); xr = sqrt(e[2] * e[2] - o * o); a0 = ang_xy(p_feixe(o, xr));
      tronco = concat([p_feixe(o), p_feixe(o, 0, Z_CANAL), p_feixe(o, xr, Z_CANAL)], arco_pts(e[2], a0, e[1], Z_EXT), [pol(R_SOBE, e[1], Z_OMBRO - 6)]);   // canaleta → desce pelo fundo → arco por baixo do deck → sobe
      if (k == 30) mangueira(concat([p_feixe(o), p_feixe(o, 0, Z_EXT - 4), p_feixe(o - 1.3, 0, Z_EXT), pol(R_FX + 6, 180, Z_EXT), pol(R_PAD, 180, Z_EXT)],   // D6: padrão (PTFE 1/16")
                                 arco_pts(R_PAD, 180, e[1], Z_EXT), [pol(R_SOBE, e[1], Z_OMBRO - 6)], ve), 1.6, col);   // sai da coluna em 180°, arco por baixo da canaleta
      else if (k == 29) mangueira(concat(tronco, ve), 3.2, col);                                  // Tris: um tubo só até a mini 29
      else {                                                                                 // HCl: tronco até o começo do arco, Y, e 2 ramos (como a água)
        if (k == 4) { mangueira(concat(tronco, [ve[0], ve[1]]), 3.2, col); y_conector(ve[1]); }
        mangueira([for (n = [1:len(ve) - 1]) ve[n]], 3.2, col);
      }
    } else {
      o = O_FEIXE[kf(k)][1];
      if (k <= 3) { mangueira(concat([p_feixe(o), p_feixe(o, 0, Z_CANAL), p_feixe(o, R_SOBE, Z_CANAL)], [ve[0], ve[1]]), 3.2, col); y_conector(ve[1]); }
      mangueira([for (n = [1:len(ve) - 1]) ve[n]], 3.2, col);                               // ramo: do Y até a mini
    }
  }
}
// 12 V e fios de serviço: coluna → canaleta (lado a lado com a água) → saem pela ponta dela → sobem pelo deck em raios diferentes →
// arco por cima do deck (fora dos trilhos) → sobem juntos na chaminé até a coroa. Cada um no seu raio: nada cruza.
function via_cabo(o, r, d) = let(z = Z_CANAL, q = p_feixe(o, sqrt(r * r - o * o)), a = ang_xy(q), za = Z_OMBRO + 4 + d / 2 + 0.5)   // r18f: corre paralelo até o raio r
  concat([p_feixe(o), p_feixe(o, 0, z), p_feixe(o, 100, z), [q[0], q[1], z]], arco_pts(r, a, A_CHAMINE, za), [pol(r, A_CHAMINE, Z_COROA - 4)]);
module cabo_12v() mangueira(via_cabo(O_FEIXE[0][1], R_CABO[0], 5), 5, "#1b1b1b");
// agitadores dos frascos: do bolso na base, por dentro da base oca (entre 2 nervuras, z 4), até o furo do centro (r18e)
A_AG = TIPO_ == "T8" ? [[3, 67.5, [[-13.5, 7]]]]                        // Torre T: só o agitador do Ca 2 (gaveta 3, a 67,5°)
  : D_ ? [[3, -30, [[0, -12], [-11.5, -7]], [[160, -27], [128, -27], [100, -30]]],   // D4: Ca 2 (gaveta 3, −27°) desce a −27° até R128 (passa a 7,6 mm
         [10, 105, [[-14, 10]], [[160, 99], [140, 105]]]]                                    // da torre do inserto do rolamento, R145 a 330°) e vai a −30° entre as nervuras; NO3 B (gaveta 10, 99°) vai a 105°
  : [[3, -15, [[0, -12], [-11.5, -7]]], [7, 75, [[-14, 10]]]];   // [frasco, ângulo do caminho na base, desvios no centro]
function via_agitador(n) = let(i = A_AG[n][0], m = A_AG[n][1], o = O_FIOS[2 + n], P = p_feixe(o))
  concat(D_ ? concat([pol(R_F - 9, ang_fr(i), 11)], [for (q = A_AG[n][3]) pol(q[0], q[1], 11)], [pol(24, m, 11)])
            : [pol(R_F - 9, ang_fr(i), 11), pol(130, ang_fr(i), 11), pol(122, m, 11), pol(24, m, 11)], [for (d = A_AG[n][2]) [d[0], d[1], 11]], [[P[0], P[1], 11]]);   // z 11: acima do poste fixo
module fios_servico() for (q = [0:1 + len(A_AG)]) let(v = via_cabo(O_FIOS[q], R_CABO[q + 1], 1.4))
  mangueira(q < 2 ? v : concat(via_agitador(q - 2), [for (x = [1:len(v) - 1]) v[x]]), 1.4, ["#7f8c8d", "#2980b9", "#e67e22", "#d35400"][q]);   // vazamento, reed, agitadores
YT_D = [162, 169, 174, 169, 164, 159, 157];   // D6: + padrão (−16,7)   // D4: y onde cada ligação do feixe (O_FEIXE) chega à sua faixa: quanto mais longe do meio, mais baixo
                                         // (assim a perna de um não passa por cima da faixa do vizinho; com 6 ligações as diagonais ficavam a −1,7 mm)
function zp_fx(n) = n == 6 ? 10.8 : 9;   // D6: o padrão passa por cima da orelha do M3 do poste em 150° (z 6–9)
module feixe_fixo() {   // no prato fixo: bocais de trás → calha → poste (não gira); a mesma ordem lateral do feixe da torre
  for (n = [0:len(O_FEIXE) - 1]) let(a = porta_fx(n), P = p_feixe(O_FEIXE[n][1]))
    let(yt = abs(a - 90) > 10 ? 156 : 162)                                                         // passa POR BAIXO do rolamento (R105–150)
    mangueira(concat(n >= 4 ? curva(via_frx(n - 4)) : [], [pol(R1 - 3, a, z_tubo_prato(n)), pol(R1 - 10, a, z_tubo_prato(n))], D_ ? [[P[0], YT_D[n], z_tubo_prato(n)]] : [], [[P[0], yt, z_tubo_prato(n)], [P[0], 151.5, 2.8], [P[0], 101, 2.8], [P[0], 94, zp_fx(n)], [P[0], P[1], zp_fx(n)], [P[0], P[1], H_GIRO]]), O_FEIXE[n][2], O_FEIXE[n][3]);
}
// ======================= D4: FRASCOS EXTERNOS (HCl e Tris) no prato fixo =======================
// O HCl (limpeza das 2 células, ~160 mL/mês) e o Tris (calibração do pH da T, ~40 mL/mês) não cabem 30 dias numa gaveta de 60 mL
// (autoreeflab/docs/10_consumo_autonomia.md). Cada um fica num frasco de 1 L de PEAD, em pé, num SUPORTE impresso (PETG) preso ao
// prato fixo (a parte que NÃO gira) por 2 M3 deitados em insertos de 2 orelhas do prato. Frasco: Nalgene 2002-0032 (Thermo Fisher),
// boca estreita, PEAD, 1000 mL: Ø91 × 216 mm, gargalo Ø27 por dentro, tampa 38-430 (medidas do fabricante). ESTIMADO (sem desenho):
// ombro de z 160 a 188, gargalo Ø38 até 201, tampa Ø41 × 15, parede 1,2. Tampa com 2 furos: o tubo de sucção desce até o fundo e o
// respiro (Ø2) deixa entrar ar. O tubo sobe da tampa, vai por cima até a frente do seu bocal, desce num pente do suporte e entra
// pelo bocal de trás (70° HCl, 63° Tris) → calha → poste → coluna do meio → canaleta → deck (feixe_fixo + mangueiras_d).
// Os frascos ficam FORA de tudo o que gira (R ≥ 216; a torre vai até R203): o giro de ±172° não bate (validar_juntas.py, teste GIRO).
FRX_D = 91; FRX_H = 216; FRX_TOPO = [160, 188, 201];          // Nalgene 2002-0032: corpo, ombro, gargalo (ESTIMADO), topo da tampa = 216
FRX_A = concat([66, 36], PAD_ ? [138] : []); FRX_R = 270;     // centro dos frascos: HCl (66°) e Tris (36°); D6: padrão (138°, R258, atrás à esquerda)
// D6: cada frasco = [Ø, altura com a tampa, [fim do corpo, fim do ombro, topo do gargalo], Ø da tampa, raio do gargalo, raio do centro]
// 500 mL: Nalgene 2002-0016 (PEAD, boca estreita): Ø73 × 170, gargalo Ø21 por dentro, tampa de 28 mm (página do produto na Thermo
// Fisher); ombro, gargalo e tampa ESTIMADOS.
FRXS = [[FRX_D, FRX_H, FRX_TOPO, 41, 19, FRX_R], [FRX_D, FRX_H, FRX_TOPO, 41, 19, FRX_R], [73, 170, [128, 150, 163], 31, 13, 258]];
SUPP_A = [125, 151];                                          // D6: M3 do suporte do padrão (13° do frasco: a chave passa; fora da emenda de 120° do prato)
SUPFR_A = [22, 51]; SUPFR_R0 = 206.5; SUPFR_E = 6;            // M3 do suporte (fora dos frascos: a chave de Ø24 passa), face de dentro e espessura da parede
SUPFR_Z = [-3, 1];                                            // placa do suporte: no chão da mesa (os pés do prato têm 3 mm), topo em z 1
COPO = [FRX_D / 2 + 0.4, FRX_D / 2 + 2.9, 40];                // copo de cada frasco: raio de dentro, de fora, altura
F_SUPFR = [for (a = SUPFR_A) ["suporte-prato", pol(SUPFR_R0 + SUPFR_E, a, 15), [-cos(a), -sin(a), 0], SUPFR_E, "esc", "ins"]];   // MUNDO
F_SUPP = [for (a = SUPP_A) ["suporte-prato", pol(SUPFR_R0 + SUPFR_E, a, 15), [-cos(a), -sin(a), 0], SUPFR_E, "esc", "ins"]];   // MUNDO (D6)
FRX_TUBO = [[7, 0], [-8, 0]];                                 // furos da tampa (coordenadas do frasco): sucção e respiro
FRX_ZH = [236, 244, 190];                                        // altura da volta de cada tubo (por cima dos 2 frascos, cada um na sua)
R_DESCE = 216;                                                // os tubos descem a R216 (num pente do suporte) e entram no bocal
function frx_xy(c) = pol(FRXS[c][5], FRX_A[c], 0);
function copo(c) = [FRXS[c][0] / 2 + 0.4, FRXS[c][0] / 2 + 2.9, 40];   // D6: copo de cada frasco
function _bz(a, b, c, n = 6) = [for (k = [1:n - 1]) let(t = k / n) (1 - t) * (1 - t) * a + 2 * (1 - t) * t * b + t * t * c];
function curva(P, r = 16) = len(P) < 3 ? P : concat([P[0]], [for (i = [1:len(P) - 2]) let(u = (P[i] - P[i - 1]) / norm(P[i] - P[i - 1]),
  v = (P[i + 1] - P[i]) / norm(P[i + 1] - P[i]), t = min(r, norm(P[i] - P[i - 1]) / 2, norm(P[i + 1] - P[i]) / 2))
  each concat([P[i] - u * t], _bz(P[i] - u * t, P[i], P[i] + v * t), [P[i] + v * t])], [P[len(P) - 1]]);   // acabamento: dobras com raio (tubo flexível de verdade)
function via_frx(c) = let(q = frx_xy(c) + [FRX_TUBO[0][0] * cos(FRX_A[c]), FRX_TUBO[0][0] * sin(FRX_A[c]), 0], a = PORTAS_TRAS[4 + c][0], zh = FRX_ZH[c])
  [[q[0], q[1], SUPFR_Z[1] + 4], [q[0], q[1], zh - 8], [q[0], q[1], zh], pol(R_DESCE, a, zh), pol(R_DESCE, a, 16), pol(R_DESCE - 4, a, 10), pol(SUPFR_R0 - 2, a, z_tubo_prato(4 + c))];
module frasco_externo(c, liq = false, parte = "tudo") translate(frx_xy(c) + [0, 0, SUPFR_Z[1]]) rotate(FRX_A[c]) {
  // Nalgene 2002-0032 / 2002-0016 (comprados; forma de vitrine, medidas do fabricante onde há, o resto ESTIMADO): corpo com fundo de
  // raio 6, ombro curvo, gargalo com 2 voltas de rosca, tampa com 30 estrias (D6: medidas de cada frasco em FRXS)
  F = FRXS[c]; R = F[0] / 2; H = F[1]; T = F[2]; dc = F[3]; Rg = F[4];
  perfil = concat([[0, 0]], [for (k = [0:8]) let(t = -90 + 90 * k / 8) [R - 6 + 6 * cos(t), 6 + 6 * sin(t)]],
                  [for (k = [0:16]) let(t = k / 16) [R - (R - Rg) * (1 - cos(90 * t)), T[0] + (T[1] - T[0]) * sin(90 * t)]],
                  [[Rg, T[2]], [Rg - 1.6, T[2]], [Rg - 1.6, T[1] - 2], [R - 1.2, T[0] - 1], [R - 1.2, 6], [R - 7, 1.2], [0, 1.2]]);
  if (parte != "tampa") {
    rotate_extrude($fn = 128) polygon(perfil);                                                            // frasco oco (parede 1,2)
    for (z = [T[1] + 3, T[1] + 7]) translate([0, 0, z]) rotate_extrude($fn = 64) translate([Rg, 0]) circle(r = 0.7, $fn = 12);   // rosca (2 voltas, só vitrine)
  }
  if (parte != "corpo") difference() {                                                              // tampa (ESTIMADO) com 2 furos
    union() { translate([0, 0, T[2] - 12]) difference() { cylinder(d = dc, h = H - T[2] + 12, $fn = 64); translate([0, 0, -1]) cylinder(d = dc - 3.4, h = 13, $fn = 48); }
              for (k = [0:29]) rotate(k * 12) translate([dc / 2, 0, T[2] - 10]) cylinder(d = 1.2, h = H - T[2] + 8, $fn = 8); }   // estrias
    translate([0, 0, H - 0.6]) difference() { cylinder(d = dc - 3, h = 1); cylinder(d = dc - 7, h = 1); }   // degrau do topo
    translate([FRX_TUBO[0][0], FRX_TUBO[0][1], T[2]]) cylinder(d = c == 2 ? 2 : 3.6, h = 30, $fn = 16);   // D6: o PTFE 1/16" passa num furo de Ø2
    translate([FRX_TUBO[1][0], FRX_TUBO[1][1], T[2]]) cylinder(d = 2, h = 30, $fn = 12);
  }
  if (c == 2 && parte != "corpo") color("#f5f5f0") translate([FRX_TUBO[1][0], FRX_TUBO[1][1], H]) { cylinder(d = 2, h = 6, $fn = 12); translate([0, 0, 6]) cylinder(d = 25, h = 9, $fn = 48); }   // D6: filtro de seringa PTFE 0,2 µm no respiro
}
module frasco_liquido(c) translate(frx_xy(c) + [0, 0, SUPFR_Z[1] + 1.3]) cylinder(r = FRXS[c][0] / 2 - 1.5, h = c == 2 ? 95 : 120, $fn = 64);   // líquido (só visual; fora do color() do frasco, senão herda a cor dele)
module suporte_frascos() difference() {   // PETG, 1 peça: placa no chão, parede contra as 2 orelhas do prato, 2 copos e 2 pentes dos tubos
  union() {
    translate([0, 0, SUPFR_Z[0]]) linear_extrude(SUPFR_Z[1] - SUPFR_Z[0]) hull() {                   // placa
      for (c = [0:1]) translate(frx_xy(c)) circle(r = COPO[1], $fn = 96);
      for (a = [SUPFR_A[0] - 4, SUPFR_A[1] + 4]) translate(pol(SUPFR_R0, a, 0)) square(1, center = true);
      for (c = [0:1]) let(a = PORTAS_TRAS[4 + c][0]) translate(pol(R_DESCE + 2, a, 0)) circle(r = 7, $fn = 24);
    }
    translate([0, 0, SUPFR_Z[0]]) arco(SUPFR_A[0] - 4, SUPFR_A[1] + 4, SUPFR_R0 + SUPFR_E, SUPFR_R0, 22 - SUPFR_Z[0]);   // parede (encosta nas orelhas)
    for (c = [0:1]) translate(frx_xy(c) + [0, 0, SUPFR_Z[1] - 0.01]) anel(COPO[1], COPO[0], COPO[2]);   // copo do frasco
    for (c = [0:1]) let(a = PORTAS_TRAS[4 + c][0]) rotate(a) translate([R_DESCE - 3, -5, SUPFR_Z[1] - 0.01]) cube([8, 10, 30]);   // pente do tubo
  }
  furos_passa(F_SUPFR);
  translate([0, 0, SUPFR_Z[0] - 1]) cylinder(r = SUPFR_R0, h = 60, $fn = 360);                      // a placa começa na parede (o prato e as orelhas ficam por dentro)
  for (c = [0:1]) let(a = PORTAS_TRAS[4 + c][0]) rotate(a) translate([R_DESCE - 4, -1.7, 8]) cube([6, 3.4, 40]);   // fenda do tubo (aberta para dentro: entra de pressão)
}
// D6: SUPORTE DO PADRÃO (PETG, 1 peça, atrás à esquerda): o 3º frasco não cabe no suporte de 2 (com 3 copos ele passaria de 256 mm) e o
// bocal do padrão fica em 114° (o PTFE corre em x = −16,7, do lado dos fios: na ordem do feixe, o maior ângulo). Placa no chão, parede
// contra 2 orelhas novas do prato (M3 deitados em 125° e 151°), 1 copo (Ø73,8 por dentro) e 1 pente com fenda de 1,8 para o PTFE.
module suporte_padrao() let(c = 2, a = PORTAS_TRAS[6][0]) difference() {
  union() {
    translate([0, 0, SUPFR_Z[0]]) linear_extrude(SUPFR_Z[1] - SUPFR_Z[0]) hull() {                   // placa
      translate(frx_xy(c)) circle(r = copo(c)[1], $fn = 96);
      for (b = [SUPP_A[0] - 4, SUPP_A[1] + 4]) translate(pol(SUPFR_R0, b, 0)) square(1, center = true);
      translate(pol(R_DESCE + 2, a, 0)) circle(r = 7, $fn = 24);
    }
    translate([0, 0, SUPFR_Z[0]]) arco(SUPP_A[0] - 4, SUPP_A[1] + 4, SUPFR_R0 + SUPFR_E, SUPFR_R0, 22 - SUPFR_Z[0]);   // parede (encosta nas orelhas)
    translate(frx_xy(c) + [0, 0, SUPFR_Z[1] - 0.01]) anel(copo(c)[1], copo(c)[0], copo(c)[2]);       // copo do frasco
    rotate(a) translate([R_DESCE - 3, -5, SUPFR_Z[1] - 0.01]) cube([8, 10, 30]);                      // pente do tubo
  }
  furos_passa(F_SUPP);
  translate([0, 0, SUPFR_Z[0] - 1]) cylinder(r = SUPFR_R0, h = 60, $fn = 360);
  rotate(a) translate([R_DESCE - 4, -0.9, 8]) cube([6, 1.8, 40]);                                     // fenda do PTFE (entra de pressão)
}
module frascos_externos() {
  color(C_CASCA) suporte_frascos();
  if (PAD_) color(C_CASCA) suporte_padrao();
  for (c = [0:len(FRX_A) - 1]) {                                      // corpo de PEAD natural (leitoso, translúcido) e tampa na cor do canal
    color([0.93, 0.93, 0.9, 0.55]) frasco_externo(c, false, "corpo");
    color(c == 2 ? [0.95, 0.85, 0.7, 0.35] : [FR_EXT[c][2] == "#c0392b" ? 0.9 : 0.3, 0.75, 0.6, 0.35]) frasco_liquido(c);
    color(FR_EXT[c][2]) frasco_externo(c, false, "tampa");
  }
}
// Torre C (T4b): tampão do furo da sonda de pH no bloco de bicos (Ø6,4; topo do bloco em 119, bloco de 22): pino Ø6 × 18 + aba Ø10 × 2.
// Preto (PETG): a câmara é óptica, o furo aberto deixaria entrar luz. Sai com a unha, para virar Torre T de novo se preciso.
module tampao_ph() translate([cam_ph_xy()[0], cam_ph_xy()[1], cam_topo_bloco() - 18]) { cylinder(d = 6, h = 18, $fn = 32); translate([0, 0, 18]) cylinder(d = 10, h = 2, $fn = 40); }
module camara_torre() if (D_) camaras_d3(); else translate([0, 0, Z_CAM]) {
  frasco(); liquido(17); agitador(); suporte(); led(); sensor(); berco(); ds18b20();
  if (D_) bloco_bicos_d([for (k = CANAIS_USO) if (!descarte(k)) [pa_k(k), agua(k) ? 2.74 : 2.1]], [for (x = SUCCAO) x[1]]); else bloco_bicos();   // D2: bloco da cópia (camara_d.scad)
  if (TIPO_ == "C") color(C_ESC) tampao_ph();                                     // Torre C (T4b): sem pH (só a titulação usa); o furo fica tampado
  translate([0, 0, MAN * 120]) intersection() { union() { if (TIPO_ != "C") sonda_ph(); celula_ec(); } translate([-100, -100, -50]) cube([200, 200, Z_COROA - Z_CAM + 60]); }   // C3: sobem pelo centro
  color("#8a8f94") translate([-6, -12, -26]) cube([12, 70, 10]);
  abre() color(C_ESC) cilindro_camara();
}
// D3: as 2 células. Cada uma = a câmara da r18g (camara.scad, sem mudar nada) em cel_tr(c), com o seu bloco de bicos (só os canais
// dela) e a sua sucção. Sonda de pH só na T (na C, tampão no furo). A célula de EC (na linha da amostra) fica ENTRE as duas, atrás,
// e sobe pelo centro como na r18g (sonda em (0; 20)).
EC_XY = [0, 20];
module camaras_d3() translate([0, 0, Z_CAM]) {
  for (c = [0:1]) {
    cel_tr(c) {
      frasco(); liquido(17); agitador(); suporte(); led(); sensor(); berco(); ds18b20();
      bloco_bicos_d([for (k = SAI_CEL[c]) [pa_k(k) - CEL_ROT, agua(k) ? 2.74 : 2.1]], [SUCCAO_D]);
      if (c == 1) color(C_ESC) tampao_ph();                                        // célula C: sem pH (o furo fica tampado)
      color("#8a8f94") translate([-6, -12, -26]) cube([12, 70, 10]);
    }
    color("#c9a227") translate([CEL_XY[c][0], -44, Z_OMBRO + 6.2 - Z_CAM]) for (x = [-16:8:16]) translate([x, 0, 0]) cube([1.2, 32, 0.6], center = true);   // grade da gota (frente)
  }
  translate([0, 0, MAN * 120]) intersection() {
    union() { cel_tr(0) sonda_ph(); translate([EC_XY[0], EC_XY[1], 0] - [cam_ec_pos()[0] + 13, cam_ec_pos()[1] + 12, 0]) celula_ec(); }
    translate([-150, -150, -50]) cube([300, 300, Z_COROA - Z_CAM + 60]);
  }
  abre() color(C_ESC) cilindro_camara();
}
CIL_TOPO = Z_SAI[0] - 3.5;
module cilindro_camara() difference() {   // coordenadas da câmara (z = 0 em Z_CAM)
  union() {
    translate([0, 0, Z_OMBRO + 4 - Z_CAM]) anel(R_CIL, R_CIL - 3, CIL_TOPO - Z_OMBRO - 4);                        // r18f: começa em cima do deck (antes entrava 2 mm nele)
    for (a = CIL_PE) translate(pol(R_CIL - 7, a, Z_OMBRO + 4 - Z_CAM)) cylinder(d = 9, h = 8, $fn = 24);          // pés com inserto
    for (a = GUIA_A) hull() { translate(pol(R_CIL - 5, a, CIL_TOPO - Z_CAM - 8)) cylinder(d = 8, h = 8, $fn = 24);
                              translate(pol(R_CIL - 1.5, a, CIL_TOPO - Z_CAM - 14)) cylinder(d = 1, h = 1, $fn = 8); }   // ressaltos do anel-guia (45°)
  }
  if (D_) translate([0, 0, Z_OMBRO - Z_CAM]) arco(-90 - CIL_ABRE, -90 + CIL_ABRE, R_CIL + 1, R_CIL - 4, CIL_TOPO - Z_OMBRO + 2);   // D3: a frente toda aberta (o cilindro vira um C de 240°): as 2 células saem por ela
  else {
  translate([0, 0, -20]) arco(-90 - 40, -90 + 40, 81, 76, 150);
  intersection() { hull() { translate([0, 0, Z_OMBRO + 3 - Z_CAM]) arco(-146, -34, 81, 76, 15); translate([0, 0, Z_OMBRO + 3 - Z_CAM + 39]) arco(-130, -50, 81, 76, 1); }
                   translate([0, 0, -50]) anel(82, 75, 200); }                                                     // passagem da bandeja (r18g: ombros a 45° até o vão da frente)
  }
  for (z = [20, 70]) translate(pol(R_CIL - 1.5, 90, z)) rotate(90) rotate([0, 90, 0]) par_abr(10, 8);   // cabos dos sensores sobem presos aqui
  for (a = CIL_PE) translate(pol(R_CIL - 7, a, Z_OMBRO + 4 - Z_CAM - 0.01)) cylinder(d = 4, h = 7, $fn = 20);
  for (a = GUIA_A) translate(pol(R_CIL - 5, a, CIL_TOPO - Z_CAM - 7)) cylinder(d = 4, h = 7.01, $fn = 20);
}
// ======================= COROA (módulo removível) =======================
SOBE_COROA = MAN * 210 + EXP * 240;
// D3: a tampa das sondas cresce de R44 para R62: por ela sobem a sonda de EC (centro, (0; 20)) e a de pH da célula T (a 48,5 mm do
// centro). PH_D3 = a sonda de pH da T em volta do centro da célula (raio, ângulo do MUNDO): camara.scad PH_XY = (0; 7,2), girado 180°.
R_TAMPA = D_ ? 62 : 44;
PH_D3 = [7.2, 90 + CEL_ROT];
CABO_CEL = [[7.5, 86], [-7.5, 86]];   // D3: onde o cabo de cada célula sobe (entre os sulcos da T, até 80°, e os da C, de 100°)
module coroa_piso() difference() {
  union() { translate([0, 0, Z_COROA - 4]) cylinder(r = R2 - PAR - 0.4, h = 4); if (D_) postes_placas(); }   // D5: 20 postes das 5 placas
  if (D_) { hull() { translate([EC_XY[0], EC_XY[1], Z_COROA - 5]) cylinder(r = 12, h = 6); translate([0, 0, Z_COROA - 5]) cylinder(r = 12, h = 6); }   // D3: sonda de EC (atrás do centro; o furo vai até o centro: as pontas dos 5 setores não ficam soltas)
            translate(cel_pt(0, PH_D3[0], PH_D3[1], Z_COROA - 5)) cylinder(r = 9, h = 6);           // D3: sonda de pH da célula T
            for (c = [0:1]) translate([CABO_CEL[c][0], CABO_CEL[c][1], Z_COROA - 5]) cylinder(d = 10, h = 6, $fn = 24); }   // D3: cabo de cada célula
  else translate([0, 0, Z_COROA - 5]) cylinder(r = 22, h = 6);                             // passagem das sondas (C3)
  for (c = [0:NC - 1]) translate(pol(R_CAS + 9, ANG_CAS[c] + A_CON, Z_COROA - 5)) cylinder(d = 14, h = 6);   // cabo de cada cassete até a placa
  hull() for (r = [120 + DC, 132 + DC]) translate(pol(r, A_CHAMINE, Z_COROA - 5)) cylinder(d = 7, h = 6);       // chaminé: 12 V + fios de baixo
  furos_passa(F_COROA);                                                                    // r18f: 6 M3 por baixo, na aba da casca
  for (a = PINO_COROA) translate([0, 0, Z_COROA - 5]) arco(a - mm_a(4.5, 135 + DC), a + mm_a(4.5, 135 + DC), R2, 132.9 + DC, 6);   // r18g: dentes dos ressaltos do pino
  translate([0, 0, Z_COROA - 5]) arco(P_A0 + 1 - mm_a(5.5, 136 + DC), P_A0 + 1 + mm_a(5.5, 136 + DC), R2, 134.8 + DC, 6);           // r18g: dente da dobradiça de cima (vai até o topo do tambor)
  if (D_) furos_postes();                                                                  // D5: inserto M3 em cada poste
}
module coroa_casca() difference() {
  union() {
    difference() {
      union() { translate([0, 0, Z_COROA]) cylinder(r = R2, h = H_COROA - 12); translate([0, 0, Z_COROA + H_COROA - 12]) cylinder(r1 = R2, r2 = R2 - 12, h = 12); }
      translate([0, 0, Z_COROA - 1]) cylinder(r = R2 - PAR, h = H_COROA - 12 + 1);
      translate([0, 0, Z_COROA + H_COROA - 12]) cylinder(r1 = R2 - PAR, r2 = R2 - 12 - PAR, h = 9);   // por dentro acompanha o chanfro
    }
    translate([0, 0, Z_COROA + H_COROA - 8]) anel(R_TAMPA + 4, R_TAMPA - 4, 8);         // r18f: anel embaixo do degrau da tampa
    for (a = PINO_COROA) translate(pol(R_PINO, a, Z_COROA - 3)) cylinder(d = 2, h = 3.01, $fn = 16);   // r18g: pinos (entram no anel do tambor: a coroa não gira)
    rotate_extrude($fn = 120) polygon([[128 + DC, Z_COROA], [R2 - PAR + 0.01, Z_COROA], [R2 - PAR + 0.01, Z_COROA + 14.8], [128 + DC, Z_COROA + 6]]);   // r18f: ABA de dentro (45°, imprime sem suporte)
  }
  translate([0, 0, Z_COROA + H_COROA - 2.5]) cylinder(r = R_TAMPA, h = 6);                // vão da tampa das sondas, com degrau (r18f: antes a tampa caía para dentro)
  translate([0, 0, Z_COROA + H_COROA - 5]) cylinder(r1 = R_TAMPA - 2.5, r2 = R_TAMPA, h = 2.51);   // r18g: degrau em cone de 45° (plano, ele ficava 3 mm no ar de cabeça para baixo)
  translate([0, 0, Z_COROA + H_COROA - 12]) cylinder(r = R_TAMPA - 3, h = 13);
  if (!D_) intersection() { rotate_extrude($fn = 240) polygon([[136.6 + DC, Z_COROA + 38], [136.6 + DC, Z_COROA + 6], [140.6 + DC, Z_COROA + 2], [146 + DC, Z_COROA + 2], [146 + DC, Z_COROA + 38]]);
                   cunha(-90 - 14.3 * 140 / R2, -90 + 14.3 * 140 / R2); }
  else translate(pol(R2 - PAR - 2, -90, Z_COROA + 22)) rotate([0, 90, -90]) cylinder(d = 5.2, h = PAR + 5, $fn = 32);   // D5: furo do LED de estado (no lugar da tela)                                         // tela (r18g: lados radiais e borda de baixo a 45°; antes o corte plano deixava cunhas finas)
  translate([0, 0, Z_COROA + 15.5]) arco(100 - mm_a(5, R2), 100 + mm_a(5, R2), R2 + 5, R2 - PAR - 0.2, 4);   // USB-C (E2) (r18g: a 100°, fora da emenda da coroa a 90°; acima da aba)
  for (a = [60:12:120]) translate(pol(R2 - 1, a, Z_COROA + 30)) rotate(a) cube([6, 3, 14], center = true);   // ventilação atrás
  furos_ins(F_COROA);
  gravacao_coroa();                                                                        // acabamento: AUTOREEFLAB gravado
  translate([0, 0, Z_COROA - 1]) arco(A_CHAMINE - 5, A_CHAMINE + 5, R2 - PAR + 0.5, 126 + DC, 18);   // r18f: a aba abre onde sobe o cabo de 12 V da chaminé
}
module tampa_sondas() difference() {   // r18f: aba apoia no degrau da casca
  union() { translate([0, 0, 2.5]) cylinder(r = R_TAMPA - 0.4, h = 2.5); cylinder(r = R_TAMPA - 3.3, h = 2.6); cylinder(r1 = R_TAMPA - 2.9, r2 = R_TAMPA - 0.4, h = 2.51); }   // r18g: aba em cone (assenta no degrau)
  if (D_) { translate([EC_XY[0], EC_XY[1], -1]) cylinder(r = 10, h = 7); translate(cel_pt(0, PH_D3[0], PH_D3[1], -1)) cylinder(r = 7.5, h = 7); }   // D3: EC (centro) e pH da T
  else { translate([0, 0, -1]) cylinder(r = 20, h = 4.5); for (a = [0, 180]) translate(pol(32, a, 3)) cylinder(d = 10, h = 3); } }
// ACABAMENTO (07/12): a janela da tela leva um VIDRO de acrílico fumê de 1,5 mm, curvo, rente à casca (R2 − 0,2), colado com
// silicone neutro nos lados da janela e na frente da tela (que fica logo atrás). Antes a tela ficava 2,4 mm para dentro e a
// janela parecia um buraco. A_TELA = meia abertura da janela (graus), a mesma do corte da casca.
A_TELA = 14.3 * 140 / R2;
module vidro_tela() translate([0, 0, Z_COROA + 5]) rotate(-90 - A_TELA + 0.12) rotate_extrude(angle = 2 * A_TELA - 0.24, $fn = 1440) translate([R2 - 1.7, 0]) square([1.5, 32.8]);   // liso (o arco() padrão saía facetado)   // comprado: acrílico fumê 1,5 mm cortado a laser e curvado
module mascara_tela() difference() {   // serigrafia preta (0,1) na face de trás do vidro: só a área ativa da tela fica aberta (58 × 22)
  translate([0, 0, Z_COROA + 5]) arco(-90 - A_TELA + 0.12, -90 + A_TELA - 0.12, R2 - 1.72, R2 - 1.95, 32.8);
  translate([0, 0, Z_COROA + 11]) arco(-90 - 29 / R2 * 180 / PI, -90 + 29 / R2 * 180 / PI, R2, R2 - 3, 22); }
GRAVA = "AUTOREEFLAB"; GRAVA_A0 = -90 + A_TELA + 4; GRAVA_PASSO = 4.6;      // gravação na coroa, à direita da tela: letra 4,5, espaçada
module gravacao_coroa() for (k = [0:len(GRAVA) - 1]) rotate(GRAVA_A0 + (k + 0.5) * GRAVA_PASSO / R2 * 180 / PI)
  translate([R2 - 0.6, 0, Z_COROA + 22]) rotate([90, 0, 90]) rotulo(GRAVA[k], 4.5, 1);   // baixo-relevo de 0,6 (tom sobre tom)
// PASSA-FIOS (comprados, borracha nitrílica preta): fecham os furos da EC (Ø20) e do pH (Ø15) na tampa das sondas: a sonda
// passa pelo miolo (Ø16,4 para a capa Ø16 da EC; Ø12,4 para o pH Ø12), a luz e a gota não. Aba de 0,6 por cima da tampa.
module passa_fio(r, ri) difference() { union() { translate([0, 0, 0.2]) cylinder(r = r - 0.1, h = 4.8, $fn = 64); translate([0, 0, 5]) cylinder(r1 = r + 1.2, r2 = r + 0.8, h = 0.6, $fn = 64); }
  translate([0, 0, -1]) cylinder(r = ri, h = 8, $fn = 48); }
module passa_fios_sondas() { translate([EC_XY[0], EC_XY[1], 0]) passa_fio(10, 8.2); translate(cel_pt(0, PH_D3[0], PH_D3[1], 0)) passa_fio(7.5, 6.2); }
module coroa_modulo() translate([0, 0, SOBE_COROA]) {
  abre() color(C_CASCA) coroa_piso();
  abre() color(C_CASCA) coroa_casca();
  abre() color(C_CASCA) translate([0, 0, Z_COROA + H_COROA - 5 + MAN * 30]) tampa_sondas();
  if (D_) color("#141818") translate([0, 0, Z_COROA + H_COROA - 5 + MAN * 30]) passa_fios_sondas();   // acabamento: passa-fio de borracha em cada furo
  color(C_ESC) translate([0, 0, Z_COROA + H_COROA - 1.2]) anel(R_TAMPA + 3, R_TAMPA + 0.4, 1.4);   // anel em volta da tampa (07/12: grafite, a pedido; combina com os passa-fios)
  if (D_) color("#7CFC9A") translate(pol(R2 - 3, -90, Z_COROA + 22)) rotate([90, 0, 0]) cylinder(d = 5, h = 6, center = true, $fn = 24);   // D5: LED de estado 5 mm difuso (a torre não tem tela própria)
  else color("#0c1414") translate(pol(R2 - 2.6, -90, Z_COROA + 22)) cube([66, 1.2, 30], center = true);                     // tela com moldura preta (66 × 30; área ativa 58 × 22), colada atrás do vidro
  if (mostrar_acrilico && !D_) color([0.04, 0.05, 0.05, 0.75]) vidro_tela();                                                  // acabamento: vidro fumê RENTE na janela (antes: buraco)
  color(C_ESC) translate([0, 0, Z_COROA - 1.6]) anel(R2 + 0.2, R2 - 2, 1.6);   // filete da coroa (07/12: grafite, a pedido do usuário)
  color("#222") translate(pol(R2 - 2, 90, Z_COROA + 14)) rotate(90) cube([9, 3, 3.2], center = true);
  if (mostrar_eletronica) translate([0, 0, Z_COROA + 6]) eletronica();
  if (mostrar_eletronica && mostrar_mangueiras && SOBE_COROA == 0) cabos_coroa();
}
// PLACA DA COROA (anel, placa perfurada): cada cassete tem o seu CONECTOR na borda (em cima do furo do piso) e os SEUS 2 DRV8833
// logo ao lado (cassete de trás = DRV 1–2, canais 1–4; os outros em ordem). ENERGIA: 12 V entra pela chaminé → fusível 2 A →
// step-down 5 V (Pico, lógica) e step-down 3,6 V → TRILHO de 3,6 V em anel (VM dos 10 DRV8833) + GND em anel; agitadores direto em 12 V.
// D5 (19/12/2026): CINCO PLACAS PERFURADAS 7 × 9 no lugar do anel (o anel R60–168 não sai de placa comprável). Placa PRINCIPAL
// na frente (−90°, atrás do LED de estado): Pico W, TCA9548A, 2 NAU7802 (fios da balança no próprio módulo), 2 AO3400, 2 MP1584, PTC,
// JST de 5 vias por célula; os EZO ligam no B2 da U4. Quatro placas de
// PAR, cada uma entre os 2 cassetes que comanda: 1 MCP23017 + 4 DRV8833 + 2 JST XH 8 (J1 = cassete anti-horário, porta A;
// J2 = horário, porta B). Entre as placas, só o BARRAMENTO de 5 vias (GND, 3,3 V, 3,6 V, SDA, SCL), de placa em placa.
// Posição: placas_coroa_dados.scad (gerado por _ferramentas/protoboard/torre_placas.py, que também desenha a montagem em
// ../placas.html). Ângulos: U1 −20° (K3+K2), U2 51° (K1+K8), U3 129° (K5+K4), U4 201° (K7+K6); folga ≥ 5,7 mm aos furos do
// piso e ≥ 5,5 mm dos postes às emendas dos setores (COROA_CORTE). Cada placa em 4 postes Ø7 × 6 com inserto M3, parafuso M3 × 6.
include <placas_coroa_dados.scad>
PL_Z = 6; PL_FURO = 3.5;                                  // vão piso–placa; furo da placa a 3,5 das bordas
function pl_mundo(p, v) = rz(p[1], [p[2] + v[0], v[1], v[2]]);   // local da placa (x radial, y tangente) → mundo
PL_POSTES = [for (p = PLACAS_COROA, sx = [-1, 1], sy = [-1, 1]) pl_mundo(p, [sx * (PL_DIM[0] / 2 - PL_FURO), sy * (PL_DIM[1] / 2 - PL_FURO), 0])];
module postes_placas() for (q = PL_POSTES) translate([q[0], q[1], Z_COROA - 0.01]) cylinder(d = 7, h = PL_Z + 0.01, $fn = 24);
module furos_postes() for (q = PL_POSTES) translate([q[0], q[1], Z_COROA + PL_Z - 7]) cylinder(d = 4.0, h = 7.01, $fn = 20);
// J de cada cassete (K1…K8 = índice de ANG_CAS): [placa, lado] (lado +1 = J1, −1 = J2)
CAS_PLACA = [[2, 1], [1, -1], [1, 1], [3, -1], [3, 1], [4, -1], [4, 1], [2, -1]];
function pl_jst(c) = let(p = PLACAS_COROA[CAS_PLACA[c][0]], cx = PL_PECAS_PAR[CAS_PLACA[c][1] > 0 ? 0 : 1])
  pl_mundo(p, [(cx[0][0] + cx[1][0]) / 2, (cx[0][1] + cx[1][1]) / 2, 0]);
module placas_coroa() for (p = PLACAS_COROA) rotate(p[1]) translate([p[2], 0, 0]) {
  color("#1f5fa8") difference() {
    translate([-PL_DIM[0] / 2, -PL_DIM[1] / 2, 0]) cube([PL_DIM[0], PL_DIM[1], 1.6]);
    for (sx = [-1, 1], sy = [-1, 1]) translate([sx * (PL_DIM[0] / 2 - PL_FURO), sy * (PL_DIM[1] / 2 - PL_FURO), -1]) cylinder(d = 3.2, h = 4, $fn = 16);
  }
  for (c = p[0] == "principal" ? PL_PECAS_PRINCIPAL : PL_PECAS_PAR) color(c[3]) translate([c[0][0], c[0][1], 1.6]) cube([c[1][0] - c[0][0], c[1][1] - c[0][1], c[2]]);
  for (sx = [-1, 1], sy = [-1, 1]) color("#9aa3a8") translate([sx * (PL_DIM[0] / 2 - PL_FURO), sy * (PL_DIM[1] / 2 - PL_FURO), 1.6]) cylinder(d = 5.5, h = 2, $fn = 16);   // M3 × 6
}
module eletronica() if (D_) placas_coroa(); else eletronica_anel();
module eletronica_anel() {
  color("#d9c27a") anel(118 + DK, D_ ? R_TAMPA - 2 : 26, 1.6);   // D3: furo do meio R60 (as sondas da T e a de EC passam por ele)
  color("#d35400") translate([0, 0, 1.6]) anel(86, 84, 0.3);                                                       // trilho 3,6 V (VM)
  color("#222") translate([0, 0, 1.6]) anel(81, 79, 0.3);                                                          // GND
  for (c = [0:NC - 1]) {
    color("#f2f2f2") rotate(ANG_CAS[c] + A_CON) translate([108 + DK, -10, 1.6]) cube([7, 20, 6]);                     // conector do cassete (lado da placa)
    for (s = [-1, 1]) color("#6a3d9a") translate(pol(96 + DK, ANG_CAS[c] + 1 + s * 8, 1.6)) rotate(ANG_CAS[c] + s * 8) translate([-9, -8, 0]) cube([18.5, 16.5, 4]);   // 2 DRV8833 do cassete
  }
  color("#f2f2f2") translate(pol(110 + DK, A_CHAMINE, 1.6)) rotate(A_CHAMINE) translate([-4, -6, 0]) cube([8, 12, 7]);   // entrada: 12 V, agitadores, vazamento, reed
  color("#c0392b") translate(pol(100 + DK, A_CHAMINE + 9, 1.6)) cube([14, 6, 8], center = false);                          // porta-fusível 2 A
  if (D_) eletronica_d3(); else {
  for (n = [0:1]) color("#1d3f8a") translate(pol(62, 125 + n * 22, 3)) rotate(125 + n * 22) cube([22, 17, 6], center = true);   // step-downs 5 V e 3,6 V
  color("#1f7a3a") translate(pol(62, 90, 3)) cube([51, 21, 3], center = true);                                     // Pico W (USB-C atrás)
  for (n = [0:D_ ? 3 : 2]) color("#1d4f9a") translate(pol(D_ ? 110 : 56, 180 + n * 26, 3)) rotate(180 + n * 26) cube([26, 20, 3], center = true);   // 3 MCP23017
  color("#c0392b") translate(pol(45, -90, 3)) cube([25, 18, 3], center = true);                                     // NAU7802
  }
}
// D3: eletrônica das 2 células na placa em anel (R60–168). O AS7341 (0x39) e o NAU7802 (0x2A) têm endereço I²C FIXO: com 2 de cada
// no mesmo barramento eles brigariam. Solução: multiplexador TCA9548A (0x70) no I²C do Pico; canal 0 = célula T (AS7341 + NAU7802),
// canal 1 = célula C (AS7341 + NAU7802). Os MCP23017 (0x20–0x23) e os EZO-pH/EC (0x63/0x64) ficam no barramento principal.
// Os 2 DS18B20 dividem o mesmo fio 1-Wire (cada um tem o seu código de 64 bits). Os 2 LEDs são ligados pelo pino LDR do AS7341 de
// cada célula (como na r18g). Os 2 agitadores (ventoinhas 12 V) ganham 2 MOSFET (AO3400, como na caixa da câmara do camara.scad).
module eletronica_d3() {
  for (n = [0:1]) color("#1d3f8a") translate(pol(100, 125 + n * 22, 3)) rotate(125 + n * 22) cube([22, 17, 6], center = true);  // step-downs 5 V e 3,6 V
  color("#1f7a3a") translate(pol(118, 90, 3)) cube([51, 21, 3], center = true);                                     // Pico W (USB-C atrás)
  for (n = [0:3]) color("#1d4f9a") translate(pol(110, 180 + n * 26, 3)) rotate(180 + n * 26) cube([26, 20, 3], center = true);   // 4 MCP23017
  for (c = [0:1]) color("#c0392b") translate(pol(80, -90 + (c == 0 ? 16 : -16), 3)) cube([25.3, 23, 3], center = true);   // 2 NAU7802 (Adafruit 4538: 25,3 × 23)
  color("#2c3e50") translate(pol(80, -90, 3)) cube([17.8, 30.5, 3], center = true);                                   // TCA9548A (Adafruit 2717; medida ESTIMADA)
  color("#7b1f1f") translate(pol(80, -42, 3)) rotate(-42) cube([24, 19, 3], center = true);                          // 2 AO3400 (agitadores T e C), placa 24 × 19 do camara.scad
  for (c = [0:1]) color("#f2f2f2") translate([CABO_CEL[c][0] + (c == 0 ? 7 : -7), CABO_CEL[c][1], 1.6 + 3.5]) cube([8, 12, 7], center = true);   // conector de cada célula (JST XH)
}
// cabos curtos: conector do cassete → furo do piso da coroa → conector da placa (8 fios); e a entrada da chaminé
module cabos_coroa() {
  if (D_) for (c = [0:NC - 1]) let(j = pl_jst(c)) color("#3a3a3a")       // D5: do furo do piso ao J da placa de par
    mangueira([pol(R_CAS + 13.9, ANG_CAS[c] + A_CON, Z_MINI[1] + 27.5), pol(R_CAS + 12, ANG_CAS[c] + A_CON, Z_COROA - 2),
               pol(R_CAS + 9, ANG_CAS[c] + A_CON, Z_COROA + PL_Z + 9), [j[0], j[1], Z_COROA + PL_Z + 9]], 4);
  else for (c = [0:NC - 1]) color("#3a3a3a") mangueira([pol(R_CAS + 13.9, ANG_CAS[c] + A_CON, Z_MINI[1] + 27.5), pol(R_CAS + 12, ANG_CAS[c] + A_CON, Z_COROA - 2),
                                             pol(112 + DK, ANG_CAS[c] + A_CON, Z_COROA + 8)], 4);
  if (D_) let(B = [for (p = PLACAS_COROA) pl_mundo(p, [-PL_DIM[0] / 2 + 3, 0, Z_COROA + PL_Z + 4])])   // D5: barramento de 5 vias, placa a placa
    color("#f2c400") mangueira([B[0], B[1], B[2], pol(76, 90, Z_COROA + PL_Z + 4), B[3], B[4]], 3.5);   // passa por dentro dos cabos das células (R86)
  if (!D_) color("#1b1b1b") mangueira([pol(R_CABO[0], A_CHAMINE, Z_COROA - 4), pol(R_CABO[0], A_CHAMINE, Z_COROA + 2), pol(112 + DK, A_CHAMINE, Z_COROA + 8)], 5);
  // D5: 12 V da chaminé e os 2 cabos das células vão à placa PRINCIPAL (frente) pelo piso, num arco por dentro das placas (R66,
  // passando por 180°): entrada (12 V, GND, vazamento, encaixe) e um JST de 5 vias por célula (a balança vai direto no NAU7802)
  if (D_) let(zc = Z_COROA + 3, arco = [for (a = [100:10:260]) pol(66, a, zc)]) {
    color("#1b1b1b") mangueira(concat([pol(R_CABO[0], A_CHAMINE, Z_COROA - 4), pol(R_CABO[0], A_CHAMINE, zc), pol(150, A_CHAMINE, zc)], arco,
                                      [pl_mundo(PLACAS_COROA[0], [-36, -24, zc]), pl_mundo(PLACAS_COROA[0], [-31, -24, Z_COROA + PL_Z + 9])]), 5);   // entrada (linha 26)
    for (c = [0:1]) color(["#16a085", "#2c3e50"][c]) mangueira(concat(via_cabo_cel(c), [pol(62 + 3 * c, 95 - 10 * c, zc)], [for (a = arco) a + [0, 0, 1 + 5 * c] - [0, 0, 0]],
                                      [pl_mundo(PLACAS_COROA[0], [-36, 20.3 - 35.5 * c, zc + 3]), pl_mundo(PLACAS_COROA[0], [-20, 20.3 - 35.5 * c, Z_COROA + PL_Z + 9])]), D_CABO_CEL);   // JST de 5 vias da célula
  }
}
// D3: CABO DE CADA CÉLULA (Ø5, ESTIMADO): AS7341 (PH2.0, 6 vias: 3V3, GND, SDA, SCL, INT, LDR do LED) + LED (2) + DS18B20 (3) +
// ventoinha (2) + TAL221 (4 fios ao NAU7802 da placa) = 17 condutores de 26–28 AWG. Sai de trás do suporte (meia altura), sobe 30,
// vai por cima de tudo até o vão entre os sulcos da T e os da C (80–100°), sobe por dentro do anel-guia (R86; o anel começa em R92),
// passa no furo do piso da coroa e entra no conector da placa. Com a coroa fora, desliga-se no conector (como os cassetes).
D_CABO_CEL = 5;
function via_cabo_cel(c) = let(x = CEL_XY[c][0], y = CEL_XY[c][1] + 31, q = CABO_CEL[c])
  [[x, y, Z_CAM + 30], [x, y, Z_CAM + 60], [q[0], q[1], Z_CAM + 60], [q[0], q[1], Z_COROA + 4], [q[0] + (c == 0 ? 3 : -3), q[1], Z_COROA + 8]];
// ======================= MONTAGEM =======================
module torre() {   // internos PRIMEIRO (o acrílico transparente esconderia o que vem depois)
  if (mostrar_base) { prato_fixo(); if (mostrar_mangueiras) feixe_fixo(); if (D_) frascos_externos(); }   // D4: frascos externos (não giram)
  translate([0, 0, H_GIRO + 14 * EXP]) rotate(giro) {
    if (mostrar_internos) {
      translate([0, 0, 20 * EXP]) { if (mostrar_gavetas) for (i = [0:N_F - 1]) gaveta(i); if (mostrar_base) vazamento_piso(); }
      if (mostrar_camara) translate([0, 0, 95 * EXP]) bandeja_gota();
      translate([0, 0, 120 * EXP]) { if (mostrar_cassetes) for (c = [0:NC - 1]) { trilhos_cassete(c); cassete(c); } if (mostrar_camara) camara_torre(); }
      if (mostrar_caminhos && EXP == 0) caminhos();
      if (mostrar_mangueiras && EXP == 0) { mangueiras(); cabo_12v(); fios_servico(); }
      if (mostrar_fixadores && EXP == 0) translate([0, 0, -H_GIRO]) fixadores_vis();
    }
    if (mostrar_casca) {
      if (mostrar_base) base();
      translate([0, 0, 20 * EXP]) { if (mostrar_base) piso(); if (mostrar_gavetas) colunas(); }
      translate([0, 0, 70 * EXP]) { deck(); ombro(); }
      if (mostrar_coroa) coroa_modulo();
      translate([0, 0, 120 * EXP]) { porta(); tambor_bombas(); }
    } else if (mostrar_coroa && mostrar_eletronica) translate([0, 0, SOBE_COROA + Z_COROA + 6]) eletronica();
  }
}

// ======================= PEÇAS (r18f) =======================
// montada(n, k) = a cópia k da peça n no lugar (coordenadas do MUNDO, giro 0): é a peça que o validador testa.
// peca(n) = a mesma peça deitada na mesa para imprimir (a cópia 0), sem suporte. Um STL por nome; as cópias de um nome são
// iguais (o validador confere). LISTA_PECAS = [nome, cópias, "impressa" | "câmara" (sai do camara.scad) | "comprada"].
module fatia(a0, a1) intersection() { children(); cunha(a0, a1); }
module fatia_lista(L, s) fatia(L[s], proximo(L, s)) children();
function setor(n, p) = len(n) == len(p) + 1 && [for (i = [0:len(p) - 1]) n[i]] == [for (i = [0:len(p) - 1]) p[i]] ? ord(n[len(p)]) - 48 : -1;   // "base_setor_3" → 3
function _gav(v, ag) = [for (i = [0:N_F - 1]) if (FR[i][2] == v && (search(FR[i][0], AGITA) != []) == ag) i];
function _bra(v) = [for (i = [0:N_F - 1]) if (FR[i][2] == v) i];
function _ns(p, n) = [for (k = [0:n - 1]) [str(p, k), 1, "impressa"]];
LISTA_PECAS = concat(_ns("prato_setor_", 6), [["poste_fixo", 1, "impressa"], ["rolamento", 1, "comprada"]],
  _ns("base_setor_", 6), [["trava_giro", 1, "impressa"]], _ns("piso_setor_", len(PISO_CORTE)), [["coluna_meio", 1, "impressa"], ["coluna", N_F, "impressa"]],
  [["berco_30", len(_gav(30, false)), "impressa"], ["berco_30_ag", len(_gav(30, true)), "impressa"], ["berco_60", len(_gav(60, false)), "impressa"],
   ["berco_60_ag", len(_gav(60, true)), "impressa"], ["braco_30", len(_bra(30)), "impressa"], ["braco_60", len(_bra(60)), "impressa"]],
  _ns("ombro_setor_", len(OMBRO_CORTE)), _ns("deck_terco_", len(DECK_CORTE)), [["canaleta", 1, "impressa"]], _ns("tambor_setor_", len(TAMBOR_CORTE)), _ns("tambor_anel_", len(TOPO_CORTE)),
  [["acrilico_faixa", 1, "comprada"], ["porta", 1, "impressa"], ["acrilico_porta", 1, "comprada"], ["pino_porta", 2, "comprada"],
   ["cassete", NC, "impressa"], ["trilho_cassete", 2 * NC, "impressa"], ["chamine", 1, "impressa"], ["bandeja_gota", 1, "impressa"],
   ["suporte_camara", D_ ? 2 : 1, "câmara"], ["cilindro_camara", 1, "impressa"], ["guia_saidas", 1, "impressa"]],   // D3: 2 câmaras (T e C)
  _ns("coroa_terco_", len(COROA_CORTE)), _ns("piso_coroa_terco_", len(PISO_COROA_CORTE)), [["tampa_sondas", 1, "impressa"], ["tubos", 1, "tubo"]], TIPO_ == "C" || D_ ? [["tampao_ph", 1, "impressa"]] : [],
  D_ ? [["suporte_frascos", 1, "impressa"], ["frasco_externo", 2, "comprada"]] : [],
  PAD_ ? [["suporte_frascos_padrao", 1, "impressa"], ["frasco_externo_padrao", 1, "comprada"]] : []);   // D6: padrão ARL-P1 (500 mL)   // D4: frascos externos de 1 L (HCl e Tris)   // D3: tampão na célula C
module G() translate([0, 0, H_GIRO]) children();
module montada(n, k = 0) {
  if (MARCO) { cube(1); translate([100, 0, 0]) cube(2); translate([0, 100, 0]) cube(3); translate([0, 0, 100]) cube(4); } else
  if (setor(n, "prato_setor_") >= 0) let(s = setor(n, "prato_setor_")) fatia(s * 60, s * 60 + 60) difference() { prato_sem_cor(); if (s != 1) translate([0, 0, -10]) cylinder(r = 500, h = 10); }
  else if (n == "poste_fixo") poste_meio();
  else if (n == "rolamento") difference() {   // anel de baixo + anel de cima + esferas, como um bloco (cravado: não se separa)
    translate([0, 0, 6]) anel(R_ROL[1], R_ROL[0], 8);
    for (f = F_PRATO_ROL) translate([f[1][0], f[1][1], 5]) { cylinder(d = 3.4, h = 6, $fn = 16); translate([0, 0, 4.6]) cylinder(d = 7, h = 10, $fn = 24); }
    for (f = F_ROL_BASE) translate([f[1][0], f[1][1], 5]) { cylinder(d = 7, h = 5.4, $fn = 24); cylinder(d = 3.4, h = 10, $fn = 16); }
  }
  else if (setor(n, "base_setor_") >= 0) G() fatia(setor(n, "base_setor_") * 60 + BASE_A0, setor(n, "base_setor_") * 60 + 60 + BASE_A0) base_sem_cor();
  else if (n == "trava_giro") G() trava_giro();
  else if (setor(n, "piso_setor_") >= 0) G() fatia_lista(PISO_CORTE, setor(n, "piso_setor_")) piso_sem_cor();
  else if (n == "coluna_meio") G() coluna_meio();
  else if (n == "coluna") G() coluna(k);
  else if (n == "berco_30") let(i = _gav(30, false)[k]) G() rotate(ang_fr(i)) gaveta_berco(i);
  else if (n == "berco_30_ag") let(i = _gav(30, true)[k]) G() rotate(ang_fr(i)) gaveta_berco(i);
  else if (n == "berco_60") let(i = _gav(60, false)[k]) G() rotate(ang_fr(i)) gaveta_berco(i);
  else if (n == "berco_60_ag") let(i = _gav(60, true)[k]) G() rotate(ang_fr(i)) gaveta_berco(i);
  else if (n == "braco_30") let(i = _bra(30)[k]) G() rotate(ang_fr(i)) gaveta_braco(i);
  else if (n == "braco_60") let(i = _bra(60)[k]) G() rotate(ang_fr(i)) gaveta_braco(i);
  else if (setor(n, "ombro_setor_") >= 0) G() fatia_lista(OMBRO_CORTE, setor(n, "ombro_setor_")) ombro_sem_cor();
  else if (setor(n, "deck_terco_") >= 0) G() fatia_lista(DECK_CORTE, setor(n, "deck_terco_")) deck_sem_cor();
  else if (n == "canaleta") G() canaleta();
  else if (setor(n, "tambor_setor_") >= 0) G() fatia_lista(TAMBOR_CORTE, setor(n, "tambor_setor_")) tambor_sem_cor();
  else if (setor(n, "tambor_anel_") >= 0) G() fatia_lista(TOPO_CORTE, setor(n, "tambor_anel_")) tambor_anel_sem_cor();
  else if (n == "acrilico_faixa") G() acrilico_faixa();
  else if (n == "porta") G() porta_moldura();
  else if (n == "acrilico_porta") G() porta_acrilico();
  else if (n == "pino_porta") G() pinos_porta(k);
  else if (n == "cassete") G() rotate(ANG_CAS[k]) cassete_placa(k);
  else if (n == "trilho_cassete") G() trilho_pos(floor(k / 2), k % 2 == 0 ? -1 : 1) trilho_c();
  else if (n == "chamine") G() chamine();
  else if (n == "bandeja_gota") G() bandeja_sem_cor();
  else if (n == "suporte_camara") G() if (D_) cel_tr(k) translate([0, 0, Z_CAM]) suporte(); else translate([0, 0, Z_CAM]) suporte();
  else if (n == "cilindro_camara") G() translate([0, 0, Z_CAM]) cilindro_camara();
  else if (n == "guia_saidas") G() guia_saidas();
  else if (setor(n, "coroa_terco_") >= 0) G() fatia_lista(COROA_CORTE, setor(n, "coroa_terco_")) coroa_casca();
  else if (setor(n, "piso_coroa_terco_") >= 0) G() fatia_lista(PISO_COROA_CORTE, setor(n, "piso_coroa_terco_")) coroa_piso();
  else if (n == "tampa_sondas") G() translate([0, 0, Z_COROA + H_COROA - 5]) tampa_sondas();
  else if (n == "tampao_ph") G() if (D_) cel_tr(1) translate([0, 0, Z_CAM]) tampao_ph(); else translate([0, 0, Z_CAM]) tampao_ph();
  else if (n == "suporte_frascos") suporte_frascos();                          // D4 (MUNDO: não gira)
  else if (n == "frasco_externo") frasco_externo(k);
  else if (n == "suporte_frascos_padrao") suporte_padrao();                 // D6 (MUNDO: não gira)
  else if (n == "frasco_externo_padrao") frasco_externo(2);
  else if (n == "tubos") { G() { mangueiras(); cabo_12v(); fios_servico(); cabos_coroa(); for (c = [0:NC - 1]) rotate(ANG_CAS[c]) chicote_cassete(); } feixe_fixo(); }   // mangueiras e fios
}
// PEÇAS DE TESTE DAS JUNTAS (r18f): pedaços recortados das PRÓPRIAS peças (mesmas folgas), para imprimir antes da torre
TESTES = ["teste_gaveta_trilho", "teste_gaveta_cauda", "teste_cassete_trilho", "teste_cassete_placa", "teste_inserto_bloco",
          "teste_inserto_deitado", "teste_inserto_tampa", "teste_tambor_junta_a", "teste_tambor_junta_b", "teste_dobradica_tambor", "teste_dobradica_porta"];
module teste(n) {
  if (n == "teste_gaveta_trilho")    // trilho do piso: nervuras, abas e travessa (a cauda corre 0,2 dos lados e 0,25 em cima)
    translate([0, 0, -H_BASE]) intersection() { rotate(-ang_fr(0)) piso_sem_cor(); translate([50 + DR, -9, 0]) cube([66, 18, 60]); }   // r18g: x ≥ 50 e ±9 (antes pegava lascas do trilho vizinho)
  else if (n == "teste_gaveta_cauda")   // cauda + aba da gaveta (desliza no trilho de cima e para na travessa)
    translate([0, 0, -Z_PISO - 0.25]) intersection() { gaveta_berco(0); translate([30 + DR, -12, 0]) cube([90, 24, Z_PISO + 6.6]); }
  else if (n == "teste_cassete_trilho")  // pé do trilho (inserto embaixo) + 30 mm de canal
    intersection() { trilho_c(); cube([10, 8, TR_BL + 30]); }
  else if (n == "teste_cassete_placa")   // a borda da placa do cassete que corre no canal
    translate([0, 0, -(Z_MINI[0] - 34)]) intersection() { cassete_placa(0); cunha(ca(15), ca(26)); translate([0, 0, Z_MINI[0] - 34]) cylinder(r = R_CAS + 18, h = 30); }
  else if (n == "teste_inserto_bloco")   // 3 furos de inserto (Ø3,9 / 4,0 / 4,1, 7 de fundo): veja qual prende melhor
    difference() { cube([42, 12, 10]); for (k = [0:2]) translate([7 + 14 * k, 6, 3]) cylinder(d = 3.9 + 0.1 * k, h = 8, $fn = 20);
                   for (k = [0:2]) translate([7 + 14 * k, 1, 9.4]) cube([0.6 + 0.6 * k, 1, 1], center = true); }   // marca 1, 2, 3 tracinhos
  else if (n == "teste_inserto_deitado")   // r18g: os mesmos 3 furos DEITADOS (45 dos insertos ficam assim: colunas, juntas do tambor, chaminé)
    difference() { cube([42, 10, 12]); for (k = [0:2]) translate([7 + 14 * k, -0.01, 6]) rotate([-90, 0, 0]) cylinder(d = 3.9 + 0.1 * k, h = 8, $fn = 20);
                   for (k = [0:2]) translate([7 + 14 * k, 8, 11.4]) cube([0.6 + 0.6 * k, 1, 1.2], center = true); }   // a mesma tampa aperta na face
  else if (n == "teste_inserto_tampa")   // tampa de 4 mm com 3 furos escareados: aperta no bloco com M3 × 10
    difference() { cube([42, 12, 4]); for (k = [0:2]) translate([7 + 14 * k, 6, 4]) rotate([180, 0, 0]) { translate([0, 0, -0.01]) cylinder(d = 3.4, h = 4.1, $fn = 16); translate([0, 0, -0.01]) cylinder(d1 = 6.9, d2 = 3.4, h = 1.75, $fn = 24); } }
  else if (n == "teste_tambor_junta_a" || n == "teste_tambor_junta_b") let(t = TAMBOR_CORTE[0])   // junta do tambor: aletas, parafuso de lado, pé, rasgo do acrílico
    rotate(-t) translate([0, 0, -(Z_OMBRO + 3)]) intersection() { tambor_sem_cor(); if (n == "teste_tambor_junta_a") cunha(t - 8, t); else cunha(t, t + 10);
                                                                translate([0, 0, Z_OMBRO + 3]) cylinder(r = R2 + 1, h = 24); }
  else if (n == "teste_dobradica_tambor")  // dobradiça de baixo, lado do tambor (pino Ø3)
    translate(-P_EIXO - [0, 0, Z_OMBRO + 3]) intersection() { tambor_sem_cor(); translate(P_EIXO) cylinder(r = 14, h = Z_OMBRO + 12); }
  else if (n == "teste_dobradica_porta")   // dobradiça de baixo, lado da porta
    translate(-P_EIXO - [0, 0, P_Z0]) intersection() { porta_moldura(); translate(P_EIXO + [0, 0, P_Z0]) cylinder(r = 14, h = 12); }
}

// para imprimir: a cópia 0 de cada nome, girada para o meio e deitada na face plana (sem suporte)
module peca(n) {
  if (search([n], TESTES) != [[]]) teste(n);
  else if (setor(n, "prato_setor_") >= 0) let(s = setor(n, "prato_setor_")) translate([0, 0, s == 1 ? 2 : 0]) rotate(-s * 60 - 30) montada(n);   // o 1 (atrás) tem o reforço do canal embaixo
  else if (n == "poste_fixo") translate([0, 0, -6]) montada(n);
  else if (n == "trava_giro") rotate([180, 0, 0]) rotate(80) translate([0, 0, -H_GIRO]) montada(n);   // placa na mesa
  else if (setor(n, "base_setor_") >= 0) let(s = setor(n, "base_setor_")) translate([0, 0, H_BASE]) rotate([180, 0, 0]) rotate(-s * 60 - 30 - BASE_A0) translate([0, 0, -H_GIRO]) montada(n);   // r18g: de cabeça para baixo (tampo na mesa: antes o tampo atravessava 40 mm no ar entre as nervuras)
  else if (setor(n, "piso_setor_") >= 0) rotate(-meio(PISO_CORTE, setor(n, "piso_setor_"))) translate([0, 0, -H_GIRO - H_BASE]) montada(n);
  else if (n == "coluna_meio") translate([0, 0, -H_GIRO - H_BASE]) montada(n);
  else if (n == "coluna") rotate([90, 0, 0]) rotate(-(ang_fr(0) + AB)) translate([0, 0, -H_GIRO - Z_PISO]) montada(n);   // r18g: deitada na face do lado (em pé eram 132 mm sobre 83 mm²)                        // em pé
  else if (n == "berco_30" || n == "berco_30_ag" || n == "berco_60" || n == "berco_60_ag")
    let(i = n == "berco_30" ? _gav(30, false)[0] : n == "berco_30_ag" ? _gav(30, true)[0] : n == "berco_60" ? _gav(60, false)[0] : _gav(60, true)[0])
    rotate(-ang_fr(i)) translate([0, 0, -H_GIRO - Z_PISO - 0.25]) montada(n);                                          // em pé
  else if (n == "braco_30" || n == "braco_60") let(v = n == "braco_30" ? 30 : 60, i = _bra(v)[0])
    translate([0, 0, Z_PISO + 8.5 + h_fr(v)]) rotate([180, 0, 0]) rotate(-ang_fr(i)) translate([0, 0, -H_GIRO]) montada(n);   // de cabeça para baixo
  else if (setor(n, "ombro_setor_") >= 0) translate([0, 0, Z_OMBRO + 6]) rotate([180, 0, 0]) rotate(-meio(OMBRO_CORTE, setor(n, "ombro_setor_"))) translate([0, 0, -H_GIRO]) montada(n);
  else if (setor(n, "deck_terco_") >= 0) rotate(-meio(DECK_CORTE, setor(n, "deck_terco_"))) translate([0, 0, -H_GIRO - Z_OMBRO]) montada(n);
  else if (n == "canaleta" && D_) translate([0, 0, 10 - Z_OMBRO]) rotate(-A_FEIXE) translate([0, 0, -H_GIRO]) montada(n);   // D4: fundo na mesa (com 34,6 mm de largura, o fundo em ponte não sai)
  else if (n == "canaleta") translate([0, 0, Z_OMBRO]) rotate([180, 0, 0]) rotate(-A_FEIXE) translate([0, 0, -H_GIRO]) montada(n);   // aberta para cima
  else if (setor(n, "tambor_setor_") >= 0) rotate(-meio(TAMBOR_CORTE, setor(n, "tambor_setor_"))) translate([0, 0, -H_GIRO - Z_OMBRO - 3]) montada(n);
  else if (setor(n, "tambor_anel_") >= 0) translate([0, 0, Z_COROA]) rotate([180, 0, 0]) rotate(-meio(TOPO_CORTE, setor(n, "tambor_anel_"))) translate([0, 0, -H_GIRO]) montada(n);   // r18g: de cabeça para baixo
  else if (n == "porta") rotate(-(P_A0 + P_A1) / 2) translate([0, 0, -H_GIRO - P_Z0]) montada(n);
  else if (n == "cassete") rotate(-ANG_CAS[0]) translate([0, 0, -H_GIRO - (Z_MINI[0] - 34)]) montada(n);             // em pé (placa curva)
  else if (n == "trilho_cassete") translate([0, 0, 8]) rotate([-90, 0, 0]) trilho_c();                             // deitado, canal para cima
  else if (n == "chamine") translate([0, 0, 7.4]) rotate([0, 90, 0]) translate([-R_CHAMINE, 0, -(Z_OMBRO + 4)]) rotate(-A_CHAMINE) translate([0, 0, -H_GIRO]) montada(n);   // deitada, U para cima
  else if (n == "bandeja_gota") translate([0, 0, -H_GIRO - Z_OMBRO - 4]) montada(n);
  else if (n == "cilindro_camara") translate([0, 0, -H_GIRO - Z_OMBRO - 4]) montada(n);
  else if (n == "guia_saidas") translate([0, 0, -H_GIRO - CIL_TOPO]) montada(n);
  else if (setor(n, "coroa_terco_") >= 0) translate([0, 0, Z_COROA + H_COROA]) rotate([180, 0, 0]) rotate(-meio(COROA_CORTE, setor(n, "coroa_terco_"))) translate([0, 0, -H_GIRO]) montada(n);
  else if (setor(n, "piso_coroa_terco_") >= 0) rotate(-meio(PISO_COROA_CORTE, setor(n, "piso_coroa_terco_"))) translate([0, 0, -H_GIRO - Z_COROA + 4]) montada(n);
  else if (n == "tampao_ph" && D_) rotate([180, 0, 0]) translate([-cam_ph_xy()[0], -cam_ph_xy()[1], -Z_CAM - cam_topo_bloco() - 2]) rotate(-CEL_ROT) translate([-CEL_XY[1][0], -CEL_XY[1][1], -H_GIRO]) montada(n);   // D3: da célula C
  else if (n == "tampao_ph") rotate([180, 0, 0]) translate([-cam_ph_xy()[0], -cam_ph_xy()[1], -H_GIRO - Z_CAM - cam_topo_bloco() - 2]) montada(n);   // aba na mesa
  else if (n == "suporte_frascos") translate([0, 0, -SUPFR_Z[0]]) rotate(-(FRX_A[0] + FRX_A[1]) / 2) translate(-pol(232, (FRX_A[0] + FRX_A[1]) / 2, 0)) montada(n);   // placa na mesa
  else if (n == "suporte_frascos_padrao") translate([0, 0, -SUPFR_Z[0]]) rotate(-134.5) translate(-pol(240, 134.5, 0)) montada(n);   // D6: placa na mesa
  else if (n == "tampa_sondas") translate([0, 0, 5]) rotate([180, 0, 0]) translate([0, 0, -H_GIRO - Z_COROA - H_COROA + 5]) montada(n);   // r18g: aba na mesa
}

// FIXADORES(): todos os parafusos no MUNDO, para o validador e para ver no 3D
function gzl(L) = [for (f = L) [f[0], f[1] + [0, 0, H_GIRO], f[2], f[3], f[4], f[5]]];
function FIXADORES() = concat(F_PRATO_ROL, F_ROL_BASE, F_POSTE, D_ ? F_SUPFR : [], PAD_ ? F_SUPP : [],
  gzl(concat(F_TRAVA, F_PISO, F_COLUNA_C, F_COL_PISO, F_COL_OMBRO, F_BRACO, F_DECK, F_TAMBOR, F_TAMBOR_PE, F_ANEL, F_TRILHO, F_CHAMINE, F_CANALETA,
             F_CILINDRO, F_SUPORTE, F_GUIA, F_COROA)));
// para ver os parafusos no 3D (mostrar_fixadores no painel)
module fixadores_vis() for (f = FIXADORES()) color(f[4] == "esc" ? "#c0c6cc" : "#9aa3a8") translate(f[1]) eixo(f[2]) {
  if (f[4] == "esc") cylinder(d1 = 6.6, d2 = 3, h = 1.7, $fn = 16); else translate([0, 0, -2]) cylinder(d = 5.5, h = 2, $fn = 16);
  cylinder(d = 2.9, h = f[3] + 5.5, $fn = 12);
  color("#c9a227") translate([0, 0, f[3]]) cylinder(d = 4.6, h = 5.7, $fn = 16);
}
if (PECA == "-") {} else if (PECA == "LISTA") { echo(LISTA = LISTA_PECAS); echo(TESTES = TESTES); echo(FIX = FIXADORES()); echo(ANG = concat([for (k = [0:len(_gav(30, false)) - 1]) [str("berco_30#", k), ang_fr(_gav(30, false)[k])]], [for (k = [0:len(_gav(30, true)) - 1]) [str("berco_30_ag#", k), ang_fr(_gav(30, true)[k])]],
                       [for (k = [0:len(_gav(60, false)) - 1]) [str("berco_60#", k), ang_fr(_gav(60, false)[k])]], [for (k = [0:len(_gav(60, true)) - 1]) [str("berco_60_ag#", k), ang_fr(_gav(60, true)[k])]],
                       [for (k = [0:NC - 1]) [str("cassete#", k), ANG_CAS[k]]])); echo(EIXO = [P_EIXO + [0, 0, H_GIRO], 0.6 / (2 * (R2 - 0.5) * sin((P_A1 - P_A0) / 2)) * 180 / PI]); } else if (MONTADA) montada(PECA, INST); else if (PECA != "") peca(PECA);
else if (vista == "cima") intersection() { torre(); translate([-500, -500, -10]) cube([1000, 1000, z_corte_cima + 10]); }
else torre();

echo(str("TORRE: Ø", 2 * R1, " × ", H_GIRO + Z_COROA + H_COROA, " mm (gira ±172° sobre o prato fixo) · ", N_F, " gavetas (curso ", TRAVA, ") · ", NC, " cassetes de 4 minis = ", 4 * NC, " canais"));
