# Caixa da tela touch (C9) no SolidCraft (T202, 06/12/2026)

A `caixa()` do `../c9.scad` refeita no SolidCraft, nas coordenadas do modelo (x na largura com o centro em 0, y para trás
com o vidro em y = 0, z para cima). 36 features nomeadas, só primitivas: casca 120,24 × 52,92 × 189,32 com cantos R8 e
cavidade 115,24 × 184,32 com cantos R5,5 (parede de 2,5, frente aberta), 4 tubos Ø11,2 das abas da tela com o bolso da
chave Ø7,2 e o furo escareado (Ø2,9, cabeça Ø6,9 a 90°, pega de 4), 2 ressaltos Ø7,4 do conversor com o furo do inserto M2
(Ø3,2 × 4,3), os rasgos das portas e do 24 V abertos até a borda, 8 + 2 rasgos de ar e os 2 buracos de fechadura.
- **Conferido:** casca 132 091,1 mm³ (conta: 132 142, cantos arredondados pela fórmula); com os tubos e os ressaltos
  150 302,1 (conta: 150 353); os 4 bolsos tiram 7 105,6 (conta: 7 105,6) e os 4 furos escareados 211,8 (conta: ~211);
  os cortes finais (insertos, rasgos, ventilação, fechaduras) levam a 136 068,7 mm³ (conta: 136 058).
- **Contra o OpenSCAD:** 136 068,7 mm³ no SolidCraft × 136 065,6 no OpenSCAD (+0,002 %). Pela malha: OpenSCAD − SolidCraft =
  61,6 mm³ e SolidCraft − OpenSCAD = 57,6, espalhados em pedaços de menos de 1 mm³ nos furos e nos cantos arredondados:
  facetamento ($fn 48 no OpenSCAD), não diferença de projeto.
- `caixa.sc`, `caixa.step`, `caixa.stl`.
