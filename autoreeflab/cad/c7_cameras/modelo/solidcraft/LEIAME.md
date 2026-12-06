# Capuz da câmera (C7) no SolidCraft (T73, 06/12/2026)

O `capuz()` do `../c7.scad` refeito como modelo paramétrico no SolidCraft, nas coordenadas do modelo (y para dentro do
aquário; costas do capuz em Y_HB = −62,3, boca em Y_HM = −3, a espuma vai da boca ao vidro). Parâmetros com os nomes do
`c7.scad`: Y_HB, T_HB 3, Y_HM, HBX 52 / HBZ 22 (meia largura e meia altura nas costas), HMX 104 / HMZ 63 (na boca),
Y_JOELHO −11, FX 2,8 / FZ 2,6 (T_CAPUZ 2,4 + folgas), ESP 10 (aba da espuma), COL_X 38, CAPUZ_Z 13,5, CAM_FX 10,5.

- **Como foi feito:** casca = loft entre o retângulo das costas e o da boca; cavidade = loft de corte das costas (+3) até
  o joelho, com a parede de 2,4 acompanhando a pirâmide; aba = loft de corte do joelho até a boca (abertura 188 × 106,
  aba de 10 para a espuma EPDM). Furo da lente Ø14, 4 alívios Ø3,2 × 1,6 das porcas M2 da câmera e 4 M3 escareados (90°,
  Ø6,9) por dentro, nos insertos da caixa. 17 features nomeadas.
- **Conferido:** casca 828 460,5 mm³ (conta: 828 459); com as cavidades, 104 550,7; com os furos, 103 840,5 mm³ (os furos
  tiram 710,1, igual à conta). O OpenSCAD dá 103 968,2 (+0,12 %), espalhado por todas as paredes (OpenSCAD − SolidCraft =
  133 mm³; SolidCraft − OpenSCAD = 6,6): vem de o OpenSCAD fazer a pirâmide por `hull()` de lajes de 0,01 mm, não de
  diferença de projeto. O SolidCraft bate com a conta analítica.
- `capuz.sc`, `capuz.step`, `capuz.stl`.
- **Paramétrico (T77):** os 5 esboços dos lofts têm 0 graus de liberdade. As cotas da câmera, que estavam em números,
  viraram parâmetros do `c7.scad`: CAM_LZ 14,4, CAM_FZ0 2, CAM_FZ1 14,5 (altura dos 4 alívios M2 = −(CAM_FZ − CAM_LZ)),
  D_ALIVIO 3,2 e D_FURO_LENTE 14. Teste: Y_HB −62,3 → −64,3 (capuz 2 mm mais longo) reconstrói tudo (106 288,9 mm³) e volta
  a 103 840,5. Aviso esperado na feature "Cavidade": o loft de corte deixa uma cavidade fechada, que o loft seguinte
  ("Aba da espuma") abre na boca.

## Cápsula do cartão de cor e botão (T98)
`capsula_botao.sc` / `.step` (4 corpos) e `capsula.stl`, `tampa_capsula.stl`, `botao.stl`, `tampa_botao.stl`: as peças
do `../c7.scad` que levam o cartão de cor para dentro do aquário: a cápsula (PETG preto) encosta no vidro por dentro com
o cartão atrás de uma janela de acrílico, e o botão (osso) a segura por fora com 2 pares de ímãs Ø20 × 5.
- **Perfil:** casca convexa do retângulo da sede (44,4 × 28,4, cantos crescidos 3) e dos 2 círculos dos ímãs (Ø26,4),
  desenhada com as tangentes e arcos exatos (`casca_circ.py`: a casca passa pelos 2 ímãs e por 2 dos 4 cantos; os outros
  2 ficam por dentro). Área 4 624,80 mm². O botão é a casca só dos 2 círculos (1 312,99 mm² = π·13,2² + 29 × 26,4).
- **Cápsula:** 7 de espessura, abertura chanfrada a 45° para o vidro (loft de 41,2 × 25,2 para 38 × 22: o lábio não faz
  sombra nos chips), sede da janela 44,4 × 28,4 × 2,1, sede do cartão 40,6 × 24,6 e os 2 bolsos dos ímãs. 32 373,63 −
  1 496,66 − 2 648,02 − 3 295,91 − 3 530,0 = 21 403,04 mm³; o SolidCraft deu 21 403,05.
- **Tampa da cápsula:** 2,4 + calço do cartão 38 × 22 × 2,2: 12 938,73 mm³ = o SolidCraft.
- **Botão:** 7 de espessura com os 2 bolsos dos ímãs: 5 660,94 mm³ = o SolidCraft. **Tampa do botão:** 3 151,18 = o SolidCraft.
- **Contra o OpenSCAD:** cápsula 7,3 / 2,0, tampa 1,4 / 0,5, botão 4,7 / 3,5, tampa do botão 1,6 / 0,04 mm³
  (facetamento dos círculos).

## Caixa da eletrônica e tampa (T99)
`caixa.sc` / `.step` (2 corpos) e `caixa.stl`, `tampa_caixa.stl`: a `caixa()` e a `tampa_caixa()` do `../c7.scad`.
- **Caixa:** bandeja de 90 × 17,7 × 128 com cantos R3 (frente de 4, paredes de 3), janela 11,6 □ do bloco do sensor,
  4 almofadas Ø4,7 da câmera (cabem no anel livre da placa), 4 colunas Ø8,2 da Zero, 2 ressaltos Ø7,4 do regulador,
  6 colunas Ø8,4 da tampa, 2 ressaltos do capuz e as 2 nervuras do teto (insertos da abraçadeira). Casca + colunas:
  71 021,50 mm³ (conta 71 021,7: colunas da tampa e ressaltos do capuz descontados do segmento de 0,34 mm² que entra na
  parede). + 4 sextavados das porcas de nylon M2 da câmera (pela frente), 4 insertos M2,5 da Zero, 2 M2 do regulador,
  4 M3 do capuz, 6 da tampa e 2 da abraçadeira: **69 020,57 mm³**. Contra o OpenSCAD: 19,6 / 19,4 mm³.
- **Tampa:** 90 × 3 × 128, canal do cordão de silicone Ø2 (anel entre os contornos crescidos 2,5 e 0,5, 1,6 de fundo),
  6 M3 escareados e o furo Ø12,3 do prensa-cabo M12. 34 536,82 − canal 1 340,13 − furos 295,26 − prensa 356,47 =
  32 544,96 mm³; o SolidCraft deu 32 544,99; com o título, 32 475,23. Contra o OpenSCAD: 53 / 65 mm³, sendo 0,5 / 13 fora
  do título.
- **Defeito achado e corrigido no `c7.scad`:** o título "AutoReefLab · C7" (6 mm, em x −12, z −60) ia de x −45,3 a
  20,9: passava 0,3 da borda da tampa (x −45, a letra "A" sairia cortada) e ficava a 2,9 do furo do prensa-cabo. Agora
  fica centrado em x 0, z −25 (de −33 a 33), longe dos furos (z −40) e do prensa (z −60). Versão anterior em
  `../_antes/c7.antes_T99.scad`; STL e zip refeitos, imprimibilidade sem avisos.

## Abraçadeira e presilha do tubo (T100)
`abracadeira.sc` / `.step` (2 corpos) e `abracadeira.stl`, `presilha.stl`: a `abracadeira()` e a `presilha()` do
`../c7.scad`, que prendem a caixa no tubo de alumínio 3/4" (Ø19,05) da cena. Canal Ø19,55 (TUBO + 2 × 0,25, em
parâmetros), eixo em y −81, z 36,4.
- **Abraçadeira:** base 30 × 36 × 15,4 em cima da caixa, 2 abas de 15 × 14 × 4,5 com M3 passante para os insertos das
  nervuras do teto, meio canal do tubo e 4 insertos M3 da presilha. 16 632 − meio canal 4 502,71 + abas 1 890 − furos
  81,71 − insertos 301,59 = 13 635,98 mm³.
- **Presilha:** 30 × 36 × 12,6, começa 1 mm acima do eixo (essa folga é o aperto no tubo), segmento do canal
  (r² acos(1/r) − √(r² − 1)) × 30 = 3 917,2 e 4 M3 passantes: 9 233,17 mm³.
- **Conferido:** as duas juntas no SolidCraft: 22 869,14 mm³ = a conta. Contra o OpenSCAD: abraçadeira 0,6 / 9,4,
  presilha 0,4 / 14,1 mm³ (facetamento do canal, $fn 64).
- Com elas, **todas as peças impressas das câmeras estão no SolidCraft** (caixa, tampa, capuz, abraçadeira, presilha,
  cápsula, tampa da cápsula, botão, tampa do botão).
