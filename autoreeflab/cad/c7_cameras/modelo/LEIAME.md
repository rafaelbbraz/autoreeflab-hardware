# C7 · Câmeras do aquário · modelo detalhado (rodada C7b, 05/12/2026)

Modelo: `c7.scad`. Ele substitui o rascunho `../cameras.scad`, que continua lá. O `mod_c7()` do rascunho agora chama
`c7_modelo()` daqui (mesmo quadro de coordenadas), então a cena C9 já usa este modelo. O arquivo desenha **uma** unidade;
o aquário leva **2 iguais**, no tubo do teto, a 470 e 1370 mm da ponta esquerda (as posições da cena C9).

Sistema de coordenadas (o do rascunho): origem na face **de fora** do vidro, no eixo da lente; x ao longo do aquário,
y para dentro do aquário (vidro de 0 a 12, água depois), z para cima.

Vistas: `-D vista="explodida"`; `-D vista="corte"` (plano x = 0, eixo da lente, com o campo vertical desenhado).
Renderizar com `--backend=Manifold --render`.

![montado](../../../img/c7_modelo.png)
![explodido](../../../img/c7_modelo_explodido.png)
![corte no eixo da lente](../../../img/c7_modelo_corte.png)

## O que é (V7, validado pelo usuário)
- **Câmera:** Raspberry Pi Camera Module 3 **Wide** (102° × 67°, 120° na diagonal, foco de 5 cm ao infinito).
- **Computador:** Pi Zero 2 W em cada câmera. Manda a imagem pelo Wi-Fi da casa direto ao Core.
- **Capuz preto** de PETG com espuma EPDM até o vidro: mata o reflexo da sala.
- **Montagem:** abraçadeira no tubo de alumínio horizontal que pende do teto (o tubo da cena C9). Nada fica preso no
  aquário, menos a cápsula do cartão e o botão de ímã.
- **Cartão de cor** submerso, por dentro do vidro, numa cápsula estanque presa por ímãs através do vidro.
- **Luz:** a luz do aquário tem horário fixo. As fotos são **agendadas sempre na mesma hora**, sem comandar a luz.
- **Vidro sujo:** o software mede o contraste dos chips do cartão e **descarta** a foto quando o vidro está sujo.
- Tudo automático.

### Como fica cada unidade
| Bloco | O que tem |
|---|---|
| Caixa (osso) | Câmera na parede da frente (4 almofadas, M2 de nylon com porca), Zero 2 W em pé embaixo dela (4 colunas, M2,5 em insertos), regulador 24 → 5 V ao lado (2 M2 de nylon). Fechada atrás pela tampa (6 M3 escareados, cordão de silicone) |
| Flat | Arducam 15 → 22 vias de **38 mm**, reto da borda de baixo da câmera à borda de cima da Zero. Por isso a câmera vai **girada 180°**: a imagem é desvirada no software (libcamera, `transform` 180) |
| Capuz (preto) | Pirâmide de 59 mm da caixa até o vidro, boca 208 × 126 com aba de 10 para a espuma EPDM 10 × 3. 4 M3 escareados por dentro, nos insertos da caixa |
| Abraçadeira + presilha (osso) | A base aparafusa no teto da caixa (2 M3 em insertos de nervuras), o tubo deita no canal e a presilha fecha por cima (4 M3; 1 mm de folga entre as duas faz o aperto) |
| Cápsula do cartão (preta, na água) | Janela de acrílico 2 mm colada por dentro, cartão seco atrás, 2 ímãs Ø20 × 5 em bolsos, tampa colada com silicone de aquário. O lábio de 1,6 encosta no vidro; a abertura tem chanfro de 45° para não fazer sombra nos chips |
| Botão (osso, por fora) | 2 ímãs na frente dos da cápsula, tampa colada. Fica ao lado do capuz e segura a cápsula pelo vidro |

### Energia e rede (justificativa)
- **24 V do trilho de lógica + regulador na caixa (Pololu D24V22F5, 5 V 2,5 A).** É a regra do doc 04: cada aparelho
  converte do trilho de 24 V e o USB só leva dados. 2,5 A é o que a Raspberry pede para a Zero 2 W.
- **5 V por USB desde a caixa de energia, não:** a 2,5 A, 2 × 3 m de fio 24 AWG (~0,5 Ω) perdem ~1,2 V. A Zero cairia abaixo de
  4,75 V nas fotos.
- **PoE, não:** a Zero 2 W não tem Ethernet. Seriam USB-Ethernet + splitter PoE + switch PoE, 3 peças a mais por câmera,
  só para alimentar.
- **Rede:** Wi-Fi 2,4 GHz da Zero. As fotos são poucas e agendadas.
- **Ligação:** o 5 V entra nos pinos 2 (5 V) e 6 (GND) da barra, com fio soldado direto, sem barra de pinos. O 24 V
  entra pelo prensa-cabo M12 da tampa, com laço de gotejamento embaixo da caixa, e sobe preso ao tubo até o teto.

## A conta do campo de visão (com refração; o rascunho errou aqui)
O rascunho fez a conta **sem refração**: tratou o caminho dentro da água como se fosse ar. Na água o ângulo fecha:
- **51° no ar viram 35,5° na água** (n = 1,34);
- **33,5° no ar viram 24,3°**.

O `campo_visao.py` refaz a conta traçando os raios pela lei de Snell (ar → vidro → água) e confere os números do `c7.scad`.

| Na água, a partir do vidro | Quadro (largura × altura) | 2 câmeras (470 e 1370) cobrem | O rascunho dizia (sem refração) |
|---|---|---|---|
| 0 (face de dentro do vidro) | 162 × 89 | 325 mm = 18 % | 178 de largura |
| 250 | 518 × 315 | 1037 mm = **57 %** | 795 de largura ("~125 mm descobertos em cada ponta") |
| 476 (vidro de trás) | 840 × 519 | 1680 mm = **93 %** | 1413 de largura ("2 cobrem os 1840") |

**Consequência:** as 2 câmeras cobrem quase todo o fundo (93 %), mas só **57 %** do aquário a 250 mm do vidro. A 250 mm,
3 câmeras dariam ~86 % e 4 dariam 100 %. **Decisão do usuário** (ver o fim).

## Peças impressas (PETG; por unidade; o aquário leva 2)
| Peça | Cor | Na mesa (mm) | ~g | Como imprime | O que faz |
|---|---|---|---|---|---|
| `caixa` | osso | 90 × 128 × 18 | 48 | frente na mesa, boca para cima | Almofadas da câmera (rebaixo da porca M2 por fora), colunas da Zero, ressaltos do regulador, 6 colunas da tampa, 2 nervuras do teto (insertos da abraçadeira, os 2 únicos insertos deitados) |
| `tampa_caixa` | osso | 90 × 128 × 3 | 23 | face de fora na mesa | 6 escareados, canal do cordão Ø2, furo do prensa-cabo M12, "AutoReefLab · C7" |
| `capuz` | **preto** | 208 × 126 × 59 | 73 | costas na mesa, boca para cima | Paredes a ≤ 42° da vertical (sem suporte), aba de 10 na boca para a espuma, furo da lente Ø14, alívio das pontas dos M2 |
| `abracadeira` | osso | 60 × 36 × 15 | 10 | fundo na mesa, canal para cima | 2 abas aparafusadas no teto da caixa, canal Ø19,55 do tubo, 4 insertos da presilha |
| `presilha` | osso | 30 × 36 × 13 | 6 | topo na mesa, canal para cima | Fecha o tubo (4 M3 × 20) |
| `capsula` | **preto** | 102 × 55 × 7 | 15 | face do vidro na mesa | Abertura 38 × 22 com chanfro, sede da janela 44,4 × 28,4, bolso do cartão, 2 bolsos de ímã (pele de 1,6 para o vidro) |
| `tampa_capsula` | **preto** | 102 × 55 × 5 | 9 | face de fora na mesa | Fecha a cápsula (colada); calço que segura o cartão contra a janela |
| `botao` | osso | 26 × 55 × 7 | 4 | face do vidro na mesa | 2 bolsos de ímã, pele de 1,6 para o vidro |
| `tampa_botao` | osso | 26 × 55 × 2 | 2 | deitada | Fecha o botão (colada) |

- **Totais:** 9 peças, ~190 g por unidade e ~380 g nas 2. A maior é o capuz (208 mm).
- **Suporte:** nenhuma peça precisa.
- **Paredes:** todas ≥ 2 mm, menos as almofadas da câmera (Ø4,7 com furo Ø2,4: parede de 1,15). O desenho da Raspberry só
  deixa livre um anel de Ø4,75 em volta de cada furo.
- **Cápsula e botão:** imprimir com 100 % de preenchimento e 4 perímetros. A cápsula fica na água, e o PETG precisa ficar
  estanque.

## Materiais (regra do recife)
- **O que fica na água:**
  - a cápsula e a tampa dela (PETG);
  - a janela de acrílico;
  - o silicone de aquário que cola as duas.
- **Ímãs da cápsula:** ficam **dentro** da cápsula fechada, atrás de 1,6 mm de PETG, sem contato com a água.
- **Cartão:** fica seco atrás da janela.
- **Metal na água:** nenhum.
- **Fora da água, na névoa:**
  - os parafusos de metal são de inox A4 com insertos de latão;
  - as cabeças expostas levam **tampinha de silicone**, como na torre: 4 na presilha, 2 na abraçadeira e 6 na tampa;
  - na câmera e no regulador, os parafusos são de nylon.
- **Tubo:** alumínio 6063-T6, fora da água.
- **Vedação da caixa:** cordão de silicone na tampa e prensa-cabo com vedação.

## Fontes (medidas usadas)
| Peça | Medidas | Fonte |
|---|---|---|
| Camera Module 3 Wide | Placa 25 × 23,862 × 1,12; furos Ø2,2 a 2,0 das bordas e a 2,0/14,5 da borda de baixo; lente a 14,4 da borda de baixo; bloco 10,8 □; ponta a 8,3 da placa; cano Ø6,95 × 4,07; conector 5,71 na borda de cima, profundidade total 12 | [desenho mecânico Wide](https://datasheets.raspberrypi.com/camera/camera-module-3-wide-mechanical-drawing.pdf) |
| Camera Module 3 (dados) | Wide: 102° × 67° (120° diag.), f = 2,75 mm, f/2,2, foco 5 cm–∞; 25 × 24 × 12,4; flat de 15 vias × 1 mm | [product brief](https://datasheets.raspberrypi.com/camera/camera-module-3-product-brief.pdf) |
| Pi Zero 2 W | 65 × 30; furos a 3,5 das bordas (58 × 23); mini HDMI a 12,4, USB a 41,4, USB de energia a 54; barra de 40 pinos centrada; entrada 5 V 2,5 A | [desenho mecânico](https://datasheets.raspberrypi.com/rpizero2/raspberry-pi-zero-2-w-mechanical-drawing.pdf), [product brief](https://datasheets.raspberrypi.com/rpizero2/raspberry-pi-zero-2-w-product-brief.pdf) |
| Flat 15 → 22 vias, 38 mm | Arducam "Ribbon Cable Set (1.5″, 2.87″, 5.9″)" (o de 1,5″ = 38 mm); a Pimoroni vende o mesmo comprimento | [Arducam](https://www.arducam.com/?p=81366), [Pimoroni](https://shop.pimoroni.com/products/camera-cable-raspberry-pi-zero-edition) |
| Regulador Pololu D24V22F5 (#2858) | 17,8 × 17,8 × 8; 2 furos Ø2,18 em cantos opostos, 13,21 entre si; entrada 5,3–36 V; 5 V 2,5 A | [Pololu 2858](https://www.pololu.com/product/2858) |
| Prensa-cabo Lapp SKINTOP ST-M 12 × 1,5 | Aperta 3,5–7, chave 15, comprimento 30, rosca 8; contraporca GMP-GL-M chave 17 | [Lapp PDF](https://products.lappgroup.com/artno=53111000PDF) (o mesmo da C4/C6) |
| Cartão Calibrite ColorChecker Classic Nano | 24 × 40 mm; 24 chips; espessura 1; área dos chips 22 × 36 | [tabela Calibrite](https://calibrite.com/wp-content/uploads/2023/11/Calibrite-Chart-comparison-chart-EN-1023.pdf), [X-Rite (espessura e chips)](https://www.xrite.com/categories/calibration-profiling/colorchecker-targets/colorchecker-classic-nano) |
| Ímã supermagnete S-20-05-N | Ø20 × 5 ±0,1, N42, niquelado, 12 g, 6,4 kg encostado no aço | [supermagnete](https://www.supermagnete.de/eng/disc-magnets-neodymium/disc-magnet-20mm-5mm_S-20-05-N) |
| Tubo de alumínio 3/4" × 16 SWG, 6063-T6 | Ø19,05 × 1,63 (RS vende em 1 m; para os ~1,8 m da frente do aquário, comprar a barra de 6 m do mesmo perfil) | [RS PRO 304-8005](https://uk.rs-online.com/web/p/metal-tubes/3048005) |
| Espuma EPDM preta 10 × 3 adesiva | EPDM, acrílico modificado, −40 a +75 °C, não é afetada por UV | [RS PRO 619-1720](https://uk.rs-online.com/web/p/foam-tapes/6191720) |
| Índice da água do mar | 1,34 (35 ‰, visível) | Quan & Fry 1995, [10.1364/AO.34.003477](https://doi.org/10.1364/AO.34.003477) |
| Insertos, parafusos | ruthex M3 Ø4,0 × 5,7, M2,5 Ø4,0 × 5,7, M2 Ø3,2 × 4,0; ISO 7045 / 10642 / 4032 | Os mesmos da torre e da C4/C6 |
| Regra de energia | Cada aparelho converte do trilho de 24 V; o USB só leva dados | `docs/04_arquitetura_eletronica.md` |

## ESTIMADO (sem cota na fonte; o código marca cada um)
- **Aquário:**
  - vidro da frente de 12 e vidro de trás de 12;
  - índice do vidro 1,52 (sodo-cálcico comum);
  - fundo de 500 por fora (o da cena).
- **Pupila da lente:** Ø1,25 (= f / N), na ponta da lente. A posição é ESTIMADA.
- **Distorção da Wide:**
  - 102 × 67 dá 109° na diagonal num quadro retilíneo; a Raspberry diz 120°;
  - para o capuz, o quadro é esticado nos cantos até 120° (o capuz fica mais largo, a favor da segurança);
  - para o cartão, uso o retilíneo, que é menor.
- **Camera Module 3:** largura do conector (16,5). O desenho põe o conector na borda de cima, a mais perto da lente; segui
  o desenho e girei a câmera.
- **Pi Zero 2 W:**
  - espessura 1,0;
  - furo Ø2,75;
  - conector da câmera 17 × 4,5 × 1,5;
  - altura dos componentes;
  - posição do microSD.
- **Flat:** entra ~4 mm em cada conector, então sobram 30 mm livres. A largura do lado de 22 vias é 11,5.
- **Pololu D24V22F5:** placa de 1,6, ordem dos pinos na borda (VIN, GND, GND, VOUT) e componentes no meio (9 × 9).
- **Cabos:** 24 V 2 × 0,5 mm² com Ø5; fios 22 AWG Ø1,6.
- **Ímãs:** a força através de ~15 mm (vidro de 12 + 2 peles de 1,6) não tem tabela publicada. A cápsula pesa ~30 g na
  água com os ímãs; conferir na primeira montagem que ela não escorrega. Se escorregar, trocar por S-20-10-N (Ø20 × 10).
- **Prensa-cabo:** altura da contraporca e forma da cúpula.

## Software (para o firmware da Zero; tudo automático)
- **Agenda:** fotos sempre no mesmo horário da luz fixa do aquário. O software **não** comanda a luz.
- **Exposição e balanço de branco:** travados (`AeEnable=0`, `AwbEnable=0`, ganho e tempo fixos).
- **Duas fotos por horário, com o foco automático da Wide (PDAF):**
  1. foco no **cartão**, a ~76 mm da lente (acima do mínimo de 50);
  2. foco nos **corais**.

  A profundidade de campo da Wide a f/2,2 não cobre o cartão e os corais na mesma foto.
- **Vidro sujo:** a foto do cartão mede o contraste entre os chips preto e branco. Abaixo do limiar, a rodada é
  descartada e marcada como "vidro sujo".
- **Cor:** a correção usa os 24 chips, sob a mesma luz dos corais. A cor continua sendo **tendência** (doc 08).
- **Imagem desvirada 180°:** a câmera está girada.

## Ordem de montagem (a mesma do `acesso_chave.py`)
0. **Insertos de latão** (ferro de solda):
   - **na caixa:** 4 M2,5 nas colunas da Zero; 2 M2 nos ressaltos do regulador; 4 M3 do capuz na frente (2 nas colunas
     de cima, 2 nos ressaltos de baixo); 6 M3 da tampa; 2 M3 nas nervuras do teto;
   - **na abraçadeira:** 4 M3.
1. **Bancada, caixa de frente para baixo:**
   - **câmera:** 4 M2 × 8 de nylon pela face de trás da placa, com as porcas M2 de nylon nos rebaixos da face de fora (fita
     segura a porca);
   - encaixar o flat na câmera;
   - **Zero 2 W:** 4 M2,5 × 6 inox; encaixar o flat na Zero;
   - **regulador:** 2 M2 × 6 de nylon;
   - soldar os fios: 5 V no pino 2, GND no pino 6, e o par de 24 V no regulador.
2. **Capuz na frente da caixa:** 4 M3 × 8 escareados, por dentro do capuz (a chave entra pela boca). Colar a espuma EPDM
   na aba da boca.
3. **Tampa de trás:**
   - prensa-cabo M12 com contraporca;
   - passar o cabo de 24 V pelo prensa-cabo;
   - cordão de silicone no canal;
   - 6 M3 × 8 escareados;
   - tampinhas de silicone nas 6 cabeças.
4. **Abraçadeira no teto da caixa:** 2 M3 × 10, com tampinhas.
5. **Cápsula e botão (bancada, antes da obra):**
   - colar a janela de acrílico na sede com silicone de aquário;
   - pôr o cartão e os 2 ímãs (polos opostos aos do botão);
   - colar a tampa com um cordão contínuo de silicone e esperar a cura (24 h, sem água);
   - no botão, os 2 ímãs e a tampa colada.
6. **Na obra:**
   - apoiar o tubo no canal da abraçadeira, com o capuz encostado no vidro;
   - presilha com 4 M3 × 20 e tampinhas;
   - o cabo de 24 V sobe preso ao tubo com abraçadeiras de nylon;
   - pôr a cápsula por dentro do vidro (mão na água uma vez, na instalação) e o botão por fora, encostado na lateral do
     capuz: ele marca a posição.

## Verificação (05/12/2026, do zero, `--sem-cache`)
- **Venv:** `../../../../monitor-diy/torre_tc/.venv/bin/python`.
- **OpenSCAD:** 2026.10.11, `--backend=Manifold --render`.
- **Verificadores da torre:** os 5 foram copiados da C6 (que veio da C4 e da torre) e adaptados. Cada um explica no
  cabeçalho o que mudou. Os originais não foram mexidos.
- **`campo_visao.py` é novo.**

```
./exportar.sh                 → RESULTADO: TODAS NA A1   (9 peças · ~190 g por unidade, ~380 g nas 2 · maior: capuz (208 mm))
validar_juntas.py --sem-cache → RESULTADO: TUDO PRESO
                                erros 0 · pedaços 0 · furo fechado 0 · interferência 0 · parafusos com problema 0 ·
                                soltos 0 · movimento de projeto impedido 0 · uso 0 · cabo dentro de peça 0
validar_juntas.py --autoteste → AUTOTESTE: ok (sem cada um dos 7 grupos de parafusos, ele acusa peça solta)
acesso_chave.py               → RESULTADO: TODOS ALCANÇÁVEIS   (26 parafusos: 26 com chave reta)
imprimibilidade.py            → RESULTADO: IMPRIME SEM SUPORTE (0 avisos)
                                insertos e porcas: 28 em furo em pé, 2 deitados (nervuras do teto da caixa: aviso)
folga_cabos.py                → RESULTADO: FOLGA OK (todos ≥ 0,5 mm)
                                5 linhas; menor folga 0,94 mm (fio 5 V × fio GND, na saída do regulador);
                                flat: 28 mm de caminho para 30 livres (2 mm de barriga)
campo_visao.py                → RESULTADO: CAMPO OK (conta confere, capuz fora do campo, cartão no quadro)
                                conta: 162 × 89 / 518 × 315 / 840 × 519, cobertura 18 / 57 / 93 % (confere ±1 mm)
                                capuz: 380 raios (5 pontos da pupila × 76 direções, cantos a 120°): 0 batem
                                cartão: 4 cantos dentro do quadro (45–89 % da borda), +3 mm para fora ainda dentro, raios livres
                                controles negativos: campo +25 % → 256 raios batem (acusou); canto 30 mm à direita → fora
                                (acusou); ponto 3 mm sob o lábio → tapado (acusou)
                                a cápsula ocupa 12,2 % da imagem (canto de baixo à direita)
```

### Movimentos livres de projeto
- **Ímãs:** discos nos bolsos; girar em volta do próprio eixo não muda nada.
- **Unidas por projeto:**
  - abraçadeira ao tubo, por atrito da presilha;
  - cápsula e botão ao vidro, pelos ímãs;
  - tampas da cápsula e do botão e a janela, coladas;
  - espuma ao capuz, adesiva;
  - prensa-cabo à tampa, rosqueado.

**Uso conferido:**
- a tampa da caixa sai 20 mm para trás sem os parafusos;
- a presilha sobe 30 mm sem os parafusos;
- sem a presilha, o tubo sai 30 mm por cima: a unidade sai do tubo.

### O que a verificação achou e foi corrigido nesta rodada
- **Espuma:** os cantos do quadro (diagonal de 120°) batiam na espuma. A boca do capuz passou de 202 × 122 para 208 × 126,
  e o botão e os ímãs foram para x = 120.
- **Cápsula:** o lábio fazia sombra de ~0,7 mm nos chips da borda de dentro. A abertura passou a 38 × 22, com chanfro de
  45° para o vidro.
- **Abraçadeira:** a parede entre os insertos da presilha e o canal tinha < 2 mm. O bloco foi alargado (36) e os
  insertos, afastados.
- **Regulador:** a chave reta batia nos componentes num dos furos. Os componentes ficam no meio (9 × 9); a chave reta agora
  alcança os dois furos.
- **Cabo de 24 V:** entrava torto no prensa-cabo. Agora chega pelo eixo.

## Lista de compras (por unidade; × 2 para o aquário)
| Item | Fabricante | Modelo | Qtd | Link |
|---|---|---|---|---|
| Câmera grande-angular | Raspberry Pi | Camera Module 3 Wide | 1 | [brief](https://datasheets.raspberrypi.com/camera/camera-module-3-product-brief.pdf) |
| Computador | Raspberry Pi | Zero 2 W (sem barra de pinos) | 1 | [brief](https://datasheets.raspberrypi.com/rpizero2/raspberry-pi-zero-2-w-product-brief.pdf) |
| microSD | — | 16 GB, A1 (ESTIMADO) | 1 | — |
| Flat 15 → 22 vias 38 mm | Arducam / Pimoroni | kit 1.5″/2.87″/5.9″ ou "Zero edition" 38 mm | 1 | [Arducam](https://www.arducam.com/?p=81366) |
| Regulador 24 → 5 V 2,5 A | Pololu | D24V22F5 #2858 | 1 | [Pololu](https://www.pololu.com/product/2858) |
| Prensa-cabo M12 + contraporca | Lapp | SKINTOP ST-M 12x1,5 + GMP-GL-M | 1 | [PDF](https://products.lappgroup.com/artno=53111000PDF) |
| Cartão de cor | Calibrite | ColorChecker Classic Nano | 1 | [X-Rite/Calibrite](https://www.xrite.com/categories/calibration-profiling/colorchecker-targets/colorchecker-classic-nano) |
| Acrílico cristal 2 mm | — | cortado 44 × 28 | 1 | — |
| Ímã de disco Ø20 × 5 N42 | supermagnete | S-20-05-N | 4 | [link](https://www.supermagnete.de/eng/disc-magnets-neodymium/disc-magnet-20mm-5mm_S-20-05-N) |
| Espuma EPDM preta 10 × 3 adesiva | RS PRO | 619-1720 (rolo de 10 m dá as 2) | ~0,7 m | [RS](https://uk.rs-online.com/web/p/foam-tapes/6191720) |
| Tubo de alumínio 3/4" × 16 SWG 6063-T6 | RS PRO ou barra local | 304-8005 (perfil) | ~1,8 m para as 2 | [RS](https://uk.rs-online.com/web/p/metal-tubes/3048005) |
| Cabo 2 × 0,5 mm² (24 V lógica) | — | Ø5 (ESTIMADO) | até o quadro | — |
| Fio de silicone 22 AWG vermelho/preto | — | — | 2 × 5 cm | — |
| Inserto de latão M3 / M2,5 / M2 | ruthex | RX-M3x5,7 / RX-M2,5x5,7 / RX-M2x4 | 16 / 4 / 2 | (os da torre) |
| Parafuso inox A4 M3 escareado | — | ISO 10642 × 8 | 10 | norma |
| Parafuso inox A4 M3 panela | — | ISO 7045 × 10 (2), × 20 (4) | 6 | norma |
| Parafuso inox A4 M2,5 panela | — | ISO 7045 × 6 | 4 | norma |
| Parafuso nylon M2 panela + porca nylon M2 | — | DIN 7985 × 8 (4) e × 6 (2) / ISO 4032 | 6 + 4 | norma |
| Tampinha de silicone para cabeça M3 | — | (a da torre) | 12 | — |
| Cordão de silicone Ø2 (tampa) | — | — | ~0,45 m | — |
| Silicone neutro de aquário | — | — | 1 bisnaga para as 2 | — |
| Abraçadeira de nylon (cabo no tubo) | — | 2,5 mm | ~6 | — |
| PETG osso #dcd6c8 + PETG preto | — | — | ~95 g + ~100 g | — |

Não comprei nem instalei nada, e não fiz push.

## Para o usuário decidir
1. **Cobertura (a conta do rascunho estava errada):** com refração, 2 Wide cobrem 93 % do vidro de trás, mas só 57 % a
   250 mm. Opções:
   - manter 2;
   - 3 câmeras (~86 % a 250 mm);
   - 4 câmeras (100 %).

   As unidades correm no tubo, então dá para mudar só a quantidade.
2. **Cápsula colada, não aparafusada:** fica menor no quadro, com 12 % da imagem em vez de ~18 %, e não tem metal nem
   parafuso na água. Para trocar o cartão (a X-Rite recomenda a cada ~2 anos), corta-se o silicone e imprime-se outra
   tampa.
3. **Cápsula no vidro:** o limpador magnético de vidro não passa nesse canto de ~100 × 55 mm, por dentro.
4. **Tubo:** 3/4" (Ø19,05). A cena C9 desenha Ø16; o eixo é o mesmo, então só o diâmetro difere.
5. **Câmera girada 180°** e Zero em pé embaixo dela (flat de 38 mm reto). A caixa fica alta e estreita (90 × 128 × 21).
