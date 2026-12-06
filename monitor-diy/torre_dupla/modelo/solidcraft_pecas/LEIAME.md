# Torre dupla · peças no SolidCraft

Cada peça é a do `../torre.scad` (TIPO "D", aberto pelo `../../ver_3d_D.scad`) refeita no SolidCraft e conferida contra
o OpenSCAD (`video/_e3/compara_malhas.sh` do site). O cassete (T73) está em `../solidcraft_cassete/` e copiado aqui
para o pacote.

## Trilho do cassete e trava do giro (T101)
`trilho_trava.sc` / `.step` (2 corpos) e `trilho_cassete.stl`, `trava_giro.stl`.
- **Trilho do cassete** (16 cópias, 2 por cassete): `trilho_c()`, barra de 10 × 8 × 161 (Z_COROA − Z_OMBRO − 9) com o
  canal da placa de 4,5 × 3,3 a partir de z 23 (TR_BL: 0,25 de folga na placa de 4) e o inserto M3 (Ø4 × 7) embaixo.
  12 880 − 2 049,3 − 87,84 = 10 742,86 mm³ = o SolidCraft. Contra o OpenSCAD: 0,1 / 0,8 mm³.
- **Trava do giro** (1): `trava_giro()`, placa em setor de anel de 18,5° (−93,5° a −75°, r 177 a 195, 3 de espessura)
  com 2 M3 escareados por baixo (a −90,5° e −87,5°, r 183), o bloco do pino de esfera girado a −81° (12 × 10, com o
  inserto M4 Ø5,6 radial) e o batente de 7 × 8 × 6,5 a −90°. 3 329,01 mm³. Contra o OpenSCAD (3 332,6): 6,6 / 9,3 mm³
  (facetamento dos arcos e dos furos).

## Chaminé (T102)
`chamine.sc` / `.step` / `.stl`: a `chamine()` do `../torre.scad` no referencial da peça (sem o `rotate(A_CHAMINE = 100)`
e o `translate(R_CHAMINE = 182)`). Calha em U de 13,4 × 16 × 162 (do ombro + 4 à coroa − 4), aberta para dentro, com
parede de trás de 1,8 e laterais de 2; leva o 12 V e os 3 fios do deck até a coroa.
- 5 pares de fendas de abraçadeira de nylon 2,5 (1,6 × 3,2 × 6, a 30 mm) que atravessam a parede de trás (r18f), a
  entrada dos fios embaixo (vêm pelo deck) e o pé de 13,4 × 9,6 × 8 com 2 insertos M3 (M3 por baixo do deck).
- **Conferido:** 35 751,2 − U 22 550,4 − fendas 112,32 − entrada 195,2 − insertos 175,68 = 12 717,6 mm³; o SolidCraft
  deu 12 717,60. Contra o OpenSCAD (com a transformação desfeita): 0,2 / 1,6 mm³.

## Guia das saídas (T103)
`guia_saidas.sc` / `.step` / `.stl`: a `guia_saidas()` do `../torre.scad`, o anel em cima do cilindro da câmara (r 92 a
105 = R_CIL − 8 a R_CIL + 5, 7,8 de altura) com um sulco de pressão de 3,8 por mangueira de saída: 27 sulcos (D3: 12 da
célula T + 15 da C), cada um no ângulo e na altura da sua via (14 na via de z 315, 6 de fundo; 13 na de z 318,8, 2,2 de
fundo), e 4 M3 escareados no topo do cilindro.
- **Conferido:** anel 62 755,83 − sulcos 5 562,79 (faixa de 3,8 dentro do anel: 2 [F(105) − F(92)] = 49,403 mm², com
  F(R) = ½ (y √(R² − y²) + R² asin(y/R)) em y = 1,9) − escareados 371,14 = 56 821,90 mm³; o SolidCraft deu 56 822,62.
  Os 0,72 a mais são reais: ver abaixo. Contra o OpenSCAD: 68,6 / 54,0 mm³ (facetamento do anel, $fn 120).
- **Observação (corrigida no T161, anel a partir de r 91):** os 4 furos ficam em r 95 (R_CIL − 5, alinhados com os ressaltos do cilindro da câmara)
  e a boca do escareado (Ø6,9) chega a r 91,55, 0,45 além da borda de dentro do anel (r 92): o assento da cabeça do M3
  escareado (ISO 10642, Ø6,72) fica com uma lasca aberta para o vão central. Para fechar, o anel teria de começar em
  r 91 (R_CIL − 9) ou a cabeça passar a panela. Decidido: anel a partir de r 91 (ver abaixo).
- **Corrigido no T161 (decisão: anel a partir de r 91):** `d3` (furo_central) passou a R_CIL − 9 mm no SolidCraft e o
  `torre.scad` passou a `anel(R_CIL + 5, R_CIL - 9, …)`. Os sulcos já atravessavam a faixa nova (começam em R_GUIA − 2 = 88).
  Volume 56 822,62 → 60 878,29 mm³ (+4 055,67; a conta da faixa r 91–92 menos os 27 sulcos dá ~4 056,8). Agora sobram 0,55 mm
  entre a boca do escareado e a borda. Versões antigas em `_antes/`.

## Canaleta (T104)
`canaleta.sc` / `.step` / `.stl`: a `canaleta()` do `../torre.scad` no referencial da peça (sem o `rotate(A_FEIXE = 90)`).
Calha de 178 × 38,6 × 10 por baixo do deck (de Z_OMBRO − 10 a Z_OMBRO), vão do feixe de 172 × 34,6 com fundo de 2,
gola Ø49 em volta do encaixe Ø44 na coluna central, ponta aberta (saem o 12 V e os fios), 2 orelhas com inserto M3 (M3
de cima, pelo deck), 5 pares de fendas de abraçadeira no fundo e os furos Ø5 de descida do HCl e do Tris (D4).
- **HCl:** os canais 4 e 12 têm a mesma descida (x 140,5, y −11,8): não é furo repetido por engano; o comentário do
  modelo diz que o HCl desce por um furo só e se divide num Y embaixo do deck. Aqui o furo é cortado uma vez.
- **Conferido:** SolidCraft 20 158,17 mm³; integração numérica independente das mesmas regiões (grade de 0,02 mm,
  camadas exatas em z) 20 158,3; contra o OpenSCAD 3,5 / 7,6 mm³ (facetamento).

## Tampa das sondas (T105)
`tampa_sondas.sc` / `.step` / `.stl`: a `tampa_sondas()` do `../torre.scad` (D3), o disco que fecha o topo da coroa:
Ø123,2 × 5 com a aba em cone por baixo (de r 59,1 a r 61,6, assenta no degrau da casca), furo Ø20 da sonda de EC no
centro da célula C (0, 20) e Ø15 do pH da célula T (48, −7,2).
- **Construção:** perfil revolvido em volta de z. O cone do OpenSCAD vai até z 2,51 e o cilindro de cima começa em
  z 2,5: o perfil corta o cone em z 2,5 (r 61,590) e sobe em degrau de 0,01 até r 61,6 (é o que a união do OpenSCAD dá;
  degrau desprezível na impressão).
- **Conferido:** tronco de cone 28 604,50 + cilindro 29 802,40 − furos 2 454,37 = 55 952,54 mm³ = o SolidCraft. Contra o
  OpenSCAD: 12,3 / 3,4 mm³ (facetamento, $fn 120).

## Suporte dos frascos externos (T106)
`suporte_frascos.sc` / `.step` / `.stl`: o `suporte_frascos()` do `../torre.scad` (D4), PETG, 1 peça: placa no chão
(casca convexa dos 2 copos r 48,4, de 2 quadradinhos de 1 mm a 18° e 55° no r 206,5 e dos círculos r 7 dos tubos a 70° e
63°, recortada em r 206,5: o prato e as orelhas ficam por dentro), parede em arco de 18° a 55° (r 206,5 a 212,5, 25 de
altura) que encosta nas orelhas do prato, 2 copos dos frascos de 1 L (HCl e Tris: Ø96,8 × 40, parede 2,5), 2 pentes com
a fenda de pressão dos tubos e 2 M3 escareados na parede.
- **Placa:** desenhada com `casca_circ.py` (tangentes e arcos exatos; os cantos dos quadradinhos entram como círculos de
  raio 0). A casca passa por 2 cantos do quadradinho de 18°, pelos 2 copos e pelo círculo do tubo de 70°.
- **Conferido:** SolidCraft 176 680,10 mm³; integração numérica independente (`sf_num.py`, grade de 0,05) 176 684,1.
  Contra o OpenSCAD (176 509,4): 507 / 288 mm³, espalhados pela peça: é o facetamento dos raios grandes (parede r 212,5
  com $fn 120, copos r 48,4 com $fn 96). A primeira versão da integração tinha um erro meu (testava só as retas da casca,
  sem os arcos): corrigida antes de concluir.

## Cilindro da câmara (T107)
`cilindro_camara.sc` / `.step` / `.stl`: o `cilindro_camara()` do `../torre.scad` (D3), nas coordenadas da câmara (z 0 em
Z_CAM = 192). Parede em C de 240° (r 97 a 100, 147,5 de altura, aberta na frente de −150° a −30°: as 2 células saem por
ela), 6 pés Ø9 × 8 com inserto M3, 4 ressaltos do anel-guia com mísula de 45° e inserto M3, e 2 pares de fendas de
abraçadeira atrás (z 20 e 70) para os cabos dos sensores.
- **Mísula:** o OpenSCAD faz `hull()` de um cilindro Ø8 (r 95) com um Ø1 mais baixo (r 98,5). A casca de 2 discos
  paralelos é um tronco de cone oblíquo = loft entre os 2 círculos (o disco Ø1 de cima fica tangente por dentro dela).
- **Conferido:** SolidCraft 186 213,22 mm³. Conta híbrida (`cc_hibrida.py`: parede em C exata 182 573,66 + pés,
  ressaltos e fendas por integração local fina) 186 213,19. A integração na grade inteira (`cc_num.py`) converge para o
  mesmo valor devagar (h 0,08 / 0,04 / 0,02: 186 287,5 / 186 239,8 / 186 210,1), por ser parede de 3 mm. Contra o
  OpenSCAD (186 088,2): 825 / 741 mm³, espalhados na parede fina (facetamento dos 2 círculos, $fn 120).

## Bandeja de gota (T108)
`bandeja_gota.sc` / `.step` / `.stl`: a `bandeja_sem_cor()` do `../torre.scad` (D3), uma bandeja só para as 2 células:
contorno = casca convexa dos lóbulos r 34 em volta de cada célula (±48, 0) e da frente até a porta (retângulo de 112 ×
2 em y −120), 12 de altura com fundo de 2 e parede de 3 (vão: lóbulos r 31 e frente de 106), e os 6 furos Ø3,4 dos
parafusos do suporte das células (a câmara aparafusa através dela; limpa-se pela porta).
- **Contorno:** `casca_circ.py` (os cantos do retângulo entram como círculos de raio 0): a casca passa pelos 2 cantos de
  baixo e pelos 2 lóbulos, por fora e por dentro.
- **Conferido:** 21 736,464 × 12 − 20 019,757 × 10 − 6 furos 108,95 = 60 531,04 mm³ = o SolidCraft. Contra o OpenSCAD:
  9,5 / 12,4 mm³ (facetamento).

## Coluna (T109)
`coluna.sc` / `.step` / `.stl`: a `coluna(0)` do `../torre.scad` (D: 20 cópias, uma entre cada par de gavetas; todas a
mesma peça girada de 18° em 18°: os vãos `ang_fr(j + 1) − ang_fr(j)` são todos de 18° e os insertos seguem `col_ang(j)`).
Setor de anel de 3,5° (−73,75° a −70,25°, r 193 a 201 = R1 − 8 a R1), do piso (z 28) ao ombro (z 160), com o inserto M3
de baixo (Ø4 × 7, M3 escareado pelo piso) e o radial de dentro a z 147 (Ø4, 6,5 dentro da coluna: M3 da orelha do
ombro).
- **Conferido:** setor 12 707,95 − inserto de baixo 87,96 − radial 81,72 (entra pela face curva r 193) = 12 538,27 mm³ =
  o SolidCraft. Contra o OpenSCAD: 68,8 / 66,1 mm³: o anel de 120 lados do OpenSCAD fica 0,06 mm para dentro nas pontas
  do arco (a caixa do SolidCraft é a exata: y −192,97 = −201 sen 73,75°), ao longo dos 132 de altura.

## Poste fixo do giro (T110)
`poste_fixo.sc` / `.step` / `.stl`: o `poste_central()` do `../torre.scad` (LISTA: "poste_fixo"). Tubo r 18 a 21 de cima do
prato (z 6) até 0,5 abaixo da base que gira (z 13,5), 3 orelhas em estádio (Ø9, de r 13 a r 25, 3 de altura) com M3
escareado a −30°, 150° e 270° (r 25), 2 fendas de abraçadeira a −120° e −60° atravessando a parede, e a entrada do feixe
que vem da calha (D4: + HCl e Tris), aberta em cima (30 × 20: um teto não sairia sem suporte), que deixa o tubo em C.
- **Conferido:** SolidCraft 2 380,13 mm³; integração numérica independente (`poste_num.py`, grade de 0,01) 2 380,06;
  contra o OpenSCAD 4,7 / 4,0 mm³ (facetamento).

## Moldura da porta (T111)
`porta.sc` / `.step` / `.stl`: a `porta_moldura()` do `../torre.scad`. Arco de 66° (−123° a −57°, r 191,6 a 195,4, z 175 a
317), janela (−118° a −61°, z 181 a 311), rebaixo por dentro para o acrílico (−119,7° a −60°, até r 194,4, z 178,8 a
313,2: o acrílico encosta na borda de fora; 0,7° mais estreito do lado do ímã), puxador de 5 × 8 × 46 com o lado de baixo
inclinado (hull de uma caixa com um retângulo mais baixo = a caixa + loft do retângulo à face de baixo dela), 2 dobradiças
Ø8 × 8 com furo de pino Ø3,2 (cego em cima) e 2 bolsos de ímã Ø4,2 × 2,5 por dentro.
- **Erro meu, corrigido:** a primeira versão fez a janela com 128 de altura; o modelo é P_H − 12 = 130. A comparação deu
  382 mm³ a mais, concentrados em z 309–313; achado pela faixa e corrigido com `timeline.edit` (extent.distance 130).
- **Conferido:** SolidCraft 20 287,42 mm³; integração numérica independente (`porta_num.py`, com a mísula do puxador e
  os bolsos radiais dos ímãs) 20 287,8; contra o OpenSCAD 261,5 / 263,1 mm³ (facetamento dos arcos finos, simétrico).

## Braços das gavetas (T112)
`bracos.sc` / `.step` (2 corpos) e `braco_30.stl`, `braco_60.stl`: o `gaveta_braco(i)` do `../torre.scad` para os frascos de
30 mL (h 75; 13 gavetas) e de 60 mL (h 95; 7 gavetas). Coluna de 12 × 12 sobre o berço (2 insertos M3 por baixo), arco até
a garra Ø32 da tampa do frasco (encaixe Ø24,6 com fenda de 4: a garra abre para tirar a tampa; o frasco desrosqueia dela)
e a presilha da mangueira (Ø3,6 com fenda de pressão de 2,2).
- **Presilha:** no OpenSCAD é `hull()` de um cilindro de 24 lados ($fn 24) com um retângulo fino (mísula de 45°, imprime
  de cabeça para baixo). A casca exata tem faces cônicas que um loft não reproduz; como o cilindro do modelo já é um
  prisma de 24 lados, a casca é um poliedro: entra como malha (exatamente a do modelo) convertida em sólido e unida ao
  braço (aqui o join passou: a casca se sobrepõe em volume, não só em face).
- **Conferido:** braço 30: 14 492,58 mm³, braço 60: 17 372,58; a diferença é exatamente 2 880 = 12 × 12 × 20 (os 20 a mais
  da coluna). Contra o OpenSCAD: 2,2 / 5,9 e 2,5 / 6,0 mm³ (facetamento da garra e dos furos).

## Berços das gavetas (T113)
`bercos.sc` / `.step` (4 corpos) e `berco_30.stl` (12 gavetas), `berco_30_ag.stl` (1: canal 19), `berco_60.stl` (6),
`berco_60_ag.stl` (1: canal 8): o `gaveta_berco(i)` do `../torre.scad`. Frente em arco de 13,5° (r 195 a 200,5, z 28,25 a 158)
com a janela do nível (estádio 14 × 74) e o puxador, fundo com borda de 2 que segura gota cortado na cunha de ±8,4°
(perto do centro as gavetas se aproximam; a borda acompanha a cunha, deslocada de 2 / sen 8,4°), anel do frasco
(Ø33 ou Ø42 + folga 0,8, parede 2,7, 14 de altura), cauda em rabo de andorinha (10 × 3,25, chanfro de 45° em cima: imprime
sem suporte), aba de batente, lugar do braço e 2 M3 escareados por baixo. Nas variantes "ag", fundo fino de 1 mm (Ø26)
sobre o agitador magnético.
- **Cuidado copiado do OpenSCAD:** o bolso da borda é subtraído só do fundo, antes da união; cortado depois, comeria o
  anel do frasco. No SolidCraft o fundo é um corpo próprio com o bolso cortado, e o anel entra depois.
- **Conferido:** berço 30 43 857,70, 30 ag 42 663,11, 60 43 176,21, 60 ag 41 981,62 mm³. O fundo fino tira exatamente
  π · 13² · 2,25 = 1 194,59 nas duas medidas; berço 30 − 60 = 681,5 (no OpenSCAD 685,4). Contra o OpenSCAD: ~180 / ~160
  mm³ em cada um, 172 / 154 deles na frente em arco (parede fina de 5,5 × 130: facetamento do anel de 120 lados); no
  resto, ~10 mm³.

## Coluna central (T114)
`coluna_central.sc` / `.step` / `.stl`: a `coluna_central()` do `../torre.scad` (D4: R 21,5). Tubo do feixe (r 19 a 21,5,
de cima da gola, z 28, até a canaleta, z 150; Ø38 por dentro: 3 águas, 12 V, 4 cabos, HCl e Tris), luva em volta da gola
da base (r 22,5, z 22 a 28,01: vedar com silicone), 3 orelhas em estádio (Ø7,5, de r 23 a 26) com M3 escareado na base,
e 4 níveis × 3 pares de fendas de abraçadeira atravessando a parede (z 47, 77, 107, 137).
- **Conferido:** SolidCraft 40 665,29 mm³; conta independente (`cc2_num.py`: anéis exatos + orelhas, escareados e fendas
  por integração local) 40 665,41. A primeira versão da conta tinha esquecido o anel de r 21,5 a 22,5 da luva que passa
  0,01 do começo do tubo (1,38 mm³). Contra o OpenSCAD: 73,5 / 81,1 mm³ (facetamento do tubo).

## Deck (T115)
`deck.sc` / `.step` (deck inteiro + os 5 setores de impressão) e `deck_setor_0.stl` … `deck_setor_4.stl`: o
`deck_sem_cor()` do `../torre.scad`, fatiado em DECK_CORTE (−100°, −20°, 42°, 110°, 176°: 5 setores, apesar do nome
"terço" na LISTA). Tampo Ø380,8 × 4 em cima do ombro, 7 pentes das vias (6,8 × 6, cada um com os furos Ø3,8 das vias que
ele cobre), 22 furos Ø6 das subidas dos frascos, as 2 passagens do feixe (águas e 12 V + fios, casca de círculos), furo
central Ø32, 5 rebaixos das aletas do tambor, 5 furos dos pés do tambor, os 16 rebaixos dos pés dos trilhos e 40 M3
escareados (deck, canaleta, trilhos, chaminé, cilindro, suporte). Todos os números saíram do próprio OpenSCAD (echo).
- **Setores:** cada um é a interseção de uma cunha com o deck inteiro (mantido como ferramenta). Os 5 somam o deck:
  99 372,31 + 78 206,86 + 84 792,54 + 81 732,08 + 105 716,04 = 449 819,83 mm³.
- **Conferido contra o OpenSCAD (setor a setor, cada um cortado pela mesma cunha):** 33,6 / 7,5 · 30,5 / 11,7 · 37,0 / 12,8 ·
  32,8 / 15,7 · 40,4 / 11,8 mm³ (facetamento do disco e dos furos).
- **HCl:** a lista de subidas tem o HCl 2 vezes no mesmo ponto (r 156, 54°); o modelo diz que ele sobe por um tubo só e se
  divide num Y em cima do deck: é um furo só (o comentário "o HCl tem 2" é da D2).
- **Observação (corrigida no T162, passo 4,6):** nos pentes, as vias empilhadas tinham passo de 3,8 (Z_VIA) e furo Ø3,8: os furos vizinhos
  ficam tangentes (parede de espessura zero na linha de contato; o SolidCraft acusa arestas não-manifold em z 173,7 e
  177,5 e não tessela o deck inteiro numa peça só). Cada setor exporta, e a mangueira de 3,2 ainda fica separada pela
  "cintura" de cada par de furos, mas a parede entre vias não existe. Ver Perguntas.
- **Corrigido no T162 (decisão: passo 4,6):** no `torre.scad`, `Z_VIA` passou a Z_OMBRO + 8 + 4,6 n; no SolidCraft, as 16 vias mudaram de altura (171,8 → 172,6; 175,6 → 177,2; 179,4 → 181,8; 183,2 → 186,4; 168 fica) e os 7 pentes de 23,6 para 26,8 mm. Parede de 0,8 entre as vias empilhadas, folga de 0,3 por lado na mangueira de 3,2. Volume 899 639,66 → 901 467,50 mm³ (6 corpos; a conta 7 × 6,8 × 6 × 3,2 = 913,92 no deck e outro tanto nos setores dá 901 467,46). Com a parede, o deck inteiro agora tessela numa peça só (`deck_inteiro.stl`, fechado). Setores: 99 372,31 · 78 467,98 · 85 053,66 · 81 862,64 · 105 977,16 mm³. Versões antigas em `_antes/`.

## Ombro (T116)
`ombro.sc` / `.step` (ombro inteiro + os 6 setores) e `ombro_setor_0.stl` … `ombro_setor_5.stl`: o `ombro_sem_cor()` do
`../torre.scad`, fatiado em OMBRO_CORTE (−77°, −23°, 49°, 103°, 175°, 229°). Anel em cone por cima das colunas (r 190,8
a 201 embaixo, 196 em cima, 6 de altura; perfil revolvido), 13 apoios do deck (setores de ±2,43° em cada parafuso do deck e
dos pés do tambor, r 182 a 193: as mangueiras passam entre eles), 20 orelhas por dentro das colunas (r 188 a 193, 20 de
altura, com o furo M3 radial), o degrau do tambor (r 194,3, z 163 a 167), a folga de 0,05 do deck, 13 insertos M3 e os
20 números das gavetas gravados 0,45 na face em cone (plano tangente ao cone a 50,19° do eixo, Liberation Sans Bold
como no OpenSCAD, arquivo da fonte do próprio OpenSCAD).
- **Conferido:** ombro 78 952,6 mm³ (OpenSCAD 78 944,4); os 6 setores somam o ombro. Setor a setor contra o OpenSCAD
  (mesma cunha): volumes a 1,8–3,7 mm³; as sobras de ~90–128 mm³ são iguais e opostas e espalhadas nas orelhas e no anel
  (arcos finos: facetamento do anel de 120 lados, como nas colunas).

## Piso (T117)
`piso.sc` / `.step` (piso inteiro + os 6 setores) e `piso_setor_0.stl` … `piso_setor_5.stl`: o `piso_sem_cor()` do
`../torre.scad`, fatiado em PISO_CORTE (−63°, −9°, 45°, 117°, 171°, 225°). Anel de r 30 a 197 sobre a base (z 22 a 28),
os pés das 20 colunas (r 193 a 201), a borda de gota r 30–34 e o batente das caudas r 40–44 (12 de altura), e o TRILHO de
cada uma das 20 gavetas: 2 nervuras de 70 × 2,4 × 4, as 2 travessas onde a aba da cauda bate (curso de 70; por baixo a
45°) e as 2 abas de 62 a 45° por cima da cauda (a gaveta fechada não levanta nem tomba; imprimem sem suporte). Piso fino
sobre os 2 agitadores, passagem Ø26 das mangueiras de água e 32 M3 escareados (piso → base e coluna ← piso).
- **Conferido:** piso 765 541,37 mm³ (OpenSCAD 765 264,6); os 6 setores somam o piso, e os 3 setores iguais (1, 3 e 4:
  54° com 3 gavetas) dão o mesmo volume, 115 910,62. Setor a setor contra o OpenSCAD: 7,8–13,8 / 42,9–72,5 mm³ (o disco
  do OpenSCAD fica por dentro do círculo: facetamento).

## Base (T118)
`base.sc` / `.step` (base inteira + os 6 setores) e `base_setor_0.stl` … `base_setor_5.stl`: a `base_sem_cor()` do
`../torre.scad`, fatiada de 60° em 60° a partir de BASE_A0 = 15° (imprime de cabeça para baixo, tampo na mesa). Casca oca:
tampo de 3 (r 197), parede de 3 com chanfro embaixo (perfil revolvido), 24 nervuras radiais (r 32 a 188, a 7,5° + 15°k),
gola do furo do feixe (anel r 30–34: gota não desce), 23 torres Ø9 dos insertos (piso, trava, rolamento, coluna central),
caixas e bolsos dos 2 agitadores (31 □ e 27 □ × 14), furo do feixe Ø38, 48 fendas de abraçadeira nas nervuras (fios dos
agitadores até o centro) e as passagens em losango dos cabos dos agitadores (caixas giradas 45° no eixo radial: esboço de
losango no plano perpendicular ao raio; imprimem sem suporte), e os 23 insertos.
- **Erro meu evitado:** a primeira versão fazia a gola como cilindro cheio menos o miolo de r 30; isso apagaria as 3
  torres dos insertos da coluna central (r 26). Corrigido antes de rodar: a gola é um anel desenhado.
- **Conferido:** base 665 438,38 mm³ (OpenSCAD 664 921,6); setores exatos 108 103,23 / 114 979,59 / 108 877,75 /
  108 103,23 / 110 026,99 / 115 347,59 (os 2 opostos iguais, como no OpenSCAD). A diferença de ~83 mm³ por setor, uniforme,
  é o facetamento do OpenSCAD: as 23 torres Ø9 de 24 lados (~368 mm³ a menos) e o tampo r 197 de 120 lados (~167) somam
  ~535, contra 517 medidos. (Os volumes dos STL variam até ~50 mm³ dos exatos: é a tesselação.)

## Prato (T119)
`prato.sc` / `.step` (prato inteiro + os 6 setores de 60°) e `prato_setor_0.stl` … `prato_setor_5.stl`: o `prato_sem_cor()`
do `../torre.scad`, a peça fixa embaixo de tudo. Disco r 199 × 6, saia r 196–199 de 16,5, anel que centraliza o rolamento,
as 2 paredes da calha, o setor de trás que desce 2 mm (livrando os pés), o pino do batente, as 2 orelhas do suporte dos
frascos (com insertos deitados), as 6 portas dos tubos na saia, o rebaixo entre as pernas e as faixas (casca convexa de 24
círculos Ø4,5 menos o pino) e os 24 sulcos dos 6 tubos (cada trecho = estádio extrudado na altura do tubo), o canal das
ligações por baixo do rolamento, os 20 encaixes cônicos do pino de esfera (loft entre os 2 círculos) e os ímãs do reed,
as fendas de abraçadeira da calha, os 15 insertos (anel do rolamento e poste) e os 6 acessos Ø9 aos M3 da base.
- **Erro meu, corrigido:** a primeira versão leu o módulo só até a metade e ficou sem as fendas da calha, os 15 insertos e
  os 6 acessos: deu 3 567 mm³ a mais, uniforme em todos os setores. Achado na comparação setor a setor e refeito.
- **Conferido:** prato 806 622,77 mm³ (OpenSCAD 806 426,1); os 6 setores somam o prato, e os setores 2 e 5 dão o mesmo
  volume nos 2 programas. Setor a setor: sobras simétricas de ~90–180 mm³ (facetamento da saia fina e dos arcos).

## Anel de cima do tambor (T120)
`tambor_anel.sc` / `.step` (anel inteiro + os 5 setores) e `tambor_anel_0.stl` … `tambor_anel_4.stl`: o
`tambor_anel_sem_cor()` do `../torre.scad` (Z_ANEL 312 a Z_COROA 330; imprime de cabeça para baixo), fatiado em
TOPO_CORTE (−132°, −50°, 25°, 100°, 180°: desencontrado das juntas de baixo). Parede r 190,8–194, friso de dentro com o
chanfro de 45° (perfil revolvido e recortado por cunha de −54,5° a 234,5°), frisos das ranhuras, as mísulas a 45° dos 13
postes (revolução recortada por uma cunha de ±1,56° em cada poste), a dobradiça de cima, os 2 ressaltos dos pinos da coroa,
o rasgo de cima do acrílico, o topo do vão da porta, os 13 M3 com rebaixo da cabeça, o furo do pino da dobradiça e os
furos Ø2,4 dos pinos da coroa.
- **Erro meu, corrigido:** na primeira versão as 13 cunhas dos postes estavam num esboço só, viraram 13 corpos e só um
  foi recortado (17 corpos no fim). Refeito com uma cunha por poste.
- **Conferido:** anel 73 270,06 mm³ (OpenSCAD 73 071,6); os 5 setores somam o anel. Setor a setor: 7–42 mm³, sobras
  quase simétricas (facetamento do anel fino de 120 lados).

## Parte de baixo do tambor (T121)
`tambor.sc` / `.step` (tambor inteiro + os 5 setores) e `tambor_setor_0.stl` … `tambor_setor_4.stl`: o `tambor_sem_cor()`
do `../torre.scad` (Z_OMBRO + 3 a Z_ANEL), fatiado em TAMBOR_CORTE (−128°, −52°, 19,3°, 74°, 153°). Parede r 190,8–194
com o vão da faixa de acrílico (−52° a 232°, de z 182 aberto em cima) e o vão da porta (aberto em cima), friso de baixo com
chanfro e os frisos das ranhuras, 7 montantes por dentro do acrílico com o pé a 45°, as mísulas de baixo dos 13 postes, as
5 aletas das juntas (4 + 7 mm) com os pés, a dobradiça de baixo com mísula (loft de 2 discos), o batente da porta com o pé a
45° (casca de 2 setores finos: loft com a corda por dentro), o rasgo de baixo e as ranhuras das pontas do acrílico, 15 M3
das juntas com insertos, 5 M3 escareados dos pés, 13 insertos do anel de cima, os ímãs do batente e o furo do pino.
Partes revolvidas em ângulo parcial (friso, montantes, postes): revolução completa recortada por uma cunha por item.
- **Desvio de 0,005 mm:** a face de fora das aletas e dos pés está em r 190,905, e não em 190,9: no OpenSCAD ela coincide
  com a face de fora das mísulas dos postes vizinhos, e o núcleo do SolidCraft recusa a extrusão com as faces coincidentes.
- **Conferido:** tambor 193 481,62 mm³ (OpenSCAD 193 284,0); os 5 setores somam o tambor e cada um é uma casca só (as
  mísulas sobre o vão da faixa se ligam pelas aletas e frisos). Setor a setor: 27–47 mm³ a mais, sobras quase simétricas
  (facetamento da parede fina e alta); os setores 3 e 4 dão o mesmo volume nos 2 programas.

## Coroa: piso e casca (T122)
`coroa.sc` / `.step` (piso + casca + os 10 setores) e `coroa_terco_0.stl` … `_4.stl`, `piso_coroa_terco_0.stl` … `_4.stl`:
o `coroa_piso()` e o `coroa_casca()` do `../torre.scad`, fatiados em COROA_CORTE (90°, 160°, 232°, 308°, 18°) e
PISO_COROA_CORTE (54°, 125°, 188°, 270°, 343°).
- **Piso da coroa:** disco r 190,4 × 4 com a passagem da sonda de EC até o centro (casca de 2 círculos: as pontas dos 5
  setores não ficam soltas), a do pH da célula T, os cabos das 2 células e dos 8 cassetes, a da chaminé (12 V e fios),
  10 M3 escareados por baixo, os dentes dos 2 pinos e o da dobradiça de cima.
- **Casca:** cúpula de 50 com chanfro de 12 em cima (perfil revolvido, parede de 3,2 e tampo de 3), o anel embaixo do
  degrau da tampa das sondas, os 2 pinos que entram no anel do tambor (a coroa não gira), a aba de dentro a 45° (imprime
  sem suporte), o vão da tampa com o degrau em cone, a janela da tela (revolução recortada por cunha), o USB-C a 100°, a
  ventilação atrás, 10 insertos e a abertura da aba onde sobe o cabo da chaminé.
- **Conferido:** piso 443 861,73 mm³ (OpenSCAD 443 676,9), casca 585 211,44 (OpenSCAD 584 983,8); os setores somam cada
  peça e cada um é uma casca só. Setor a setor: piso 2–43 mm³; casca com sobras simétricas de ~340–400 (facetamento da
  cúpula fina de 120 lados), volumes a −5…+60.
- **Torre completa:** com a coroa, todas as peças estruturais da torre estão no SolidCraft. A torre foi montada só com elas
  (prato fixo; o resto subido H_GIRO = 14 como no `montada()`; as 20 colunas giradas de 18° em 18°) e fecha nas alturas.

## Suporte da câmara e tampão do pH (T123)
`suporte_tampao.sc` / `.step` (2 corpos) e `suporte_camara.stl`, `tampao_ph.stl`.
- **Suporte da câmara** (2 cópias: célula T e célula C): o `suporte()` do `../../camara.scad`, no referencial da câmara.
  Cilindro Ø52 de z −26 a 46 com o poço do frasco quadrado (28 □, cantos R1: folga de 1,5 — o frasco está na balança e não
  pode encostar), o alojamento da ventoinha agitadora 25 × 25, o canal da célula de carga de 100 g, as 3 janelas ópticas
  Ø6 (LED em −x, AS7341 em +x, a 3ª em −y), o bolso do LED (LED_X = 12,5 + 2 + 8,6), a fenda, os SMD e o conector da placa
  AS7341, o furo do DS18B20, a saída dos fios da ventoinha, a portinha do lado +y (o frasco sai de lado) e 3 insertos M3.
  71 406,14 mm³. Contra o OpenSCAD com `$fn = 120` (o da torre): 20,4 / 27,0 mm³.
- **Cuidado na comparação:** chamado com `use <camara.scad>`, o OpenSCAD não leva o `$fn = 64` do arquivo e facetaria o
  cilindro com 30 lados (~1 115 mm³ a menos); dentro da torre ele herda o `$fn = 120` do `torre.scad`, e é com ele que
  comparo.
- **Tampão do pH** (célula C, que não tem pH: o furo fica tampado): haste Ø6 × 18 com aba Ø10 × 2. 666,02 mm³ = π·9·18 +
  π·25·2. Contra o OpenSCAD: 3,3 / 0,02 mm³.
- Com eles, **todas as peças impressas da torre dupla estão no SolidCraft**.
