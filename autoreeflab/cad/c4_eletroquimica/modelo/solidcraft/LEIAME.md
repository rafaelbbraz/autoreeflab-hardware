# Régua das sondas (C4) no SolidCraft (T74, 06/12/2026)

A `regua()` do `../c4.scad` refeita como modelo paramétrico no SolidCraft, nas coordenadas do modelo (origem na borda de
cima do vidro do sump, x para dentro do sump). Parâmetros com os nomes do `c4.scad`: VIDRO 10, T_DENTRO 5,
X_S = VIDRO + T_DENTRO + 22, GS_L 80, Z_RB −86, H_RG 8, Y_ORP 14, Y_PH 40, Y_T 66, FURO_SONDA 12,6, REB_SONDA 16,4,
FURO_HASTE 18,6, REB_HASTE 22,4, REB_H 2, Y_PAR1 27, Y_PAR2 53, D_PASSA 3,4.

- `regua.sc` (9 features: a régua, os 3 furos das sondas, os 3 rebaixos dos anéis de silicone, os 2 M3 de nylon),
  `regua.step`, `regua.stl`.
- **Conferido:** 18 775,03 mm³, igual à conta analítica (18 774,9). OpenSCAD: 18 829,1. Diferença booleana:
  SolidCraft − OpenSCAD = 0,01 mm³; OpenSCAD − SolidCraft = 52,3 mm³ (só o facetamento dos furos).
- **Vidro do sump (ESTIMADO no LEIAME):** VIDRO é parâmetro; 10 → 12 mm desloca a régua 2 mm para dentro do sump
  (x 15–52 → 17–54) sem mudar o volume, como no OpenSCAD.

## Tampa da caixa (T81)
`tampa_caixa.sc` / `.step` / `.stl`: o `tampa_caixa()` do `../c4.scad` no SolidCraft, nas coordenadas do modelo (a tampa
fecha a boca da caixa em X_BOCA = −56, por fora do vidro). Parâmetros: X_BOCA, T_TAMPA 4, Y0 99 / Z0 −131 (canto do
interior), W_IN 156, H_IN 98, ABA 11 (PAR 3 + ABA_CX 8), CANAL_IN 0,3, CANAL_OUT 2,7, CANAL_H 1,6, D_PASSA 3,4.
- Placa = o interior crescido 11 (retângulo arredondado, raio 11); canal da junta de silicone (cordão Ø2) entre o
  interior crescido 0,3 e 2,7, com 1,6 de fundo, na face de dentro; 7 M3 escareados (90°, Ø6,9) pela face de fora.
- **Conferido:** 82 629,62 mm³ = a conta (placa 85 024,5 − canal 1 986,9 − furos 408,0). Contra o OpenSCAD:
  SolidCraft − OpenSCAD = 97,8 mm³ (a gravação "AutoReefLab · C4", não modelada), OpenSCAD − SolidCraft = 22,7 mm³
  (facetamento dos furos). Esboços com 0 graus de liberdade.
- **Paramétrico:** H_IN 98 → 108 aumenta o volume em 7 043,2 mm³ = placa (+7 120) − canal (+76,8), com os furos de cima
  acompanhando.

## Presilha dos cabos (T84)
`presilha.sc` / `.step` / `.stl`: a `presilha()` do `../c4.scad` no SolidCraft. Bloco de 22 × 72 × 12 por fora da
prateleira do gancho; para cada sonda (Y_ORP, Y_PH, Y_T) um canal de pressão em X_PENTE = XB − 16: assento Ø3,4 do cabo
(Ø2,8), fenda de entrada de 2,4 até a face e chanfro em V (quadrado de 3 a 45°, losango num esboço); 2 M3 de nylon com
rebaixo Ø6,5 da cabeça.
- **Conferido:** 17 759,26 mm³ = a conta (bloco 19 008 − 3 canais 741,7 − 2 furos 507,2). Contra o OpenSCAD: 0,01 /
  26,1 mm³ (facetamento). Esboço com 0 graus de liberdade. Mover Y_PH 2 mm desloca o canal inteiro, mesmo volume.

## Haste da temperatura (T85)
`haste.sc` / `.step` / `.stl`: a `haste()` do `../c4.scad` no SolidCraft. Tubo de PETG Ø18 × 105 com aba Ø24 × 3 no
topo (apoia no anel de silicone da régua), furo Ø13,6 da Micro PT-1000 e, no fundo de 3, o furo Ø6,6 da rosca 1/4"-28
(a porca de nylon aperta por baixo). Posição: X_S, Y_T; topo em Z_TP = −ALT_AGUA + 65; fundo em Z_TP − L_HASTE + AJ_T.
- **Conferido:** 12 720,72 mm³ = a conta (12 720,4). Contra o OpenSCAD: 206 mm³ em cada sentido (o facetamento num tubo
  longo tira de uma parede e põe na outra; o líquido é zero).
- **Nível da água (ESTIMADO no LEIAME):** ALT_AGUA é parâmetro; 140 → 160 mm desce a haste inteira 20 mm, mesmo volume.

## Gancho das sondas (T86)
`gancho.sc` / `.step` / `.stl`: o `gancho_sondas()` do `../c4.scad` no SolidCraft. O perfil (ponte sobre o vidro, perna
de fora, prateleira da presilha, perna de dentro, pé da régua e mão-francesa a 45°) é um polígono só, com os 14 vértices
em expressões de VIDRO, ABRE, T_PONTE, T_FORA, T_DENTRO, ABA_Z0/1, Z_RB e Z_PE, extrudado em GS_L = 80. Furos: 2 travas M4
de nylon (Ø4,5 pela perna de fora, porca sextavada de 7,2 do lado do vidro), 2 M3 da presilha (com porca sextavada de 5,8
por baixo da prateleira) e 2 M3 da régua no pé. Os sextavados são desenhados por 6 linhas em expressões (o comando de
polígono não aceita centro em expressão).
- **Conferido:** área do perfil 1 072 mm² × 80 − furos e porcas 787,0 = 84 972,97 mm³ = a conta. Contra o OpenSCAD:
  11,7 / 17,0 mm³ (orientação dos sextavados e facetamento). Esboços com 0 graus de liberdade.
- **Vidro do sump:** VIDRO 10 → 12 desloca o gancho inteiro 2 mm (com travas, porcas e furos), mesmo volume.

## Gancho da caixa (T87)
`gancho_caixa.sc` / `.step` / `.stl`: o `gancho_caixa()` do `../c4.scad`. Perfil em U de 8 vértices em expressões
(ponte, perna de fora até GC_ZB −90, perna de dentro até −30), extrudado em GC_L = 60 a partir de GC_Y0 = 121,5; 2 travas
M4 de nylon com porca sextavada (GC_Y0 + 15 e GC_Y0 + GC_L − 15) e 2 insertos M3 (Ø4 × 6,3) onde a caixa aparafusa.
- **Conferido:** perfil 1 068 mm² × 60 − travas 483,4 − insertos 150,8 = 63 445,79 mm³ = a conta. Contra o OpenSCAD:
  0,01 / 4,9 mm³. VIDRO 10 → 12 desloca o gancho 2 mm, mesmo volume.

## Tampa da régua (T88)
`tampa_regua.sc` / `.step` / `.stl`: a `tampa_regua()` do `../c4.scad`. Placa de 37 × 80 × 3 sobre a régua (de Z_RB + 8
a Z_TP), 2 ressaltos Ø10 × 3 com a porca de nylon M3 (sextavado de 5,8, vértice como no OpenSCAD), furos Ø12,8 (ORP e pH)
e Ø18,8 (haste) e 2 M3. Prende os anéis de silicone nos rebaixos da régua.
- **Conferido:** 7 532,76 mm³ = a conta. Contra o OpenSCAD: 33,0 / 18,5 mm³ (a gravação "ORP · pH · T", não modelada,
  e o facetamento).

## Caixa da eletrônica (T89)
`caixa.sc` / `.step` / `.stl`: a `caixa()` do `../c4.scad` no SolidCraft, a peça mais complexa das sondas, feita em 3
etapas conferidas uma a uma:
1. **Casca + aba + interior:** casca de 44 × 162 × 104 com cantos R3 (PAR), aba de 14 mm com cantos R11 (PAR + ABA_CX)
   e chanfro de 8 a 45° que termina exatamente no contorno da casca, interior de 156 × 98 × 41 (W_IN, H_IN, D_IN).
   158 054,57 mm³ = a conta (158 054,5).
2. **Colunas e trilhos:** 12 colunas Ø7 × 13,5 dos 3 ISCCB-2, 4 colunas Ø6,5 × 8 do Pico W (2 com os pinos de posição
   Ø1,8 na ponta do USB), 2 trilhos de 11 × 4 × 24 do regulador com as ranhuras da placa (1,4 × 1,0). 167 415,11 mm³ =
   a conta (167 415,1).
3. **Furos:** 3 gotas truncadas dos prensa-cabos M16 e 1 do M12 no fundo (desenhadas como no `gota()`: círculo + ponta a
   45° cortada, para imprimir sem suporte), dreno em labirinto (desce, anda 5 mm dentro da aba e sai por baixo), 7
   insertos M3 da tampa na aba, 12 insertos M2,5 nas colunas, 2 furos M3 do gancho e os 2 furos do Pico com o sextavado
   da porca de nylon M2 por trás. 163 354,70 mm³ (conta 163 354,4). A marca "C4 · pH ORP T" gravada 0,6 no topo tira
   36,7 → **163 318,01 mm³**.
- **Contra o OpenSCAD:** 188,0 / 81,9 mm³ (0,1 %: facetamento dos furos e cantos redondos e a fonte da gravação).
- Esta conferência achou um erro no `video/_e3/compara_malhas.sh`: com caminho relativo, o import falhava e o script
  dava "A − B vazio, B − A = tudo". Agora ele usa caminhos absolutos.
- Com ela, as sondas têm **as 8 peças impressas no SolidCraft**.
