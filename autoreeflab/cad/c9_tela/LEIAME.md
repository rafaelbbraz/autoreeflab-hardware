# C9 · Tela touch com o app (dados reais, T179, 06/12/2026)

Equipamento novo da central dividida (`../../site/INSTRUMENTOS.md`, seção 21). É o Edge do doc 01 (agenda, fila, SQLite,
`painel_local`), saído da caixa de energia e posto numa tela de 7" na parede ao lado do aquário. Ela cria a rede Wi-Fi do
laboratório (ponto de acesso), vai à internet pelo cabo de rede da casa e recebe 24 V da caixa de energia (no nobreak).
Sem a tela, os instrumentos pausam no estado seguro (doc 01, "Edge travado").

## Peças compradas (medidas de datasheet)

| Peça | Medidas | Dados | Fonte |
|---|---|---|---|
| **Raspberry Pi Touch Display 2, 7"** | **120,24 × 189,32**, cantos R 8; espessura **14,92** sem o filme (vidro 0,7; degraus atrás 2,0 / 3,0 / 8,5); área ativa 86,94 × 154,56 (janela 88 × 155) | 720 × 1280 em retrato, toque capacitivo; −20 a +70 °C; alimentada pelos 5 V do GPIO da Pi; vem com 2 cabos flat, cabo de energia e **8 parafusos M2,5** | product brief RP-009106 (`datasheets/touch-display-2-product-brief.pdf`, p. 2 e 4; desenho em `datasheets/touch-display-2-7in-desenho.png`) |
| (furação atrás da tela) | chapa traseira 99,71 × 168,55, a 6,45 ± 0,5 do topo; tudo centrado na largura | **4 colunas Ø 5 para a Pi: 49 (largura) × 58 (altura)**, linhas a 86,21 e 144,21 do topo; **4 abas para a caixa: 70,71 × 140**, linhas a 18,21 e 158,21 do topo; conector DSI a ~105,6 do topo | idem, p. 4 |
| **Raspberry Pi 5** | placa 85 × 56, furos 58 × 49 (casam com as colunas da tela) | — | product brief da Pi 5 (o mesmo da V8, `../c8_central/datasheets/`) |
| **M.2 HAT+ + SSD NVMe** | 65 × 56,5, espaçador 16 | banco SQLite (WAL) do Edge | product brief do M.2 HAT+ (V8) |
| **Pololu D36V50F5** (24 → 5 V) | **25,4 × 25,4 × 9,5**, 3 furos de 0,086" (2,18 mm) | entrada 5,5–50 V, saída 5 V **5,5 A**; 7,0 g | pololu.com/product/4091/specs |

## Consumo

- Pi 5 + Touch Display 2: **5,26 W** com o sistema rodando e **7,46 W** na partida (medido pela Tom's Hardware, review da
  Touch Display 2); Pi 5 sozinha 2,55 W.
- SSD: ~2 W (doc 04). **Total ~7,3 W rodando, ~9,5 W na partida** → ~0,34 A em 24 V (conversor ~90 %, ESTIMADO).
- A Pi alimentada pelos pinos de 5 V (sem USB-PD) limita as portas USB a 600 mA (doc 04 [Geerling]); a tela não usa USB.

## ESTIMADO (medir na peça)
- profundidade da caixa: tela 14,92 + coluna da Pi + Pi + HAT+ (16) + SSD + folga de ar; fechar no modelo.
- eficiência do D36V50F5 a 24 V / 1,5 A.

## Próximo
`modelo/c9.scad` no nível da torre (LISTA_PECAS, FIXADORES, montada/peça, 4 verificadores): moldura impressa pela frente,
caixa traseira com a Pi, ventilação, entrada do cabo de 24 V e do cabo de rede, furos de parede e pé opcional de bancada.
