# Câmara óptica do C6 no SolidCraft (T71, 06/12/2026)

O corpo da câmara (`corpo_cam_local()` do `../c6.scad`) refeito como modelo paramétrico no SolidCraft, com os nomes de
parâmetro do `c6.scad`: HB 25, HCAM 36, FUNDO 6, POCO 13, ZB 21, AP_LED 2, AP_DET 3, R_FEX 9,5, R_FEM 10, SEDE 12,9,
QDET 15, T_OPA 5, T_CHL 3, RUBI 3, RUBI_X −11, RUBI_Y −10,5. Sem os insertos (estes ficam no `c6.scad`).

- `camara.sc`: o projeto (13 features nomeadas: corpo, poço da cubeta, aberturas, sedes, bolsos dos detectores, poço do
  rubi e os 2 furinhos). `camara.step` e `camara.stl` (qualidade fina) e `camara.glb` exportados dele.
- **Conferido:** volume 74 650,4 mm³, igual à conta analítica em cada etapa (84 930 → 74 814,4 → 74 662,8). O do OpenSCAD
  dá 74 729,5 (círculos em polígono inscrito cortam menos). Diferença booleana das malhas: SolidCraft − OpenSCAD = 0,02 mm³,
  OpenSCAD − SolidCraft = 76,9 mm³ (só o facetamento dos círculos).
- **Paramétrico:** T_OPA 5 → 4 mm baixa o volume em 94,3 mm³, como previsto (sede 1 mm mais curta, bolso 1 mm mais longo).
- Feito na sessão sem janela do SolidCraft (MCP); abra `camara.sc` no app para editar.
- **Furinhos paramétricos (T78):** os 2 furinhos de Ø1 (LED azul → rubi e rubi → detector da clorofila) tinham base,
  direção e comprimento em números. Agora saem de P1X −7,5, P2Y −8, RUBI_X, RUBI_Y e D_FURINHO (os P1, P2 e RUBI_C do
  `c6.scad`): a direção é o vetor até o rubi e o comprimento, a distância. Mesmo volume (74 650,4 mm³). Teste: RUBI_X −11 →
  −12 move o poço e os furinhos reapontam para ele; volta ao desfazer. Com isso todas as cotas da câmara seguem parâmetros.

## Tampa da câmara (T79)
`tampa_camara.sc` / `.step` / `.stl`: o `tampa_camara()` refeito no SolidCraft (bloco, saia com rebordo, labirinto de
luz, topo da cubeta, bolso dos 2 conectores, 2 furos dos tubos FEP, 2 rebaixos + furos M3, pino do rubi), com os mesmos
nomes de parâmetro. 35 101,9 mm³ = a conta. Contra o OpenSCAD corrigido: SolidCraft − OpenSCAD = 12,6 mm³ (a gravação
"C6", não modelada aqui), OpenSCAD − SolidCraft = 39,1 mm³ (facetamento dos furos). Foi refazendo esta peça que apareceu
o defeito da saia (ver o LEIAME do modelo, "Correção T79").

## Bucha do LED e espaçadores dos detectores (T82)
`optica_pecas.sc` / `.step` / `.stl`: 3 corpos, lado a lado (bucha em x 0, espaçador OPA em 30, CHL em 60), como o
`bucha_local()` e o `espacador_local(tf)` do `c6.scad`. Os comprimentos saem das cotas da câmara:
L_BUCHA = HB − (R_FEX + T_EX) − 0,1 = 10,4; L_OPA = HB − (R_FEM + T_OPA) − 0,1 = 9,9; L_CHL = HB − (R_FEM + T_CHL) − 0,1 = 11,9.
- Bucha: Ø12,6 com furo Ø5,2 do LED e rebaixo Ø6,1 da aba (LED_ABA 1). Espaçadores: 14,6 × 14,6 (QDET − 0,4) com furo Ø7 e
  janela do OPT101 de 7,4 × 10,4 × 4 na ponta de fora.
- **Conferido:** 1 067,52 + 1 575,39 + 1 924,74 = 4 567,64 mm³ = a conta. OpenSCAD: diferença só de facetamento
  (21,1 mm³ por fora da bucha; 4,7 mm³ nos furos).
- **Para o filtro comprado:** o RG665 tem 3,00 ± 0,2 mm (Edmund #54-659). T_CHL 3 → 3,2 encurta o espaçador da
  clorofila para 11,7 e baixa 34,94 mm³ (= 0,2 × a seção 174,68 mm²); as outras 2 peças não mudam.

## Base (T90)
`base.sc` / `.step` / `.stl`: a `base()` do `../c6.scad`. Bandeja de 232 × 200 (BW × BD) com fundo de 4 (TB) e borda de
2,5 × 10 (RIM, segura uma gota), 3 anéis dos frascos (Ø do frasco + 0,8 de folga + 2 × 2,4 de parede, 10 de altura:
60 mL Ø42 para OPA e RO, 30 mL Ø33 para o padrão), 8 furos M3 escareados a 90° por baixo (4 da câmara, 4 da caixa) e as
gravações de 0,6 mm.
- **Conferido:** 185 600 + borda 21 350 + anéis 9 535,9 − furos 466,3 = 216 019,6 mm³; o SolidCraft deu 216 019,59. Com
  as gravações: 215 934,97 mm³. Contra o OpenSCAD: 146 / 141 mm³, sendo 77 / 66 fora das gravações (facetamento dos
  anéis e dos escareados) e o resto na fonte.
- **Defeito achado e corrigido no `c6.scad`:** o título "AutoReefLab · C6 fluorímetro" ficava no meio (x 80–152,
  y 10–14) e cruzava o nome "OPA" (x 101–111, y 9–13) e encostava em "padrão NH4+": a gravação sairia ilegível. Agora ele
  fica na frente da câmara (centro x 42, de 6 a 78). Versão anterior em `../_antes/c6.antes_T90.scad`; `exportar.sh`
  e `imprimibilidade.py` rodados de novo (todas na A1, sem suporte).

## Caixa da eletrônica (T91)
`caixa.sc` / `.step` / `.stl`: a `caixa()` do `../c6.scad` (posição de montagem; imprime com a frente na mesa). Feita em 3
etapas:
1. **Casca:** 220 × 44 × 120 (CX, Y_PF…Y_CT, CZ), frente de 5 (FW), paredes de 3 (PAR), aberta atrás para a tampa.
   210 156,00 mm³ = a conta.
2. **Colunas e ressaltos:** 6 colunas 9 × 9 da tampa, 4 ressaltos da base (saem da frente: sem suporte), 8 colunas Ø7 da
   placa A e da perfurada, 4 colunas Ø6,5 do Pico W com os 2 pinos de posição, 3 ressaltos Ø9 da presilha do coletor e o
   bloco da presilha das linhas. 241 283,35 mm³ (conta 241 283,4, já sem a coluna da placa A que fica dentro do bloco e o
   canto do bloco dentro da coluna da tampa).
3. **Cortes:** berços das 5 minis com a folga do motor, passa-fios e os 2 rasgos da abraçadeira de cada uma, 4 furos dos
   cabos da câmara, furo em gota do prensa-cabo M12 na parede direita (ponta para cima na impressão), 6 insertos da
   tampa, 4 da base, 8 das placas, 5 das presilhas com os furos passantes, os 2 furos do Pico com o sextavado da porca de
   nylon M2 na frente e a marca "C6 · C10". **235 082,28 mm³**.
- **Contra o OpenSCAD (235 123,1):** 34,7 / 69,4 mm³ (0,04 %: facetamento e fonte).

## Tampa da caixa e presilhas (T92)
- `tampa_caixa.sc` / `.step` / `.stl`: placa de 220 × 3 × 120 com 6 M3 escareados a 90° (TAMPA_XZ) e "AutoReefLab · C6"
  gravado 0,6 por fora. 79 200 − 6 × 49,21 = 78 904,74 mm³; o SolidCraft deu 78 904,76; com a gravação 78 776,15. Contra o
  OpenSCAD: 100 / 114 mm³, sendo 0,3 / 3,2 fora da gravação (o resto é a fonte).
- `presilhas.sc` / `.step` (2 corpos) e `presilha_coletor.stl`, `presilha_linhas.stl`: presilhas de pressão (a mangueira
  entra pela fenda da frente, mais estreita, e trava no canal). Coletor: 124 × 12 × 16, canal Ø3,4 com fenda de 2,6, 3
  bolsos dos tês (corpo 6,4 e barb 3,4), 3 M3 passantes; 19 941,01 mm³, contra o OpenSCAD 15,1 / 21,6. Linhas: 20 × 12 ×
  22, canal do descarte Ø3,4 (fenda 2,6) e da amostra Ø1,8 para o PTFE de 1/16" (fenda 1,3), 2 M3; 4 461,59 mm³, contra o
  OpenSCAD 0,05 / 6,4 (facetamento).
- **Defeito achado e corrigido no `c6.scad`:** os nomes "A", "OPA" e "NH4" da presilha do coletor estavam em TES + 20
  = 88, 128, 168, exatamente os x dos furos dos parafusos F_COL, na mesma altura (z 116): o furo Ø3,4 e a cabeça do
  parafuso apagavam as letras. Agora cada nome fica em cima do seu tê (x 68, 108, 148, z 116,5). Versão anterior em
  `../_antes/c6.antes_T92.scad`; STL e zip refeitos, imprimibilidade sem avisos.

## Tampas dos LEDs e coberturas dos detectores (T93)
`tampas_led_det.sc` / `.step` (2 corpos) e `tampa_led.stl`, `cobertura_det.stl`: a cópia 0 de cada uma no lugar de
montagem (a cópia 1 é a mesma peça girada 180° em volta da cubeta).
- **Tampa do LED:** chapa de 38 × 16 × 3 (CAP) no braço de 0°, furo Ø4 dos terminais e 2 M3 a ±15. 1 824 − 37,70 −
  54,48 = 1 731,82 mm³; o SolidCraft deu 1 731,83. Contra o OpenSCAD: 0,01 / 1,8 mm³.
- **Cobertura do detector (PETG preto: a placa FR4 deixa passar luz):** 35 × 22,5 × 10,1 (COB + placa) no braço de
  90°, rebaixo da placa de 30,4 × 18,4 × 1,6, cavidade dos componentes de 15 × 12 × 6,5 além do rebaixo, furo Ø4,5 do
  cabo e 2 M3 a ±12. 7 953,75 − 894,98 − 1 170 − 31,81 − 154,34 = 5 702,62 mm³ = o SolidCraft. Contra o OpenSCAD:
  0,02 / 3,97 mm³.
- **Encaixe conferido:** interseção com a câmara e com a tampa da câmara = 0 mm³ (só as faces se tocam; a saia da
  tampa tem os recortes nos braços).
- Com elas, **todas as peças impressas do fluorímetro estão no SolidCraft**: base, câmara, tampa da câmara, buchas,
  espaçadores, tampas dos LEDs, coberturas, caixa, tampa da caixa e as 2 presilhas.

## C6d (06/12/2026)
A base, a caixa, a tampa da caixa e as presilhas mudaram na C6d (miolo reorganizado, casco novo). Os .sc antigos delas saíram daqui; as peças novas (casco, base, caixa, tampa, régua das minis, presilha do coletor e berço) estão em `../stl/` e no `../c6.scad`. As peças da óptica abaixo continuam valendo.
