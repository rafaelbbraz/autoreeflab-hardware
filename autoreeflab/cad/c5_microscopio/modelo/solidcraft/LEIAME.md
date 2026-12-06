# Berço da lâmina do C5 no SolidCraft (T72, 06/12/2026)

O `berco()` do `../c5.scad` refeito como modelo paramétrico no SolidCraft, nas coordenadas do mundo do modelo (topo da
mesa do OpenFlexure em Z_ST = 154). Parâmetros com os nomes do `c5.scad`: LAM_L 75,5, LAM_W 25,5, H_LAM 2,5, FOLGA 0,2,
BER_X 46, BER_Y 24, SAIA_X 33, SAIA_H 8, Z_ST 154, NUT_XY = 24,5/√2, GR_X 41, GR_Y 18, D_PASSA 3,4, D_INS 4.

- `berco.sc` (12 features nomeadas: placa, 2 saias, bolso da lâmina, 4 furos para as porcas M3 da mesa, 4 furos de
  inserto dos grampos), `berco.step`, `berco.stl`.
- **Conferido:** 15 460,68 mm³, igual à conta analítica (placa + saias − bolso = 15 853,06; − 4 furos Ø3,4 × 2,5 − 4
  insertos Ø4 × 6). OpenSCAD: 15 460,4. Diferença booleana: SolidCraft − OpenSCAD = 7,6 mm³ (a gravação "C5 / entra",
  que ficou fora daqui); OpenSCAD − SolidCraft = 6,6 mm³ (facetamento dos furos).
- **Para a lâmina comprada:** o LEIAME do C5 manda conferir H_LAM (espessura da µ-Slide, ESTIMADA) antes de imprimir.
  Aqui basta mudar o parâmetro: H_LAM 2,5 → 3,0 sobe o topo para 157 e o volume em 1 206,9 mm³ (área da placa × 0,5).

## Grampos (T83)
No mesmo `berco.sc`, os 2 grampos (`grampo(k)` do `c5.scad`): barras de 14 × 44 × 3 (GR_X0 31, GR_X1 45, GR_MEIA 22,
GR_T 3) que assentam em Z_ST + H_LAM, com os furos Ø3,4 nos mesmos GR_X / GR_Y dos insertos do berço (alinhados por
construção). 1 793,52 mm³ cada = a conta; contra o OpenSCAD: 0,0 / 2,7 mm³ (facetamento). Com H_LAM 2,5 → 3,0 o berço
engrossa e os grampos sobem 0,5 junto (z 157–160), sem mudar de volume. `berco.stl` só o berço; `grampos.stl` os 2 grampos.

## Base (T94)
`base.sc` / `.step` / `.stl`: a `base()` do `../c5.scad`. Bandeja de 228 × 234 (BX × BY) com fundo de 4 (TB, o suporte
do OpenFlexure assenta em z = TB) e borda de 2,5 × 10, rebaixada a 1,5 na saída da gaveta (y −45…85, lado +x), anel do
frasco de RO (60 mL, Ø42 + 0,8 de folga + 2 × 2,4), 8 M3 escareados das 4 travas e 4 da caixa, e as gravações "RO" e
"AutoReefLab · C5 microscopia de fluxo".
- **Conferido:** 213 408 + borda 22 850 − saída da gaveta 2 762,5 + anel 3 404,59 − 12 furos 699,48 = 236 200,61 mm³; o
  SolidCraft deu 236 200,67. Com as gravações: 236 154,74 mm³. Contra o OpenSCAD: 66,3 / 67,5 mm³ (facetamento do anel
  e dos escareados, e a fonte).
- **Gravações conferidas antes** (no C6 duas estavam em cima de outras coisas): o título fica em x −76…−4, y −59…−55,
  fora do suporte do OpenFlexure (interseção 0) e longe dos furos; o "RO" fica a 5 mm do anel.

## Caixa da eletrônica e tampa (T95)
`caixa.sc` / `.step` (2 corpos) e `caixa.stl`, `tampa_caixa.stl`: a `caixa()` e a `tampa_caixa()` do `../c5.scad`, no
lugar de montagem.
- **Caixa:** casca 184 × 48 × 114 (frente 5, paredes 3; 180 216 mm³ = conta), + 5 colunas da tampa (as de baixo a z 28:
  a chave passa por cima da borda da base), 4 ressaltos da base, 4 colunas Ø8,5 × 12 da placa perfurada (o fio da mini
  sai do passa-fio até y 128) e 2 ressaltos Ø9 da presilha do tê: 207 387,75 mm³ (conta 207 389,02; a diferença de 1,27
  é exata: os ressaltos do tê começam 0,01 dentro da parede e têm 7,49 de interior). + berços das 3 minis com folga do
  motor, passa-fios e rasgos da abraçadeira, 2 furos em gota dos prensa-cabos M12 (24 V e cabo da gaveta do Pi), 15
  insertos, 2 furos da presilha e as gravações "C5", "RO", "amostra", "descarte": **203 279,72 mm³**. Contra o OpenSCAD:
  39,4 / 59,6 mm³.
- **Tampa:** 184 × 3 × 114 com 5 M3 escareados: 62 928 − 5 × 49,21 = 62 681,95; o SolidCraft deu 62 681,97; com
  "AutoReefLab · C5" gravado, 62 554,06. Contra o OpenSCAD: 99,9 / 113,7 mm³ (a fonte das letras de 8 mm, como na tampa
  do C6).
- Gravações conferidas antes: os nomes das minis ficam 4 mm acima dos rasgos e fora da presilha do tê; o "C5" fica longe
  dos prensa-cabos; o título da tampa fica longe dos 5 furos.

## Presilha do tê (T96)
`presilha_te.sc` / `.step` / `.stl`: a `presilha_te()` do `../c5.scad`. Bloco de 32 × 12 × 20 na frente da caixa; o RO e
a amostra entram pelos lados no canal Ø3,4 (y 106, z 100), o coletor sai por cima pelo rasgo do barb; tê e mangueiras
entram por pressão pela fenda de 2,6 da frente. 2 M3 passantes até os insertos da caixa.
- **Conferido:** 7 680 − canal e fenda 663,60 (fenda ∩ canal = meio segmento de círculo de 3,94 mm² × 32) − bolso do tê
  244,11 − rasgo do barb 178,02 − furos 217,91 = 6 376,36 mm³; o SolidCraft deu 6 376,32. Contra o OpenSCAD: 0,05 /
  6,4 mm³ (facetamento).

## As 4 travas do suporte (T97)
`travas.sc` / `.step` (4 corpos) e `trava_fd.stl`, `trava_ef.stl`, `trava_et.stl`, `trava_t.stl`: as `trava(i)` do
`../c5.scad`. Cada uma é a coluna (prisma da envoltória 2D das 2 metades, uma alinhada com cada face do suporte, 62 de
altura) + a língua de cima (casca das lajes de z 50–51 e 58–62, com o lado de baixo a ~45°), recortadas da casca do
suporte do OpenFlexure com folga de 0,15 (o suporte não é furado), e 2 insertos M3 por baixo.
- **Construção:** coluna e língua por esboços com os pontos de TRAVAS; a língua por loft entre os 2 perfis. Na trava_ef
  os perfis têm 6 e 8 vértices, e o loft ligava os vértices errados (faltavam 21 mm³): lá a língua é feita como a casca
  convexa exata das 32 quinas das lajes, um prisma cortado pelas 14 faces não horizontais da casca (cada corte é um
  esboço no plano da face, com a normal exata; arredondada, os vértices não fechavam com os da coluna e o join falhava).
  A casca do suporte (`suporte_folga()`, 186 triângulos) entra como malha convertida em sólido, só para o recorte.
- **Conferido contra o OpenSCAD:** fd 18 584,5 mm³ (0,03 / 1,94), ef 18 884,9 (0,03 / 1,94), et 13 660,8 (0,02 / 1,99),
  t 14 038,1 (0,02 / 2,0): o que sobra é só o facetamento dos insertos.
- Com elas, **todas as peças impressas da microscopia estão no SolidCraft** (base, 4 travas, berço, 2 grampos, caixa,
  tampa, presilha do tê).
