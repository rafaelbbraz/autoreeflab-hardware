# Placa do cassete (torre dupla D4) no SolidCraft (T75, 06/12/2026)

A `cassete_placa()` do `../torre.scad` (D4, as 8 cópias são iguais) refeita no SolidCraft, nas coordenadas da torre.
Parâmetros: R_CAS 162 (face de dentro), T_PL 4, Z_MINI0 220, Z_MINI1 262, MEIA_PL = 25·112/162 (o cassete da r18g, de
R112, levado para R162 com o mesmo comprimento: ca()), MEIA_ALCA = 6·112/162, MEIA_DEDO = 3,5·112/162.

- **Como foi feito:** placa = revolução de um retângulo 4 × 110 em ±17,28°; alça e mísula = revoluções aparadas em
  |y| ≤ 10 e unidas; vão do dedo = revolução de corte; ressalto do conector JST = polígono extrudado ±6 e girado a A_CON
  (+8,30°); 4 passagens de fio (8 × 8) e 8 fendas de abraçadeira (1,6 × 3,2), cada grupo girado ao ângulo da ponta do
  motor da sua mini (T_MINI + T_FIO).
- **Conferido:** placa 43 535,8 mm³ (conta 43 536,2); com alça, mísula e dedo 45 544,2 (conta ≈ 45 542); final
  44 761,9 mm³. OpenSCAD: 44 788,7 (+0,06 %). Diferença booleana: ~400 mm³ em cada sentido, espalhados por toda a placa,
  do facetamento ($fn = 120) das faces de R162 e R166 do OpenSCAD; líquido de 29 mm³.
- **Paramétrico (T76):** o esboço do ressalto do conector foi redesenhado em R_CAS e Z_MINI1 (0 graus de liberdade) e as
  12 caixas das passagens de fio e fendas passaram a Z_MINI0 / Z_MINI1 / R_CAS (`timeline.edit`). Teste: Z_MINI1 262 → 264
  sobe o topo para 310 e o volume em 791,56 mm³ = a faixa de 2 mm a mais da placa curva (791,57); alça, conector,
  passagens e fendas só se deslocam (72 faces antes e depois); volta a 44 761,9 ao desfazer.
- **Limite:** a mísula aqui acompanha o arco; no OpenSCAD o `hull()` faz a borda de dentro reta (flecha de 0,4 mm).
- `cassete.sc`, `cassete.step`, `cassete.stl`.
