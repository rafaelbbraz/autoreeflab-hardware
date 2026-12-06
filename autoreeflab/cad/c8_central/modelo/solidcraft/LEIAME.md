# Caixa e tampa do Pico W (C8) no SolidCraft (T204, 06/12/2026)

A `caixa_pi()` e a `tampa_pi()` do `../c8.scad` (a caixa do Pico W dos avisos, no trilho de sinais) refeitas no SolidCraft,
no quadro local da caixa (x ao longo do trilho de 0 a 66,5, y para fora da placa, z para cima; o `c8.scad` põe a caixa em
X_PI = 300, Y_CAIXA = 7,5, Z_CAIXA = 597,5). 2 corpos, ~60 features nomeadas.
- **Como foi feita:** casca 66,5 × 20,5 × 65 com a cavidade aberta na frente e na ponta do micro-USB; o clipe de trilho
  como as 5 caixas do perfil (a mesma geometria do `clipe_din()` extrudado em x); cada ressalto da tampa como uma caixa
  de 14 × 8 com chanfro de 6 × 6 na aresta de cima (dá exatamente o envoltório do bloco de 8 × 8 com a faixa na parede);
  as 2 colunas longe da parede como **loft por 5 seções** (t = 0; 0,25; 0,5; 0,75; 1): em cada altura t o envoltório
  da coluna com o ponto da rampa é o envoltório de 2 círculos (o da coluna e um de raio t·3,6 que anda do ponto até o
  centro), desenhado com as tangentes externas exatas; furos dos insertos M2 e M3; ventilação. Tampa 66,5 × 3 × 65 com 4
  furos escareados (Ø3,4, cabeça Ø6,9 a 90°) e 4 rasgos de ar.
- **Conferido:** com loft de 2 seções (gota → círculo) a rampa ficava 7,3 mm³ menor que o envoltório em cada coluna
  (cilindro + cone, 23,7); com 5 seções a diferença cai abaixo de 0,2. A junção do loft com o cilindro da coluna falhava
  (faces coincidentes): o loft passou a ser a coluna inteira.
- **Contra o OpenSCAD:** caixa 28 612,9 mm³ no SolidCraft × 28 621,8 no OpenSCAD (−0,03 %): 4,4 mm³ são as pontas das 2
  colunas encostadas na parede, que o SolidCraft deixa só cilíndricas (o envoltório com a faixa da parede acrescenta
  2,2 mm³ em cada uma; ficam na ponta fechada, sem efeito na montagem), o resto é facetamento. Tampa 12 014,7 × 12 015,5.
  **Erro meu no caminho:** o escareado da tampa saiu primeiro com Ø4,89 na face (lido errado do `c8.scad`: o cone começa
  1,75 abaixo da face e chega a Ø6,9 nela); a comparação das malhas mostrou 18,4 mm³ a mais em cada furo; corrigido.
- `caixa_pico.sc`, `caixa_pico.step` (2 corpos), `caixa_pico.stl`, `tampa_pico.stl`.
